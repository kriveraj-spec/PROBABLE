"""La lectura del gráfico de un activo por plazos, como la escribe un analista: tendencia, media de 20 y MACD en 4 horas,
día, semana y mes (pedido de Rivera, 27-dic-2026: que cuente todo lo que muestra una app de análisis).

Reúne lo que ya existía (`probable.temporalidades`) y lo pone en palabras. Solo usa velas cerradas. Describe el gráfico:
LAB-CM1, LAB-CM2 y LAB-56 mostraron que nada de esto acierta la dirección por sí solo, así que no abre operaciones."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import temporalidades as tp
from probable.intradia import ZONA

PLAZOS = ("4 h", "día", "semana", "mes")
PALABRA = {1: "sube", -1: "baja", 0: "lateral", None: "sin datos"}
EN = {"4 h": "4 horas", "día": "días", "semana": "semanas", "mes": "meses"}
MEDIA = 20


def _cerradas(diarias: pd.DataFrame, momento: pd.Timestamp, velas: pd.DataFrame | None) -> dict[str, pd.Series]:
    """Cierres de cada plazo con las velas ya terminadas en `momento`, con las mismas reglas que `temporalidades.analizar`."""
    t = pd.Timestamp(momento).tz_convert(ZONA)
    hoy = t.tz_localize(None).normalize()
    c = diarias.assign(fecha=pd.to_datetime(diarias.fecha)).sort_values("fecha").set_index("fecha").close
    c = c.loc[(c.index < hoy) | ((c.index == hoy) & (t.hour >= 16))]
    out = {"día": c}
    for n, p in (("semana", "W"), ("mes", "M")):
        g = c.groupby(c.index.to_period(p)).last()
        out[n] = g.loc[g.index < hoy.to_period(p)]
    if velas is not None and len(velas):
        ini = pd.to_datetime(velas.timestamp, utc=True).dt.tz_convert(ZONA)
        k = (ini.dt.hour * 60 + ini.dt.minute - 570) // 5
        v = pd.DataFrame({"ini": ini, "dia": ini.dt.date, "g": k // tp.CORTAS["4 h"][0], "close": velas.close})
        v = v.loc[(k >= 0) & (k < 78) & (ini + pd.Timedelta(minutes=5) <= t)].sort_values("ini")
        g = v.groupby(["dia", "g"]).close.last()
        if len(g) and v.dia.iloc[-1] == t.date() and t.hour < 16 and not (g.index[-1][1] == 0 and (t.hour, t.minute) >= (13, 30)):
            g = g.iloc[:-1]  # la que está en curso no cuenta
        out["4 h"] = g
    return out


def _macd(c: pd.Series) -> dict | None:
    if len(c) < 35:  # 26 de la media lenta y 9 de la señal
        return None
    linea = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    barras = (linea - linea.ewm(span=9, adjust=False).mean()).to_numpy()
    d = np.sign(np.diff(barras[-40:]))
    sigue = int(np.argmax(d[::-1] != d[-1])) if (d != d[-1]).any() else len(d)
    return {"barra": int(np.sign(barras[-1])), "linea": int(np.sign(linea.iloc[-1])), "va": int(d[-1]), "velas": sigue}


def leer(diarias: pd.DataFrame, momento: pd.Timestamp, velas: pd.DataFrame | None = None) -> dict:
    """diarias: fecha, high, low, close. velas (opcional): timestamp, open, high, low, close de 5 minutos."""
    a = tp.analizar(diarias, momento, velas=velas)
    cs = _cerradas(diarias, momento, velas)
    out = {"fecha": str(cs["día"].index[-1].date()), "precio": round(float(cs["día"].iloc[-1]), 4), "plazos": {}}
    for n in PLAZOS:
        x, c = a["plazos"].get(n), cs.get(n)
        if not x or c is None or not len(c):
            continue
        media = float(c.iloc[-MEDIA:].mean()) if len(c) >= MEDIA else None
        out["plazos"][n] = {"tendencia": x["tendencia"], "media20": None if media is None else round(media, 4),
                            "sobre_media": None if media is None else int(np.sign(c.iloc[-1] - media)), "macd": _macd(c),
                            "maximo": round(x["maximo"], 4) if np.isfinite(x["maximo"]) else None,
                            "minimo": round(x["minimo"], 4) if np.isfinite(x["minimo"]) else None}
    return out


def lados(x: dict) -> dict[str, int]:
    return {n: p["tendencia"] for n, p in x["plazos"].items() if p["tendencia"] is not None}


def frases(x: dict) -> list[str]:
    """Lo que diría un analista al mirar el gráfico diario y si los plazos largos lo acompañan."""
    out, d = [], x["plazos"].get("día") or {}
    if d.get("sobre_media"):
        otros = [n for n in ("semana", "mes") if (x["plazos"].get(n) or {}).get("tendencia") == d["sobre_media"]]
        out.append(f"cerró {'sobre' if d['sobre_media'] > 0 else 'debajo de'} su media de 20 días ({d['media20']:,.2f})"
                   + (f", y {' y '.join('la semana' if n == 'semana' else 'el mes' for n in otros)} "
                      f"{'van' if len(otros) > 1 else 'va'} para el mismo lado" if otros else ", sin que la semana ni el mes lo acompañen"))
    m = d.get("macd")
    if m and m["va"]:
        va = "creciendo" if m["va"] > 0 else "bajando"
        out.append(f"las barras del MACD llevan {m['velas']} {'día' if m['velas'] == 1 else 'días'} {va}"
                   + (" aunque su línea sigue bajo cero: la caída pierde fuerza" if m["va"] > 0 > m["linea"] else
                      " aunque su línea sigue sobre cero: la subida pierde fuerza" if m["va"] < 0 < m["linea"] else ""))
    return out
