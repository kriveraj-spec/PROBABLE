"""LAB-HL2: ¿las bóvedas de Hyperliquid que venían ganando siguen ganando? (protocolo en investigacion/LAB_HL2.md)

Una bóveda es una cuenta pública a la que cualquiera puede sumarse: copiarla no tiene retraso, solo la comisión del dueño.
Uso: uv run python -m herramientas.labhl2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labhl1 import INFO, SELLO, TABLA, pedir

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_HL2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labhl2_resumen.json"
MUESTRA, SEMILLA = 3500, 2026
FECHAS = pd.date_range("2023-12-01", "2024-11-01", freq="28D")
HOLD, PASADO, MINIMO = pd.Timedelta(days=28), pd.Timedelta(days=84), 10_000.0
COMISION = 0.10  # parte de la ganancia que se queda el dueño de la bóveda
H1, H2 = "H1 las que más ganaron", "H2 las más parejas"


def curva(d: dict) -> pd.DataFrame:
    """Puntos hasta 2024: fecha, valor de la cuenta, ganancia acumulada y rendimiento desde el punto anterior."""
    p = dict(d["portfolio"])["allTime"]
    v = pd.DataFrame({"valor": {k: float(x) for k, x in p["accountValueHistory"]}, "gana": {k: float(x) for k, x in p["pnlHistory"]}}).dropna().sort_index()
    v.index = pd.to_datetime(v.index, unit="ms")
    v = v[v.index < SELLO]
    delta = v.gana.diff()
    puesto = np.maximum(v.valor.shift(), v.valor - delta)  # lo que había, más lo que entró en el tramo
    v["r"] = np.where(puesto > 0, np.clip(delta / puesto.where(puesto > 0), -1, 3), 0.0)
    return v


def panel(curvas: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Una fila por bóveda y fecha. La nota usa puntos hasta la fecha; el resultado empieza en el primer punto posterior."""
    filas = []
    for x, v in curvas.items():
        for t in FECHAS:
            antes, luego = v[(v.index <= t) & (v.index > t - PASADO)], v[v.index > t]
            if len(antes) < 3 or not len(luego) or v.valor[v.index <= t].iloc[-1] < MINIMO:
                continue
            entra = luego.index[0]
            if luego.valor.iloc[0] < MINIMO:  # cerró o se vació antes de poder entrar: no hay a qué sumarse
                continue
            r = luego.r[(luego.index > entra) & (luego.index <= entra + HOLD + pd.Timedelta(days=7))]
            if entra - t > pd.Timedelta(days=21) or t + HOLD + pd.Timedelta(days=21) >= SELLO:
                continue
            total = float((1 + r).prod() - 1)  # si cerró no hay más puntos: se queda con lo que tenía
            pasado = antes.r.iloc[1:]
            filas.append((t, x, float((1 + pasado).prod() - 1), float(pasado.mean() / (pasado.std() + 0.01)) if len(pasado) > 1 else np.nan, total - COMISION * max(total, 0)))
    return pd.DataFrame(filas, columns=["fecha", "boveda", "ganancia", "pareja", "neto"])


def elegir(t: pd.DataFrame, nota: str) -> pd.DataFrame:
    """Por fecha: la décima parte con mejor nota contra todas las demás de esa fecha."""
    filas = []
    for f, g in t.dropna(subset=[nota]).groupby("fecha"):
        if len(g) < 30:
            continue
        k = len(g) // 10
        g = g.sort_values(nota, ascending=False)
        a, b = g.neto.iloc[:k], g.neto.iloc[k:]
        filas.append((f, k, len(g), a.mean(), b.mean(), a.mean() - b.mean(), a.median(), (a > 0).mean(), (b > 0).mean()))
    return pd.DataFrame(filas, columns=["fecha", "elegidas", "todas", "neto", "resto", "x", "mediana", "acierto", "esperado"])


