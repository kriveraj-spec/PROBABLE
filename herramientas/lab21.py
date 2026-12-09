"""LAB-21 (investigacion/LAB21.md): promedio simple del simulador y la logística para P(caída > 5 % a un mes).
Uso: uv run python -m herramientas.lab21"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import contexto, escenarios, riesgo_aprendido

INICIO, FIN = pd.Period("1970-01", "M"), pd.Period("2024-12", "M")
SEMILLA, REPLICAS, BLOQUE, ETA = 20261209, 4000, 12, 10.0


def serie() -> pd.DataFrame:
    ind = contexto.indicadores()
    log = riesgo_aprendido.entrenar(ind, FIN).set_index("mes")
    filas = []
    for t in ind.index[(ind.index >= INICIO) & (ind.index <= FIN)]:
        y = ind.at[t, "sig_1m"]
        if pd.isna(y) or t not in log.index or pd.isna(log.at[t, "p_modelo"]):
            continue
        hist = ind.loc[ind.index <= t - 1, "sig_1m"]
        s = escenarios.simular(hist, ind["vol"].reindex(hist.index), ind.at[t, "vol"], n=2000, semilla=t.ordinal)
        filas.append({"mes": t, "sim": float((s < -0.05).mean()), "log": float(log.at[t, "p_modelo"]), "frecuencia": float(log.at[t, "p_base"]),
                      "caida": float(y < -0.05)})
    d = pd.DataFrame(filas).set_index("mes")
    d["promedio"] = (d["sim"] + d["log"]) / 2
    perdidas, w = np.zeros(2), []
    for sim, lg, y in d[["sim", "log", "caida"]].itertuples(index=False):
        p = np.exp(-ETA * (perdidas - perdidas.min()))
        w.append(p[0] / p.sum())
        perdidas += [(sim - y) ** 2, (lg - y) ** 2]
    d["peso_sim"] = w
    d["ponderado"] = d["peso_sim"] * d["sim"] + (1 - d["peso_sim"]) * d["log"]
    return d


def prueba(d: pd.DataFrame, a: str, b: str) -> dict:
    dif = ((d[a] - d.caida) ** 2 - (d[b] - d.caida) ** 2).to_numpy()
    n, rng = len(dif), np.random.default_rng(SEMILLA)
    inicios = np.arange(n - BLOQUE + 1)
    k = -(-n // BLOQUE)
    bs = np.array([np.concatenate([dif[i:i + BLOQUE] for i in rng.choice(inicios, k)])[:n].mean() for _ in range(REPLICAS)])
    return {"diferencia": float(dif.mean()), "ic95": np.quantile(bs, [0.025, 0.975]).tolist(), "p": float(np.mean(bs >= 0))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = serie()
    h1 = prueba(d, "promedio", "sim")
    tramos = {"1970–1994": ("1970-01", "1994-12"), "1995–2009": ("1995-01", "2009-12"), "2010–2024": ("2010-01", "2024-12")}
    cols = ["sim", "log", "promedio", "ponderado", "frecuencia"]
    tabla = pd.DataFrame({m: {"total": ((d[m] - d.caida) ** 2).mean(),
                              **{k: ((d.loc[a:b, m] - d.loc[a:b, "caida"]) ** 2).mean() for k, (a, b) in tramos.items()}}
                          for m in cols}).T
    veredicto = "pasa" if h1["p"] < 0.05 and h1["diferencia"] < 0 else "no pasa"
    texto = ["# LAB-21 · resultados", "", "Generado por `herramientas/lab21.py` con el protocolo de la etiqueta `LAB-21`.", "",
             f"Meses: {len(d)}; caídas de más de 5 %: {int(d.caida.sum())}.", "",
             "| modelo | Brier total | 1970–1994 | 1995–2009 | 2010–2024 |", "|---|---:|---:|---:|---:|",
             *[f"| {m} | {r.total:.5f} | {r['1970–1994']:.5f} | {r['1995–2009']:.5f} | {r['2010–2024']:.5f} |" for m, r in tabla.iterrows()], "",
             (f"- **H1, promedio frente a simulador:** diferencia {h1['diferencia']:.6f}, IC 95 % {h1['ic95'][0]:.6f} a "
             f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} → **{veredicto}**."),
             f"- Peso final del simulador en la ponderación en línea (descriptivo): {d['peso_sim'].iloc[-1]:.2f}.",
             f"- Correlación entre los dos modelos: {d['sim'].corr(d['log']):.2f}.", ""]
    (RAIZ / "investigacion" / "LAB21_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
