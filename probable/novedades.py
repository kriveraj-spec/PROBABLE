"""Lo que pasa afuera: qué se publicó, a qué activo toca, cuánto suele moverlo y si después se cumplió.

Pedido de Rivera (27-dic-2026): «sigue investigando todo innovando y mejorando el pensamiento de probable, su conciencia
en internet que funcione». Funciones puras: el lector está en `herramientas/novedades.py`.

- Cada novedad tiene una clase fija por reglas (no la interpreta un modelo de lenguaje) y los activos que toca.
- La expectativa es la probabilidad de un día fuerte, más movido de lo normal (LAB-NV1). No dice hacia dónde.
- Se anota antes de que abra la sesión que juzga y se califica después. Nunca vota ni abre operaciones.
"""

from __future__ import annotations

import re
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
           "fed": "anuncio de la Fed", "empleo": "dato de empleo", "ipc": "dato de inflación",
           "prensa": "noticias de prensa", "oficial": "comunicado oficial"}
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


def clave_viva(clase: str, activo: str) -> str:
    """Como `clave`, pero los fondos amplios y los del Tesoro usan lo medido en 1994–2015 (LAB-NV2)."""
    amplio = "bolsa" if activo in ("SPY", "QQQ", "IWM", "DIA") else "tesoro" if activo in ("TLT", "IEF") else None
    return f"{clase}:{amplio}" if amplio and clase in MACRO else clave(clase, activo)


def con_numero(medido: dict, macro: dict) -> tuple[dict[str, dict], set[str]]:
    """(lo medido, clases que se ganaron poner número): resultados si pasó LAB-NV1 y las fechas que pasaron LAB-NV2."""
    usan = {k for k, x in macro.items() if x["pasa"]}
    medidas = {**medido.get("medidas", {}), **{k: {"n": macro[k]["n"], "de_mas": macro[k]["de_mas"], "opina": True} for k in usan}}
    if medido.get("todas", {}).get("pasa"):
        usan |= set(medido["medidas"]) if medido.get("sin_resultados", {}).get("pasa") else {"resultados"}
    return medidas, usan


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
        # Con un reporte de resultados el mismo día, el movimiento es del reporte y no de lo demás.
        for k in ["resultados"] if "resultados" in v["claves"] else v["claves"]:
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


# ---------------------------------------------------------------- en vivo
def toca_oficial(fuente: str, titulo: str, categoria: str = "") -> list[str]:
    """Activos que toca un comunicado oficial. Vacío: se lee, pero no apunta a nada de lo que miro."""
    t = titulo.lower()
    tiene = lambda *xs: any(re.search(rf"\b{x}", t) for x in xs)
    if fuente == "Fed":
        return ["SPY", "QQQ", "TLT", "IEF"] if "monetary" in categoria.lower() or tiene("fomc", "federal open market") else []
    if fuente in ("Empleo", "Inflación", "Precios al productor"):
        return ["SPY", "QQQ", "TLT"]
    if fuente == "PIB e ingresos":
        return ["SPY", "QQQ", "TLT"] if tiene("personal income", "gdp", "gross domestic") else []
    if fuente == "Banco Central Europeo":
        return ["EFA"] if tiene("monetary policy decision", "monetary policy statement") else []
    if fuente.startswith("Energía"):
        return (["USO"] if tiene("oil", "crude", "petroleum", "gasoline", "diesel") else []) + (["UNG"] if tiene("natural gas", "lng") else [])
    if fuente == "Casa Blanca":
        return [a for a, xs in {"SPY": ("tariff", "trade", "import"), "FXI": ("china", "chinese"), "SMH": ("semiconductor", "chip", "artificial intelligence"),
                                "XLE": ("oil", "energy", "drilling"), "CPER": ("copper",), "XBI": ("drug", "pharmaceutical")}.items() if tiene(*xs)]
    return []


def apertura(d: date) -> datetime:
    from probable import mente
    return datetime.combine(d, APERTURA, mente.NY)