def p_signos(x: np.ndarray) -> float:
    """Cada fecha es una observación: signos al azar, exacto."""
    s = np.array(list(product((1, -1), repeat=len(x))))
    return float(np.mean(s @ x >= x.sum() - 1e-12))


def juicio(e: pd.DataFrame) -> dict:
    m = len(e) // 2
    return {"fechas": len(e), "elegidas": int(e.elegidas.sum()), "neto": 100 * e.neto.mean(), "resto": 100 * e.resto.mean(), "x": 100 * e.x.mean(), "mitad1": 100 * e.x.iloc[:m].mean(),
            "mitad2": 100 * e.x.iloc[m:].mean(), "mediana": 100 * e.mediana.mean(), "acierto": 100 * e.acierto.mean(), "esperado": 100 * e.esperado.mean(), "p": p_signos(e.x.to_numpy()),
            "detalle": [[str(f.date()), int(n), 100 * a, 100 * b] for f, n, a, b in zip(e.fecha, e.todas, e.neto, e.resto, strict=True)]}


def veredicto(res: dict) -> dict[str, bool]:
    return holm({k: v["p"] if min(v["mitad1"], v["mitad2"], v["neto"]) > 0 else 1.0 for k, v in res.items()})


def informe(res: dict, pasa: dict[str, bool], notas: str) -> str:
    t = ["# LAB-HL2 · resultados: ¿siguen ganando las bóvedas que venían ganando?", "",
         "Generado por `herramientas/labhl2.py` con el protocolo de `investigacion/LAB_HL2.md` (subido antes de la corrida). En % por cada cuatro semanas, tras la comisión del dueño.", "", notas, "",
         "| regla | fechas | elegidas | neto | las demás | exceso 1.ª mitad | exceso 2.ª mitad | exceso | la del medio | ganan | ganan las demás | p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['fechas']} | {v['elegidas']} | {v['neto']:+.2f} | {v['resto']:+.2f} | {v['mitad1']:+.2f} | {v['mitad2']:+.2f} | {v['x']:+.2f} | {v['mediana']:+.2f} | {v['acierto']:.0f} % | "
          f"{v['esperado']:.0f} % | {v['p']:.4f} |" for k, v in res.items()]
    t += ["", "## Veredicto (Holm al 5 % sobre dos)", "", *[f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**" for k in res], "", "## Por fecha (elegidas / las demás, %; solo describe)", ""]
    return "\n".join([*t, *[f"- {k}: " + " · ".join(f"{f} ({n}): {a:+.1f} / {b:+.1f}" for f, n, a, b in v["detalle"]) for k, v in res.items()], ""])


def main(_: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t = pd.DataFrame([k["summary"] for k in pedir(TABLA.format("vaults"))])
    nace = pd.to_datetime(t.createTimeMillis, unit="ms")
    t = t[nace < FECHAS[-1] - pd.Timedelta(days=28)]
    t = t.sample(min(MUESTRA, len(t)), random_state=SEMILLA)
    curvas, fallas, ini = {}, 0, time.time()
    for x in t.vaultAddress:
        try:
            d = pedir(INFO, {"type": "vaultDetails", "vaultAddress": x})
            curvas[x] = curva(d)
        except (urllib.error.URLError, TypeError, KeyError, ValueError):
            fallas += 1
        time.sleep(1.0)
        if len(curvas) % 500 == 0:
            print("datos", len(curvas), round(time.time() - ini), "s", flush=True)
    q = panel(curvas)
    notas = f"{len(t)} bóvedas al azar de las creadas hasta octubre de 2024 ({100 * t.isClosed.mean():.0f} % ya cerradas), {fallas} sin datos; {q.boveda.nunique()} llegan a contar en alguna fecha."
    res = {k: juicio(elegir(q, n)) for k, n in ((H1, "ganancia"), (H2, "pareja"))}
    pasa = veredicto(res)
    txt = informe(res, pasa, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "notas": notas, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
