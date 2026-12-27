"""LAB-MM5: arriesgadas contra tranquilas, a favor el último día de la semana y en contra el lunes (investigacion/LAB_MM5.md).

2025+ sellado. Uso: uv run python -m herramientas.labmm5 CARPETA_DATOS"""

from __future__ import annotations

import io
import itertools
import json
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.lab76 import bloque
from herramientas.labe1 import FRENCH, _bajar
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ, leer_french
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM5_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm5_resumen.json"
ARCHIVO = "F-F_Research_Data_Factors_daily"
VENTANA_BETA = 250
HOY = ((date(2014, 1, 1), date(2020, 1, 1)), (date(2020, 1, 1), date(2025, 1, 1)))
ANTES = ((date(1928, 1, 1), date(1946, 1, 1)), (date(1946, 1, 1), date(1963, 1, 1)))
AUTOR = (date(1964, 1, 1), date(2014, 1, 1))
P1, P2, P3 = "P1 pequeñas contra grandes", "P2 grandes que ganan poco contra las que ganan mucho", "P3 pequeñas contra grandes, antes"
PRUEBAS = {P1: ("tamano", HOY, 10e-4), P2: ("ganancia", HOY, 20e-4), P3: ("tamano", ANTES, 0.0)}


def semanas(riesgo: pd.Series, calma: pd.Series, costo: float) -> pd.DataFrame:
    """Un evento por semana: (riesgo − β·calma) del último día menos lo mismo del lunes siguiente, menos el costo."""
    ses, r, c = list(riesgo.index), riesgo.to_numpy(float), calma.reindex(riesgo.index).to_numpy(float)
    filas, validos = [], lunes_validos(ses)
    for i in range(VENTANA_BETA, len(ses) - 1):
        # i = último día de la semana; i+1 = lunes. Se entra al cierre de i−1, así que β usa hasta i−1
        if ses[i + 1] not in validos:
            continue
        a, b = r[i - VENTANA_BETA:i], c[i - VENTANA_BETA:i]
        beta = np.cov(a, b)[0, 1] / np.var(b, ddof=1)
        ultimo, lunes = r[i] - beta * c[i], r[i + 1] - beta * c[i + 1]
        filas.append((ses[i + 1], ultimo - lunes - costo, ultimo - lunes - costo, costo, ultimo, lunes))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo", "ultimo", "lunes"])


def lunes_validos(ses: list[date]) -> set[date]:
    """Lunes cuya sesión anterior es el viernes o el sábado de esa misma semana."""
    return {b for a, b in itertools.pairwise(ses) if a.weekday() in (4, 5) and b.weekday() == 0 and (b - a).days <= 3}


def ausentes(e: pd.DataFrame, rango: tuple[date, date]) -> list[date]:
    """Semanas que el calendario histórico de la bolsa de Nueva York da por válidas y que los datos no traen."""
    # el calendario empieza antes y sigue después para no perder la semana del borde
    esperadas = lunes_validos(calendario_nyse(rango[0] - timedelta(days=7), rango[1] - timedelta(days=1)))
    return sorted(d for d in esperadas - set(e.fecha) if d >= rango[0])


