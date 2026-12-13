"""Situación: qué hacer ahora, activo por activo (todo en simulación).

Cumple el contrato de comportamiento de CLAUDE.md: primero las posiciones abiertas, luego la
vigilancia; cada línea dice activo, hora de Lima, estado, motivo, acción, invalidación y próxima
revisión. Separa decisión y ejecución: una «REDUCCIÓN propuesta» no es una orden (los libros deciden
con sus reglas al cierre). Si los datos fallan o la cuenta no cuadra con los libros, bloquea las
entradas y lo dice. Las alertas solo se repiten cuando algo cambia.

Función pura: recibe el estado ya leído (posiciones de la cuenta paper, libros, operaciones de horas,
pronósticos) y devuelve líneas; `herramientas/situacion.py` hace la lectura y escribe el resultado."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

LIMA = ZoneInfo("America/Lima")
TOLERANCIA = 0.01  # acciones: diferencias menores son redondeo de fracciones
VIGENCIA_DIARIO = timedelta(days=4)  # el pronóstico diario va un día atrás (el VIX de FRED llega al día siguiente)


def lima(t: datetime) -> str:
    return t.astimezone(LIMA).strftime("%d-%m %H:%M")


@dataclass
class Linea:
    activo: str
    estado: str  # BÚSQUEDA, ESPERA, ENTRADA, MANTENIMIENTO, REDUCCIÓN, SALIDA (siempre simulados)
    motivo: str
    accion: str
    invalidacion: str
    proxima_revision: str
    origen: str  # «horas», «libros», «vigilancia»
    rota: bool = False  # ¿el precio ya rompió la invalidación?

    def clave(self) -> str:
        return f"{self.origen}|{self.activo}|{self.estado}|{self.rota}"


def _nivel(precio_ref: float, p05: float) -> float:
    return precio_ref * (1 + p05)


def evaluar(ahora: datetime, posiciones: dict[str, dict], libros: dict, ops_horas: list[dict],
            pronos_1d: dict[str, dict], pronos_2h: dict[str, dict], pendientes: set[str],
            proxima_diaria: datetime, proxima_corrida: datetime, vigilados: list[str]) -> tuple[list[Linea], list[str]]:
    """Devuelve (líneas, avisos). `posiciones`: {símbolo: {cantidad, precio}} de la cuenta paper.
    `pendientes`: símbolos con órdenes propias aún sin ejecutar."""
    avisos: list[str] = []
    ultimo = max((p["fecha"] for p in pronos_1d.values()), default=None)
    if ultimo is None or ahora - datetime.fromisoformat(ultimo).replace(tzinfo=ahora.tzinfo) > VIGENCIA_DIARIO:
        avisos.append(f"Pronóstico a 1 día vencido (último: {ultimo or 'ninguno'}): entradas bloqueadas.")

    abiertas_h = [o for o in ops_horas if "salida_id" not in o
                  or (o.get("salida_tipo") in ("al_cierre", "red") and o.get("precio_salida") is None
                      and o["fecha"] == ahora.date().isoformat())]
    horas: dict[str, float] = {}
    for o in abiertas_h:
        horas[o["simbolo"]] = horas.get(o["simbolo"], 0.0) + o["cantidad"]
    objetivo: dict[str, float] = {}
    for lb in libros.values():
        for s, q in lb.get("acciones", {}).items():
            objetivo[s] = objetivo.get(s, 0.0) + q

    lineas: list[Linea] = []
    rev_diaria = f"{lima(proxima_diaria)} (rutina diaria)"
    for o in abiertas_h:  # 1) operaciones de horas abiertas
        s, ref = o["simbolo"], o.get("precio_entrada") or o["senal_precio"]
        p2 = pronos_2h.get(s)
        nivel = _nivel(ref, p2["p05"]) if p2 else None
        precio = posiciones.get(s, {}).get("precio")
        rota = bool(nivel and precio and precio < nivel)
        al_cierre = o.get("salida_tipo") in ("al_cierre", "red")
        vence = datetime.fromisoformat(o["vence"])
        lineas.append(Linea(
            s, "SALIDA" if al_cierre else "MANTENIMIENTO",
            f"operación de horas «{o['estrategia']}» abierta a {ref:.2f}",
            "sale con la orden al cierre ya enviada" if al_cierre else
            f"mantener hasta {lima(vence)} y salir" + (" (red al cierre ya puesta en Alpaca)" if o.get("red_id") else ""),
            f"bajo {nivel:.2f} (escenario malo a 2 h)" if nivel else "sin pronóstico a 2 h: solo el vencimiento",
            lima(min(vence, proxima_corrida)), "horas", rota))

    for s in sorted(set(objetivo) | (set(posiciones) - set(horas))):  # 2) libros diarios
        real = posiciones.get(s, {}).get("cantidad", 0.0) - horas.get(s, 0.0)
        meta = objetivo.get(s, 0.0)
        if abs(real) < TOLERANCIA and meta < TOLERANCIA:
            continue
        p1, precio = pronos_1d.get(s), posiciones.get(s, {}).get("precio")
        # El pronóstico a 1 día suele ser de una sesión anterior (el VIX llega con un día de retraso): se usa su
        # ancho (p05) sobre el último cierre conocido, no su precio viejo.
        ref = posiciones.get(s, {}).get("cierre_previo") or (p1["cierre"] if p1 else None)
        nivel = _nivel(ref, p1["p05"]) if p1 and ref else None
        rota = bool(nivel and precio and precio < nivel)
        inval = f"bajo {nivel:.2f} (escenario malo a 1 día)" if nivel else "sin pronóstico a 1 día"
        if abs(real - meta) < TOLERANCIA:
            estado, accion = ("REDUCCIÓN", "propuesta: revisar el tamaño al cierre (no es una orden)") if rota else ("MANTENIMIENTO", "mantener")
            motivo = f"{meta:.3f} acciones según los libros"
        elif s in pendientes:
            estado = "ENTRADA" if meta > real else ("SALIDA" if meta < TOLERANCIA else "REDUCCIÓN")
            accion, motivo = "orden ya enviada: se ejecuta a la apertura", f"de {real:.3f} a {meta:.3f} acciones"
        else:
            estado, accion = "MANTENIMIENTO", "pendiente de conciliación: no abrir nada en este activo"
            motivo = f"la cuenta tiene {real:.3f} y los libros {meta:.3f}, sin orden pendiente"
            avisos.append(f"{s}: la cuenta paper no cuadra con los libros ({real:.3f} frente a {meta:.3f}).")
        lineas.append(Linea(s, estado, motivo, accion, inval, rev_diaria, "libros", rota))

    bloqueo = next((a for a in avisos if "bloqueadas" in a or "no cuadra" in a), None)
    con_posicion = {x.activo for x in lineas}
    for s in vigilados:  # 3) vigilancia: activos sin posición
        if s in con_posicion:
            continue
        p2 = pronos_2h.get(s)
        if p2 is None:
            lineas.append(Linea(s, "BÚSQUEDA", "sin pronóstico a 2 h todavía", "esperar datos", "—", lima(proxima_corrida), "vigilancia"))
        elif p2.get("entrar") and not bloqueo:
            lineas.append(Linea(s, "ENTRADA", p2.get("porque", ""), "candidata (las estrategias de horas deciden)",
                                f"bajo {_nivel(p2['cierre'], p2['p05']):.2f}", lima(proxima_corrida), "vigilancia"))
        else:
            motivo = p2.get("porque", "") if not bloqueo else f"{bloqueo} ({p2.get('porque', '')})"
            lineas.append(Linea(s, "ESPERA", motivo, "no entrar", "—", lima(proxima_corrida), "vigilancia"))
    return lineas, avisos


def nuevas(lineas: list[Linea], previas: dict[str, str]) -> list[Linea]:
    """Solo lo que cambió respecto del último estado avisado de cada activo (evita alertas repetidas).
    `previas`: {«origen|activo»: última clave}. De la vigilancia solo alerta una ENTRADA."""
    return [x for x in lineas if previas.get(f"{x.origen}|{x.activo}") != x.clave()
            and (x.origen != "vigilancia" or x.estado == "ENTRADA")]


def redactar(ahora: datetime, lineas: list[Linea], avisos: list[str], alertas: list[Linea]) -> str:
    def tabla(filas: list[Linea]) -> list[str]:
        return ["| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |", "|---|---|---|---|---|---|",
                *[f"| {x.activo} | {x.estado}{' ⚠' if x.rota else ''} | {x.motivo} | {x.accion} | {x.invalidacion} | {x.proxima_revision} |"
                  for x in filas]]
    pos = [x for x in lineas if x.origen != "vigilancia"]
    vig = [x for x in lineas if x.origen == "vigilancia"]
    return "\n".join([
        f"# Situación a las {lima(ahora)} de Lima (simulación)", "",
        ("Generado por `herramientas/situacion.py`. Todo es simulación en la cuenta paper: un estado no es una orden "
         "y una decisión no confirma una ejecución. ⚠ = el precio ya rompió la invalidación."), "",
        "## Datos", "", *([f"- {a}" for a in avisos] or ["- Sin problemas detectados."]), "",
        "## Alertas nuevas", "", *([f"- {x.activo}: {x.estado} · {x.motivo} · {x.accion}" for x in alertas] or ["- Ninguna."]), "",
        "## Posiciones abiertas (primero)", "", *(tabla(pos) if pos else ["Sin posiciones."]), "",
        "## Vigilancia", "", *tabla(vig), ""])


def a_dict(x: Linea) -> dict:
    return asdict(x)
