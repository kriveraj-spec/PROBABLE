"""LAB-MM13: el rebote de enero en los fondos cerrados que no son municipales (protocolo en investigacion/LAB_MM13.md).

Mide cuánto se acerca el precio al valor del fondo alrededor de enero. Datos de Yahoo; 2025+ sellado.
Uso: uv run python -m herramientas.labmm13 CARPETA_DATOS. Con SONDEO definido cuenta fondos por enero, sin rendimientos."""

from __future__ import annotations

import json
import os
import sys
from datetime import date

import numpy as np
import pandas as pd

from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo
from herramientas.labmm9 import CORTE, COSTO, LISTA, P1, P2, juzgar, ventanas, yahoo
from herramientas.labmm11 import SALTO, candidatos, tablas
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM13_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm13_resumen.json"
MERCADO = ["SPY", "HYG", "IEF"]
HISTORIA, HISTORIA_MIN = 250, 60
A1, A2, A3, A4 = "A1 costo doble", "A2 entrar una sesión después", "A3 sin el mejor enero", "A4 en dinero, contra SPY, HYG e IEF"


# ---------------- reglas ----------------

def elegibles(d: pd.DataFrame, entrada: date) -> list[str]:
    """Fondos con precio y valor al entrar y sin saltos de más de 25 % en la distancia durante las 250 sesiones anteriores."""
    t = d.loc[d.index <= entrada].iloc[-HISTORIA - 1:]
    sanos = t.ffill().pct_change(fill_method=None).abs().max().fillna(0) <= SALTO
    return [s for s in d if pd.notna(d.loc[entrada, s]) and sanos[s]]


def distancia(a: pd.DataFrame, p: pd.DataFrame, v: pd.DataFrame) -> pd.DataFrame:
    """Precio sobre valor, los dos con los repartos sumados. Sin esto, un reparto mueve la relación cuando el fondo no vale lo que cuesta.

    El reparto sale de comparar el cierre visto con el ajustado: ajustado hoy / ayer = visto hoy / (visto ayer − reparto)."""
    a, p, v = a.ffill(), p.ffill(), v.ffill()
    reparto = p.shift(1) - p / (a / a.shift(1))
    reparto = reparto.where(reparto > 1e-4 * p.shift(1), 0.0)  # lo menor es redondeo
    paso = (a / a.shift(1)) / (v / (v.shift(1) - reparto))
    return paso.where(paso.notna(), 1.0).cumprod().where(p.notna() & v.notna())


def acercamiento(d: pd.DataFrame, entrada: date, salida: date, quienes: list[str]) -> float:
    """Cambio medio de la relación entre precio y valor que da `distancia`."""
    t = d.loc[(d.index >= entrada) & (d.index <= salida), quienes].ffill()
    return float((t.iloc[-1] / t.iloc[0] - 1).mean())


def en_dinero(a: pd.DataFrame, m: pd.DataFrame, entrada: date, salida: date, quienes: list[str]) -> float:
    """Rendimiento del grupo menos la mezcla de SPY, HYG e IEF que se movió como él hasta el día anterior a entrar."""
    r = pd.concat([a[quienes].pct_change(fill_method=None).mean(axis=1).rename("g"), m[MERCADO].pct_change(fill_method=None)], axis=1)
    h = r.loc[r.index < entrada].iloc[-HISTORIA:].dropna()
    if len(h) < HISTORIA_MIN:
        raise ValueError(f"poca historia antes de {entrada}")
    w = np.linalg.lstsq(np.column_stack([np.ones(len(h)), h[MERCADO]]), h.g.to_numpy(), rcond=None)[0][1:]
    t = a.loc[(a.index >= entrada) & (a.index <= salida), quienes].ffill()
    return float((t.iloc[-1] / t.iloc[0] - 1).mean() - w @ (m.loc[salida, MERCADO] / m.loc[entrada, MERCADO] - 1).to_numpy())


def eventos(d: pd.DataFrame, g: pd.DataFrame, ses: list[date], mes: int, costo: float) -> dict[str, pd.DataFrame]:
    filas = {P1: [], P2: []}
    for entrada, corta, larga in ventanas(ses, mes):
        q = elegibles(d, entrada)
        for h, s in ((P1, corta), (P2, larga)):
            x = acercamiento(g, entrada, s, q) - costo
            filas[h].append({"fecha": entrada, "neto": x, "x": x, "costo": costo, "n": len(q)})
    return {h: pd.DataFrame(f) for h, f in filas.items()}


