"""Entrenamiento reproducible. Ejecutar desde este directorio con el entorno de PROBABLE."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from arch.data.sp500 import load

from probable.riesgo_corto import MODELOS, Aprendiz, es_caida, ventanas

BASE = Path("salidas/entrenamiento_sp500")


def restaurar(estado):
    m = Aprendiz(estado["umbral"])
    for k in ("n", "caidas", "intercepto", "pendiente", "choques"):
        setattr(m, k, list(estado[k]) if k == "choques" else estado[k])
    m.recientes.extend(estado["recientes"])
    m.perdidas = np.array(estado["perdidas"])
    return m


def entrenar(precios, horizonte, umbral, corte, inicio_evaluacion):
    m = Aprendiz(umbral)
    registros = []
    d = ventanas(precios, horizonte, corte).dropna(subset=["retorno"])
    for desde, hasta, sigma, r in d.itertuples(index=False, name=None):
        p = m.estimar(sigma)
        if desde >= pd.Timestamp(inicio_evaluacion):
            registros.append(
                {"desde": desde, "hasta": hasta, **p, "caida": int(es_caida(r, umbral))}
            )
        m.aprender(sigma, r, p)
    estado = dict(
        vars(m),
        recientes=list(m.recientes),
        perdidas=m.perdidas.tolist(),
        horizonte=horizonte,
        activo="S&P 500 índice",
        ultimo_resultado=d.hasta.iloc[-1].isoformat(),
    )
    nombre = f"{horizonte}_{round(100 * umbral)}pct"
    ruta = BASE / f"estado_{nombre}.json"
    ruta.write_text(json.dumps(estado, allow_nan=False), encoding="utf-8")
    assert restaurar(json.loads(ruta.read_text())).estimar(0.01) == m.estimar(0.01)
    a = pd.DataFrame(registros)
    a.to_csv(BASE / f"evaluacion_{nombre}.csv", index=False, lineterminator="\n")
    print(
        nombre,
        m.n,
        m.caidas,
        len(a),
        a.caida.sum(),
        {k: round(((a[k] - a.caida) ** 2).mean(), 6) for k in MODELOS},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("minutos_csv", help="SP500_NOV2019_IDay.csv de matplotlib/mplfinance")
    args = parser.parse_args()
    BASE.mkdir(parents=True, exist_ok=True)
    serie = pd.read_csv(args.minutos_csv, index_col="Date", parse_dates=True).Close
    serie.index = serie.index.tz_localize("America/New_York")
    assert not serie.index.has_duplicates
    grupos = serie.sort_index().resample("15min")
    precios = grupos.last().where(grupos.count() == 15).dropna()
    entrenar(precios, "hora", 0.01, "2019-11-08 16:00-05:00", "2019-11-08 09:30-05:00")
    diarios = load()["Adj Close"]
    for umbral in (0.01, 0.05):
        entrenar(diarios, "sesion", umbral, "2018-12-31 16:00-05:00", "2016-01-01 00:00-05:00")
