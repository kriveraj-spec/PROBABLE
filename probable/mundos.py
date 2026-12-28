"""Los mercados donde corren las miles de cuentas además de la bolsa (LAB-MC2, pedido de Rivera del 28-dic-2026: «que esté en
todos los mercados, o memecoins, o coins»): cripto y el resto del mundo. Cada activo paga su costo medido."""

from __future__ import annotations

import json
from pathlib import Path

from probable.intradia import DESLIZAMIENTO, MEDIO_SPREAD, MEDIO_SPREAD_CRIPTO, TARIFA_CRIPTO
from probable.miles import SESION, Mundo

MEDIDO = Path(__file__).resolve().parents[1] / "calibraciones" / "mercados.json"  # la misma medición que usa la cuenta de todos los mercados
_ACTIVOS: dict[str, dict] = json.loads(MEDIDO.read_text(encoding="utf-8"))["activos"] if MEDIDO.exists() else {}


def costo(activo: str) -> float:
    """Ida y vuelta: medio spread medido y deslizamiento por lado; en cripto, además la comisión de Alpaca (0,25 % por lado).
    Nunca menos que el supuesto de siempre."""
    cripto = "/" in activo
    supuesto = MEDIO_SPREAD_CRIPTO if cripto else MEDIO_SPREAD.get(activo, 2e-4)
    return 2 * (max(1e-4 * (_ACTIVOS.get(activo, {}).get("media_dif_pb") or 0.0), supuesto) + DESLIZAMIENTO + (TARIFA_CRIPTO if cripto else 0.0))


def _usd(*nombres: str) -> tuple[str, ...]:
    return tuple(f"{n}/USD" for n in nombres)


GRANDES = _usd("BTC", "ETH", "SOL", "XRP", "ADA", "AVAX", "LINK", "LTC", "BCH", "DOT")
MEMECOINS = _usd("DOGE", "SHIB", "PEPE", "WIF", "BONK", "TRUMP")
OTRAS = _usd("UNI", "AAVE", "FIL", "CRV", "GRT", "SUSHI", "YFI", "LDO", "ARB")
CRIPTO = Mundo("cripto", {"todas": (*GRANDES, *MEMECOINS, *OTRAS), "grandes": GRANDES, "memecoins": MEMECOINS, "otras": OTRAS},
               {"todo el día": (0, 300), "de 0 a 8 h": (0, 96), "de 8 a 16 h": (96, 192), "de 16 a 24 h": (192, 300)}, 288, 300, 4.9, costo,
               cortos=False, huecos=True, caminos=2000, monedas=500, libres=500, monedas_libres=250)

MATERIAS = ("USO", "UNG", "SLV", "CPER", "DBA", "GDX")
MONEDAS = ("UUP", "FXE", "FXY")
PAISES = ("EEM", "EFA", "EWJ", "EWZ", "FXI", "INDA", "EWG")
BONOS = ("IEF", "LQD", "HYG")
SECTORES = ("XLE", "XLF", "XLV", "XLU", "XBI")
GLOBAL = Mundo("global", {"todos": ("SPY", *MATERIAS, *MONEDAS, *PAISES, *BONOS, *SECTORES), "materias primas": MATERIAS, "países": PAISES,
                          "monedas y bonos": (*MONEDAS, *BONOS), "sectores": SECTORES}, SESION, 78, 78, 2.5, costo, ("SPY",),
               huecos=True, caminos=2000, monedas=500, libres=500, monedas_libres=250)