def ataques(d: pd.DataFrame, g: pd.DataFrame, a: pd.DataFrame, m: pd.DataFrame, ses: list[date],
            larga: bool) -> dict[str, pd.DataFrame]:
    filas: dict[str, list] = {A1: [], A2: [], A3: [], A4: []}
    for entrada, corta, fin in ventanas(ses, 1):
        s, q, sig = fin if larga else corta, elegibles(d, entrada), ses[ses.index(entrada) + 1]
        x = acercamiento(g, entrada, s, q)
        tarde = acercamiento(g, sig, s, elegibles(d, sig))
        for k, bruto, costo in ((A1, x, 2 * COSTO), (A2, tarde, COSTO), (A3, x, COSTO), (A4, en_dinero(a, m, entrada, s, q), COSTO)):
            filas[k].append({"fecha": entrada, "neto": bruto - costo, "x": bruto - costo, "costo": costo})
    ev = {k: pd.DataFrame(f) for k, f in filas.items()}
    ev[A3] = ev[A3].drop(index=ev[A3].neto.idxmax()).reset_index(drop=True)
    return ev


def aguanta(ev: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """Todos piden ganar; A1, A3 y A4 también p < 0,05."""
    res = {k: resumir(e) for k, e in ev.items()}
    return {k: {**r, "aguanta": bool(r["neto"] > 0 and (k == A2 or r["p"] < 0.05))} for k, r in res.items()}


def lectura(res: dict, pasa: dict[str, bool], otros: dict[str, dict]) -> str:
    if not all(r["datos"] for r in res.values()):
        return "faltan datos"
    if not any(pasa.values()):
        return "no"
    bien = any(all(r["aguanta"] for r in o.values()) for o in otros.values())
    return "pasa y aguanta" if bien else "pasa, pero no aguanta los ataques"


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    a, p, v = tablas(candidatos(archivo(LISTA)), ses)
    d, g = p / v, distancia(a, p, v)
    m = pd.DataFrame({s: yahoo(s) for s in MERCADO}).reindex(ses)
    if os.getenv("SONDEO"):
        for e, c, z in ventanas(ses, 1):
            q = elegibles(d, e)
            print(e, c, z, "fondos", len(q), "con dato al salir", int(d.loc[c, q].notna().sum()), int(d.loc[z, q].notna().sum()),
                  "mercado completo", bool(m.loc[[e, c, z]].notna().all().all()), "historia", int((m.index < e).sum()))
        return
    ev = eventos(d, g, ses, 1, COSTO)
    resto = [eventos(d, g, ses, k, COSTO) for k in range(2, 13)]
    media = {h: float(np.mean([o[h].neto.mean() for o in resto])) * 1e4 for h in ev}
    res, pasa = juzgar(ev, media)
    otros = {h: aguanta(ataques(d, g, a, m, ses, h == P2)) for h in ev if pasa[h]}
    lee = lectura(res, pasa, otros)

    def linea(h: str, tramo: str, r: dict, fin: str) -> str:
        return (f"| {h} | {tramo} | {r['n']} | {r['neto']:+.0f} | {r['error']:.0f} | {r['peor']:+.0f} | {r['gana']:.0f} | "
                f"{r['p']:.4f} | {fin} |")
    txt = ["# LAB-MM13 · resultados", "",
           ("Generado por `herramientas/labmm13.py` con el protocolo de `investigacion/LAB_MM13.md` (subido antes de la corrida). "
            "En pb por enero, cuánto subió el precio sobre el valor del fondo, después de 30 pb de costo. Segunda corrida, con los repartos "
            "bien descontados; la primera está en el protocolo."), "",
           "| prueba | tramo o ataque | eneros | neto | error | peor | gana % | p | pasa |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for h, r in res.items():
        txt += [linea(h, "2008–2024", r["total"], "sí" if pasa[h] else "no"), linea(h, "2008–2015", r["mitad1"], ""),
                linea(h, "2016–2024", r["mitad2"], ""), linea(h, "2020–2024", r["limpio"], "")]
        txt += [linea(h, k, o, "sí" if o["aguanta"] else "no") for k, o in otros.get(h, {}).items()]
    txt += ["", "| enero | fondos | " + " | ".join(h[:2] for h in ev) + " |", "|---|---:|---:|---:|"]
    txt += [f"| {x.fecha.year + 1} | {x.n} | {1e4 * x.neto:+.0f} | {1e4 * y.neto:+.0f} |"
            for x, y in zip(ev[P1].itertuples(), ev[P2].itertuples(), strict=True)]
    txt += ["", f"**Lectura: {lee}.**", "",
            f"La misma ventana en los otros once meses, neta: {media[P1]:+.0f} pb en P1 y {media[P2]:+.0f} en P2."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"lectura": lee, "pasa": pasa, "neto": res, "ataques": otros, "otros_meses_pb": media},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
