"""Vigencia del pronóstico mensual al presentar las decisiones del cerebro."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

ASUNTO_RIESGO = "Riesgo del mercado de EE. UU. el próximo mes"


def fecha_lima() -> date:
    return datetime.now(ZoneInfo("America/Lima")).date()


def aviso_temporal(asunto: str, corte: str, hoy: date) -> str | None:
    """El cierre del mes t respalda exclusivamente el pronóstico para el mes t+1."""
    if asunto != ASUNTO_RIESGO:
        return None
    try:
        fin = date.fromisoformat(f"{corte}-01")
        objetivo = date(fin.year + (fin.month == 12), fin.month % 12 + 1, 1)
    except (ValueError, OverflowError):
        return "Pendiente de una fecha de corte mensual válida."
    mes = hoy.replace(day=1)
    if mes == objetivo:
        return None
    if mes > objetivo:
        return (
            f"Evaluación histórica para {objetivo:%Y-%m}, con datos hasta {corte}. "
            f"Pendiente de una estimación para {mes:%Y-%m}."
        )
    return f"Pronóstico para {objetivo:%Y-%m}, posterior al mes consultado ({mes:%Y-%m})."
