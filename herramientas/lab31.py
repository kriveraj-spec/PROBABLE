"""LAB-31: volatilidad realizada de 15 minutos frente a la de cierres diarios en BTC/USD y ETH/USD
(protocolo en investigacion/LAB31.md). Uso: uv run python -m herramientas.lab31"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from herramientas import descargar_cripto
from herramientas.lab4 import RAIZ
from herramientas.lab24 import winkler
from herramientas.lab25 import realizada
from probable import intradia
from probable import pronostico as pn

CRIPTO = ["BTC/USD", "ETH/USD"]
FIN_CAL, PRUEBA, FIN = "2022-12-31", "2023-01-01", "2024-12-31"
REPLICAS, SEMILLA = 4000, 20261209


def sesiones(simbolo: str) -> pd.DataFrame:
    b = pd.read_parquet(descargar_cripto.ruta(simbolo), columns=["timestamp", "close"])
    return intradia.sesion(b, cripto=True).sort_values("inicio")


def evaluar(simbolo: str) -> tuple[pd.DataFrame, dict]:
    s = sesiones(simbolo)
    cierre, sig_b = realizada(s)
    prf = intradia.perfil(s.loc[s["fecha"] <= FIN_CAL])
    salida, dos = [], {}
    for nombre, sig in (("a", pn.vol_propia(cierre)), ("b", sig_b)):
        t = pn.tabla_z(cierre, sig, 1)
        lo, hi = np.quantile(t.loc[t.index <= FIN_CAL, "z"], [0.05, 0.95])
        pr = t.loc[(t.index >= PRUEBA) & (t.index <= FIN)]
        salida.append(pd.DataFrame({f"w{nombre}": winkler(lo * pr.s, hi * pr.s, pr.r),
                                    f"dentro_{nombre}": (pr.r >= lo * pr.s) & (pr.r <= hi * pr.s)}, index=pr.index))
        t2 = intradia.tabla(s, sig / 100, prf)
        cal2, pr2 = t2.loc[t2["fecha"] <= FIN_CAL], t2.loc[(t2["fecha"] >= PRUEBA) & (t2["fecha"] <= FIN)]
        lo2, hi2 = np.quantile(cal2["z"], [0.05, 0.95])
        dos[nombre] = (float(winkler(lo2 * pr2.s, hi2 * pr2.s, pr2.r).mean()),
                       float(((pr2.r >= lo2 * pr2.s) & (pr2.r <= hi2 * pr2.s)).mean()))
    return pd.concat(salida, axis=1, join="inner").dropna().assign(activo=simbolo), dos


def prueba(d: pd.DataFrame) -> dict:
    """Bootstrap por conglomerados activo × mes de la diferencia A − B (positiva: B mejor)."""
    d = d.assign(grupo=d["activo"] + pd.PeriodIndex(d.index, freq="M").astype(str), dif=d["wa"] - d["wb"])
    g = d.groupby("grupo")["dif"].agg(["sum", "count"])
    idx = np.random.default_rng(SEMILLA).integers(0, len(g), (REPLICAS, len(g)))
    bs = g["sum"].to_numpy()[idx].sum(1) / g["count"].to_numpy()[idx].sum(1)
    return {"diferencia": float(d["dif"].mean()), "ic95": np.quantile(bs, [0.025, 0.975]).tolist(),
            "p": float(np.mean(bs <= 0)), "grupos": len(g)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    res = {a: evaluar(a) for a in CRIPTO}
    d = pd.concat([r[0] for r in res.values()])
    h1 = prueba(d)
    por = d.groupby("activo")[["wa", "wb", "dentro_a", "dentro_b"]].mean().reindex(CRIPTO)
    cob_b = d["dentro_b"].mean()
    adopta = h1["p"] < 0.05 and h1["diferencia"] > 0 and 0.87 <= cob_b <= 0.93
    texto = ["# LAB-31 · resultados", "", "Generado por `herramientas/lab31.py` con el protocolo de la etiqueta `LAB-31`.", "",
             (f"Ventanas de prueba a 1 día (2023–2024): {len(d)}. Puntaje medio A {d.wa.mean():.5f}, B {d.wb.mean():.5f}. "
              f"Cobertura A {100 * d.dentro_a.mean():.1f} %, B {100 * cob_b:.1f} %."), "",
             "| activo | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |",
             "|---|---:|---:|---:|---:|---|---|",
             *[f"| {a} | {r.wa:.5f} | {r.wb:.5f} | {100 * r.dentro_a:.1f} % | {100 * r.dentro_b:.1f} % | "
               f"{res[a][1]['a'][0]:.5f} / {res[a][1]['b'][0]:.5f} | {100 * res[a][1]['a'][1]:.1f} / {100 * res[a][1]['b'][1]:.1f} % |"
               for a, r in por.iterrows()], "",
             (f"- **H1, B frente a A:** diferencia {h1['diferencia']:.6f} (positiva: B mejor), IC 95 % {h1['ic95'][0]:.6f} a "
              f"{h1['ic95'][1]:.6f}, p = {h1['p']:.4f} con {h1['grupos']} conglomerados → **{'pasa' if h1['p'] < 0.05 else 'no pasa'}**."),
             f"- **Adopción:** {'sí' if adopta else 'no'}.", ""]
    (RAIZ / "investigacion" / "LAB31_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
