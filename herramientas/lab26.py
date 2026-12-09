"""LAB-26: impulso intradía, la primera media hora (con la noche) predice la última (protocolo en investigacion/LAB26.md).
Uso: uv run python -m herramientas.lab26"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab25 import sesiones
from probable import intradia

PRUEBA, FIN = "2022-01-01", "2024-12-31"
BLOQUE, REPLICAS, SEMILLA = 20, 4000, 20261209


def tabla(s: pd.DataFrame) -> pd.DataFrame:
    """Por día: r1 (cierre previo → 10:00), r2 (15:30 → 16:00) y la regla neta de costos."""
    p = s.pivot_table(index="fecha", columns="franja", values="close", aggfunc="last")
    if not {1, 23, 25} <= set(p.columns):
        return pd.DataFrame(columns=["r1", "r2"])
    d = pd.DataFrame({"r1": np.log(p[1] / p[25].shift(1)), "r2": np.log(p[25] / p[23])}).dropna()
    return d


def regla(d: pd.DataFrame, costo: float) -> pd.DataFrame:
    senal = np.sign(d["r1"])
    bruto = senal * d["r2"]
    return d.assign(senal=senal, bruto=bruto, neto=bruto - costo * (senal != 0))


def prueba(x: np.ndarray) -> dict:
    n, rng = len(x), np.random.default_rng(SEMILLA)
    inicios, k = np.arange(n - BLOQUE + 1), -(-n // BLOQUE)
    bs = np.array([np.concatenate([x[i:i + BLOQUE] for i in rng.choice(inicios, k)])[:n].mean() for _ in range(REPLICAS)])
    return {"media": float(x.mean()), "ic95": np.quantile(bs, [0.025, 0.975]).tolist(), "p": float(np.mean(bs <= 0))}


def resumen(d: pd.DataFrame) -> dict:
    activos = d.loc[d.senal != 0]
    return {"dias": len(d), "acierto": float((np.sign(activos.r2) == activos.senal).mean()),
            "corr": float(d[["r1", "r2"]].corr().iloc[0, 1]), "bruto_pb": 1e4 * float(d.bruto.mean()),
            "neto_pb": 1e4 * float(d.neto.mean())}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filas, h1 = [], None
    for a in ("SPY", "QQQ", "IWM", "DIA"):
        d = regla(tabla(sesiones(a)), intradia.costo_ida_vuelta(a))
        for nombre, parte in (("2016–2021", d.loc[d.index < PRUEBA]), ("2022–2024", d.loc[(d.index >= PRUEBA) & (d.index <= FIN)])):
            r = resumen(parte)
            filas.append(f"| {a} | {nombre} | {r['dias']} | {100 * r['acierto']:.1f} % | {r['corr']:+.3f} | {r['bruto_pb']:+.2f} | {r['neto_pb']:+.2f} |")
        if a == "SPY":
            h1 = prueba(d.loc[(d.index >= PRUEBA) & (d.index <= FIN), "neto"].to_numpy())
    pasa = h1["p"] < 0.05 and h1["media"] > 0
    texto = ["# LAB-26 · resultados", "", "Generado por `herramientas/lab26.py` con el protocolo de la etiqueta `LAB-26`.", "",
             "| activo | periodo | días | acierto del signo | corr(r1, r2) | bruto (pb/día) | neto (pb/día) |",
             "|---|---|---:|---:|---:|---:|---:|", *filas, "",
             (f"- **H1 (SPY 2022–2024, neto):** media {1e4 * h1['media']:+.2f} pb/día, IC 95 % {1e4 * h1['ic95'][0]:+.2f} a "
              f"{1e4 * h1['ic95'][1]:+.2f}, p = {h1['p']:.4f} → **{'pasa' if pasa else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if pasa else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB26_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
