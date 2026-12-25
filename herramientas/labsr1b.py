"""LAB-SR1b: ataque al resultado de LAB-SR1 (investigacion/LAB_SR1.md, «Revisión después de ver el resultado»).

Descriptivo: se escribió después de ver que LAB-SR1 pasa por poco. No cambia el veredicto ni elige otra versión.
Uso: uv run python -m herramientas.labsr1b CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labsr1 as sr
from herramientas.labe1 import _bajar
from herramientas.labfd1 import resumir

RESULTADOS = sr.RAIZ / "investigacion" / "LAB_SR1_robustez.md"
RESUMEN = sr.RAIZ / "calibraciones" / "labsr1b_resumen.json"
DESDE, MITAD = date(1995, 1, 1), date(2010, 1, 1)
TECNOLOGIA = 45


def version(datos: dict[str, tuple[pd.DataFrame, pd.DataFrame]], meses: int = sr.MESES, salto: int = 0, cuantos: int = sr.CUANTOS,
            sin: int | None = None, costo: float = sr.COSTO) -> dict[str, pd.DataFrame]:
    """La regla de LAB-SR1 con una pieza cambiada. `salto`: meses recientes que no se miran."""
    out = {}
    for k, (ret, n) in datos.items():
        if sin is not None:
            ret, n = ret.drop(columns=sin, errors="ignore"), n.drop(columns=sin, errors="ignore")
        anual = np.log1p(ret).rolling(meses).sum().shift(1 + salto).where(n.shift(1) >= sr.MIN_EMPRESAS)
        vale = anual.notna()
        sirve = (vale.sum(axis=1) >= sr.MIN_SECTORES).to_numpy()[:, None]
        w = ((anual.rank(axis=1, ascending=False, method="first") <= cuantos) & sirve) / cuantos
        igual = (vale & sirve).div(vale.sum(axis=1).clip(lower=1), axis=0)
        cst, r = costo * w.diff().abs().sum(axis=1) / 2, ret.fillna(0.0)
        neto = (w * r).sum(axis=1) - cst
        d = pd.DataFrame({"neto": neto, "x": neto - (igual * r).sum(axis=1), "costo": cst})[w.sum(axis=1) > 0]
        if len(d):
            out[k] = d
    return out


def medir(paises: dict[str, pd.DataFrame]) -> dict:
    ev = sr.juntar(paises)
    ev = ev[ev.fecha >= DESDE]
    a, b = ev[ev.fecha < MITAD], ev[ev.fecha >= MITAD]
    return {**resumir(ev), "mitad1": 1e4 * a.x.mean(), "mitad2": 1e4 * b.x.mean()}


def cobertura(datos: dict[str, tuple[pd.DataFrame, pd.DataFrame]]) -> dict[str, dict]:
    return {k: {"desde": str(r.index[0]), "sectores": int(((n >= sr.MIN_EMPRESAS).sum(axis=1)).max()),
                "sectores_tipico": float((n >= sr.MIN_EMPRESAS).sum(axis=1).median())} for k, (r, n) in datos.items()}


def estudiar(datos: dict[str, tuple[pd.DataFrame, pd.DataFrame]], eeuu: tuple[pd.DataFrame, pd.DataFrame]) -> dict:
    base = version(datos)
    filas = {"tal como se registró": medir(base),
             "costo doble": medir(version(datos, costo=2 * sr.COSTO)),
             "mirando 6 meses": medir(version(datos, meses=6)),
             "mirando 9 meses": medir(version(datos, meses=9)),
             "12 meses sin contar el último": medir(version(datos, meses=11, salto=1)),
             "2 sectores": medir(version(datos, cuantos=2)),
             "4 sectores": medir(version(datos, cuantos=4)),
             "sin tecnología": medir(version(datos, sin=TECNOLOGIA)),
             "EE. UU. con estos datos": medir(version({"usa": eeuu}))}
    fuera = {k: medir({q: v for q, v in base.items() if q != k})["x"] for k in base}
    peor = min(fuera, key=fuera.get)
    filas[f"sin {sr.PAISES[peor]} (el país que más aporta)"] = medir({q: v for q, v in base.items() if q != peor})
    x, u = sr.juntar(base).set_index("fecha").x, sr.juntar(version({"usa": eeuu})).set_index("fecha").x
    j = pd.concat([x, u], axis=1, join="inner").dropna()
    por_ano = x[x.index >= DESDE].groupby(lambda d: d.year).sum()
    return {"filas": filas, "correlacion_eeuu": float(j.corr().iloc[0, 1]), "anos_positivos": int((por_ano > 0).sum()), "anos": len(por_ano),
            "peor_ano": [int(por_ano.idxmin()), 1e4 * float(por_ano.min())], "mejor_ano": [int(por_ano.idxmax()), 1e4 * float(por_ano.max())]}


def informe(r: dict, cob: dict[str, dict]) -> str:
    t = ["# LAB-SR1 · ¿aguanta? Ataque al resultado", "",
         ("Generado por `herramientas/labsr1b.py`. Se escribió **después** de ver que LAB-SR1 pasa por poco: describe, no decide. "
          "Exceso en pb por mes contra todos los sectores del país por igual, con costos."), "",
         "| versión | meses | exceso | sin su mejor 10 % | p | 1995–2009 | 2010–2024 |", "|---|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['n']} | {v['x']:+.1f} | {v['sin_mejor']:+.1f} | {v['p']:.4f} | {v['mitad1']:+.1f} | {v['mitad2']:+.1f} |" for k, v in r["filas"].items()]
    t += ["", f"- Correlación mensual con la misma regla en EE. UU.: {r['correlacion_eeuu']:.2f}.",
          (f"- Años con exceso positivo: {r['anos_positivos']} de {r['anos']}. Peor: {r['peor_ano'][0]} ({r['peor_ano'][1]:+.0f} pb). "
          f"Mejor: {r['mejor_ano'][0]} ({r['mejor_ano'][1]:+.0f} pb)."), "",
          "## Qué datos hay", "", "| país | desde | sectores con 5 empresas o más: típico | máximo |", "|---|---|---:|---:|"]
    t += [f"| {sr.PAISES.get(k, 'EE. UU.')} | {v['desde']} | {v['sectores_tipico']:.0f} | {v['sectores']} |" for k, v in cob.items()]
    return "\n".join([*t, ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = {k: sr.leer(_bajar(sr.URL.format(pais=k), Path(carpeta) / f"jkp_{k}.zip")) for k in (*sr.PAISES, "usa")}
    cob, eeuu = cobertura(datos), datos.pop("usa")
    r = estudiar(datos, eeuu)
    txt = informe(r, cob)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({**r, "cobertura": cob}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
