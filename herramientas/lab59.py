"""LAB-59: cerebro-v1, un solo cerebro que mira el gráfico y todo lo demás y decide esperar o subir/bajar a 2 h, al
cierre, a mañana o a 5 días (protocolo en investigacion/LAB59.md). Uso: uv run python -m herramientas.lab59 CARPETA"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab54, lab56
from herramientas.integridad_sip import leer_cerebro
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import cerebro_integrado as cb
from probable import errores, intradia

ESTADO = RAIZ / "calibraciones" / "lab59_cerebro.json"
RESULTADOS = RAIZ / "investigacion" / "LAB59_resultados.md"
SEMILLA = 59


def cargar(carpeta: Path) -> pd.DataFrame:
    x = lab56.preparar(carpeta)
    barras = pd.concat(
        [leer_cerebro(f, lab54.FIN) for f in sorted(carpeta.glob("*_15m_sip_*.parquet"))],
        ignore_index=True,
    )
    return cb.preparar(x, cb.diario(barras))


def apuestas(x: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    v = x[["activo", "fecha"]].join(d)
    v["R"] = np.nan
    for k in cb.PLAZOS:
        m = v.plazo == k
        v.loc[m, "R"] = x.loc[m, f"R_{k}"]
    v["costo"] = v.activo.map(intradia.costo_ida_vuelta)
    v["neto"] = np.where(v.dir != 0, v.dir * v.R - v.costo, 0.0)
    v["extra"] = np.where(v.dir != 0, v.dir * v.R - v.R, 0.0)
    v["fecha"] = pd.to_datetime(v.fecha)
    return v.loc[v.R.notna() | (v.dir == 0)]


def resumen(v: pd.DataFrame) -> dict:
    a = v.loc[(v.dir != 0) & v.R.notna()]
    dia = a.groupby("fecha")
    out = {"oportunidades": len(v), "apuestas": len(a), "espera_%": 100 * float((v.dir == 0).mean()),
           "explora_%": 100 * float(a.explora.mean()) if len(a) else 0.0,
           "acierto_%": 100 * float((a.dir * a.R > 0).mean()) if len(a) else float("nan"),
           "sube_%": 100 * float((a.dir > 0).mean()) if len(a) else float("nan"),
           "neto_pb": 1e4 * float(a.neto.mean()) if len(a) else float("nan"),
           "extra_pb": 1e4 * float(a.extra.mean()) if len(a) else float("nan")}
    if a.fecha.nunique() >= 40:
        out["H_neto"] = bootstrap(dia.neto.mean().to_numpy(), semilla=SEMILLA)
        out["H_deriva"] = bootstrap(dia.extra.mean().to_numpy(), semilla=SEMILLA)
    out["por_plazo"] = {k: {"n": len(g), "acierto_%": 100 * float((g.dir * g.R > 0).mean()), "neto_pb": 1e4 * float(g.neto.mean())}
                        for k, g in a.groupby("plazo")}
    q = a.loc[~a.explora]
    if len(q) >= 30:
        t = pd.qcut(q.esperado_pb.rank(method="first"), 3, labels=["baja", "media", "alta"])
        out["conviccion"] = {str(k): {"n": len(g), "esperado_pb": float(g.esperado_pb.mean()), "real_pb": 1e4 * float(g.neto.mean()),
                                      "acierto_%": 100 * float((g.dir * g.R > 0).mean())} for k, g in q.groupby(t, observed=True)}
    return out


def diferencia_pareada(con_graficos: pd.DataFrame, sin_graficos: pd.DataFrame) -> pd.Series:
    """La fila original identifica la misma oportunidad en ambas ramas de la ablación."""
    par = con_graficos.join(sin_graficos[["activo", "fecha", "neto"]], how="inner",
                            rsuffix="_sin", validate="one_to_one")
    if not (par.activo.eq(par.activo_sin) & par.fecha.eq(par.fecha_sin)).all():
        raise ValueError("Las oportunidades de los dos modelos no coinciden")
    par = par.loc[par.fecha >= lab54.PRUEBA]
    return (par.neto - par.neto_sin).groupby(par.fecha).mean().dropna()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = cargar(Path(sys.argv[1]))
    corridas = {"cerebro-v1 (todo)": cb.Cerebro(), "mismo cerebro sin análisis de gráficos": cb.Cerebro(cb.SIN_GRAFICOS)}
    vs, res = {}, {}
    for nombre, c in corridas.items():
        vs[nombre] = apuestas(x, cb.recorrer(x, c))
        res[nombre] = resumen(vs[nombre].loc[vs[nombre].fecha >= lab54.PRUEBA])
    c = corridas["cerebro-v1 (todo)"]
    ESTADO.write_text(json.dumps(c.a_dict() | {"protocolo": "investigacion/LAB59.md", "hasta": "2024-12-31"}), encoding="utf-8")
    r = res["cerebro-v1 (todo)"]
    pasa1 = bool(r.get("H_neto", {}).get("p", 1) < 0.05 and r.get("H_deriva", {}).get("p", 1) < 0.05
                 and r["neto_pb"] > 0 and r["extra_pb"] > 0)
    # H2: ganancia por oportunidad (esperar = 0) con gráficos frente a sin gráficos, por sesión.
    diferencia = diferencia_pareada(vs["cerebro-v1 (todo)"], vs["mismo cerebro sin análisis de gráficos"])
    h2 = bootstrap(diferencia.to_numpy(), semilla=SEMILLA)
    v = vs["cerebro-v1 (todo)"]
    prueba = v.loc[(v.fecha >= lab54.PRUEBA) & (v.dir != 0)]
    dg = errores.diagnosticar(prueba.assign(r=prueba.R, p=None).drop(columns="p"), minimo=300)
    pes = {k: pd.Series(c.pesos(k)[1:], index=c.nombres) for k in cb.PLAZOS}

    def f(val, fmt="{:+.2f}"):
        return "—" if val is None or (isinstance(val, float) and not np.isfinite(val)) else fmt.format(val)

    lin = ["# LAB-59 · resultados (cerebro-v1: decide según el gráfico y todo lo demás)", "",
           "Generado por `herramientas/lab59.py` con el protocolo `investigacion/LAB59.md`.", "",
           f"{len(x)} momentos de decisión de 16 activos (2016–2024), cada uno con {len(cb.RASGOS)} cosas observadas. Se juzga 2022–2024.", "",
           "## Hipótesis", "",
           (f"- **H1 (cuando entra, gana tras costos y a «siempre sube» en el mismo plazo):** neto {f(r['neto_pb'])} pb por apuesta "
            f"(p {f(r.get('H_neto', {}).get('p'), '{:.3f}')}); sobre la deriva {f(r['extra_pb'])} pb "
            f"(p {f(r.get('H_deriva', {}).get('p'), '{:.3f}')}). **{'PASA' if pasa1 else 'No pasa'}.**"),
           (f"- **H2 (el análisis de gráficos suma):** {1e4 * h2['media']:+.3f} pb por oportunidad y sesión (p {h2['p']:.3f}). "
            f"**{'PASA' if h2['p'] < 0.05 and h2['media'] > 0 else 'No pasa'}.**"), "",
           "| Versión | Oportunidades | Espera | Apuestas | Exploración | Acierto | Dice sube | Neto (pb) | Sobre deriva (pb) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for nombre, q in res.items():
        lin.append(f"| {nombre} | {q['oportunidades']} | {q['espera_%']:.0f} % | {q['apuestas']} | {q['explora_%']:.0f} % | "
                   f"{f(q['acierto_%'], '{:.1f}')} % | {f(q['sube_%'], '{:.0f}')} % | {f(q['neto_pb'])} | {f(q['extra_pb'])} |")
    lin += ["", "## A qué plazo decidió entrar (2022–2024)", "", "| Plazo | Apuestas | Acierto | Neto (pb) |", "|---|---|---|---|",
            *[f"| {k} | {g['n']} | {g['acierto_%']:.1f} % | {g['neto_pb']:+.2f} |" for k, g in r["por_plazo"].items()],
            "", "## ¿Sabe cuándo tiene razón? (apuestas sin exploración, por ventaja esperada)", "",
            "| Convicción | Apuestas | Esperaba (pb) | Obtuvo (pb) | Acierto |", "|---|---|---|---|---|",
            *[f"| {k} | {g['n']} | {g['esperado_pb']:+.1f} | {g['real_pb']:+.1f} | {g['acierto_%']:.1f} % |"
              for k, g in r.get("conviccion", {}).items()],
            "", "## Diagnóstico automático (2022–2024)", "", errores.texto(dg, "cerebro-v1"), "",
            "## Lo que más pesa al cierre de 2024 (en desvíos del plazo por desvío del rasgo)", ""]
    for k, w in pes.items():
        top = w.reindex(w.abs().sort_values(ascending=False).index).head(6)
        lin.append(f"- **{k}:** " + "; ".join(f"{cb.nombre(n)} {v:+.3f}" for n, v in top.items()))
    RESULTADOS.write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
