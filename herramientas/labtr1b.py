"""LAB-TR1B: ataque a la pista que dejó LAB-TR1 (elegir por la subida de 12 meses). Se escribió después de ver el
resultado: solo describe, no cambia el veredicto ni elige una versión. Uso: uv run python -m herramientas.labtr1b CARPETA_DATOS"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labtr1 as tr
from herramientas.lab76 import permutacion
from probable import memoria_larga as ml

SALIDA = tr.RAIZ / "investigacion" / "LAB_TR1_robustez.md"
TECNOLOGIA = ("Hardw", "Softw", "Chips", "LabEq")


def ataques(c: pd.DataFrame, mercado: pd.Series, prueba: date = tr.PRUEBA) -> dict[str, dict[str, tuple[float, float, float]]]:
    X, y, vale, nombres, ent, sal = tr.preparar(c)
    nota = X[:, :, nombres.index("subida_12m_sin_ultimo_mes")]
    va = np.asarray((ent >= pd.Timestamp(prueba)) & (ent < pd.Timestamp(tr.FIN)))
    nota, y, vale, f = nota[va], y[va], vale[va], [d.date() for d in ent[va]]
    m = (mercado.reindex(sal[va]).to_numpy() / mercado.reindex(ent[va]).to_numpy()) - 1
    igual = (y * vale).sum(axis=1) / vale.sum(axis=1)

    def neto(n=nota, v=vale, k=tr.CUANTAS):
        return tr.cartera(tr.elegir(n, v, k), y, v)
    base, bruto = neto()
    w = tr.elegir(nota, vale)
    aporte = (w * (y - igual[:, None])).sum(axis=0)

    def quitar(cuales):
        v = vale.copy()
        v[:, [i for i, a in enumerate(c.columns) if a in cuales]] = False
        return neto(v=v)[0]
    mejor = c.columns[int(aporte.argmax())]
    sin_riesgo = base.copy()
    for t in (np.array([d < tr.RECIENTE for d in f]), np.array([d >= tr.RECIENTE for d in f])):
        if t.sum() > 50:  # descuenta lo que sube solo por moverse más que el promedio
            sin_riesgo[t] = base[t] - np.polyfit(igual[t], base[t], 1)[0] * igual[t]
    tarde = np.vstack([np.zeros((1, nota.shape[1])), nota[:-1]])
    series = {"la regla": base, "costo doble": base - (bruto - base), "contra el mercado entero": base + igual - m,
              "descontando su riesgo": sin_riesgo, "sin tecnología": quitar(TECNOLOGIA), f"sin la que más aportó ({mejor})": quitar((mejor,)),
              "solo 3 industrias": neto(k=3)[0], "10 industrias": neto(k=10)[0], "una semana tarde": neto(n=tarde)[0]}
    dias = np.array(f)
    tramos = {"1975–2024": dias >= prueba, "2010–2016": (dias >= tr.RECIENTE) & (dias < date(2017, 1, 1)),
              "2017–2024": dias >= date(2017, 1, 1), "2010–2024": dias >= tr.RECIENTE}
    return {n: {t: (1e4 * x[k].mean(), 1e4 * x[k].std(ddof=1) / k.sum() ** 0.5, permutacion(list(dias[k]), x[k]))
                for t, k in tramos.items() if k.sum() > 50} for n, x in series.items()}


def informe(r: dict) -> str:
    tr_ = list(next(iter(r.values())))
    t = ["# LAB-TR1 · ataque a la pista de los 12 meses", "",
         "Escrito **después** de ver el resultado de LAB-TR1: solo describe. Generado por `herramientas/labtr1b.py`.", "",
         "Exceso con costo en pb por semana (p).", "", "| ataque | " + " | ".join(tr_) + " |", "|---|" + "---|" * len(tr_)]
    t += [f"| {n} | " + " | ".join(f"{x[k][0]:+.1f} ± {x[k][1]:.1f} ({x[k][2]:.3f})" for k in tr_) + " |" for n, x in r.items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos") / "memoria_larga"
    d, m = ml._french(datos, "I49", tr.DESDE), ml._french(datos, "MKT", tr.DESDE)
    c = (1 + d.fillna(0)).cumprod().where(d.notna())
    t = informe(ataques(c, (1 + m["Mkt-RF"] + m["RF"]).cumprod()))
    SALIDA.write_text(t, encoding="utf-8")
    print(t)


if __name__ == "__main__":
    main()
