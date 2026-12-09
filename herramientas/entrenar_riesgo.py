"""Entrenamiento progresivo del riesgo de caída. Ejecutar con --muestra-sp500 o con datos locales."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from probable.riesgo_aprendido import entrenar

INICIO = pd.Period("2016-01", "M")
FIN = pd.Period("2021-12", "M")


def muestra_sp500():
    from matplotlib import get_data_path

    ruta = Path(get_data_path()) / "sample_data" / "Stocks.csv"
    precios = pd.read_csv(ruta, comment="#", usecols=["Date", "^GSPC"], parse_dates=["Date"])
    precios = precios.loc[precios.Date < "2022-01-01"].dropna().set_index("Date")["^GSPC"]
    precios.index = precios.index.to_period("M")
    if precios.index.has_duplicates or (precios <= 0).any():
        raise ValueError("mes ambiguo o precio inválido")
    retorno = precios.reindex(pd.period_range(precios.index.min(), FIN, freq="M")).pct_change(
        fill_method=None
    )
    return pd.DataFrame({"exceso": retorno, "vol": retorno.rolling(12).std() * np.sqrt(12)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--muestra-sp500", action="store_true")
    args = parser.parse_args()
    if args.muestra_sp500:
        ind = muestra_sp500()
        fuente = "S&P 500 de Matplotlib, retorno del índice de precios y volatilidad de 12 meses"
    else:
        from probable.contexto import indicadores

        ind = indicadores()
        fuente = "Mercado de EE. UU., exceso mensual y volatilidad del contexto de PROBABLE"
    salida = entrenar(ind, FIN)
    prueba = salida.loc[
        salida.objetivo.between(INICIO, FIN) & salida.meses_aprendidos.ge(24)
    ].dropna(subset=["caida"])
    if prueba.empty:
        raise ValueError("faltan meses evaluables")
    ruta = Path("salidas") / ("riesgo_sp500.csv" if args.muestra_sp500 else "riesgo_exceso.csv")
    ruta.parent.mkdir(exist_ok=True)
    salida.to_csv(ruta, index=False)
    print(f"{fuente}. Evaluación progresiva por mes objetivo, {INICIO} a {FIN}.")
    print(
        f"Meses {len(prueba)}, caídas {int(prueba.caida.sum())}, "
        f"Brier del modelo {prueba.brier_modelo.mean():.5f}, "
        f"Brier de referencia {prueba.brier_base.mean():.5f}. Detalle en {ruta}."
    )


if __name__ == "__main__":
    main()
