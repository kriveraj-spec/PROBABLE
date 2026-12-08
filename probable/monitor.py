"""Cerebro C5: vigilancia secuencial en vivo (simulada) y alertas.

Acumula evidencia nueva, mes a mes, de una hipótesis ya cerrada en el laboratorio, sin operar y
sin tocar el bloque sellado 2025-01-02 … 2026-12-08. Solo cuentan observaciones que empiezan
el 2026-12-09 o después.

Prueba de razón de probabilidades secuencial de Wald (SPRT): con cada observación x se suma
log LR = (δ·x − δ²/2)/σ², comparando H1 (exceso medio δ) frente a H0 (exceso 0). Se puede
mirar cada mes sin inflar el error, a diferencia de repetir una prueba t: con A = ln((1−β)/α)
y B = ln(β/(1−α)), la probabilidad de una alerta "a favor" falsa es ≤ α."""

from __future__ import annotations

import json
import math
import os
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

INICIO_VIGILANCIA = date(2026, 12, 9)


@dataclass(frozen=True)
class Observacion:
    fecha_inicio: date
    fecha_fin: date
    x: float  # exceso medio de la observación (p. ej., promedio de los 8 ETF en un cambio de mes)
    completos: int  # activos con datos completos
    esperados: int


@dataclass
class Vigilancia:
    hipotesis: str
    delta: float  # exceso por observación si H1 fuera cierta
    sigma: float  # desviación de x por observación, fijada con datos históricos ≤ 2024
    alfa: float = 0.05
    beta: float = 0.20

    def __post_init__(self) -> None:
        if not all(math.isfinite(x) and x > 0 for x in (self.delta, self.sigma, self.alfa, self.beta)):
            raise ValueError("parámetros no positivos o no finitos")
        if self.alfa + self.beta >= 1:
            raise ValueError("alfa y beta deben sumar menos que uno")
        self.observaciones: list[Observacion] = []

    @property
    def limite_a_favor(self) -> float:
        return math.log((1 - self.beta) / self.alfa)

    @property
    def limite_en_contra(self) -> float:
        return math.log(self.beta / (1 - self.alfa))

    def agregar(self, o: Observacion) -> list[str]:
        """Registra una observación y devuelve las alertas que genera."""
        alertas = []
        if (o.fecha_fin < o.fecha_inicio or not math.isfinite(o.x)
                or not 0 <= o.completos <= o.esperados or o.esperados <= 0):
            raise ValueError("observación con fechas, cobertura o rendimiento inválidos")
        if o.fecha_inicio < INICIO_VIGILANCIA:
            raise ValueError("observación dentro del bloque sellado o del pasado: no cuenta")
        if any(p.fecha_inicio == o.fecha_inicio for p in self.observaciones):
            raise ValueError("observación duplicada")
        if self.observaciones and o.fecha_inicio <= self.observaciones[-1].fecha_fin:
            raise ValueError("observaciones solapadas o desordenadas")
        if o.completos < o.esperados:
            alertas.append(f"calidad: {o.esperados - o.completos} activo(s) sin datos completos; no se cuenta")
            return alertas
        antes = self.estado()
        self.observaciones.append(o)
        despues = self.estado()
        if despues != antes:
            alertas.append(f"cambio de estado: {antes} → {despues}")
        if abs(o.x) > 5 * self.sigma:
            alertas.append("valor extremo (> 5 σ): revisar datos antes de confiar")
        return alertas

    def log_lr(self) -> float:
        d, s2 = self.delta, self.sigma ** 2
        return sum((d * o.x - d * d / 2) / s2 for o in self.observaciones)

    def estado(self) -> str:
        llr = self.log_lr()
        if llr >= self.limite_a_favor:
            return "evidencia a favor: proponer a Rivera la prueba final"
        if llr <= self.limite_en_contra:
            return "evidencia en contra: archivar la hipótesis"
        return "sin decisión: seguir acumulando"

    def resumen(self) -> dict:
        n = len(self.observaciones)
        media = sum(o.x for o in self.observaciones) / n if n else float("nan")
        return {"hipotesis": self.hipotesis, "observaciones": n, "exceso_medio": media,
                "log_lr": self.log_lr(), "limite_a_favor": self.limite_a_favor,
                "limite_en_contra": self.limite_en_contra, "estado": self.estado()}

    def guardar(self, ruta: Path) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ruta.parent,
                                             delete=False) as f:
                temporal = Path(f.name)
                for o in self.observaciones:
                    f.write(json.dumps(asdict(o), default=str, allow_nan=False) + "\n")
                f.flush()
                os.fsync(f.fileno())
            temporal.replace(ruta)
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)

    def cargar(self, ruta: Path) -> None:
        if not ruta.exists():
            return
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            d["fecha_inicio"] = date.fromisoformat(d["fecha_inicio"])
            d["fecha_fin"] = date.fromisoformat(d["fecha_fin"])
            if d["completos"] != d["esperados"]:
                raise ValueError("observación incompleta en la bitácora")
            self.agregar(Observacion(**d))


def meses_esperados(delta: float, sigma: float, alfa: float = 0.05, beta: float = 0.20) -> float:
    """Número medio de observaciones hasta decidir si H1 es cierta (aproximación de Wald)."""
    a, b = math.log((1 - beta) / alfa), math.log(beta / (1 - alfa))
    paso = delta ** 2 / (2 * sigma ** 2)  # E[log LR] por observación bajo H1
    return ((1 - beta) * a + beta * b) / paso