def juzgar(ev: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    res, ps = {}, {}
    for h, e in ev.items():
        m1, m2 = PRUEBAS[h][1]
        t = bloque(e, (m1[0], m2[1]))
        r = {"total": resumir(t), "mitad1": resumir(bloque(e, m1)), "mitad2": resumir(bloque(e, m2)),
             "ultimo": 1e4 * t.ultimo.mean(), "lunes": 1e4 * t.lunes.mean()}
        r["ausentes"] = [str(d) for d in ausentes(t, (m1[0], m2[1]))]
        r["datos"] = bool(not r["ausentes"] and not t.neto.isna().any())
        ps[h] = r["total"]["p"] if r["datos"] and min(r[k]["neto"] for k in ("total", "mitad1", "mitad2")) > 0 else 1.0
        res[h] = r
    return res, holm(ps)


def lectura(res: dict, pasa: dict[str, bool]) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if pasa[P1] or pasa[P2]:
        return "sirve para seguirlo en vivo sin órdenes"
    return "existió, pero no paga hoy" if pasa[P3] else "no"


def titulo_real(texto: str) -> str:
    """Título de la tabla ponderada por valor. El archivo diario de ganancias la rotula «Monthly» aunque sus fechas son de
    ocho cifras: se acepta cualquier rótulo, pero la primera fecha tiene que ser diaria."""
    lineas = [x.strip() for x in texto.splitlines()]
    hallados = [i for i, x in enumerate(lineas) if " ".join(x.split()).startswith("Average Value Weighted Returns --")]
    if len(hallados) != 1:
        raise ValueError(f"título no reconocido; el archivo trae {[x for x in lineas if 'verage' in x][:8]}")
    fecha = lineas[hallados[0] + 2].split(",")[0].strip()
    if len(fecha) != 8 or not fecha.isdigit():
        raise ValueError(f"la tabla no es diaria: primera fecha {fecha!r}")
    return lineas[hallados[0]]


def carteras(nombre: str, dir_: Path) -> pd.DataFrame:
    url = FRENCH.replace(ARCHIVO, nombre)
    with zipfile.ZipFile(io.BytesIO(_bajar(url, dir_ / url.rsplit("/", 1)[1]))) as z:
        return leer_french(url, dir_, titulo_real(z.read(z.namelist()[0]).decode("latin-1")))


def cargar(dir_: Path) -> dict[str, tuple[pd.Series, pd.Series]]:
    t = carteras("6_Portfolios_2x3_daily", dir_)
    g = carteras("6_Portfolios_ME_OP_2x3_daily", dir_)
    chicas = [k for k in t if k.startswith(("SMALL", "ME1"))]
    grandes = [k for k in t if k.startswith(("BIG", "ME2"))]
    if len(chicas) != 3 or len(grandes) != 3:
        raise ValueError(f"columnas inesperadas: {list(t)}")
    return {"tamano": (t[chicas].mean(axis=1, skipna=False), t[grandes].mean(axis=1, skipna=False)),
            "ganancia": (g["BIG LoOP"], g["BIG HiOP"])}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    series = cargar(Path(carpeta))
    ev = {h: semanas(*series[s], costo) for h, (s, _, costo) in PRUEBAS.items()}
    res, pasa = juzgar(ev)
    control = {}
    for h in (P1, P2):
        e = bloque(semanas(*series[PRUEBAS[h][0]], 0.0), AUTOR)
        control[h] = {"total": resumir(e), "ultimo": 1e4 * e.ultimo.mean(), "lunes": 1e4 * e.lunes.mean()}

    def fila(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.1f} | {r['error']:.1f} | {r['sin_mejor']:+.1f} | {r['peor']:+.0f} | "
                f"{r['gana']:.0f} | {r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM5 · resultados", "",
           ("Generado por `herramientas/labmm5.py` con el protocolo de `investigacion/LAB_MM5.md` (subido antes de la corrida). "
            "En pb por semana, después de costo."), "",
           "| prueba | años | semanas | neto | error | sin el mejor 10 % | peor | gana % | p | pasa |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        m1, m2 = PRUEBAS[h][1]
        for k, (a, b), fin in (("total", (m1[0], m2[1]), "sí" if pasa[h] else "no"), ("mitad1", m1, ""), ("mitad2", m2, "")):
            txt.append(fila(h, f"{a.year}–{b.year - 1}", r[k], fin))
    txt += [fila(f"control sin costo: {h[3:]}", "1964–2013", r["total"], "no decide") for h, r in control.items()]
    txt += ["", "Semanas que faltan frente al calendario de la bolsa de Nueva York: "
            + " · ".join(f"{h[:2]} {len(r['ausentes'])}{' (' + ', '.join(r['ausentes'][:12]) + ')' if r['ausentes'] else ''}"
                         for h, r in res.items()) + "."]
    txt += ["", f"**Lectura: {lectura(res, pasa)}.**", "", "## Por día, antes de costo (descriptivo)", ""]
    txt += [f"- {h}{extra}: último día {r['ultimo']:+.1f} pb, lunes {r['lunes']:+.1f} pb"
            for grupo, extra in ((res, ""), (control, ", 1964–2013")) for h, r in grupo.items()]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "lectura": lectura(res, pasa), "detalle": res, "controles": control},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
