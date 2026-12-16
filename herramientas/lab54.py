"""LAB-54: el autoaprendiz (siempre da dirección y aprende de cada error) en 2016–2024 (protocolo en
investigacion/LAB54.md). Recorre una sola vez en orden de reloj; juzga 2022–2024 y guarda los pesos finales para
arrancar el vivo. Uso: uv run python -m herramientas.lab54 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import autoaprendiz as aa
from probable import calendario, velas

PRUEBA, FIN = "2022-01-01", "2025-01-01"
SEMILLA = 54
PESOS = RAIZ / "calibraciones" / "lab54_autoaprendiz.json"
RESULTADOS = RAIZ / "investigacion" / "LAB54_resultados.md"
SOLO_PRECIOS = velas.PRECIO + velas.MERCADO + velas.CONTEXTO


def preparar(carpeta: Path) -> pd.DataFrame:
    partes = []
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f)
        activo = str(b["symbol"].iloc[0]) if "symbol" in b and len(b) else f.name.split("_")[0]
        b = b.loc[pd.to_datetime(b["timestamp"], utc=True) < pd.Timestamp(FIN, tz="UTC")]
        partes.append(velas.rasgos_activo(b, activo))
    x = velas.con_mercado(pd.concat(partes, ignore_index=True), fed=set(calendario.FOMC))
    return x.sort_values(["decision", "activo"]).reset_index(drop=True)


def logloss(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def evaluar(x: pd.DataFrame, p: np.ndarray, p_precios: np.ndarray, p_base: np.ndarray) -> dict:
    m = x.r.notna() & (x.r != 0) & (x.fecha >= PRUEBA) & np.isfinite(p)
    e = x.loc[m].assign(p=p[m], pp=p_precios[m], pb=p_base[m])
    y = (e.r > 0).astype(float).to_numpy()
    e["dir"] = np.where(e.p >= 0.5, 1.0, -1.0)
    e["neto"] = e.dir * e.r - e.activo.map(costo)
    e["extra"] = e.dir * e.r - e.r
    e["ll"], e["ll_pp"], e["ll_pb"] = logloss(e.p.to_numpy(), y), logloss(e.pp.to_numpy(), y), logloss(e.pb.to_numpy(), y)
    dia = e.groupby("fecha")
    h1n = bootstrap(dia.neto.mean().to_numpy(), semilla=SEMILLA)
    h1d = bootstrap(dia.extra.mean().to_numpy(), semilla=SEMILLA)
    h2 = bootstrap((dia.ll_pb.mean() - dia.ll.mean()).to_numpy(), semilla=SEMILLA)
    h3 = bootstrap((dia.ll_pp.mean() - dia.ll.mean()).to_numpy(), semilla=SEMILLA)
    # Holm sobre las tres hipótesis; H1 usa el mayor de sus dos p (tienen que cumplirse ambas).
    ps = {"H1": max(h1n["p"], h1d["p"]), "H2": h2["p"], "H3": h3["p"]}
    orden = sorted(ps, key=ps.get)
    pasa, sigue = {}, True
    for i, h in enumerate(orden):
        sigue = sigue and ps[h] < 0.05 / (3 - i)
        pasa[h] = sigue
    conf = (e.p - 0.5).abs()
    tramos = {}
    for nombre, lo, hi in (("<52 %", 0, 0.02), ("52–55 %", 0.02, 0.05), ("55–60 %", 0.05, 0.10), ("≥60 %", 0.10, 1)):
        s = (conf >= lo) & (conf < hi)
        if s.any():
            tramos[nombre] = {"n": int(s.sum()), "acierto_%": 100 * float(((e.dir[s] * e.r[s]) > 0).mean())}
    e["anio"] = e.fecha.dt.year
    anios = {int(a): {"acierto_%": 100 * float(((g.dir * g.r) > 0).mean()), "sobre_deriva_pb": 1e4 * float(g.extra.mean()),
                      "auc": float(roc_auc_score(g.r > 0, g.p))} for a, g in e.groupby("anio")}
    por_activo = {a: {"acierto_%": 100 * float(((g.dir * g.r) > 0).mean()), "sobre_deriva_pb": 1e4 * float(g.extra.mean())}
                  for a, g in e.groupby("activo")}
    return {"n": len(e), "fechas": int(e.fecha.nunique()), "auc": float(roc_auc_score(y, e.p)),
            "auc_precios": float(roc_auc_score(y, e.pp)), "brier": float(((e.p - y) ** 2).mean()),
            "brier_base": float(((e.pb - y) ** 2).mean()), "acierto_%": 100 * float(((e.dir * e.r) > 0).mean()),
            "sube_%": 100 * float((e.dir > 0).mean()), "subio_%": 100 * float(y.mean()),
            "H1_neto": h1n, "H1_deriva": h1d, "H2": h2, "H3": h3, "pasa": pasa, "tramos": tramos, "anios": anios,
            "por_activo": por_activo}


def informe(res: dict, modelo: aa.Autoaprendiz, n_total: int) -> str:
    def pb(v: float) -> str:
        return f"{1e4 * v:+.2f}"

    pesos = modelo.pesos().sort_values(key=np.abs, ascending=False)
    lineas = ["# LAB-54 · resultados", "", "Generado por `herramientas/lab54.py` con el protocolo `investigacion/LAB54.md`.", "",
              (f"El aprendiz recorrió {n_total} decisiones de 2016–2024 en orden de reloj (cada una antes de ver su "
               f"resultado). Se juzgan {res['n']} decisiones de 2022–2024 ({res['fechas']} sesiones)."), "",
              f"- AUC: {res['auc']:.4f} (solo precios {res['auc_precios']:.4f}; moneda 0,5).",
              f"- Brier: {res['brier']:.5f} (solo tasa base {res['brier_base']:.5f}).",
              f"- Dijo sube {res['sube_%']:.0f} % de las veces; subió {res['subio_%']:.1f} %; acertó {res['acierto_%']:.1f} %.",
              (f"- **H1 (votar siempre rinde):** neto {pb(res['H1_neto']['media'])} pb por sesión (p {res['H1_neto']['p']:.4f}); "
               f"sobre la deriva {pb(res['H1_deriva']['media'])} pb (p {res['H1_deriva']['p']:.4f}). "
               f"**{'PASA' if res['pasa']['H1'] else 'no pasa'}.**"),
              (f"- **H2 (aprende algo real frente a la tasa base):** mejora de pérdida log {res['H2']['media']:+.6f} por sesión, "
               f"p {res['H2']['p']:.4f}. **{'PASA' if res['pasa']['H2'] else 'no pasa'}.**"),
              (f"- **H3 (gráficos y volumen suman sobre los precios):** mejora {res['H3']['media']:+.6f}, p {res['H3']['p']:.4f}. "
               f"**{'PASA' if res['pasa']['H3'] else 'no pasa'}.**"), "",
              "## Acierto por confianza (2022–2024)", "", "| Confianza | Decisiones | Acierto |", "|---|---|---|",
              *[f"| {k} | {v['n']} | {v['acierto_%']:.1f} % |" for k, v in res["tramos"].items()], "",
              "## Por año", "", "| Año | Acierto | Sobre la deriva (pb) | AUC |", "|---|---|---|---|",
              *[f"| {a} | {v['acierto_%']:.1f} % | {v['sobre_deriva_pb']:+.2f} | {v['auc']:.4f} |" for a, v in res["anios"].items()], "",
              "## Por activo", "", "| Activo | Acierto | Sobre la deriva (pb) |", "|---|---|---|",
              *[f"| {a} | {v['acierto_%']:.1f} % | {v['sobre_deriva_pb']:+.2f} |" for a, v in res["por_activo"].items()], "",
              "## Lo que aprendió (pesos al cierre de 2024, ordenados por fuerza)", "",
              "Positivo = cuando el rasgo sube, el modelo cree más en «sube». Los rasgos van normalizados.", "",
              *[f"- {velas.NOMBRES.get(k, k)} (`{k}`): {v:+.4f}" for k, v in pesos.items()], "",
              f"Sesgo final: P(sube) base {1 / (1 + np.exp(-modelo.b)):.3f}.", ""]
    return "\n".join(lineas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = preparar(Path(sys.argv[1]))
    completo, precios, base = aa.Autoaprendiz(velas.TODOS), aa.Autoaprendiz(SOLO_PRECIOS), aa.Autoaprendiz([])
    p = aa.recorrer(x, completo)
    pp = aa.recorrer(x, precios)
    pb = aa.recorrer(x, base)
    res = evaluar(x, p, pp, pb)
    PESOS.parent.mkdir(exist_ok=True)
    PESOS.write_text(json.dumps(completo.a_dict() | {"protocolo": "investigacion/LAB54.md", "hasta": "2024-12-31"},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(res, completo, len(x)), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