def agenda(d: date) -> list[str]:
    """Fed, empleo e inflación con fecha oficial en esa sesión."""
    import json

    from probable import calendario
    ruta = calendario.PROXIMAS.parent / "macro_proximas.json"
    m = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    return [k for k, xs in (("fed", {x.isoformat() for x in calendario.proximas()}), ("empleo", m.get("empleo", [])), ("ipc", m.get("ipc", [])))
            if d.isoformat() in xs]


def esperar(novedades: list[dict], sesion: date | None, c: pd.DataFrame, medidas: dict, usan: set[str], previas: list[dict], ahora: datetime) -> list[dict]:
    """Lo que espera de la próxima sesión, solo de lo ya publicado y visto antes de que abra. Si llega algo más se anota otra
    versión: la anterior no se toca y se juzga la última."""
    if sesion is None or ahora >= apertura(sesion):
        return []
    toca: dict[str, dict] = {}
    for n in novedades:
        if n.get("juzga") == sesion.isoformat():
            for a in n["activos"]:
                x = toca.setdefault(a, {"claves": set(), "por": []})
                x["claves"] |= {clave_viva(k, a) for k in n["clases"]}
                x["por"].append(n["id"])
    for k in agenda(sesion):
        for a in c.columns:
            toca.setdefault(a, {"claves": set(), "por": []})["claves"].add(clave_viva(k, a))
    ultima = {(e["sesion"], e["activo"]): e for e in previas}
    f, _ = fuertes(c)
    vara = f.rolling(MEMORIA, min_periods=MINIMO).mean().iloc[-1]
    out = []
    for a, x in sorted(toca.items()):
        if a not in vara.index or not np.isfinite(vara[a]):
            continue
        claves = sorted(x["claves"])
        antes = ultima.get((sesion.isoformat(), a))
        if antes and antes["claves"] == claves:
            continue
        p, manda = expectativa(float(vara[a]), [k for k in claves if k in usan], medidas)
        out.append({"sesion": sesion.isoformat(), "activo": a, "claves": claves, "por": x["por"][-5:], "vara": round(float(vara[a]), 4),
                    "prob": round(p, 4), "manda": manda, "hasta": str(c.index[-1]), "registrada": ahora.isoformat(timespec="seconds")})
    return out


def validas(filas: list[dict]) -> list[dict]:
    """Las que cuentan: calificadas, y la última versión anotada antes de abrir para cada activo y sesión."""
    return list({(e["sesion"], e["activo"]): e for e in filas if "fuerte" in e}.values())


def calificar(filas: list[dict], c: pd.DataFrame, ahora: datetime) -> int:
    """Llena `fuerte` y `movio` de las sesiones que ya cerraron. No cambia lo que se había esperado."""
    pend = [e for e in filas if "fuerte" not in e and date.fromisoformat(e["sesion"]) in c.index]
    if not pend:
        return 0
    f, _ = fuertes(c)
    r = c.pct_change(fill_method=None)
    n = 0
    for e in pend:
        d = date.fromisoformat(e["sesion"])
        if e["activo"] in c and np.isfinite(f.at[d, e["activo"]]):
            e.update(fuerte=int(f.at[d, e["activo"]]), movio=round(float(r.at[d, e["activo"]]), 5), calificada=ahora.isoformat(timespec="seconds"))
            n += 1
    return n


def marcador(filas: list[dict]) -> dict:
    """Cómo le va en vivo donde puso un número distinto de lo normal, contra no haber leído nada."""
    todas = validas(filas)
    x = [e for e in todas if e.get("manda")]
    if not x:
        return {"casos": 0, "sin_cambio": len(todas), "sin_cambio_fuertes": int(sum(e["fuerte"] for e in todas)),
                "sin_cambio_normal": round(float(sum(e["vara"] for e in todas)), 1)}
    y, p, v = (np.array([e[k] for e in x], float) for k in ("fuerte", "prob", "vara"))
    return {"casos": len(x), "sesiones": len({e["sesion"] for e in x}), "prometido": round(float(p.mean()), 4), "paso": round(float(y.mean()), 4),
            "vara": round(float(v.mean()), 4), "mejora_%": round(100 * float(1 - ((y - p) ** 2).mean() / max(((y - v) ** 2).mean(), 1e-9)), 1)}
