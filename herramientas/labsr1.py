"""LAB-SR1: la rotación de sectores de LAB-R5, en doce países fuera de EE. UU. (protocolo en investigacion/LAB_SR1.md).

Cada mes y en cada país, los 3 sectores que más subieron en 12 meses contra todos los sectores del país por igual.
Datos: rendimientos por sector y país de Jensen, Kelly y Pedersen (jkpfactors.com, CC BY-NC 4.0; no se versionan).
2025+ sellado. Uso: uv run python -m herramientas.labsr1 CARPETA_DATOS"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labe1 import _bajar
from herramientas.labr4 import historico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_SR1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labsr1_resumen.json"
URL = "https://jkpfactors-data.s3.amazonaws.com/public/industry/%5B{pais}%5D_%5Bgics%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip"
PAISES = {"gbr": "Reino Unido", "jpn": "Japón", "deu": "Alemania", "fra": "Francia", "can": "Canadá", "aus": "Australia",
          "che": "Suiza", "ita": "Italia", "esp": "España", "nld": "Países Bajos", "swe": "Suecia", "hkg": "Hong Kong"}
# (primera mitad, segunda mitad, años previos que solo se muestran)
TRAMOS = ((date(1995, 1, 1), date(2010, 1, 1)), (date(2010, 1, 1), date(2025, 1, 1)), (date(1988, 1, 1), date(1995, 1, 1)))
FIN = pd.Period("2024-12", "M")
MESES, CUANTOS = 12, 3
MIN_EMPRESAS, MIN_SECTORES = 5, 6
COSTO = 0.0020  # ida y vuelta de la parte de la cartera que se cambia
PAISES_A_FAVOR = 8
PRUEBAS_ACUMULADAS = 46


def leer(contenido: bytes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Rendimiento y número de empresas por mes (filas) y sector GICS de dos cifras (columnas), hasta 2024."""
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        t = pd.read_csv(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(".csv")))))
    faltan = {"gics", "date", "n", "ret"} - set(t.columns)
    if faltan:
        raise ValueError(f"Faltan columnas: {sorted(faltan)}; hay {list(t.columns)}")
    t = t[t.gics.notna()].assign(gics=lambda x: x.gics.astype(int), mes=lambda x: pd.to_datetime(x.date.astype(str)).dt.to_period("M"))
    if not t.gics.between(10, 60).all():
        raise ValueError(f"Se esperaban sectores de dos cifras; hay {sorted(t.gics.unique())[:5]}")
    t = t[t.mes <= FIN]
    todos = pd.period_range(t.mes.min(), t.mes.max(), freq="M")
    return tuple(t.pivot(index="mes", columns="gics", values=c).reindex(todos).astype(float) for c in ("ret", "n"))


def pesos(ret: pd.DataFrame, n: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pesos de los tres mejores y de todos por igual en cada mes, con lo que se sabía al cierre del mes anterior."""
    anual = np.log1p(ret).rolling(MESES).sum().shift(1).where(n.shift(1) >= MIN_EMPRESAS)
    vale = anual.notna()
    sirve = (vale.sum(axis=1) >= MIN_SECTORES).to_numpy()[:, None]
    tres = (anual.rank(axis=1, ascending=False, method="first") <= CUANTOS) & sirve
    return tres / CUANTOS, (vale & sirve).div(vale.sum(axis=1).clip(lower=1), axis=0)


def medir_pais(ret: pd.DataFrame, n: pd.DataFrame) -> pd.DataFrame:
    """Por mes: lo que ganan los tres con costo, y su exceso sobre todos los sectores del país por igual."""
    w, igual = pesos(ret, n)
    cst = COSTO * w.diff().abs().sum(axis=1) / 2
    r = ret.fillna(0.0)
    bruto = (w * r).sum(axis=1)
    return pd.DataFrame({"neto": bruto - cst, "x": bruto - (igual * r).sum(axis=1) - cst, "costo": cst})[w.sum(axis=1) > 0]


def juntar(paises: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Un solo número por mes: el promedio de los países que tienen datos."""
    m = pd.concat(paises).groupby(level=1).mean()
    return m.assign(fecha=[p.to_timestamp().date() for p in m.index]).reset_index(drop=True)


def por_pais(paises: dict[str, pd.DataFrame]) -> dict[str, dict]:
    a, b = (pd.Period(TRAMOS[0][0], "M"), pd.Period(TRAMOS[1][0], "M"))
    fila = {}
    for k, v in paises.items():
        d = v[v.index >= a]
        fila[k] = {"n": len(d), "x": 1e4 * d.x.mean(), "mitad1": 1e4 * d.x[d.index < b].mean(), "mitad2": 1e4 * d.x[d.index >= b].mean()}
    return fila


def veredicto(res: dict, pais: dict[str, dict]) -> bool:
    favor = sum(v["x"] > 0 for v in pais.values())
    return bool(res["juicio"]["p"] < 0.05 and res["mitad1"]["x"] > 0 and res["mitad2"]["x"] > 0
                and res["juicio"]["neto"] > 0 and favor >= PAISES_A_FAVOR)


def informe(res: dict, pais: dict[str, dict], pasa: bool) -> str:
    t = ["# LAB-SR1 · resultados: rotación de sectores en doce países", "",
         ("Generado por `herramientas/labsr1.py` con el protocolo de `investigacion/LAB_SR1.md` (subido antes de la corrida). "
          "En pb por mes. «Exceso» es contra todos los sectores del mismo país por igual, ya con costos."), "",
         "| años | meses | exceso | neto | gana | p |", "|---|---:|---:|---:|---:|---:|"]
    for c, tramo in (("mitad1", "1995–2009"), ("mitad2", "2010–2024"), ("juicio", "**1995–2024, decide**"), ("autor", "1988–1994, solo se muestra")):
        a = res[c]
        t.append(f"| {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    t += ["", "## Por país", "", "| país | meses | exceso 1995–2024 | 1995–2009 | 2010–2024 |", "|---|---:|---:|---:|---:|"]
    t += [f"| {PAISES[k]} | {v['n']} | {v['x']:+.1f} | {v['mitad1']:+.1f} | {v['mitad2']:+.1f} |" for k, v in pais.items()]
    dura = 0.05 / PRUEBAS_ACUMULADAS
    favor = sum(v["x"] > 0 for v in pais.values())
    return "\n".join([*t, "", f"Países con exceso positivo: {favor} de {len(pais)}.", "", "## Veredicto", "",
                      f"- Rotación de sectores fuera de EE. UU.: **{'PASA' if pasa else 'no pasa'}**"
                      + (f"; barra dura (p < {dura:.4f}): {'sí' if res['juicio']['p'] < dura else 'no'}" if pasa else ""), "",
                      "## Datos", "", "- Rendimientos mensuales por sector y país de Jensen, Kelly y Pedersen (jkpfactors.com, CC BY-NC 4.0)", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    paises = {k: medir_pais(*leer(_bajar(URL.format(pais=k), Path(carpeta) / f"jkp_{k}.zip"))) for k in PAISES}
    res, pais = historico(juntar(paises), TRAMOS), por_pais(paises)
    pasa = veredicto(res, pais)
    txt = informe(res, pais, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "paises": pais}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
