"""LAB-67b (descriptivo, sin hipótesis): ¿cuánto cuesta el retraso de los datos gratis a la zona de ruido en SPY, QQQ
y XLK? Mismas reglas de LAB-67, ejecutando 0 a 3 velas de 15 min más tarde. Sirve para leer la nota «real» del
seguimiento en sombra (herramientas/tendencia_vivo.py), donde una decisión de :00 se ve ~35 min después.
Uso: uv run python -m herramientas.lab67b CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import zona_ruido as zr

RESULTADOS = RAIZ / "investigacion" / "LAB67b_resultados.md"
ACTIVOS = ("SPY", "QQQ", "XLK")
INICIO, CORTE, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
RETRASOS = (0, 1, 2, 3)


def con_retraso(m: dict, c: float, r: int) -> pd.Series:
    arriba, abajo = zr.bordes(m)
    neto = np.full(len(m["c"]), np.nan)
    for d in range(len(m["c"])):
        if not np.isfinite(arriba[d, 1]):
            continue
        o = m["o"][d]

        def precio(k: int, o: np.ndarray = o) -> float | None:
            j = k + 1 + r
            return float(o[j]) if j < zr.VELAS else None

        neto[d], _ = zr.resultado(o, m["c"][d, -1], zr.eventos(m, d, arriba, abajo), c, precio)
    return pd.Series(neto, index=m["fechas"]).dropna()


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    L = ["# LAB-67b · costo del retraso en la zona de ruido (descriptivo)", "",
         ("Reglas de LAB-67; la orden se ejecuta en la apertura de la vela 1 + r después de la decisión (r = velas de "
         "15 min de retraso). Neto de costos, pb por día. p unilateral (bootstrap por bloques) solo como referencia."), "",
         "| activo | retraso | neto 16–21 | neto 22–24 | p 22–24 |", "|---|---|---|---|---|"]
    for a in ACTIVOS:
        f = next(iter(sorted(carpeta.glob(f"{a.lower()}_15m_sip_*.parquet"))), None)
        if f is None:
            continue
        b = pd.read_parquet(f)
        b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp(FIN, tz="UTC")]
        m = zr.matrices(b)
        for r in RETRASOS:
            s = con_retraso(m, costo(a), r)
            d, v = s.loc[(s.index >= INICIO) & (s.index < CORTE)], s.loc[s.index >= CORTE]
            p = bootstrap(v.to_numpy(), semilla=67)["p"]
            L.append(f"| {a} | {15 * r} min | {1e4 * d.mean():+.2f} | {1e4 * v.mean():+.2f} | {p:.3f} |")
            print(L[-1], flush=True)
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
