"""Cerebro C7: filtro de propuestas de hipótesis (coordinacion/Plantilla_hipotesis.md).

Antes de pre-registrar una tanda, Claude o Codex llenan una propuesta. Este módulo la revisa:
exige mecanismo y referencia, información distinta de las ya descartadas, y potencia
suficiente para detectar el efecto que la literatura sugiere tras costos. Así se gasta el
presupuesto de hipótesis (C3) solo en ideas que podrían demostrarse con los datos disponibles."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist

from probable.cerebro import Registro, decision


def efecto_minimo(sigma: float, n: int, alfa: float = 0.05, potencia: float = 0.8,
                  variantes: int = 1) -> float:
    """Exceso medio mínimo detectable (misma unidad que sigma) con una prueba unilateral y
    corrección de Bonferroni por `variantes` (aproximación prudente al Reality Check)."""
    if n < 2 or sigma <= 0:
        raise ValueError("se necesitan n ≥ 2 y sigma > 0")
    z = NormalDist().inv_cdf
    return (z(1 - alfa / variantes) + z(potencia)) * sigma / n ** 0.5


@dataclass(frozen=True)
class Propuesta:
    id: str
    mecanismo: str  # por qué existiría el efecto (riesgo, comportamiento, flujos)
    referencia: str  # artículo o fuente publicada
    informacion: str  # qué información nueva aporta
    frecuencia: str
    variantes: int
    n_esperado: int  # observaciones independientes en el periodo de diseño
    sigma: float  # desviación del exceso por observación (estimada sin mirar el diseño)
    efecto_esperado: float  # exceso neto que sugiere la literatura, tras costos


def revisar(p: Propuesta, registro: Registro) -> list[str]:
    """Devuelve los motivos de rechazo; lista vacía si la propuesta puede pre-registrarse."""
    m = []
    if len(p.mecanismo.strip()) < 20:
        m.append("falta un mecanismo económico explícito")
    if not p.referencia.strip():
        m.append("falta una referencia publicada")
    if p.id in registro.hipotesis:
        m.append("el id ya existe: una variación necesita un id nuevo")
    descartadas = {h.informacion for h in registro.hipotesis.values() if decision(h) == "descartar"}
    if p.informacion in descartadas:
        m.append(f"la información '{p.informacion}' ya se probó y se descartó")
    if p.variantes > 12:
        m.append("más de 12 variantes: reducir antes de gastar presupuesto de hipótesis")
    if p.efecto_esperado <= 0:
        m.append("el efecto esperado tras costos debe ser positivo")
    elif p.efecto_esperado < efecto_minimo(p.sigma, p.n_esperado, variantes=p.variantes):
        m.append("potencia insuficiente: con estos datos el efecto esperado no se detectaría")
    return m
