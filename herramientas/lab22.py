"""LAB-22 (investigacion/LAB22.md): ¿el diferencial de crédito mejora P(caída > 5 % a un mes) sobre la volatilidad?
Uso: uv run python -m herramientas.lab22"""

import sys
from math import exp, log, sqrt

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab21 import prueba
from probable import contexto

INICIO, FIN, MINIMO, ALFA = pd.Period("1970-01", "M"), pd.Period("2024-12", "M"), 60, 0.025


def z_expansiva(x: pd.Series) -> pd.Series:
    """Estandariza con la media y la desviación de la historia hasta el mes anterior (sin mirar adelante)."""
    m, s = x.expanding(MINIMO).mean().shift(1), x.expanding(MINIMO).std().shift(1)
    return ((x - m) / s).clip(-3, 3)


def progresiva(rasgos: pd.DataFrame, y: pd.Series) -> pd.Series:
    """Logística progresiva con la regla de riesgo_aprendido, generalizada a varios rasgos."""
    w0, w = log(0.1 / 0.9), np.zeros(rasgos.shape[1])
    p_out = []
    for n, (x, yy) in enumerate(zip(rasgos.to_numpy(), y.to_numpy(), strict=True), start=1):
        z = max(-30.0, min(30.0, w0 + float(w @ x)))
        p = 1 / (1 + exp(-z))
        p_out.append(p)
        paso = 0.3 / sqrt(1 + n / 24)
        w0 += paso * (yy - p)
        w += paso * ((yy - p) * x - 0.01 * w)
    return pd.Series(p_out, index=rasgos.index)


def serie() -> pd.DataFrame:
    ind = contexto.indicadores()
    d = pd.DataFrame({"vol": np.log(ind["vol"] / 0.15).clip(-3, 3),
                      "nivel": z_expansiva(ind["credito"]),
                      "cambio": z_expansiva(ind["credito"].diff(3)),
                      "caida": (ind["sig_1m"] < -0.05).astype(float).where(ind["sig_1m"].notna())})
    d = d.loc[(d.index >= INICIO) & (d.index <= FIN)].dropna()
    for nombre, cols in (("base", ["vol"]), ("nivel", ["vol", "nivel"]), ("cambio", ["vol", "cambio"])):
        d[f"p_{nombre}"] = progresiva(d[cols], d["caida"])
    return d


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = serie()
    e = d.iloc[24:]  # como riesgo_aprendido: se evalúa tras 24 meses aprendidos
    tramos = {"1972–1994": (None, "1994-12"), "1995–2009": ("1995-01", "2009-12"), "2010–2024": ("2010-01", None)}
    texto = ["# LAB-22 · resultados", "", "Generado por `herramientas/lab22.py` con el protocolo de la etiqueta `LAB-22`.", "",
             f"Meses evaluados: {len(e)} ({e.index[0]}–{e.index[-1]}); caídas de más de 5 %: {int(e.caida.sum())}.", "",
             "| modelo | Brier total | " + " | ".join(tramos) + " |", "|---|---:|---:|---:|---:|"]
    for m in ("base", "nivel", "cambio"):
        b = (e[f"p_{m}"] - e.caida) ** 2
        texto.append(f"| {m} | {b.mean():.5f} | " + " | ".join(f"{b.loc[a:z].mean():.5f}" for a, z in tramos.values()) + " |")
    texto.append("")
    for h, m in (("H1, nivel", "nivel"), ("H2, cambio", "cambio")):
        r = prueba(e.rename(columns={f"p_{m}": "a", "p_base": "b"}), "a", "b")
        v = "pasa" if r["p"] < ALFA and r["diferencia"] < 0 else "no pasa"
        texto.append(f"- **{h} frente a base:** diferencia {r['diferencia']:.6f}, IC 95 % {r['ic95'][0]:.6f} a "
                     f"{r['ic95'][1]:.6f}, p = {r['p']:.4f} → **{v}**.")
    texto.append("")
    (RAIZ / "investigacion" / "LAB22_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
