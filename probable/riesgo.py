"""Cerebro C4: agente de riesgo con veto (coordinacion/Plan_maestro.md).

Toda propuesta de entrada pasa por `revisar` antes de convertirse en una posición ficticia.
Revisa todas las reglas y devuelve todos los motivos de veto, no solo el primero. No existe
forma de saltarse un veto: no hay parámetro de anulación. Usa los límites aprobados por
Rivera en `config.Parametros` y exige que el cerebro (C2) haya validado la hipótesis."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from probable.cerebro import Registro, decision
from probable.config import Parametros

PERDIDA_DIARIA_MAX = Decimal("0.02")  # valor por defecto ajustable; propuesta que Rivera puede cambiar


@dataclass(frozen=True)
class Propuesta:
    hipotesis: str
    activo: str
    hora_senal: datetime
    hora_cotizacion: datetime
    precio: Decimal
    cantidad: Decimal
    modo: str = "simulacion"


@dataclass(frozen=True)
class Contexto:
    ahora: datetime
    sesion_abierta: bool
    posiciones_abiertas: int
    capital: Decimal
    perdida_del_dia: Decimal = Decimal(0)  # positiva si se pierde, en US$ ficticios
    conciliacion_pendiente: bool = False
    desconectado: bool = False


@dataclass(frozen=True)
class Dictamen:
    aprobada: bool
    motivos: list[str] = field(default_factory=list)


def revisar(p: Propuesta, c: Contexto, registro: Registro,
            parametros: Parametros | None = None,
            perdida_diaria_max: Decimal = PERDIDA_DIARIA_MAX) -> Dictamen:
    par = parametros or Parametros()
    m: list[str] = []
    if p.modo != "simulacion":
        m.append("solo se permite simulación: el dinero real está fuera del proyecto")
    h = registro.hipotesis.get(p.hipotesis)
    if h is None:
        m.append(f"hipótesis {p.hipotesis} no registrada en el cerebro")
    elif decision(h) != "vigilar en simulación":
        m.append(f"hipótesis {p.hipotesis} sin ventaja demostrada (decisión: {decision(h)})")
    if any(t.utcoffset() is None for t in (p.hora_senal, p.hora_cotizacion, c.ahora)):
        m.append("hora sin zona horaria")
    else:
        if c.ahora - p.hora_senal >= par.caducidad_senal:
            m.append("señal caducada")
        if p.hora_senal > c.ahora or p.hora_cotizacion > c.ahora:
            m.append("marca de tiempo en el futuro")
        if p.hora_cotizacion <= p.hora_senal:
            m.append("la cotización debe ser posterior a la señal")
        if c.ahora - p.hora_cotizacion > par.tolerancia_cotizacion:
            m.append("cotización atrasada")
    if not c.sesion_abierta:
        m.append("sesión cerrada")
    if c.desconectado:
        m.append("sin conexión con los datos")
    if c.conciliacion_pendiente:
        m.append("conciliación pendiente")
    if c.posiciones_abiertas >= par.max_posiciones:
        m.append("límite de posiciones abiertas alcanzado")
    if not all(isinstance(x, Decimal) and x.is_finite() for x in
               (p.precio, p.cantidad, c.capital, c.perdida_del_dia, perdida_diaria_max,
                par.fraccion_max_posicion, par.comision_por_operacion)):
        return Dictamen(False, [*m, "importes o límites no válidos"])
    if (c.capital <= 0 or c.perdida_del_dia < 0 or c.posiciones_abiertas < 0
            or not 0 < perdida_diaria_max <= 1 or not 0 < par.fraccion_max_posicion <= 1
            or par.comision_por_operacion < 0):
        m.append("contexto o límites no válidos")
    if p.precio <= 0 or p.cantidad <= 0:
        m.append("precio o cantidad no válidos")
    elif p.precio * p.cantidad > par.fraccion_max_posicion * c.capital:
        m.append("tamaño mayor que el máximo por posición")
    elif p.precio * p.cantidad + par.comision_por_operacion > c.capital:
        m.append("efectivo insuficiente para cubrir la comisión")
    if c.perdida_del_dia >= perdida_diaria_max * c.capital:
        m.append("pérdida diaria máxima alcanzada")
    return Dictamen(not m, m)
