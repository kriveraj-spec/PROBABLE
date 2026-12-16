"""LAB-57: explorador-v1, PROBABLE arriesga probando ideas nuevas (muestreo de Thompson) y aprende de todas, en
2016–2024 (protocolo en investigacion/LAB57.md). Uso: uv run python -m herramientas.lab57 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from herramientas import lab54, lab56
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import explorador as ex

ESTADO = RAIZ / "calibraciones" / "lab57_explorador.json"
RESULTADOS = RAIZ / "investigacion" / "LAB57_resultados.md"
SEMILLA = 57


def evaluar(x: pd.DataFrame, d: pd.DataFrame) -> dict:
    m = x.r.notna() & (x.r != 0) & (d.dir != 0)
    e = x.loc[m, ["activo", "fecha", "r"]].assign(dir=d.dir[m], idea=d.idea[m], p=d.p[m])
    e["fecha"] = pd.to_datetime(e.fecha)
    e["bien"] = (e.dir * e.r) > 0
    e["extra"] = e.dir * e.r - e.r
    e["neto"] = e.dir * e.r - e.activo.map(costo)
    prueba = e.loc[e.fecha >= lab54.PRUEBA]
    dia = prueba.groupby("fecha")
    h_neto = bootstrap(dia.neto.mean().to_numpy(), semilla=SEMILLA)
    h_der = bootstrap(dia.extra.mean().to_numpy(), semilla=SEMILLA)
    tramos = {}
    for nombre, lo, hi in (("<52 %", 0, 0.52), ("52–55 %", 0.52, 0.55), ("55–60 %", 0.55, 0.60), ("≥60 %", 0.60, 1.01)):
        s = prueba.loc[(prueba.p >= lo) & (prueba.p < hi)]
        if len(s):
            tramos[nombre] = {"n": len(s), "acierto_%": 100 * float(s.bien.mean()), "sobre_deriva_pb": 1e4 * float(s.extra.mean())}
    anios = {int(a): {"n": len(g), "acierto_%": 100 * float(g.bien.mean()), "sobre_deriva_pb": 1e4 * float(g.extra.mean()),
                      "neto_pb": 1e4 * float(g.neto.mean()), "sube_%": 100 * float((g.dir > 0).mean())}
             for a, g in e.groupby(e.fecha.dt.year)}
    ideas = (prueba.groupby("idea").agg(n=("bien", "size"), acierto=("bien", "mean"), extra=("extra", "mean"))
             .sort_values("n", ascending=False))
    return {"n": len(prueba), "fechas": int(prueba.fecha.nunique()), "acierto_%": 100 * float(prueba.bien.mean()),
            "sube_%": 100 * float((prueba.dir > 0).mean()), "neto": h_neto, "deriva": h_der,
            "pasa": bool(h_neto["p"] < 0.05 and h_der["p"] < 0.05 and h_neto["media"] > 0 and h_der["media"] > 0),
            "tramos": tramos, "anios": anios, "ideas": ideas, "distintas": int(prueba.idea.nunique())}


def informe(res: dict, e: ex.Explorador, n_total: int) -> str:
    def pb(v: float) -> str:
        return f"{1e4 * v:+.2f}"

    top = res["ideas"].head(15)
    lineas = ["# LAB-57 · resultados (explorador-v1)", "",
              "Generado por `herramientas/lab57.py` con el protocolo `investigacion/LAB57.md`.", "",
              (f"El explorador recorrió {n_total} decisiones de 16 activos (2016–2024) en orden de reloj: en cada una "
               "sorteó qué idea usar y aprendió de todas al vencer la ventana. Se juzga 2022–2024."), "",
              "## Hipótesis", "",
              (f"- **H1 (gana tras costos y a «siempre sube»):** sobre la deriva {pb(res['deriva']['media'])} pb por sesión "
               f"(p {res['deriva']['p']:.3f}); neto {pb(res['neto']['media'])} pb (p {res['neto']['p']:.3f}). "
               f"**{'PASA' if res['pasa'] else 'No pasa'}.**"),
              (f"- Votos 2022–2024: {res['n']} en {res['fechas']} sesiones; acierto {res['acierto_%']:.1f} %; dijo sube "
               f"el {res['sube_%']:.0f} %; usó {res['distintas']} ideas distintas."), "",
              "## Por año (2016–2021 descriptivo)", "", "| Año | Votos | Acierto | Dice sube | Sobre deriva (pb) | Neto (pb) |",
              "|---|---|---|---|---|---|",
              *[f"| {a} | {v['n']} | {v['acierto_%']:.1f} % | {v['sube_%']:.0f} % | {v['sobre_deriva_pb']:+.2f} | "
                f"{v['neto_pb']:+.2f} |" for a, v in res["anios"].items()],
              "", "## ¿Sabe cuándo confiar? (acierto esperado de la idea elegida, 2022–2024)", "",
              "| Confianza | Votos | Acierto | Sobre deriva (pb) |", "|---|---|---|---|",
              *[f"| {k} | {v['n']} | {v['acierto_%']:.1f} % | {v['sobre_deriva_pb']:+.2f} |" for k, v in res["tramos"].items()],
              "", "## Ideas que más usó en 2022–2024", "", "| Idea | Votos | Acierto | Sobre deriva (pb) |", "|---|---|---|---|",
              *[f"| {k} | {int(f.n)} | {100 * f.acierto:.1f} % | {1e4 * f.extra:+.2f} |" for k, f in top.iterrows()],
              "", f"## Lo que cree al cierre de 2024 ({e.creadas} mezclas creadas en total)", "",
              "| Idea | Acierto esperado | Datos efectivos |", "|---|---|---|",
              *[f"| {f.idea} | {100 * f.acierto:.1f} % | {f.datos:.0f} |" for f in e.ranking(15).itertuples()], ""]
    return "\n".join(lineas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = lab56.preparar(Path(sys.argv[1]))
    e = ex.Explorador()
    d = ex.recorrer(x, e)
    res = evaluar(x, d)
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(e.a_dict() | {"protocolo": "investigacion/LAB57.md", "hasta": "2024-12-31"},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(res, e, len(x)), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
