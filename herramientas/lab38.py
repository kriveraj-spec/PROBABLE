"""LAB-38: escala del rango de 2 horas con la volatilidad de la sesión en curso (protocolo en investigacion/LAB38.md).
Uso: uv run python -m herramientas.lab38 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango, sesion_historica
from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from herramientas.lab25 import realizada
from probable import intradia

FIN_CAL, PRUEBA, FIN = "2022-01-01", "2022-01-01", "2025-01-01"


def tabla(s: pd.DataFrame, sigma: pd.Series, prf: pd.Series) -> pd.DataFrame:
    """La tabla de `intradia.tabla` con dos escalas: sa (vigente) y sb (con la sesión en curso hasta la vela cerrada)."""
    a = intradia.tabla(s, sigma, prf)
    b = intradia.tabla(s, sigma, prf, en_curso=True)
    return a.assign(sa=a["s"], sb=b["s"].reindex(a.index))


def evaluar(barras: pd.DataFrame) -> pd.DataFrame:
    s = sesion_historica(barras, FIN).reset_index(drop=True)
    s = s.loc[s.fecha < FIN]
    prf = intradia.perfil(s.loc[s.fecha < FIN_CAL])
    sigma = realizada(s)[1] / 100
    t = tabla(s, sigma, prf).dropna(subset=["sa", "sb", "r"])
    t = t.loc[(t.sa > 0) & (t.sb > 0)]
    cal, pr = t.loc[t.fecha < FIN_CAL], t.loc[t.fecha >= PRUEBA]
    qa = np.quantile(cal.r / cal.sa, [0.05, 0.95])
    qb = np.quantile(cal.r / cal.sb, [0.05, 0.95])
    d = pd.DataFrame({"r": pr.r.to_numpy(), "franja": pr.franja.to_numpy(),
                      "lo_a": qa[0] * pr.sa.to_numpy(), "hi_a": qa[1] * pr.sa.to_numpy(),
                      "lo_b": qb[0] * pr.sb.to_numpy(), "hi_b": qb[1] * pr.sb.to_numpy()}, index=pd.DatetimeIndex(pr.fecha))
    return d.assign(wa=winkler(d.lo_a, d.hi_a, d.r), wb=winkler(d.lo_b, d.hi_b, d.r),
                    dentro_a=d.r.between(d.lo_a, d.hi_a), dentro_b=d.r.between(d.lo_b, d.hi_b))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    partes = []
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = leer_rango(f, FIN)
        partes.append(evaluar(b).assign(activo=b.symbol.iloc[0]))
    d = pd.concat(partes)
    h1 = prueba(d)
    cob_b = d.dentro_b.mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean()
    anio = d.groupby(d.index.year)[["dentro_a", "dentro_b"]].mean()
    tramo = d.groupby(np.where(d.franja < 9, "mañana", "tarde"))[["wa", "wb"]].mean()
    texto = ["# LAB-38 · resultados", "", "Generado por `herramientas/lab38.py` con el protocolo de la etiqueta `LAB-38`.", "",
             (f"Ventanas de 2 horas (2022–2024): {len(d)} en {d.activo.nunique()} activos. Puntaje medio A (σ del día previo) "
              f"{1e4 * d.wa.mean():.2f} pb, B (con la sesión en curso) {1e4 * d.wb.mean():.2f} pb. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A pb | puntaje B pb | mejora | cobertura A | cobertura B |", "|---|---:|---:|---:|---:|---:|",
             *[f"| {a} | {1e4 * r.wa:.2f} | {1e4 * r.wb:.2f} | {100 * (1 - r.wb / r.wa):+.1f} % | {100 * r.dentro_a:.1f} % | "
               f"{100 * r.dentro_b:.1f} % |" for a, r in por.iterrows()], "",
             "Cobertura por año: " + "; ".join(f"{y}: A {100 * r.dentro_a:.1f} %, B {100 * r.dentro_b:.1f} %" for y, r in anio.iterrows()) + ".", "",
             "Por tramo: " + "; ".join(f"{k}: A {1e4 * r.wa:.2f}, B {1e4 * r.wb:.2f} pb" for k, r in tramo.iterrows()) + ".", "",
             (f"- **H1, B frente a A:** diferencia {1e4 * h1['diferencia']:.3f} pb (positiva: B mejor), IC 95 % {1e4 * h1['ic95'][0]:.3f} a "
              f"{1e4 * h1['ic95'][1]:.3f} pb, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB38_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
