"""LAB-NV3: saltos con y sin noticia (protocolo en investigacion/LAB_NV3.md). 2025+ sellado. No opera.
Uso: uv run python -m herramientas.labnv3 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date, time
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab76 import permutacion
from probable import curiosidad as cu
from probable import novedades as nv

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_NV3_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labnv3.json"
SALTO, PLAZO, P_MAX = 2.5, 5, 0.025
DISENO, PRUEBA = (date(2017, 1, 1), date(2022, 1, 1)), (date(2022, 1, 1), date(2025, 1, 1))


def tabla(barras: pd.DataFrame, campo: str) -> pd.DataFrame:
    f = pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    return barras.assign(fecha=f).pivot_table(index="fecha", columns="symbol", values=campo).sort_index()


def con_noticia(docs: pd.DataFrame, horas: pd.Series, ses: list[date]) -> set[tuple[date, str]]:
    """(sesión, activo) con un documento serio entre el cierre anterior y el de esa sesión."""
    s, out = np.array(ses, dtype="datetime64[D]"), set()
    for a, h, forma, items in zip(docs.activo, horas, docs.forma, docs["items"], strict=True):
        if set(nv.clases_sec(forma, items or "")) & cu.SERIAS:
            i = int(np.searchsorted(s, np.datetime64(h.date())))
            if i < len(ses) and ses[i] == h.date() and h.time() >= time(16):
                i += 1
            if i < len(ses):
                out.add((ses[i], a))
    return out


def eventos(c: pd.DataFrame, o: pd.DataFrame, noticias: set[tuple[date, str]], activos: list[str]) -> pd.DataFrame:
    propio, z, beta = cu.descomponer(c)
    ses, filas = list(c.index), []
    for a in activos:
        for i in np.flatnonzero((z[a].abs() >= SALTO).to_numpy()):
            if i + PLAZO >= len(ses):
                continue
            b = beta[a].iloc[i]
            bruto = c[a].iloc[i + PLAZO] / o[a].iloc[i + 1] - 1 - b * (c.SPY.iloc[i + PLAZO] / o.SPY.iloc[i + 1] - 1)
            hay = (ses[i], a) in noticias
            lado = np.sign(propio[a].iloc[i]) * (1 if hay else -1)
            filas.append({"fecha": ses[i], "activo": a, "noticia": hay, "bruto": lado * bruto, "neto": lado * bruto - costo(a) - abs(b) * costo("SPY")})
    return pd.DataFrame(filas).dropna()


def estudio(ev: pd.DataFrame) -> dict:
    out = {}
    for nombre, hay in (("sin noticia, en contra", False), ("con noticia, a favor", True)):
        x = ev.loc[ev.noticia == hay]
        r = {}
        for t, (a, b) in (("2017-2021", DISENO), ("2022-2024", PRUEBA)):
            y = x.loc[[a <= d < b for d in x.fecha]]
            r[t] = {"n": len(y), "bruto_pb": round(1e4 * float(y.bruto.mean()), 1), "neto_pb": round(1e4 * float(y.neto.mean()), 1),
                    "acierto": round(float((y.bruto > 0).mean()), 4), "p": round(permutacion(list(y.fecha), y.neto.to_numpy()), 5)}
        r["pasa"] = r["2022-2024"]["neto_pb"] > 0 and r["2022-2024"]["p"] < P_MAX and r["2017-2021"]["neto_pb"] > 0
        out[nombre] = r
    return out


def informe(r: dict) -> str:
    t = ["# LAB-NV3 · resultados: saltos con y sin noticia", "", "Protocolo: `investigacion/LAB_NV3.md`. Generado por `herramientas/labnv3.py`.", "",
         "| regla | años | saltos | antes de costos | tras costos | acierta | p | ¿pasa? |", "|---|---|---|---|---|---|---|---|"]
    for n, x in r.items():
        t += [f"| {n} | {a} | {x[a]['n']} | {x[a]['bruto_pb']:+.1f} pb | {x[a]['neto_pb']:+.1f} pb | {100 * x[a]['acierto']:.1f} % | {x[a]['p']} | "
              f"{('sí' if x['pasa'] else 'no') if a == '2022-2024' else ''} |" for a in ("2017-2021", "2022-2024")]
    return "\n".join(t) + "\n"


def main() -> None:
    from herramientas import lab65
    from herramientas.labnv1 import documentos, horas_ny
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    barras, docs = lab65.barras(carpeta), documentos(carpeta)
    c, o = tabla(barras, "close"), tabla(barras, "open")
    ev = eventos(c, o, con_noticia(docs, horas_ny(docs.acepta)[0], list(c.index)), sorted(set(docs.activo)))
    r = estudio(ev)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
