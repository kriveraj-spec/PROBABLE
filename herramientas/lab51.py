"""LAB-51: prima por anuncio de resultados y subida previa (protocolo en investigacion/LAB51.md).
Uso: uv run python -m herramientas.lab51 [CARPETA_IGNORADA]"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas import activos
from herramientas.lab4 import RAIZ
from herramientas.lab27 import reportes

RESULTADOS = RAIZ / "investigacion" / "LAB51_resultados.md"
PRUEBA, FIN = "2022-01-01", "2024-12-31"
PREVIA, VENTANA = 5, 2  # 5 sesiones antes del cierre previo al 8-K; ventana del anuncio: t0−1 → t0+1
REPLICAS, SEMILLA = 10000, 20261213


def eventos(ticker: str, fechas: list[str], c: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Por cada 8-K 2.02: exceso sobre SPY en las 5 sesiones previas (t0−6 → t0−1) y en la ventana del anuncio
    (t0−1 → t0+1), y como control el exceso medio del mismo activo en ventanas del mismo largo ese año."""
    d = pd.concat({"a": c, "m": spy}, axis=1, join="inner").dropna()
    idx = d.index
    la, lm = np.log(d["a"].to_numpy()), np.log(d["m"].to_numpy())
    exc = np.diff(la) - np.diff(lm)  # exceso diario logarítmico, exc[k] = día k+1
    anio = idx[1:].year
    media_anual = pd.Series(exc).groupby(anio).mean()
    filas = []
    for f in fechas:
        i = idx.searchsorted(pd.Timestamp(f))
        if i < PREVIA + 1 or i + 1 >= len(idx) or idx[i] - pd.Timestamp(f) > pd.Timedelta(days=4):
            continue
        previa = la[i - 1] - la[i - 1 - PREVIA] - (lm[i - 1] - lm[i - 1 - PREVIA])
        anuncio = la[i + 1] - la[i - 1] - (lm[i + 1] - lm[i - 1])
        mu = float(media_anual.get(idx[i].year, 0.0))
        filas.append({"ticker": ticker, "fecha": idx[i], "previa": previa - PREVIA * mu, "anuncio": anuncio - VENTANA * mu,
                      "previa_bruta": previa, "anuncio_bruto": anuncio})
    return pd.DataFrame(filas)


def prueba(e: pd.DataFrame, col: str) -> dict:
    g = e.assign(q=pd.PeriodIndex(e["fecha"], freq="Q").astype(str)).groupby("q")[col].agg(["sum", "count"])
    rng = np.random.default_rng(SEMILLA)
    k = rng.integers(0, len(g), (REPLICAS, len(g)))
    bs = g["sum"].to_numpy()[k].sum(1) / g["count"].to_numpy()[k].sum(1)
    return {"n": len(e), "media_pb": 1e4 * float(e[col].mean()), "p": float(np.mean(bs <= 0)),
            "positivos_%": 100 * float((e[col] > 0).mean())}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rep = reportes()
    spy = activos.cierres("SPY")
    todos = []
    for t, fechas in rep.items():
        try:
            c = activos.cierres(t)
        except Exception as exc:  # noqa: BLE001
            print(f"{t}: sin precios ({exc})")
            continue
        todos.append(eventos(t, [f for f in fechas if "2016-01-01" <= f <= FIN], c, spy))
    e = pd.concat(todos, ignore_index=True)
    pr, dev = e.loc[(e.fecha >= PRUEBA) & (e.fecha <= FIN)], e.loc[e.fecha < PRUEBA]
    h = {"previa": prueba(pr, "previa"), "anuncio": prueba(pr, "anuncio")}
    orden = sorted(h, key=lambda k: h[k]["p"])
    pasa = {orden[0]: h[orden[0]]["p"] < 0.025, orden[1]: h[orden[0]]["p"] < 0.025 and h[orden[1]]["p"] < 0.05}
    nombre = {"previa": "5 sesiones antes del anuncio (H1)", "anuncio": "ventana del anuncio, 2 sesiones (H2)"}
    texto = ["# LAB-51 · resultados", "",
             "Generado por `herramientas/lab51.py` con el protocolo de `investigacion/LAB51.md` (fusionado antes de la corrida).",
             (f"Empresas: {e.ticker.nunique()}. Eventos 2022–2024: {len(pr)}; 2016–2021: {len(dev)}. Exceso sobre SPY menos "
             "el exceso normal del mismo activo ese año. Holm sobre H1 y H2."), "",
             "| ventana | eventos | media 2022–24 (pb) | positivos | p | ¿pasa? | media 2016–21 (pb) | p 2016–21 |",
             "|---|---:|---:|---:|---:|---|---:|---:|"]
    for k in ("previa", "anuncio"):
        d = prueba(dev, k)
        texto.append(f"| {nombre[k]} | {h[k]['n']} | {h[k]['media_pb']:+.1f} | {h[k]['positivos_%']:.0f} % | {h[k]['p']:.4f} | "
                     f"{'sí' if pasa[k] else 'no'} | {d['media_pb']:+.1f} | {d['p']:.4f} |")
    texto += ["", "Medias en puntos básicos de exceso logarítmico. p unilateral (bootstrap por trimestres de calendario).", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
