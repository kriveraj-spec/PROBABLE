"""Parámetros aprobados por Rivera el 8 de diciembre de 2026 (paso 2). Solo simulación."""

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal


@dataclass(frozen=True)
class Parametros:
    caducidad_senal: timedelta = timedelta(minutes=5)
    tolerancia_cotizacion: timedelta = timedelta(seconds=2)
    capital_ficticio: Decimal = Decimal(1000)  # US$ ficticios, no es dinero autorizado
    max_posiciones: int = 1
    fraccion_max_posicion: Decimal = Decimal("0.10")
    horizonte: timedelta = timedelta(hours=4)  # salida fija de G01
    ventana_nivel: int = 20  # barras cerradas previas
    duracion_barra: timedelta = timedelta(minutes=15)
    tolerancia_salida: timedelta = timedelta(minutes=1)  # más tarde se marca salida tardía
    comision_por_operacion: Decimal = Decimal(0)  # se fija en el paso 4 (costos)
    estrategia: str = "G01-demo"
    version: str = "0.1"
