"""LAB-56: análisis técnico de gráficos (soportes, líneas, figuras, Fibonacci, Gann, RSI, MACD, Bollinger) en 2016–2024
(protocolo en investigacion/LAB56.md). Parte A: cada figura vota la dirección del manual. Parte B: el autoaprendiz con
esos rasgos (v3) frente al mismo sin ellos (v2). Uso: uv run python -m herramientas.lab56 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from herramientas import lab54
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import autoaprendiz as aa
from probable import calendario, graficos, velas

PESOS = RAIZ / "calibraciones" / "lab56_autoaprendiz.json"
RESULTADOS = RAIZ / "investigacion" / "LAB56_resultados.md"
SEMILLA = 56
V3 = velas.TODOS + graficos.RASGOS


def preparar(carpeta: Path) -> pd.DataFrame:
    partes, graf = [], []
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f)
        activo = str(b["symbol"].iloc[0]) if "symbol" in b and len(b) else f.name.split("_")[0]
        b = b.loc[pd.to_datetime(b["timestamp"], utc=True) < pd.Timestamp(lab54.FIN, tz="UTC")]
        partes.append(velas.rasgos_activo(b, activo))
        graf.append(graficos.rasgos(b, activo))
    x = velas.con_mercado(pd.concat(partes, ignore_index=True), fed=set(calendario.FOMC))
    x = x.merge(pd.concat(graf, ignore_index=True), on=["activo", "inicio"], how="left")
    x[graficos.RASGOS] = x[graficos.RASGOS].fillna(0.0)
    return x.sort_values(["decision", "activo"]).reset_index(drop=True)


def probar_regla(x: pd.DataFrame, d: pd.Series) -> dict:
    m = (d != 0) & x.r.notna()
    e = x.loc[m].assign(dir=d[m])
    if e.empty:
        return {"n": 0}
    e["extra"] = e.dir * e.r - e.r
    e["neto"] = e.dir * e.r - e.activo.map(costo)
    out = {"n": len(e), "acierto_%": 100 * float(((e.dir * e.r) > 0).mean()), "sube_%": 100 * float((e.dir > 0).mean())}
    for nombre, sel in (("diseno", e.fecha < lab54.PRUEBA), ("prueba", e.fecha >= lab54.PRUEBA)):
        s = e.loc[sel]
        out[f"extra_{nombre}_pb"] = 1e4 * float(s.extra.mean()) if len(s) else float("nan")
        out[f"neto_{nombre}_pb"] = 1e4 * float(s.neto.mean()) if len(s) else float("nan")
    s = e.loc[e.fecha >= lab54.PRUEBA]
    if s.fecha.nunique() >= 20:
        dia = s.groupby("fecha")
        pe = bootstrap(dia.extra.mean().to_numpy(), semilla=SEMILLA)["p"]
        pn = bootstrap(dia.neto.mean().to_numpy(), semilla=SEMILLA)["p"]
        out["p"] = max(pe, pn)
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = preparar(Path(sys.argv[1]))
    reglas = {n: pd.Series(np.asarray(f(x), float), index=x.index) for n, f in graficos.REGLAS.items()}
    reglas["chartista-v1 (todas, por prioridad)"] = graficos.chartista(x)
    res = {n: probar_regla(x, d) for n, d in reglas.items()}
    # Holm sobre las 13 reglas.
    orden = sorted([n for n in res if "p" in res[n]], key=lambda n: res[n]["p"])
    sigue = True
    for i, n in enumerate(orden):
        sigue = sigue and res[n]["p"] < 0.05 / (len(orden) - i)
        res[n]["pasa"] = sigue
    # Parte B: v3 (con gráficos) frente a v2 (sin gráficos) y a la tasa base, misma manera de aprender.
    v3 = aa.Autoaprendiz(V3, "autoaprendiz-v3")
    p3 = aa.recorrer(x, v3)
    p2 = aa.recorrer(x, aa.Autoaprendiz(velas.TODOS, "autoaprendiz-v2"))
    pb = aa.recorrer(x, aa.Autoaprendiz([], "autoaprendiz-v2"))
    ev = lab54.evaluar(x, p3, p2, pb)  # en este informe, «solo precios» = v2 sin gráficos
    PESOS.parent.mkdir(exist_ok=True)
    PESOS.write_text(json.dumps(v3.a_dict() | {"protocolo": "investigacion/LAB56.md", "hasta": "2024-12-31",
                                               "sensato": bool(ev["brier"] <= ev["brier_base"])},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    pasa_b = ev["H3"]["p"] < 0.05
    m = x.r.notna() & (x.r != 0) & (x.fecha >= lab54.PRUEBA)
    y = (x.r[m] > 0).astype(int)

    def f(v: float, fmt: str = "{:+.2f}") -> str:
        return "—" if v is None or (isinstance(v, float) and not np.isfinite(v)) else fmt.format(v)

    pesos = v3.pesos()[graficos.RASGOS].sort_values(key=np.abs, ascending=False)
    lineas = ["# LAB-56 · resultados (análisis técnico de gráficos)", "",
              "Generado por `herramientas/lab56.py` con el protocolo `investigacion/LAB56.md`.", "",
              f"{len(x)} decisiones de 16 activos, 2016–2024. Se juzga 2022–2024; 2016–2021 es descriptivo.", "",
              "## Parte A: cada figura vota la dirección del manual", "",
              ("«Sobre la deriva» = mejor que comprar siempre en las mismas ventanas. Pasa si sobre la deriva y neto > 0 "
               "en 2022–2024 con p < 0,05 tras Holm (13 pruebas)."), "",
              "| Regla | Votos | Acierto | Dice sube | Sobre deriva 2016–21 (pb) | Sobre deriva 2022–24 (pb) | Neto 2022–24 (pb) | p | ¿Pasa? |",
              "|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        if not r.get("n"):
            lineas.append(f"| {n} | 0 | — | — | — | — | — | — | no |")
            continue
        lineas.append(f"| {n} | {r['n']} | {r['acierto_%']:.1f} % | {r['sube_%']:.0f} % | {f(r['extra_diseno_pb'])} | "
                      f"{f(r['extra_prueba_pb'])} | {f(r['neto_prueba_pb'])} | {f(r.get('p'), '{:.3f}')} | "
                      f"{'**sí**' if r.get('pasa') else 'no'} |")
    lineas += ["", "## Parte B: el autoaprendiz con los rasgos de gráficos (v3) frente al mismo sin ellos (v2)", "",
               f"- AUC 2022–2024: v3 {ev['auc']:.4f}, v2 {ev['auc_precios']:.4f} (moneda 0,5).",
               f"- Brier: v3 {ev['brier']:.5f}, tasa base {ev['brier_base']:.5f}.",
               (f"- **Los gráficos suman (pérdida log de v3 < v2):** mejora {ev['H3']['media']:+.6f} por sesión, "
                f"p {ev['H3']['p']:.4f}. **{'PASA' if pasa_b else 'no pasa'}.**"),
               (f"- Votando siempre: sobre la deriva {1e4 * ev['H1_deriva']['media']:+.2f} pb por sesión "
                f"(p {ev['H1_deriva']['p']:.3f}); neto {1e4 * ev['H1_neto']['media']:+.2f} pb (p {ev['H1_neto']['p']:.3f})."),
               "- AUC de cada rasgo solo (2022–2024, 0,5 = nada): " + "; ".join(
                   f"{k} {roc_auc_score(y, x.loc[m, k]):.3f}" for k in graficos.RASGOS if x.loc[m, k].nunique() > 1),
               "", "### Lo que aprendió v3 de los gráficos (pesos al cierre de 2024)", "",
               *[f"- {graficos.NOMBRES.get(k, k)} (`{k}`): {w:+.4f}" for k, w in pesos.items()], ""]
    RESULTADOS.write_text("\n".join(lineas), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
