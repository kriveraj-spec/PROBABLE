"""Paso 3: reproducción local sin red.

Procesa eventos ficticios o grabados en orden de llegada y guarda una bitácora de solo
adiciones (JSONL). Al reiniciar, reconstruye el estado desde la bitácora, ignora eventos ya
procesados, no repite avisos y exige conciliar antes de volver a operar.

Toda entrada pasa antes por el agente de riesgo (cerebro C4, `probable.riesgo`): si la hipótesis
no está validada por el cerebro, o se rompe cualquier límite, la señal se descarta con los
motivos del veto. El dictamen se guarda en la bitácora para que un reinicio reproduzca la misma
decisión aunque el registro del cerebro haya cambiado después.

Solo simulación: no hay red, cuentas, órdenes reales ni modelos de lenguaje.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

from probable import riesgo
from probable.cerebro import Registro
from probable.config import Parametros

LIMA = ZoneInfo("America/Lima")


def instante(texto: str) -> datetime:
    valor = datetime.fromisoformat(texto)
    if valor.tzinfo is None:
        raise ValueError("hora sin zona horaria")
    return valor.astimezone(UTC)


@dataclass(frozen=True)
class Aviso:
    clave: str
    hora: str  # ISO en UTC
    estado: str
    motivo: str
    invalidacion: str
    proxima_revision: str

    def texto(self, activo: str) -> str:
        h = instante(self.hora).astimezone(LIMA).strftime("%H:%M:%S")
        return (
            f"{h} Lima · SIMULACIÓN · {activo} · {self.estado}\n"
            f"    Motivo: {self.motivo}\n"
            f"    Invalidación: {self.invalidacion}\n"
            f"    Próxima revisión: {self.proxima_revision}"
        )


def _lima(t: datetime) -> str:
    return t.astimezone(LIMA).strftime("%H:%M:%S")


def _precio(valor: object) -> Decimal:
    try:
        precio = Decimal(str(valor))
    except InvalidOperation as exc:
        raise ValueError("precio inválido") from exc
    if not precio.is_finite() or precio <= 0:
        raise ValueError("precio no positivo o no finito")
    return precio


class Motor:
    """Una estrategia, un activo, una posición ficticia como máximo."""

    def __init__(self, bitacora: Path, activo: str, parametros: Parametros | None = None,
                 registro: Registro | None = None, hipotesis: str | None = None):
        self.ruta = Path(bitacora)
        self.activo = activo
        self.p = parametros or Parametros()
        self.avisos: list[Aviso] = []
        self.operaciones: list[dict] = []
        self._claves: set[str] = set()
        self._ids: set[str] = set()
        self._nuevos: list[Aviso] = []
        self._reproduciendo = False
        self.conectado = True
        self.sesion_abierta = True
        self.conciliacion_pendiente = False
        self.maximos: list[Decimal] = []
        self.pendiente: dict | None = None
        self.posicion: dict | None = None
        self.efectivo = self.p.capital_ficticio
        self.ultima: datetime | None = None
        # Por defecto, el registro real del cerebro: sin hipótesis validada no hay entradas.
        self.registro = registro if registro is not None else Registro.cargar()
        self.hipotesis = hipotesis or self.p.estrategia
        self._dictamenes: dict[str, dict] = {}  # dictámenes ya registrados, por evento
        self._evento_actual: str | None = None
        self._dictamen_nuevo: dict | None = None

        if self.ruta.exists():
            self._reconstruir()

    # ---------- persistencia ----------
    def _reconstruir(self) -> None:
        self._reproduciendo = True
        n = 0
        registros = [json.loads(linea) for linea in self.ruta.read_text(encoding="utf-8").splitlines()
                     if linea.strip()]
        self._dictamenes = {r["evento_id"]: r for r in registros if r["registro"] == "dictamen"}
        for registro in registros:
            if registro["registro"] == "evento":
                n += 1
                self._ids.add(registro["evento"]["id"])
                self._evento_actual = registro["evento"]["id"]
                try:
                    self._aplicar(registro["evento"])
                except (ValueError, KeyError, ArithmeticError) as exc:
                    raise ValueError(f"evento {self._evento_actual} inválido al reconstruir: {exc}") from exc
            elif registro["registro"] == "aviso":
                aviso = Aviso(**registro["aviso"])
                self._claves.add(aviso.clave)
                self.avisos.append(aviso)
        self._reproduciendo = False
        if n:  # el proceso se reinició: conciliar antes de actuar
            self.procesar({"id": f"reinicio-{n}", "tipo": "reinicio",
                           "recepcion": self.ultima.isoformat()})

    def procesar(self, evento: dict) -> list[Aviso]:
        """Aplica un evento nuevo. Los duplicados se ignoran sin efecto."""
        if evento["id"] in self._ids:
            return []
        ahora = instante(evento["recepcion"])
        if self.ultima is not None and ahora < self.ultima:
            raise ValueError("orden temporal: evento anterior al último procesado")
        self._nuevos = []
        self._evento_actual, self._dictamen_nuevo = evento["id"], None
        self._aplicar(evento)
        self._ids.add(evento["id"])
        lineas = [json.dumps({"registro": "evento", "evento": evento}, ensure_ascii=False)]
        if self._dictamen_nuevo:
            lineas.append(json.dumps(self._dictamen_nuevo, ensure_ascii=False))
        lineas += [json.dumps({"registro": "aviso", "aviso": asdict(a)}, ensure_ascii=False)
                   for a in self._nuevos]
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8") as f:  # un solo write por evento
            f.write("\n".join(lineas) + "\n")
            f.flush()
            os.fsync(f.fileno())
        return list(self._nuevos)

    def _avisar(self, hora: datetime, estado: str, motivo: str, invalidacion: str = "—",
                proxima: str = "—") -> None:
        if self._reproduciendo:
            return  # el aviso ya está en la bitácora
        p = self.p
        clave = f"{p.estrategia}|{p.version}|{self.activo}|{hora.isoformat()}|{estado}"
        if clave in self._claves:
            return
        aviso = Aviso(clave, hora.isoformat(), estado, motivo, invalidacion, proxima)
        self._claves.add(clave)
        self.avisos.append(aviso)
        self._nuevos.append(aviso)

    # ---------- reglas ----------
    def _entradas_bloqueadas(self) -> str | None:
        if not self.conectado:
            return "sin conexión de datos"
        if not self.sesion_abierta:
            return "sesión terminada"
        if self.conciliacion_pendiente:
            return "conciliación pendiente"
        if self.posicion is not None:
            return f"ya hay {self.p.max_posiciones} posición abierta (máximo)"
        return None

    def _descartar_pendiente(self, hora: datetime, motivo: str) -> None:
        if self.pendiente:
            self._avisar(hora, "DESCARTAR", motivo, proxima="Siguiente vela cerrada.")
            self.pendiente = None

    def _aplicar(self, e: dict) -> None:
        ahora = instante(e["recepcion"])
        # Validar antes de mover el reloj o descartar una señal. También al reconstruir.
        aplicar = getattr(self, f"_e_{e['tipo']}")
        if e["tipo"] == "barra":
            if ahora < instante(e["inicio"]) + self.p.duracion_barra:
                raise ValueError("vela abierta: no puede usarse antes de su cierre")
            if _precio(e["cierre"]) > _precio(e["maximo"]):
                raise ValueError("cierre superior al máximo de la vela")
        elif e["tipo"] == "cotizacion":
            if instante(e["origen"]) > ahora:
                raise ValueError("cotización futura respecto de la recepción")
            if _precio(e["compra"]) > _precio(e["venta"]):
                raise ValueError("cotización cruzada")
        self.ultima = ahora
        if self.pendiente and ahora >= self.pendiente["vence"]:
            self._avisar(self.pendiente["vence"], "DESCARTAR",
                         "La señal venció sin cotización ejecutable válida.",
                         proxima="Siguiente vela cerrada.")
            self.pendiente = None
        aplicar(e, ahora)

    def _e_barra(self, e: dict, ahora: datetime) -> None:
        maximo, cierre = Decimal(str(e["maximo"])), Decimal(str(e["cierre"]))
        previas = self.maximos[-self.p.ventana_nivel:]
        self.maximos.append(maximo)
        if len(previas) < self.p.ventana_nivel:
            return
        nivel = max(previas)
        if cierre > nivel:
            bloqueo = self._entradas_bloqueadas()
            if bloqueo:
                self._avisar(ahora, "OBSERVAR",
                             f"Cierre {cierre} sobre el nivel {nivel}, sin entrada: {bloqueo}.",
                             proxima="Siguiente vela cerrada.")
                return
            vence = ahora + self.p.caducidad_senal
            self.pendiente = {"nivel": nivel, "decidida": ahora, "vence": vence}
            self._avisar(ahora, "ESPERAR",
                         f"Cierre {cierre} sobre el nivel {nivel} (volumen relativo "
                         f"{e.get('volumen_relativo', '?')}). Falta una cotización posterior.",
                         f"Cotización bajo {nivel} antes de entrar.",
                         f"Al recibir cotización o a las {_lima(vence)}.")
        elif maximo > nivel:
            self._avisar(ahora, "ESPERAR (RECHAZO)",
                         f"La mecha llegó a {maximo} sobre el nivel {nivel}, pero cerró en "
                         f"{cierre}. No hay ruptura.", proxima="Siguiente vela cerrada.")

    def _e_cotizacion(self, e: dict, ahora: datetime) -> None:
        origen = instante(e["origen"])
        compra, venta = Decimal(str(e["compra"])), Decimal(str(e["venta"]))
        atraso = ahora - origen
        if atraso > self.p.tolerancia_cotizacion:
            if self.pendiente or self.posicion:
                self._avisar(ahora, "BLOQUEO",
                             f"Cotización atrasada {atraso.total_seconds():.0f} s. No se usa.",
                             "Datos vencidos.", "Siguiente cotización vigente.")
            return
        if self.posicion and origen >= self.posicion["salida_programada"]:
            if self.conciliacion_pendiente or not self.conectado:
                self._avisar(ahora, "BLOQUEO", "Salida debida, pero falta conciliar.",
                             proxima="Conciliación.")
                return
            self._cerrar(ahora, origen, compra)
            return
        if not self.pendiente or origen <= self.pendiente["decidida"]:
            return
        bloqueo = self._entradas_bloqueadas()
        if bloqueo:
            self._descartar_pendiente(ahora, f"Entrada bloqueada: {bloqueo}.")
            return
        if venta <= self.pendiente["nivel"]:
            self._descartar_pendiente(ahora, f"El precio vendedor {venta} volvió bajo el nivel.")
            return
        monto = self.efectivo * self.p.fraccion_max_posicion
        cantidad = (monto / venta).quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
        dictamen = self._revisar_riesgo(ahora, origen, venta, cantidad)
        if not dictamen["aprobada"]:
            self._descartar_pendiente(ahora, "Veto del agente de riesgo: " + "; ".join(dictamen["motivos"]) + ".")
            return
        costo = cantidad * venta + self.p.comision_por_operacion
        self.efectivo -= costo
        salida = ahora + self.p.horizonte
        self.posicion = {"cantidad": cantidad, "precio_entrada": venta, "entrada": ahora,
                         "costo_entrada": costo,
                         "salida_programada": salida, "nivel": self.pendiente["nivel"]}
        self.operaciones.append({"tipo": "compra", "hora": ahora.isoformat(),
                                 "cantidad": str(cantidad), "precio": str(venta)})
        self._avisar(ahora, "ENTRADA SIMULADA",
                     f"Compra ficticia de {cantidad} a {venta} (precio vendedor), "
                     f"{costo.quantize(Decimal('0.01'))} de {self.p.capital_ficticio}.",
                     f"Salida fija; nivel de referencia {self.pendiente['nivel']}.",
                     f"Salida programada a las {_lima(salida)}.")
        self.pendiente = None

    def _perdida_del_dia(self, ahora: datetime) -> Decimal:
        hoy = ahora.astimezone(LIMA).date()
        neto = sum((Decimal(o["resultado"]) for o in self.operaciones
                    if o["tipo"] == "venta" and instante(o["hora"]).astimezone(LIMA).date() == hoy),
                   Decimal(0))
        return max(Decimal(0), -neto)

    def _revisar_riesgo(self, ahora: datetime, origen: datetime, precio: Decimal,
                        cantidad: Decimal) -> dict:
        """Dictamen del agente de riesgo. Al reconstruir se reutiliza el de la bitácora."""
        if self._reproduciendo and self._evento_actual in self._dictamenes:
            return self._dictamenes[self._evento_actual]
        propuesta = riesgo.Propuesta(self.hipotesis, self.activo, self.pendiente["decidida"], origen,
                                     precio, cantidad)
        contexto = riesgo.Contexto(ahora, self.sesion_abierta, 1 if self.posicion else 0, self.efectivo,
                                   self._perdida_del_dia(ahora), self.conciliacion_pendiente,
                                   not self.conectado)
        d = riesgo.revisar(propuesta, contexto, self.registro, self.p)
        registro = {"registro": "dictamen", "evento_id": self._evento_actual,
                    "aprobada": d.aprobada, "motivos": d.motivos}
        self._dictamen_nuevo = registro
        return registro

    def _cerrar(self, ahora: datetime, origen: datetime, compra: Decimal) -> None:
        pos = self.posicion
        ingreso = pos["cantidad"] * compra - self.p.comision_por_operacion
        # El ingreso ya descuenta la salida. La compra también tuvo comisión.
        resultado = ingreso - pos["costo_entrada"]
        self.efectivo += ingreso
        tardia = origen - pos["salida_programada"] > self.p.tolerancia_salida
        self.operaciones.append({"tipo": "venta", "hora": ahora.isoformat(),
                                 "cantidad": str(pos["cantidad"]), "precio": str(compra),
                                 "resultado": str(resultado), "tardia": tardia})
        nota = (" Salida tardía: evaluación incompleta para el horizonte de G01."
                if tardia else "")
        self._avisar(ahora, "SALIDA SIMULADA",
                     f"Venta ficticia de {pos['cantidad']} a {compra} (precio comprador). "
                     f"Resultado {resultado.quantize(Decimal('0.01'))}.{nota}",
                     proxima="Siguiente vela cerrada.")
        self.posicion = None

    def _e_desconexion(self, e: dict, ahora: datetime) -> None:
        self.conectado = False
        self._descartar_pendiente(ahora, "Desconexión: la señal no puede ejecutarse.")
        if self.posicion:
            self._avisar(ahora, "AVISO",
                         "Datos interrumpidos con posición ficticia abierta. Se conserva la "
                         "última posición conocida; no se asume cierre ni protección.",
                         proxima="Al reconectar: conciliar.")
        else:
            self._avisar(ahora, "AVISO", "Datos interrumpidos. Entradas bloqueadas.",
                         proxima="Al reconectar: conciliar.")

    def _e_reconexion(self, e: dict, ahora: datetime) -> None:
        self.conectado = True
        self.conciliacion_pendiente = True
        self._avisar(ahora, "CONCILIAR", "Conexión recuperada. Conciliar antes de actuar.",
                     proxima="Conciliación.")

    def _e_reinicio(self, e: dict, ahora: datetime) -> None:
        self.pendiente = None
        self.conciliacion_pendiente = True
        self._avisar(ahora, "CONCILIAR", "Proceso reiniciado. Conciliar antes de actuar.",
                     proxima="Conciliación.")

    def _e_conciliacion(self, e: dict, ahora: datetime) -> None:
        esperado_cant = self.posicion["cantidad"] if self.posicion else Decimal(0)
        cant, efectivo = Decimal(e["cantidad"]), Decimal(e["efectivo"])
        if cant == esperado_cant and efectivo == self.efectivo:
            self.conciliacion_pendiente = False
            self._avisar(ahora, "CONCILIADO", f"Posición {cant} y efectivo {efectivo} coinciden.",
                         proxima="Siguiente evento.")
        else:
            self.conciliacion_pendiente = True
            self._avisar(ahora, "INCIDENTE",
                         f"Conciliación no coincide: registrado {esperado_cant} y "
                         f"{self.efectivo}; recibido {cant} y {efectivo}. Operaciones bloqueadas.",
                         proxima="Revisión manual de Rivera.")

    def _e_fin_sesion(self, e: dict, ahora: datetime) -> None:
        self.sesion_abierta = False
        self._descartar_pendiente(ahora, "Fin de sesión: no se abren posiciones nuevas.")
        if self.posicion:
            self.conciliacion_pendiente = True
            self._avisar(ahora, "FIN DE SESIÓN",
                         "Posición ficticia abierta queda pendiente de conciliar.",
                         proxima="Inicio de la próxima sesión.")
        else:
            self._avisar(ahora, "FIN DE SESIÓN", "Sin posiciones abiertas.",
                         proxima="Inicio de la próxima sesión.")

    def _e_inicio_sesion(self, e: dict, ahora: datetime) -> None:
        self.sesion_abierta = True
