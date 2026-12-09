"""LAB-23 (investigacion/LAB23.md): ejecutar a la apertura frente al cierre siguiente.
Uso: uv run python -m herramientas.lab23"""

import sys

import numpy as np
import pandas as pd

from herramientas.estres import diario_crisis
from herramientas.lab4 import RAIZ
from probable import cuenta, stooq
from probable.lab7 import fred

INICIO, FIN, SEMILLA, REPLICAS, BLOQUE = "2010-01-01", "2024-12-31", 20261209, 4000, 4


def semanas(valor: pd.Series) -> np.ndarray:
    return valor.iloc[::5].pct_change().dropna().to_numpy()


def cvar(r: np.ndarray, q: float = 0.05) -> float:
    return float(np.sort(r)[: max(1, int(np.floor(q * len(r))))].mean())


def prueba(ra: np.ndarray, rb: np.ndarray) -> dict:
    """p unilateral de que B no sea menos severo que A en CVaR 5 % (bootstrap por bloques de semanas)."""
    n, rng = len(ra), np.random.default_rng(SEMILLA)
    k, inicios = -(-n // BLOQUE), np.arange(n - BLOQUE + 1)
    dif = []
    for _ in range(REPLICAS):
        i = np.concatenate([np.arange(s, s + BLOQUE) for s in rng.choice(inicios, k)])[:n]
        dif.append(cvar(rb[i]) - cvar(ra[i]))
    dif = np.array(dif)
    return {"diferencia": cvar(rb) - cvar(ra), "ic95": np.quantile(dif, [0.025, 0.975]).tolist(), "p": float(np.mean(dif <= 0))}


def resumen(v: pd.Series) -> dict:
    anios = len(v) / 252
    return {"anual": (v.iloc[-1] / v.iloc[0]) ** (1 / anios) - 1, "peor_caida": float((v / v.cummax() - 1).min()),
            "peor_semana": float(semanas(v).min()), "cvar5": cvar(semanas(v))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    spy, vix = stooq.leer("SPY"), fred("VIXCLS")
    diario = diario_crisis(spy["cierre"], vix, INICIO, FIN, True)
    cierres = spy.loc[INICIO:FIN, ["cierre"]].rename(columns={"cierre": "SPY"})
    aperturas = spy.loc[INICIO:FIN, ["apertura"]].rename(columns={"apertura": "SPY"})
    va = cuenta.simular(cierres, diario, cuenta.politica_tamano)["valor"]
    vb = cuenta.simular(cierres, diario, cuenta.politica_tamano, ejecucion=aperturas)["valor"]
    h1 = prueba(semanas(va), semanas(vb))
    ra, rb = resumen(va), resumen(vb)
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and rb["anual"] >= ra["anual"] - 0.005
    pct = lambda x: f"{100 * x:+.2f} %"
    texto = ["# LAB-23 · resultados", "", "Generado por `herramientas/lab23.py` con el protocolo de la etiqueta `LAB-23`.", "",
             "| Ejecución | Rend. anual | Peor caída | Peor semana | CVaR 5 % semanal |", "|---|---:|---:|---:|---:|",
             f"| A: cierre siguiente | {pct(ra['anual'])} | {pct(ra['peor_caida'])} | {pct(ra['peor_semana'])} | {pct(ra['cvar5'])} |",
             f"| B: apertura siguiente | {pct(rb['anual'])} | {pct(rb['peor_caida'])} | {pct(rb['peor_semana'])} | {pct(rb['cvar5'])} |", ""]
    for nombre, (a, b) in {"2020": ("2020-02-01", "2020-06-30"), "2022": ("2022-01-01", "2022-12-31")}.items():
        sa, sb = va.loc[a:b], vb.loc[a:b]
        texto.append(f"- Ventana {nombre}: peor caída A {pct((sa / sa.cummax() - 1).min())}, B {pct((sb / sb.cummax() - 1).min())}.")
    texto += [(f"- **H1 (CVaR 5 % de B menos severo):** diferencia {100 * h1['diferencia']:+.3f} puntos, IC 95 % "
              f"{100 * h1['ic95'][0]:+.3f} a {100 * h1['ic95'][1]:+.3f}, p = {h1['p']:.4f} → **{'pasa' if h1['p'] < 0.05 and h1['diferencia'] > 0 else 'no pasa'}**."),
              f"- **Adopción** (H1 y rendimiento no más de 0,5 puntos peor): **{'sí' if adopta else 'no'}**.", ""]
    (RAIZ / "investigacion" / "LAB23_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
