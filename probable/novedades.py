"""Lo que pasa afuera: qué se publicó, a qué activo toca, cuánto suele moverlo y si después se cumplió.

Pedido de Rivera (27-dic-2026): «sigue investigando todo innovando y mejorando el pensamiento de probable, su conciencia
en internet que funcione». Funciones puras: el lector está en `herramientas/novedades.py`.

- Cada novedad tiene una clase fija por reglas (no la interpreta un modelo de lenguaje) y los activos que toca.
- La expectativa es la probabilidad de un día fuerte, más movido de lo normal (LAB-NV1). No dice hacia dónde.
- Se anota antes de que abra la sesión que juzga y se califica después. Nunca vota ni abre operaciones.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, time, timedelta

import numpy as np
import pandas as pd

from probable import dias

APERTURA = time(9, 30)
VIDA, MEMORIA, MINIMO = 20, 250, 120
FICTICIOS, MIN_CASOS = 50, 100
ITEMS = (("resultados", ("2.02",)), ("grave", ("1.03", "3.01", "4.01", "4.02")), ("recorte", ("2.05", "2.06")),
         ("acuerdo", ("1.01", "2.01")), ("directivos", ("5.02",)), ("deuda", ("2.03",)), ("votacion", ("5.07",)),
         ("anuncio", ("7.01", "8.01")))
FORMAS = (("informe", ("10-Q", "10-K")), ("accionista", ("SC 13D", "SC 13G", "SCHEDULE 13D", "SCHEDULE 13G")),
          ("emision", ("S-3", "424B")), ("junta", ("DEF 14A",)))
MACRO = ("fed", "empleo", "ipc")
NOMBRES = {"resultados": "resultados del trimestre", "grave": "un aviso grave (quiebra, auditor o cuentas que ya no valen)",
           "recorte": "recorte o pérdida de valor", "acuerdo": "un acuerdo o una compra", "directivos": "cambio de directivos",
           "deuda": "deuda nueva", "votacion": "votación de accionistas", "anuncio": "un anuncio de la empresa",
           "otro 8-K": "un aviso a la SEC", "informe": "informe trimestral o anual", "accionista": "un accionista grande",
           "interno": "un directivo compró o vendió", "emision": "emisión de acciones o deuda", "junta": "junta de accionistas",
           "fed": "anuncio de la Fed", "empleo": "dato de empleo", "ipc": "dato de inflación"}
FONDOS = ("SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "SMH", "KRE", "XBI",
          "VNQ", "EEM", "EFA", "FXI", "EWZ", "GDX")
BONOS = ("TLT", "IEF", "HYG", "LQD")


def grupo(a: str) -> str:
    return "empresa" if a in dias.EMPRESAS else "bonos" if a in BONOS else "fondos" if a in FONDOS else "otros"


def clases_sec(forma: str, items: str = "") -> list[str]:
    """Clases de un documento de la SEC. Las enmiendas (/A) y los formularios sin clase no cuentan."""
    if forma == "8-K":
        puestos = {x.strip() for x in items.split(",")}
        return [n for n, xs in ITEMS if puestos & set(xs)] or ["otro 8-K"]
    if forma == "4":
        return ["interno"]
    return [n for n, xs in FORMAS if not forma.endswith("/A") and any(forma == x or (x == "424B" and forma.startswith(x)) for x in xs)]


def clave(clase: str, activo: str) -> str:
    return f"{clase}:{grupo(activo)}" if clase in MACRO else clase


def sesion_que_juzga(cuando: datetime, sesiones: list[date]) -> date | None:
    """Primera sesión que abre después de publicarse (`cuando` en hora de Nueva York; `sesiones` en orden)."""
    d = cuando.date() if cuando.time() < APERTURA else cuando.date() + timedelta(days=1)
    i = int(np.searchsorted(np.array(sesiones, dtype="datetime64[D]"), np.datetime64(d)))
    return sesiones[i] if i < len(sesiones) else None


# ---------------------------------------------------------------- cuánto suele mover
def fuertes(c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(día fuerte 1/0, frecuencia de días fuertes que ya se sabía al cierre anterior), por fecha y activo."""
    r = c.pct_change(fill_method=None)
    vol = np.sqrt((r**2).ewm(halflife=VIDA, min_periods=60).mean()).shift(1)
    f = (r.abs() > vol).where(r.notna() & vol.notna()).astype(float)
    return f, f.rolling(MEMORIA, min_periods=MINIMO).mean().shift(1)


def aprender(casos: pd.DataFrame) -> dict[str, dict]:
    """casos: una fila por activo, sesión y clase con `clave`, `fuerte`, `vara` → cuánto se aparta cada clase de su vara."""
    out = {}
    for k, x in casos.groupby("clave"):
        n, de_mas = len(x), float((x.fuerte - x.vara).sum())
        out[str(k)] = {"n": n, "de_mas": round(de_mas, 4), "opina": n >= MIN_CASOS}
    return out


def efecto(m: dict | None) -> float:
    """Puntos de probabilidad que suma una clase, encogidos hacia cero si hay pocos casos."""
    return m["de_mas"] / (m["n"] + FICTICIOS) if m and m["opina"] else 0.0


def sumar_vivo(medidas: dict[str, dict], vivos: Iterable[dict]) -> dict[str, dict]:
    """Lo medido en la historia más lo calificado en vivo: así sigue aprendiendo de lo que pasa."""
    out = {k: dict(v) for k, v in medidas.items()}
    for v in vivos:
        for k in v["claves"]:
            m = out.setdefault(k, {"n": 0, "de_mas": 0.0, "opina": False})
            m["n"], m["de_mas"] = m["n"] + 1, m["de_mas"] + v["fuerte"] - v["vara"]
            m["opina"] = m["opina"] or m["n"] >= MIN_CASOS
    return out


def expectativa(vara: float, claves: Iterable[str], medidas: dict[str, dict]) -> tuple[float, str | None]:
    """(probabilidad de día fuerte, clase que manda). Manda la que más se aparta; None si ninguna opina."""
    e = {k: efecto(medidas.get(k)) for k in claves}
    k = max(e, key=lambda x: abs(e[x]), default=None)
    if k is None or not e[k]:
        return vara, None
    return float(np.clip(vara + e[k], 0.01, 0.99)), k
