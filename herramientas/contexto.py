"""Construye la base de contexto del cerebro (B1) con datos hasta 2024-12 y la valida:
¿el régimen o los meses análogos anticipan el mes siguiente mejor que la media histórica?
Uso: uv run python -m herramientas.contexto
Escribe coordinacion/contexto/regimenes.md (agregados) y salidas/contexto_meses.parquet."""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from probable import contexto

INICIO_PRUEBA = pd.Period("1970-01", "M")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ind = contexto.indicadores()
    reg = contexto.regimenes(ind)
    tabla = contexto.tabla_siguientes(ind, reg)
    tabla3 = contexto.tabla_siguientes(ind, reg, "sig_3m")
    # Retroceso fuera de muestra: pronóstico del mes siguiente con (a) media histórica,
    # (b) media del régimen hasta t, (c) media de 24 análogos. Error cuadrático y acierto de signo.
    filas = []
    for t in ind.index[ind.index >= INICIO_PRUEBA]:
        y = ind.at[t, "sig_1m"]
        if pd.isna(y) or pd.isna(reg.at[t, "regimen"]):
            continue
        pasado = ind.loc[ind.index <= t - 1]
        mismo = pasado.loc[reg.loc[pasado.index, "regimen"] == reg.at[t, "regimen"], "sig_1m"].dropna()
        try:
            an = ind.loc[contexto.analogos(ind, t), "sig_1m"]
        except ValueError:
            continue
        filas.append({"mes": t, "y": y, "media": pasado["sig_1m"].dropna().mean(),
                      "regimen": mismo.mean() if len(mismo) >= 12 else pasado["sig_1m"].dropna().mean(),
                      "analogos": an.mean(), "p_sube_analogos": (an > 0).mean()})
    bt = pd.DataFrame(filas).set_index("mes")
    err = {k: {"ECM (x10^4)": 1e4 * ((bt[k] - bt["y"]) ** 2).mean(),
               "R2 fuera de muestra %": 100 * (1 - ((bt[k] - bt["y"]) ** 2).sum() / ((bt["media"] - bt["y"]) ** 2).sum()),
               "acierto de signo %": 100 * (np.sign(bt[k]) == np.sign(bt["y"])).mean()}
           for k in ("media", "regimen", "analogos")}
    # Calibración de la probabilidad de subida de los análogos (Brier) frente a la frecuencia histórica.
    sube = (bt["y"] > 0).astype(float)
    frec = pd.Series([(ind.loc[ind.index <= t - 1, "sig_1m"].dropna() > 0).mean() for t in bt.index], index=bt.index)
    brier = {"análogos": ((bt["p_sube_analogos"] - sube) ** 2).mean(), "frecuencia histórica": ((frec - sube) ** 2).mean()}
    # Estrategia ilustrativa: invertido en el mercado solo si el régimen/análogos esperan exceso > 0.
    estr = {k: np.where(bt[k] > 0, bt["y"], 0.0) for k in ("regimen", "analogos")}
    estr["siempre invertido"] = bt["y"].to_numpy()
    resumen_estr = {k: {"exceso anual %": 1200 * np.mean(v), "Sharpe": np.sqrt(12) * np.mean(v) / np.std(v),
                        "meses invertido %": 100 * np.mean(v != 0)} for k, v in estr.items()}
    actual = reg.dropna().iloc[-1]
    texto = ["# Contexto del cerebro: regímenes de mercado (1927–2024)", "",
             "Generado por `herramientas/contexto.py` desde `probable/contexto.py`. Solo agregados; datos hasta 2024-12 (la prueba final sigue sellada).", "",
             "Régimen = volatilidad (terciles de su propia historia) | tendencia (precio frente a media de 10 meses) | curva (10 años − 3 meses del mes anterior).", "",
             f"Último régimen conocido (diciembre 2024): **{actual['regimen']}**.", "",
             "## Exceso del mercado de EE. UU. el mes siguiente, por régimen", "", md(tabla), "",
             "## Los tres meses siguientes", "", md(tabla3), "",
             f"## Retroceso fuera de muestra ({bt.index[0]}–{bt.index[-1]}, {len(bt)} meses)", "",
             "¿Anticipan el régimen o los 24 meses más parecidos el mes siguiente mejor que la media histórica?", "",
             md(pd.DataFrame(err).T), "", "Calibración de la probabilidad de subida (Brier, menor es mejor):", "",
             md(pd.DataFrame({"Brier": brier})), "",
             "Estrategia ilustrativa (no pre-registrada, solo para dimensionar): estar en el mercado solo cuando el pronóstico es positivo.", "",
             md(pd.DataFrame(resumen_estr).T), ""]
    (RAIZ / "coordinacion" / "contexto" / "regimenes.md").write_text("\n".join(texto), encoding="utf-8")
    pd.concat([ind, reg], axis=1).to_parquet(RAIZ / "salidas" / "contexto_meses.parquet")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
