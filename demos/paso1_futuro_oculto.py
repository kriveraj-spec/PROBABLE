"""Paso 1 del tablero: demostración manual con futuro oculto.

Datos 100 % ficticios. Sin red, sin cuentas y sin órdenes. Nunca abre posiciones:
los límites de la cartera ficticia siguen sin aprobar (paso 2), así que una entrada
posible solo se registra como observación.

Tres casos que la demostración debe distinguir:
  * RECHAZO: la mecha cruza el nivel y el cierre queda debajo. Se espera.
  * ESPERA: el cierre supera el nivel, pero todavía no hay una cotización posterior a la decisión.
  * BLOQUEO: llega una cotización atrasada (origen viejo). Se bloquea la entrada y se avisa.

Uso:  uv run python -m demos.paso1_futuro_oculto
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

LIMA = ZoneInfo("America/Lima")
DURACION = timedelta(minutes=15)
VENTANA = 20  # barras cerradas previas para el nivel (G01)
CADUCIDAD_SENAL = timedelta(minutes=5)  # provisional, a decidir en el paso 2
TOLERANCIA_COTIZACION = timedelta(seconds=2)  # provisional, a decidir en el paso 2


@dataclass(frozen=True)
class Barra:
    inicio: datetime  # la marca es el inicio, como en Alpaca
    apertura: float
    maximo: float
    minimo: float
    cierre: float
    volumen_relativo: float
    latencia: timedelta = timedelta(seconds=1)

    @property
    def disponible_desde(self) -> datetime:
        return self.inicio + DURACION + self.latencia


@dataclass(frozen=True)
class Cotizacion:
    origen: datetime  # hora en que la plaza generó el precio
    recepcion: datetime  # hora en que llegó a la laptop
    compra: float
    venta: float


@dataclass(frozen=True)
class Decision:
    hora: datetime
    estado: str
    motivo: str
    invalidacion: str
    proxima_revision: str

    def aviso(self, activo: str = "ACTIVO-FICTICIO") -> str:
        h = self.hora.astimezone(LIMA).strftime("%H:%M:%S")
        return (
            f"{h} Lima · SIMULACIÓN · {activo} · {self.estado}\n"
            f"    Motivo: {self.motivo}\n"
            f"    Invalidación: {self.invalidacion}\n"
            f"    Próxima revisión: {self.proxima_revision}"
        )


def _lima(t: datetime) -> str:
    return t.astimezone(LIMA).strftime("%H:%M:%S")


def ejecutar(barras: list[Barra], cotizaciones: list[Cotizacion], limites_aprobados: bool = False):
    """Recorre los eventos en orden de llegada y solo ve lo disponible en cada instante."""
    eventos = [(b.disponible_desde, 0, b) for b in barras]
    eventos += [(c.recepcion, 1, c) for c in cotizaciones]
    eventos.sort(key=lambda e: (e[0], e[1]))

    vistas: list[Barra] = []
    pendiente: dict | None = None
    decisiones: list[Decision] = []

    for ahora, _, ev in eventos:
        if pendiente and ahora > pendiente["vence"]:
            decisiones.append(Decision(
                pendiente["vence"], "DESCARTAR",
                "La señal venció sin cotización ejecutable válida.",
                "—", "Siguiente vela cerrada."))
            pendiente = None

        if isinstance(ev, Barra):
            previas = vistas[-VENTANA:]
            vistas.append(ev)
            if len(previas) < VENTANA:
                continue  # historia insuficiente: no se decide
            nivel = max(b.maximo for b in previas)
            if ev.cierre > nivel:
                pendiente = {"nivel": nivel, "decidida": ahora, "vence": ahora + CADUCIDAD_SENAL}
                decisiones.append(Decision(
                    ahora, "ESPERAR",
                    f"Cierre {ev.cierre:.2f} por encima del nivel {nivel:.2f} "
                    f"(volumen relativo {ev.volumen_relativo:.1f}). Falta una cotización "
                    "posterior a la decisión.",
                    f"Cotización bajo {nivel:.2f} antes de entrar.",
                    f"Al recibir cotización o a las {_lima(pendiente['vence'])}."))
            elif ev.maximo > nivel:
                decisiones.append(Decision(
                    ahora, "ESPERAR (RECHAZO)",
                    f"La mecha llegó a {ev.maximo:.2f} sobre el nivel {nivel:.2f}, "
                    f"pero cerró en {ev.cierre:.2f}. No hay ruptura.",
                    "No aplica: no hay señal.", "Siguiente vela cerrada."))
            continue

        # Cotización
        if not pendiente or ev.origen <= pendiente["decidida"]:
            continue  # anterior a la decisión: no sirve para ejecutar
        atraso = ev.recepcion - ev.origen
        if atraso > TOLERANCIA_COTIZACION:
            decisiones.append(Decision(
                ahora, "BLOQUEO",
                f"Cotización atrasada {atraso.total_seconds():.0f} s "
                f"(tolerancia {TOLERANCIA_COTIZACION.total_seconds():.0f} s). Entradas bloqueadas.",
                "Datos vencidos: no se usa este precio.",
                f"Cotización vigente antes de las {_lima(pendiente['vence'])}."))
            continue
        if ev.venta <= pendiente["nivel"]:
            decisiones.append(Decision(
                ahora, "DESCARTAR", f"El precio vendedor {ev.venta:.2f} volvió bajo el nivel.",
                "—", "Siguiente vela cerrada."))
        elif limites_aprobados:
            decisiones.append(Decision(
                ahora, "ENTRADA SIMULADA", f"Compra ficticia al precio vendedor {ev.venta:.2f}.",
                f"Cierre bajo {pendiente['nivel']:.2f}.",
                f"Salida fija a las {_lima(ahora + timedelta(hours=4))}."))
        else:
            decisiones.append(Decision(
                ahora, "OBSERVAR",
                f"Entrada simulable al precio vendedor {ev.venta:.2f}, pero no se abre: "
                "los límites de la cartera ficticia no están aprobados.",
                f"Cierre bajo {pendiente['nivel']:.2f}.", "Decisión de Rivera (paso 2)."))
        pendiente = None
    return decisiones


# ---------- Escenario ficticio (lunes 7-dic-2026; Lima = UTC-5) ----------
T0 = datetime(2026, 12, 7, 10, 0, tzinfo=UTC)  # 05:00 Lima, inicio de la historia ficticia


def escenario_barras() -> list[Barra]:
    barras = []
    for i in range(VENTANA):  # historia tranquila bajo 100, con máximo exacto 100,00
        maximo = 100.00 if i == 12 else 99.60 + (i % 5) * 0.05
        barras.append(Barra(T0 + i * DURACION, 99.4, maximo, 99.1, 99.5, 1.0))
    # 10:00–10:15 Lima: la mecha cruza y cierra debajo (rechazo)
    barras.append(Barra(datetime(2026, 12, 7, 15, 0, tzinfo=UTC), 99.6, 100.70, 99.2, 99.30, 1.2))
    # 10:15–10:30 Lima: cierra encima con volumen 1,7
    barras.append(Barra(datetime(2026, 12, 7, 15, 15, tzinfo=UTC), 99.3, 100.90, 99.3, 100.80, 1.7))
    # 10:30–10:45 Lima: futuro que la decisión de las 10:30 no puede ver
    barras.append(Barra(datetime(2026, 12, 7, 15, 30, tzinfo=UTC), 100.8, 101.2, 100.1, 100.4, 1.1))
    return barras


def _hora(h, m, s=0):
    return datetime(2026, 12, 7, h, m, s, tzinfo=UTC)


def cotizaciones_normales() -> list[Cotizacion]:
    return [
        Cotizacion(_hora(15, 29, 58), _hora(15, 29, 59), 100.75, 100.78),  # antes de decidir
        Cotizacion(_hora(15, 30, 3), _hora(15, 30, 3), 100.82, 100.85),  # vigente
    ]


def cotizaciones_atrasadas() -> list[Cotizacion]:
    return [
        Cotizacion(_hora(15, 30, 2), _hora(15, 30, 40), 100.82, 100.85),  # 38 s de atraso
    ]


def main() -> None:
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    for titulo, cots in [("A. Cotización vigente", cotizaciones_normales()),
                         ("B. Cotización atrasada", cotizaciones_atrasadas())]:
        print(f"\n=== {titulo} ===")
        for d in ejecutar(escenario_barras(), cots):
            print(d.aviso())


if __name__ == "__main__":
    main()

__all__ = ["Barra", "Cotizacion", "Decision", "ejecutar", "replace"]
