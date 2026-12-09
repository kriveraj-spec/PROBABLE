"""LAB-25: volatilidad realizada con barras de 15 minutos frente a la de cierres diarios (protocolo en investigacion/LAB25.md).
Uso: uv run python -m herramientas.lab25"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab24 import prueba, winkler
from probable import intradia
from probable import pronostico as pn

ACTIVOS = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "TLT", "GLD",
           "CPER", "FCX", "SCCO", "NVDA", "AAPL", "MSFT"]
FIN_CAL, PRUEBA, FIN, LAM = "2021-12-31", "2022-01-01", "2024-12-31", 0.94


def sesiones(simbolo: str) -> pd.DataFrame:
    b = pd.read_parquet(RAIZ / "datos" / f"{simbolo.lower()}_15m_sip_20160101_20250101.parquet", columns=["timestamp", "close"])
    return intradia.sesion(b).sort_values("inicio")


def realizada(s: pd.DataFrame, lam: float = LAM, minimo: int = 20) -> tuple[pd.Series, pd.Series]:
    """Cierres diarios (última barra) y σ anual en % (como el VIX) de la varianza realizada: rendimientos de
    15 minutos de la sesión más el salto de la noche (primera barra frente al cierre previo)."""
    lr = np.log(s["close"])
    intra = (lr.groupby(s["fecha"]).diff() ** 2).groupby(s["fecha"]).sum()
    primera, ultima = lr.groupby(s["fecha"]).first(), lr.groupby(s["fecha"]).last()
    noche = (primera - ultima.shift(1)) ** 2
    rv = (intra + noche).dropna()
    sigma = np.sqrt(rv.ewm(alpha=1 - lam, min_periods=minimo).mean() * 252) * 100
    return np.exp(ultima), sigma


def evaluar_diario(simbolo: str) -> pd.DataFrame:
    cierre, sig_b = realizada(sesiones(simbolo))
    salida = []
    for nombre, sig in (("a", pn.vol_propia(cierre)), ("b", sig_b)):
        t = pn.tabla_z(cierre, sig, 1)
        cal = t.loc[t.index <= FIN_CAL]
        lo, hi = np.quantile(cal["z"], [0.05, 0.95])
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        salida.append(pd.DataFrame({f"w{nombre}": winkler(lo * pr.s, hi * pr.s, pr.r),
                                    f"dentro_{nombre}": (pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)}, index=pr.index))
    d = pd.concat(salida, axis=1, join="inner").dropna()
    return d.assign(activo=simbolo)


def evaluar_2h(simbolo: str) -> dict:
    s = sesiones(simbolo)
    cierre, sig_b = realizada(s)
    prf = intradia.perfil(s.loc[s["fecha"] <= FIN_CAL])
    res = {}
    for nombre, sig in (("a", pn.vol_propia(cierre)), ("b", sig_b)):
        t = intradia.tabla(s, sig / 100, prf)
        cal, pr = t.loc[t["fecha"] <= FIN_CAL], t.loc[(t["fecha"] >= PRUEBA) & (t["fecha"] <= FIN)]
        lo, hi = np.quantile(cal["z"], [0.05, 0.95])
        res[nombre] = (float(winkler(lo * pr.s, hi * pr.s, pr.r).mean()), float(((pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)).mean()))
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = pd.concat([evaluar_diario(a) for a in ACTIVOS])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(ACTIVOS)
    dos = {a: evaluar_2h(a) for a in ACTIVOS}
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    texto = ["# LAB-25 · resultados", "", "Generado por `herramientas/lab25.py` con el protocolo de la etiqueta `LAB-25`.", "",
             (f"Ventanas de prueba a 1 sesión (2022–2024): {len(d)}. Puntaje medio A {d.wa.mean():.5f}, B {d.wb.mean():.5f}. "
             f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |",
             "|---|---:|---:|---:|---:|---|---|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % | "
               f"{dos[a]['a'][0]:.5f} / {dos[a]['b'][0]:.5f} | {100 * dos[a]['a'][1]:.1f} / {100 * dos[a]['b'][1]:.1f} % |"
               for a, r in por.iterrows()], "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB25_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
