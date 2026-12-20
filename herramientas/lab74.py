"""LAB-74: rebalanceo de fin de mes de los fondos de pensiones (protocolo en investigacion/LAB74.md).

Si en el mes las acciones le ganaron mucho a los bonos, los fondos con peso fijo venden acciones y compran bonos en los
últimos días: SPY rinde menos que TLT esos días (y al revés). Señal al cierre de 6 sesiones antes del fin de mes;
operación SPY − TLT en las 5 sesiones siguientes (hasta el cierre del último día del mes).
Uso: uv run python -m herramientas.lab74 CARPETA_DATOS"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab71 import rendimientos

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB74_resultados.md"
DIAS = 5
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
REPLICAS, SEMILLA = 20000, 74


def meses(c: pd.DataFrame, dias: int = DIAS) -> pd.DataFrame:
    """Una fila por mes completo: diferencia SPY − TLT del mes hasta la señal y en los `dias` finales."""
    ses = list(c.index)
    clave = pd.Series([(d.year, d.month) for d in ses], index=ses)
    filas = []
    grupos = list(clave.groupby(clave).groups.items())
    for j in range(1, len(grupos)):
        _, dias_mes = grupos[j]
        dias_mes = list(dias_mes)
        if len(dias_mes) < dias + 3:
            continue
        ult_prev = list(grupos[j - 1][1])[-1]  # cierre del mes anterior
        senal, fin = dias_mes[-dias - 1], dias_mes[-1]
        mtd = (c.loc[senal] / c.loc[ult_prev] - 1)
        fut = (c.loc[fin] / c.loc[senal] - 1)
        filas.append({"mes": fin, "senal": senal, "mtd": mtd.SPY - mtd.TLT, "final": fut.SPY - fut.TLT,
                      "trimestre": fin.month in (3, 6, 9, 12)})
    return pd.DataFrame(filas)


def probar(x: pd.DataFrame, cst: float) -> dict:
    """Apuesta contra la dirección del mes: −signo(mtd) × (SPY − TLT final) − costo. Bootstrap por meses."""
    g = -np.sign(x.mtd.to_numpy()) * x.final.to_numpy() - cst
    rng = np.random.default_rng(SEMILLA)
    b = g[rng.integers(0, len(g), (REPLICAS, len(g)))].mean(1) if len(g) else np.array([np.nan])
    return {"n": len(g), "media_pb": 1e4 * g.mean() if len(g) else np.nan, "p": float(np.mean(b <= 0)),
            "acierto_%": 100 * float((g > 0).mean()) if len(g) else np.nan,
            "corr": float(np.corrcoef(x.mtd, x.final)[0, 1]) if len(g) > 2 else np.nan}


def _tramo(x: pd.DataFrame, r: tuple[str, str]) -> pd.DataFrame:
    a, z = date.fromisoformat(r[0]), date.fromisoformat(r[1])
    return x.loc[(x.mes >= a) & (x.mes < z)]


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65

    r = rendimientos(lab65.barras(Path(carpeta)), ["SPY", "TLT"])
    c = (1 + r.fillna(0)).cumprod()
    x = meses(c)
    cst = costo("SPY") + costo("TLT")
    d, j = probar(_tramo(x, DISENO), cst), probar(_tramo(x, JUICIO), cst)
    pasa = j["media_pb"] > 0 and j["p"] < 0.05 and d["media_pb"] > 0
    txt = ["# LAB-74 · resultados", "",
           "Generado por `herramientas/lab74.py` con el protocolo de `investigacion/LAB74.md` (fusionado antes de la corrida).",
           (f"Señal: SPY − TLT del mes hasta 6 sesiones antes del fin; operación contraria en las {DIAS} sesiones finales "
           f"(largo TLT / corto SPY si las acciones iban ganando). Costo {1e4 * cst:.1f} pb por mes (dos patas, ida y vuelta)."), "",
           "| tramo | meses | media neta (pb/mes) | acierta % | correlación mes→final | p |", "|---|---:|---:|---:|---:|---:|",
           f"| 2016–21 | {d['n']} | {d['media_pb']:+.1f} | {d['acierto_%']:.0f} | {d['corr']:+.2f} | {d['p']:.3f} |",
           f"| 2022–24 | {j['n']} | {j['media_pb']:+.1f} | {j['acierto_%']:.0f} | {j['corr']:+.2f} | {j['p']:.3f} |", "",
           f"**Veredicto H1: {'PASA' if pasa else 'no pasa'}.**", "", "## Descriptivo (no decide)", "",
           "| subconjunto | tramo | meses | media neta (pb) | p |", "|---|---|---:|---:|---:|"]
    for nombre, m in (("fin de trimestre", x.trimestre),
                      ("|diferencia del mes| en el tercio alto (umbral de 2016–21)",
                       x.mtd.abs() >= _tramo(x, DISENO).mtd.abs().quantile(2 / 3))):
        for tn, tr in (("2016–21", DISENO), ("2022–24", JUICIO)):
            s = probar(_tramo(x.loc[m], tr), cst)
            txt.append(f"| {nombre} | {tn} | {s['n']} | {s['media_pb']:+.1f} | {s['p']:.3f} |")
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
