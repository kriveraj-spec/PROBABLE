"""LAB-CC1 · cuándo comprar: diez momentos del índice contra comprar un día cualquiera, y si conviene esperarlos.

Protocolo: investigacion/LAB_CC1.md. Corre en la nube (laboratorio.yml, opción `labcc1`). No opera.
Uso: uv run python -m herramientas.labcc1 datos
"""

from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labcc1_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_CC1_resultados.md"
MERCADOS = {"EE. UU.": "F-F_Research_Data_Factors_daily_CSV.zip", "Europa": "Europe_3_Factors_Daily_CSV.zip",
            "Japón": "Japan_3_Factors_Daily_CSV.zip", "Asia-Pacífico": "Asia_Pacific_ex_Japan_3_Factors_Daily_CSV.zip"}
MOMENTOS = ("pánico", "cae 10 %", "cae 20 %", "vuelve la calma", "rebote confirmado", "cruce dorado", "nuevo máximo",
            "descanso en subida", "impulso", "noviembre")
PLAZOS, SEPARA, SORTEOS, SEMILLA = (20, 60, 120), 20, 5000, 20261229
GRUPOS_POR_ANIO = 2
MESES = {20: "1 mes", 60: "3 meses", 120: "6 meses"}
DISENO, MITAD, EXAMEN = ("1927-07-01", "1990-01-01"), "1958-01-01", ("1991-10-01", "2025-01-01")
ESPERA_MAX = 250


# ---------------------------------------------------------------- datos
def leer(texto: str) -> pd.DataFrame:
    """Mercado y letras, en fracción diaria, de un archivo diario de factores de Kenneth French."""
    filas = [x.split(",") for x in texto.splitlines() if re.match(r"\s*\d{8}\s*,", x)]
    cab = next(x for x in texto.splitlines() if "Mkt-RF" in x).split(",")
    i, j = (next(k for k, c in enumerate(cab) if c.strip() == n) for n in ("Mkt-RF", "RF"))
    d = pd.DataFrame({"exceso": [float(f[i]) for f in filas], "rf": [float(f[j]) for f in filas]},
                     pd.to_datetime([f[0].strip() for f in filas], format="%Y%m%d"))
    return d[(d > -99).all(axis=1)] / 100


def descargar(carpeta: Path) -> dict[str, pd.DataFrame]:
    out = {}
    for m, archivo in MERCADOS.items():
        with zipfile.ZipFile(io.BytesIO(ml._bajar(ml._FRENCH + archivo, carpeta / archivo))) as z:
            d = leer(z.read(z.namelist()[0]).decode("latin-1"))
        out[m] = d[d.index < EXAMEN[1]]
    return out


# ---------------------------------------------------------------- momentos
def momentos(d: pd.DataFrame) -> pd.DataFrame:
    """Por sesión y momento, si hoy se cumple por primera vez. Solo mira hasta el cierre de hoy."""
    r = d.exceso + d.rf
    p = (1 + r).cumprod()
    alto = p.rolling(250, min_periods=250).max()
    baja = p / alto - 1
    vol = r.rolling(20).std()
    corte = vol.shift(1).expanding(min_periods=1000).quantile(0.95)
    miedo = vol > corte
    pico = vol.rolling(60).max()
    m50, m200 = p.rolling(50).mean(), p.rolling(200).mean()
    f = pd.DatetimeIndex(p.index)
    fin_mes = np.r_[f.month[1:] != f.month[:-1], False]  # el calendario de feriados se conoce de antemano
    e = pd.DataFrame({
        "pánico": miedo & (baja <= -0.10),
        "cae 10 %": baja <= -0.10,
        "cae 20 %": baja <= -0.20,
        "vuelve la calma": (vol <= pico / 2) & (miedo.astype(float).rolling(60).max() > 0),
        "rebote confirmado": (p > m50) & (baja.rolling(60).min() <= -0.10),
        "cruce dorado": m50 > m200,
        "nuevo máximo": (p >= alto) & ((p >= alto).astype(float).shift(1).rolling(60).max() == 0),
        "descanso en subida": (p <= 0.95 * p.rolling(60).max()) & (p > m200),
        "impulso": p.pct_change(10) >= 0.08,
        "noviembre": (f.month == 10) & fin_mes,
    }, index=p.index)[list(MOMENTOS)]
    listo = corte.notna() & alto.notna()
    out = {}
    for k in MOMENTOS:
        x = (e[k] & listo).to_numpy()
        prende = np.flatnonzero(x & ~np.r_[True, x[:-1]])
        elegidos, ultimo = [], -SEPARA
        for i in prende:
            if i - ultimo >= SEPARA:
                elegidos.append(i)
                ultimo = i
        out[k] = np.isin(np.arange(len(x)), elegidos)
    return pd.DataFrame(out, index=p.index)


