"""LAB-NM1 · quitarle el mercado a cada apuesta: el mismo alumno, apostando por el activo contra su parte de SPY.

Protocolo: investigacion/LAB_NM1.md. Corre en la nube (laboratorio.yml, opción `labnm1`). No opera.
Uso: uv run python -m herramientas.labnm1 CARPETA_PARQUETS
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import bootstrap, costo
from herramientas.lab54 import PRUEBA, preparar
from probable import autoaprendiz as aa
from probable import maestro, velas

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labnm1_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_NM1_resultados.md"
SESIONES, MINIMO, SEMILLA = 60, 20, 20261231


def betas(x: pd.DataFrame) -> pd.Series:
    """β de cada activo contra SPY con las 60 sesiones anteriores. `x` trae `spy`, el rendimiento de SPY en la misma ventana."""
    v = x.loc[x.r.notna() & x.spy.notna()]
    s = pd.DataFrame({"activo": v.activo, "fecha": v.fecha, "xy": v.r * v.spy, "xx": v.spy**2}).groupby(["activo", "fecha"]).sum()
    dias = pd.Index(sorted(x.fecha.unique()), name="fecha")
    out = []
    for a, g in s.groupby(level=0):
        g = g.droplevel(0).reindex(dias)
        r = g.rolling(SESIONES, min_periods=MINIMO).sum().shift(1)
        out.append(pd.DataFrame({"activo": a, "fecha": dias, "beta": (r.xy / r.xx).clip(-1, 3).to_numpy()}))
    b = pd.concat(out).set_index(["activo", "fecha"]).beta
    return pd.Series(b.reindex(pd.MultiIndex.from_frame(x[["activo", "fecha"]])).to_numpy(), x.index)


def cubrir(x: pd.DataFrame) -> pd.DataFrame:
    """Añade lo que hizo SPY en la misma ventana, la β previa y el residuo; deja fuera a SPY."""
    x = x.copy()
    x["spy"] = x.decision.map(x.loc[x.activo == "SPY"].set_index("decision").r)
    x["beta"] = betas(x)
    x["directo"] = x.r
    x["residuo"] = x.r - x.beta * x.spy
    return x.loc[x.activo != "SPY"].reset_index(drop=True)


def juzgar(x: pd.DataFrame, p: np.ndarray, r: pd.Series, costos: pd.Series) -> dict:
    """Un alumno en 2022–2024: acierto contra el azar, neto, reparto de errores y dispersión."""
    m = x.residuo.notna() & (r != 0) & (x.fecha >= PRUEBA) & np.isfinite(p)
    e = pd.DataFrame({"inicio": x.decision, "fecha": x.fecha, "activo": x.activo, "r": r, "costo": costos})[m]
    d = pd.Series(np.where(p[m] >= 0.5, 1.0, -1.0), e.index)
    v = maestro.ventanas(e)
    quien = maestro.explicar(v, d)
    bruto = d * e.r
    dia = pd.DataFrame({"fecha": e.fecha, "neto": bruto - e.costo, "sobre": (bruto > 0) - quien["azar"], "bruto": bruto}).groupby("fecha").mean()
    b1, b2 = bootstrap(dia.sobre.to_numpy(), semilla=SEMILLA), bootstrap(dia.neto.to_numpy(), semilla=SEMILLA)
    return quien | {"dice_gana": float((d > 0).mean()), "p_acierto": b1["p"], "p_neto": b2["p"], "neto": b2["media"], "bruto": float(dia.bruto.mean()), "costo": float(e.costo.mean()),
                    "varia": float(bruto.std()), "varia_sesion": float(dia.bruto.std()), "peor_sesion": float(dia.bruto.min()),
                    "anios": {int(a): float((g.bien).mean()) for a, g in pd.DataFrame({"a": pd.to_datetime(e.fecha).dt.year, "bien": bruto > 0}).groupby("a")}}


def estudio(x: pd.DataFrame, rasgos: list[str] | None = None) -> dict:
    c = cubrir(x)
    c_uno = c.activo.map({a: costo(a) for a in c.activo.unique()}).astype(float)
    c_dos = c_uno + c.beta.abs() * costo("SPY")
    out = {}
    for nombre, col, cos in (("como hoy", "directo", c_uno), ("corregido", "residuo", c_dos)):
        p = aa.recorrer(c.assign(r=c[col]), aa.Autoaprendiz(rasgos or velas.TODOS, "autoaprendiz-v2"))
        out[nombre] = juzgar(c, p, c[col], cos)
    k = out["corregido"]
    orden = sorted((("H1", k["p_acierto"]), ("H2", k["p_neto"])), key=lambda q: q[1])
    primero = orden[0][1] < 0.025
    out["pasa"] = {orden[0][0]: primero, orden[1][0]: primero and orden[1][1] < 0.05}
    return out


def informe(r: dict) -> str:
    filas = (("acierto", "acierto", 100, "{:.1f} %"), ("al azar, con las mismas veces de cada lado", "azar", 100, "{:.1f} %"),
             ("dice «gana»", "dice_gana", 100, "{:.0f} %"), ("p de acertar más que el azar", "p_acierto", 1, "{:.4f}"),
             ("errores que vienen del movimiento común", "errores_del_mercado", 100, "{:.0f} %"),
             ("aciertos que vienen del movimiento común", "aciertos_del_mercado", 100, "{:.0f} %"),
             ("gana antes de costos (pb por apuesta)", "bruto", 1e4, "{:+.2f}"), ("costo (pb)", "costo", 1e4, "{:.2f}"),
             ("gana tras costos (pb)", "neto", 1e4, "{:+.2f}"), ("p de ganar tras costos", "p_neto", 1, "{:.4f}"),
             ("cuánto varía cada apuesta (pb)", "varia", 1e4, "{:.0f}"), ("cuánto varía la sesión entera (pb)", "varia_sesion", 1e4, "{:.1f}"),
             ("peor sesión (pb por apuesta)", "peor_sesion", 1e4, "{:+.0f}"))
    a, b = r["como hoy"], r["corregido"]
    t = ["# LAB-NM1 · Quitarle el mercado a cada apuesta (resultados)", "",
         "Generado por `herramientas/labnm1.py` con el protocolo de `investigacion/LAB_NM1.md`, escrito antes de la corrida.", "",
         (f"{b['apuestas']:,} apuestas a dos horas en {b['sesiones']} sesiones de 2022–2024. H1, acierta más que el azar: **{'PASA' if r['pasa']['H1'] else 'no pasa'}**. "
         f"H2, gana tras costos: **{'PASA' if r['pasa']['H2'] else 'no pasa'}**."), "",
         "| | como hoy | corregido (contra SPY) |", "|---|---:|---:|", *[f"| {n} | {f.format(z * a[k])} | {f.format(z * b[k])} |" for n, k, z, f in filas], "",
         "| año | acierto como hoy | acierto corregido |", "|---|---:|---:|", *[f"| {y} | {100 * a['anios'][y]:.1f} % | {100 * b['anios'][y]:.1f} % |" for y in b["anios"]], "",
         "Fuente: velas de 15 minutos SIP de Alpaca. Solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(preparar(Path(carpeta)))
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
