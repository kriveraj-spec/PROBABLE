"""LAB-MM7: las acciones que suben de noche siguen subiendo de noche (protocolo en investigacion/LAB_MM7.md).

2025+ sellado. Uso: uv run python -m herramientas.labmm7 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labfd1, labpr3, practica
from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from probable import dias
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM7_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm7_resumen.json"
ACCIONES = tuple(sorted({*dias.EMPRESAS, *practica.NUEVAS, *labpr3.MOVIDAS}))
PUNTAS, NOCHES_MIN, ACCIONES_MIN, HUECO, COSTO = 20, 15, 100, 10, 8e-4
JUICIO = (date(2016, 2, 1), date(2025, 1, 1))
MITADES = ((date(2016, 2, 1), date(2020, 1, 1)), (date(2020, 1, 1), date(2025, 1, 1)))
RECIENTE = (date(2022, 1, 1), date(2025, 1, 1))
P1, P2 = "P1 noche: nocturnas contra diurnas", "P2 día: diurnas contra nocturnas"


def tablas(b: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aperturas y cierres por sesión (filas) y activo. Tras un hueco de más de 10 sesiones el activo sale para siempre."""
    fecha = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    b = b.assign(fecha=fecha).loc[(fecha >= date(2016, 1, 1)) & (fecha < JUICIO[1])]
    ses = calendario_nyse(b.fecha.min(), b.fecha.max())
    a, c = (b.pivot_table(index="fecha", columns="symbol", values=v, aggfunc="last").reindex(ses) for v in ("open", "close"))
    for s in c:
        hay = np.flatnonzero(c[s].notna().to_numpy())
        saltos = np.flatnonzero(np.diff(hay) > HUECO + 1)
        if len(saltos):
            corte = hay[saltos[0]] + 1
            a.iloc[corte:, a.columns.get_loc(s)] = np.nan
            c.iloc[corte:, c.columns.get_loc(s)] = np.nan
    return a, c


def carteras(a: pd.DataFrame, c: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Por sesión, lo que ganan de noche (cierre previo → apertura) y de día las nocturnas y las diurnas del mes anterior."""
    noche, dia = a / c.shift(1) - 1, c / a - 1
    mes = np.array([d.year * 12 + d.month for d in a.index])
    filas, cuenta = [], {"sin_precio": 0, "posiciones": 0, "min_acciones": 10**6}
    for m in np.unique(mes)[1:]:
        antes, ahora = mes == m - 1, mes == m
        # solo entra al orden quien tiene cierre en la última sesión del mes, que es cuando se decide
        vale = (noche[antes].notna().sum() >= NOCHES_MIN) & c[antes].iloc[-1].notna()
        orden = np.log1p(noche.loc[antes, vale]).sum().sort_values(kind="stable").index
        cuenta["min_acciones"] = min(cuenta["min_acciones"], len(orden))
        if len(orden) < 2 * PUNTAS:
            raise ValueError(f"solo {len(orden)} acciones para ordenar")
        baja, alta = orden[:PUNTAS], orden[-PUNTAS:]
        for t in (noche, dia):
            x = t.loc[ahora, [*baja, *alta]]
            cuenta["sin_precio"] += int(x.isna().sum().sum())
            cuenta["posiciones"] += x.size
        filas.append(pd.DataFrame({f"{n}_{k}": t.loc[ahora, q].fillna(0).mean(axis=1)
                                   for n, t in (("noche", noche), ("dia", dia)) for k, q in (("alta", alta), ("baja", baja))}))
    return pd.concat(filas), cuenta


def evento(bruto: pd.Series, costo: float) -> pd.DataFrame:
    x = bruto.to_numpy(float) - costo
    return pd.DataFrame({"fecha": list(bruto.index), "neto": x, "x": x, "costo": costo})


def pruebas(k: pd.DataFrame, costo: float) -> dict[str, pd.DataFrame]:
    return {P1: evento(k.noche_alta - k.noche_baja, costo), P2: evento(k.dia_baja - k.dia_alta, costo)}


def juzgar(ev: dict[str, pd.DataFrame], completo: bool) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, e in ev.items():
        r = {"total": resumir(bloque(e, JUICIO)), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
        r["datos"] = bool(completo and not e.neto.isna().any())
        ps[h] = r["total"]["p"] if r["datos"] and min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool], bruto: dict) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if any(pasa.values()):
        return "sirve para seguir: falta el ataque con el precio de las 9:45"
    existe = any(min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 and r["total"]["p"] < 0.025 for r in bruto.values())
    return "existe, pero no paga el costo" if existe else "no"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ruta = Path(carpeta) / "labmm7_diarias.parquet"
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        labfd1.barras([*ACCIONES, "SPY"], True).to_parquet(ruta)
    a, c = tablas(pd.read_parquet(ruta))
    spy_completo = bool(a.SPY.notna().all() and c.SPY.notna().all() and c.index[-1] == date(2024, 12, 31))
    spy = a.SPY / c.SPY.shift(1) - 1
    a, c = a.drop(columns="SPY"), c.drop(columns="SPY")
    k, cuenta = carteras(a, c)
    completo = spy_completo and cuenta["min_acciones"] >= ACCIONES_MIN and k.index[0].month == 2 and k.index[0].year == 2016
    res, pasa = juzgar(pruebas(k, COSTO), completo)
    bruto, _ = juzgar(pruebas(k, 0.0), completo)
    control = {f"{h}, 2022–2024": resumir(bloque(e, RECIENTE)) for h, e in pruebas(k, COSTO).items()}
    control["solo comprar nocturnas de noche, contra SPY"] = resumir(evento(k.noche_alta - spy.reindex(k.index), COSTO))

    def fila(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.1f} | {r['error']:.1f} | {r['sin_mejor']:+.1f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM7 · resultados", "",
           ("Generado por `herramientas/labmm7.py` con el protocolo de `investigacion/LAB_MM7.md` (subido antes de la corrida). "
            f"En pb por sesión, después de {1e4 * COSTO:.0f} pb de costo."), "",
           "| prueba | años | sesiones | neto | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [fila(h, "2016–2024", r["total"], "sí" if pasa[h] else "no"), fila(h, "2016–2019", r["mitad1"], ""),
                fila(h, "2020–2024", r["mitad2"], ""), fila(f"{h[:2]} antes de costos", "2016–2024", bruto[h]["total"], "")]
    txt += [fila(f"control: {h}", "2022–2024" if "2022" in h else "2016–2024", r, "no decide") for h, r in control.items()]
    sin = sorted(set(ACCIONES) - set(c.columns[c.notna().any()]))
    txt += ["", f"**Lectura: {lectura(res, pasa, bruto)}.**", "", "## Datos", "",
            f"- Acciones con precio: {len(ACCIONES) - len(sin)} de {len(ACCIONES)}{'. Sin precio: ' + ', '.join(sin) if sin else ''}.",
            f"- El mes con menos acciones para ordenar tuvo {cuenta['min_acciones']}.",
            f"- Posiciones sin precio, contadas como cero: {cuenta['sin_precio']} de {cuenta['posiciones']}.",
            f"- SPY tiene vela en todas las sesiones: {'sí' if spy_completo else 'no'}."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lectura(res, pasa, bruto), "cuenta": cuenta, "sin_precio": sin,
                                   "neto": res, "bruto": bruto, "controles": control}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