def futuro(d: pd.DataFrame, h: int) -> np.ndarray:
    """Rendimiento sobre letras de comprar al cierre siguiente y mantener h sesiones."""
    m, b = (1 + d.exceso + d.rf).cumprod().to_numpy(), (1 + d.rf).cumprod().to_numpy()
    out = np.full(len(d), np.nan)
    n = len(d) - 1 - h
    out[:n] = m[1 + h:1 + h + n] / m[1:1 + n] - b[1 + h:1 + h + n] / b[1:1 + n]
    return out


def tramo(d: pd.DataFrame, r: tuple[str, str]) -> np.ndarray:
    return np.asarray((d.index >= r[0]) & (d.index < r[1]))


# ---------------------------------------------------------------- prueba
def ventajas(series: list[tuple[np.ndarray, np.ndarray]], rng: np.random.Generator, sorteos: int = SORTEOS, anio: int = 250) -> dict:
    """`series`: por mercado, (señal, rendimiento futuro) del tramo. Media de la ventaja y p corriendo el calendario.

    El salto es la misma fracción del tramo en todos los mercados, para que sus pánicos sigan coincidiendo. Se compara la
    ventaja entre su propio error, sumada por semestre: tras un pánico todo se mueve más y, sin eso, el azar pasaría de más."""
    partes = []
    for s, y in series:
        ok = np.isfinite(y)
        i = np.flatnonzero(s[ok])
        partes.append((i, y[ok] - y[ok].mean(), i * GRUPOS_POR_ANIO // anio))
    n = sum(len(i) for i, _, _ in partes)
    if n < 5:
        return {"n": n, "ventaja": 0.0, "p": 1.0}
    k = 1 + max(int(g.max()) for i, _, g in partes if len(i))
    corto = min(len(e) for _, e, _ in partes)
    salto = np.r_[0.0, rng.uniform(min(anio / corto, 0.25), 1 - min(anio / corto, 0.25), sorteos)]  # el primero es lo real
    grupos = np.zeros((len(salto), k))
    for i, e, g in partes:
        v = e[(i[None, :] + (salto * len(e)).astype(int)[:, None]) % len(e)]
        for j in np.unique(g):
            grupos[:, j] += v[:, g == j].sum(1)
    t = grupos.sum(1) / np.sqrt((grupos**2).sum(1))
    return {"n": n, "ventaja": float(grupos[0].sum() / n), "p": float((1 + (t[1:] >= t[0]).sum()) / (1 + sorteos))}


def disenar(d: pd.DataFrame, m: pd.DataFrame, rng: np.random.Generator) -> list[dict]:
    t, out = tramo(d, DISENO), []
    viejo = np.asarray(d.index < MITAD)[t]
    for k in MOMENTOS:
        s = m[k].to_numpy()[t]
        todos = [{"momento": k, "plazo": h, **ventajas([(s, futuro(d, h)[t])], rng)} for h in PLAZOS]
        x = min(todos, key=lambda z: z["p"])
        y = futuro(d, x["plazo"])[t]
        x["mitades"] = [float(np.nanmean(y[s & q]) - np.nanmean(y[q])) if (s & q).any() else 0.0 for q in (viejo, ~viejo)]
        x["sigue"] = x["p"] < 0.05 and min(x["mitades"]) > 0
        out.append(x)
    for x in sorted((x for x in out if x["sigue"]), key=lambda z: z["p"])[3:]:
        x["sigue"] = False
    return out


def examinar(datos: dict, moms: dict, x: dict, rng: np.random.Generator) -> dict:
    s = {k: (moms[k][x["momento"]].to_numpy()[tramo(d, EXAMEN)], futuro(d, x["plazo"])[tramo(d, EXAMEN)]) for k, d in datos.items()}
    r = {"momento": x["momento"], "plazo": x["plazo"], **ventajas(list(s.values()), rng)}
    r["mercados"] = {k: {"n": int((a & np.isfinite(y)).sum()), "ventaja": float(np.nanmean(y[a]) - np.nanmean(y)) if (a & np.isfinite(y)).any() else 0.0}
                     for k, (a, y) in s.items()}
    return r


def decidir(ex: list[dict]) -> None:
    sigue = True
    for i, x in enumerate(sorted(ex, key=lambda z: z["p"])):
        sigue = sigue and x["p"] < 0.05 / (len(ex) - i)
        v = [z["ventaja"] > 0 for z in x["mercados"].values()]
        x["pasa"] = bool(sigue and v[0] and sum(v) >= 3)


# ---------------------------------------------------------------- fichas y espera
def ficha(d: pd.DataFrame, s: np.ndarray) -> dict:
    """Qué pasó tras el momento: sube, rinde (con letras incluidas) y peor caída en el camino. `s`: sesiones que cuentan."""
    p = (1 + d.exceso + d.rf).cumprod().to_numpy()
    out = {}
    for h in PLAZOS:
        i = np.flatnonzero(s)
        i = i[i + 1 + h < len(p)]
        if not len(i):
            continue
        camino = p[i[:, None] + 1 + np.arange(h + 1)] / p[i + 1][:, None] - 1
        out[MESES[h]] = {"n": len(i), "sube_%": 100 * float((camino[:, -1] > 0).mean()), "rinde_%": 100 * float(camino[:, -1].mean()),
                         "cae_%": 100 * float(camino.min(1).mean())}
    return out


def esperar(d: pd.DataFrame, s: np.ndarray) -> dict:
    """Dinero que llega cada fin de mes: guardarlo en letras hasta el momento (un año como mucho) contra comprar ya."""
    m, b = (1 + d.exceso + d.rf).cumprod().to_numpy(), (1 + d.rf).cumprod().to_numpy()
    f = d.index
    llega = np.flatnonzero(np.r_[f.month[1:] != f.month[:-1], False])
    llega = llega[(f[llega] >= DISENO[0]) & (llega + ESPERA_MAX + 1 < len(m))]
    senal = np.flatnonzero(s)
    k = np.searchsorted(senal, llega)
    compra = np.minimum(np.r_[senal, 10**9][k], llega + ESPERA_MAX) + 1
    ya = llega + 1
    gana = (b[compra] / b[ya]) / (m[compra] / m[ya]) - 1  # cuántas acciones de más se compran por esperar
    return {"n": len(ya), "sale_mejor_%": 100 * float((gana > 0).mean()), "media_%": 100 * float(gana.mean()),
            "espera_meses": float((compra - ya).mean() / 21), "llega_%": 100 * float((compra < llega + ESPERA_MAX + 1).mean())}


def estudio(datos: dict) -> dict:
    rng = np.random.default_rng(SEMILLA)
    moms = {k: momentos(d) for k, d in datos.items()}
    us, mu = datos["EE. UU."], moms["EE. UU."]
    dis = disenar(us, mu, rng)
    ex = [examinar(datos, moms, x, rng) for x in dis if x["sigue"]]
    decidir(ex)
    desde = np.asarray(us.index >= DISENO[0])
    return {"diseño": dis, "examen": ex, "pasan": [x["momento"] for x in ex if x["pasa"]],
            "fichas": {"un día cualquiera": ficha(us, desde), **{k: ficha(us, mu[k].to_numpy() & desde) for k in MOMENTOS}},
            "esperar": {k: esperar(us, mu[k].to_numpy()) for k in MOMENTOS},
            "todos_examen": [examinar(datos, moms, x, rng) for x in dis]}


def informe(r: dict) -> str:
    t = ["# LAB-CC1 · Experto en cuándo comprar (resultados)", "",
         "Generado por `herramientas/labcc1.py` con el protocolo de `investigacion/LAB_CC1.md`, escrito antes de la corrida.", "",
         "Ventaja: lo que rinde comprar en ese momento menos comprar un día cualquiera del mismo tramo.", "",
         "## Diseño: EE. UU. 1927–1989", "", "| momento | mejor plazo | veces | ventaja | p | 1927–57 | 1958–89 | sigue |", "|---|---|---:|---:|---:|---:|---:|---|"]
    t += [f"| {x['momento']} | {MESES[x['plazo']]} | {x['n']} | {100 * x['ventaja']:+.2f} % | {x['p']:.4f} | {100 * x['mitades'][0]:+.2f} % | {100 * x['mitades'][1]:+.2f} % "
          f"| {'sí' if x['sigue'] else 'no'} |" for x in r["diseño"]]

    def tabla(xs: list[dict]) -> list[str]:
        cab = ["| momento | plazo | veces | ventaja | p | " + " | ".join(MERCADOS) + " |", "|---|---|---:|---:|---:|" + "---:|" * len(MERCADOS)]
        return cab + [f"| {x['momento']} | {MESES[x['plazo']]} | {x['n']} | {100 * x['ventaja']:+.2f} % | {x['p']:.4f} | "
                      + " | ".join(f"{100 * z['ventaja']:+.2f} % ({z['n']})" for z in x["mercados"].values()) + " |" for x in xs]
    t += ["", "## Examen: cuatro mercados, 1991–2024", ""]
    t += tabla(r["examen"]) if r["examen"] else ["Ningún momento pasó el diseño, así que no hubo examen."]
    t += ["", f"**Veredicto: {'PASA: ' + ', '.join(r['pasan']) if r['pasan'] else 'NO PASA ninguno'}.**", "",
          "## Ficha de cada momento en EE. UU., 1927–2024 (describe, no decide)", "",
          "Sube: veces que terminó arriba. Rinde: promedio con letras incluidas. Cae: peor caída promedio en el camino.", "",
          "| momento | " + " | ".join(f"{m}: veces, sube, rinde, cae" for m in MESES.values()) + " |", "|---|" + "---|" * len(MESES)]
    t += [f"| {k} | " + " | ".join(f"{z['n']:,}, {z['sube_%']:.0f} %, {z['rinde_%']:+.1f} %, {z['cae_%']:.1f} %" if (z := f.get(m)) else "" for m in MESES.values()) + " |"
          for k, f in r["fichas"].items()]
    t += ["", "## ¿Esperar el momento o comprar ya? EE. UU., dinero que llega cada mes desde 1927", "",
          "Guardar el dinero en letras hasta que llegue el momento, un año como mucho, contra comprar ese día.", "",
          "| esperar a | sale mejor | acciones de más o de menos | espera | llega antes de un año |", "|---|---:|---:|---:|---:|"]
    t += [f"| {k} | {x['sale_mejor_%']:.0f} % | {x['media_%']:+.2f} % | {x['espera_meses']:.1f} meses | {x['llega_%']:.0f} % |" for k, x in r["esperar"].items()]
    t += ["", "## Todos los momentos en 1991–2024 (describe, no decide)", "", *tabla(r["todos_examen"]), "",
          "Fuente: biblioteca de Kenneth French. Solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = descargar(Path(carpeta) / "labcc1")
    for k, d in datos.items():
        print(f"{k}: {len(d):,} sesiones, {d.index[0]:%Y-%m-%d} a {d.index[-1]:%Y-%m-%d}")
    r = estudio(datos)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
