"""Diagnóstico de las decisiones de LAB-11 (diseño, desde la caché) y LAB-12 (recalculado en
memoria, sin cambios en el modelo). Uso:
    uv run python -m herramientas.diagnostico_decisiones
Escribe salidas/diagnostico_decisiones.md (local, no se publica)."""

import sys

import pandas as pd

from herramientas import lab12
from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from probable import diagnostico, french, lab11


def base_por_activo(m, h, bloques):
    filas = {}
    for ini, _ in bloques:
        tr = lab11.indices_entrenamiento(m, h, ini)
        filas[str(ini.year)] = pd.Series(m.etiqueta[h][tr]).groupby(m.activo[tr]).mean()
    return pd.DataFrame(filas).T


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    m = lab11.muestras(r, clase, horizontes=(1, 5))
    texto = ["# Diagnóstico de decisiones (predicción, decisión simulada y resultado económico)", "",
             ("Generado por `herramientas/diagnostico_decisiones.py` según la guía de Codex (PR #39). "
             "Solo agregados; sin reentrenar LAB-11 ni abrir 2025 en adelante."), ""]
    casos = []
    for h in (1, 5):
        pr = pd.read_parquet(RAIZ / "salidas" / f"lab11_diseno_h{h}.parquet")
        base = base_por_activo(m, h, lab11.bloques(1995, 2009))
        casos += [(f"LAB-11 diseño, {mod}, h={h}", pr, mod, h, base) for mod in ("GBM", "CNN", "ENSAMBLE")]
    pr12 = lab12.gbm_walk_forward(m, 5)
    casos.append(("LAB-12 réplica, GBM, h=5", pr12, "GBM", 5, base_por_activo(m, 5, lab12.BLOQUES)))
    for nombre, pr, mod, h, base in casos:
        w = lab11.posiciones(pr, mod, h)
        pos, inv = diagnostico.posiciones_tomadas(pr, w, mod)
        c = lab11.rendimiento(w, r, costo, h, f["RF"])
        c = c.loc[(c.index > pr["fecha"].min()) & (c.index <= pr["fecha"].max())]
        vig = w.reindex(c.index).ffill(limit=h - 1).shift(1).fillna(0.0) if h > 1 else \
            w.reindex(c.index).shift(1).fillna(0.0)
        eco = {"bruto anual %": 25200 * c["bruto"].mean(), "costos anual %": 25200 * c["costo"].mean(),
               "neto anual %": 25200 * c["neto"].mean(), "exposición bruta media": vig.abs().sum(axis=1).mean(),
               "exposición neta media": vig.sum(axis=1).mean()}
        texto += [f"## {nombre}", "", f"Fechas con pesos inválidos: {len(inv)}.", "",
                  "### Decisiones tomadas (por bloque)", "", md(diagnostico.resumen(pos, base)), "",
                  "### Resultado económico (fuente: `rendimiento`, P&L diario neto)", "",
                  md(pd.DataFrame({"valor": eco})), "",
                  "### Calendario", "", md(pd.DataFrame({"días": diagnostico.calendario(c, r, f["Mkt-RF"])})), ""]
        print(f"listo: {nombre}", flush=True)
    (RAIZ / "salidas" / "diagnostico_decisiones.md").write_text("\n".join(texto), encoding="utf-8")


if __name__ == "__main__":
    main()
