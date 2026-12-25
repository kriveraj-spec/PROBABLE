"""LAB-R3: ¿el POC intacto («naked POC») atrae al precio como un imán? (protocolo en investigacion/LAB_R3.md).

M1: ¿vuelve al POC intacto más que a otro precio igual de lejos? M2: ¿ir hacia él deja dinero después de costos?
Diseño 2016–21, juicio 2022–24 con Holm sobre dos. 2025+ sellado.
Uso: uv run python -m herramientas.labr3 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab72
from herramientas.lab76 import DISENO, JUICIO
from herramientas.labfd1 import juzgar
from herramientas.labr1 import por_dia
from probable import minutos as mn

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R3_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr3_resumen.json"
ESCALON = 2e-4  # alto de cada nivel del perfil: 0,02 % del precio (unos 10 centavos en QQQ a 500)
ESPERA = 5  # sesiones para volver
DIAS_RANGO = 20
PLACEBOS, MINIMO, SEMILLA = 20, 5, 2026
LEJOS_DEL_POC = 0.10  # el precio de comparación está al menos a un décimo del rango normal de su propio POC
PRUEBAS_ACUMULADAS = 39
M1, M2 = "M1 el precio vuelve al POC intacto", "M2 ir hacia el POC intacto deja dinero"


def poc(h: np.ndarray, lo: np.ndarray, v: np.ndarray) -> float:
    """Precio con más volumen de la sesión. El volumen de cada minuto se reparte parejo entre su mínimo y su máximo."""
    base, paso = lo.min(), lo.min() * ESCALON
    a, z = ((lo - base) / paso).astype(int), ((h - base) / paso).astype(int)
    cambio = np.zeros(z.max() + 2)
    parte = v / (z - a + 1)
    np.add.at(cambio, a, parte)
    np.add.at(cambio, z + 1, -parte)
    return float(base + (int(np.argmax(np.cumsum(cambio)[:-1])) + 0.5) * paso)


def vuelta(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, d: int, nivel: float) -> tuple[bool, float]:
    """(¿toca el nivel en las 5 sesiones que siguen a d?, resultado de ir hacia él desde la apertura de d+1). Si la
    apertura ya pasó el nivel, cuenta como tocado pero no hay operación (vacío). Si no llega, sale al quinto cierre."""
    s = 1 if nivel > c[d] else -1
    entra = o[d + 1]
    if s * (nivel - entra) <= 0:
        return True, np.nan
    for k in range(d + 1, d + 1 + ESPERA):
        if s * ((h[k] if s > 0 else lo[k]) - nivel) >= 0:
            sale = o[k] if s * (o[k] - nivel) > 0 else nivel  # si abre pasado el nivel, sale en la apertura
            return True, s * (sale / entra - 1)
    return False, s * (c[d + ESPERA] / entra - 1)


def eventos(p: mn.Panel, rng: np.random.Generator) -> pd.DataFrame:
    """Un caso por POC que sigue intacto después de una sesión completa. Se compara con 20 precios de otras sesiones del
    mismo activo y periodo que también se negociaron, tampoco se tocaron al día siguiente y quedaron al mismo lado y a la
    misma distancia (en rangos diarios normales), pero que no eran el POC."""
    f, o, h, lo, c = p.fechas, p.o[:, 0], p.h.max(1), p.lo.min(1), p.c[:, -1]
    pocs = np.array([poc(p.h[d], p.lo[d], p.v[d]) for d in range(len(f))])
    rango = pd.Series((h - lo) / c).rolling(DIAS_RANGO).mean().to_numpy()
    cst, filas = mn.costo(p, p.simbolo), []
    for t0, t1 in (DISENO, JUICIO):
        # d es el cierre en que se decide: el POC es de la sesión d−1 y la sesión d no lo tocó.
        dias = np.array([d for d in range(DIAS_RANGO, len(f) - ESPERA) if t0 <= f[d] and f[d + ESPERA] < t1], int)
        if not len(dias):
            continue
        for d in dias:
            nivel = pocs[d - 1]
            if lo[d] <= nivel <= h[d]:
                continue
            lejos = (nivel / c[d] - 1) / rango[d]
            q = dias[dias != d]
            otro = c[q] * (1 + lejos * rango[q])
            sirve = ((lo[q - 1] <= otro) & (otro <= h[q - 1]) & ((otro < lo[q]) | (otro > h[q]))
                     & (np.abs(otro - pocs[q - 1]) > LEJOS_DEL_POC * rango[q] * c[q]))
            if sirve.sum() < MINIMO:
                continue
            i = rng.choice(np.flatnonzero(sirve), min(PLACEBOS, int(sirve.sum())), replace=False)
            azar = [vuelta(o, h, lo, c, int(q[k]), float(otro[k])) for k in i]
            toca, g = vuelta(o, h, lo, c, int(d), float(nivel))
            ga = [x for _, x in azar if np.isfinite(x)]
            k = float(cst[d + 1, 0])
            filas.append((f[d], p.simbolo, abs(lejos), toca, np.mean([t for t, _ in azar]), g - k,
                          g - np.mean(ga) - k if ga else np.nan, k))
    return pd.DataFrame(filas, columns=["fecha", "activo", "lejos", "toca", "esperado", "neto", "x", "costo"])


def pruebas(ev: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """M1 se escribe en la escala de `juzgar` (×10.000) de modo que salga en puntos porcentuales."""
    dif = (ev.toca.astype(float) - ev.esperado) / 100
    return {M1: por_dia(pd.DataFrame({"fecha": ev.fecha, "neto": dif, "x": dif, "costo": 0.0})),
            M2: por_dia(ev.loc[np.isfinite(ev.x)])}


def informe(res: dict, pasa: dict[str, bool], ev: pd.DataFrame, solo_qqq: dict) -> str:
    def tabla(r: dict) -> list[str]:
        t = ["| prueba | tramo | días | diferencia con el azar | neto | p |", "|---|---|---:|---:|---:|---:|"]
        for h, v in r.items():
            for k, tramo in (("diseno", "2016–21"), ("juicio", "2022–24")):
                a = v[k]
                t.append(f"| {h} | {tramo} | {a['n']} | {a['x']:+.1f} {'puntos' if h == M1 else 'pb'} | "
                         f"{'' if h == M1 else format(a['neto'], '+.1f') + ' pb'} | {a['p']:.4f} |")
        return t
    dura = 0.05 / PRUEBAS_ACUMULADAS
    txt = ["# LAB-R3 · resultados: ¿el POC intacto es un imán?", "",
           ("Generado por `herramientas/labr3.py` con el protocolo de `investigacion/LAB_R3.md` (subido antes de la corrida). "
            "La comparación es con precios igual de lejos y al mismo lado que no eran el POC."), "", *tabla(res), "",
           "## Veredicto (Holm al 5 % sobre dos)", ""]
    for h, v in res.items():
        txt.append(f"- {h}: **{'PASA' if pasa[h] else 'no pasa'}**"
                   + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[h] else ""))
    txt += ["", "## Con qué frecuencia vuelve en 5 sesiones", "", "| tramo | distancia (rangos diarios) | casos | POC intacto | otro precio |",
            "|---|---|---:|---:|---:|"]
    for tramo, r in (("2016–21", DISENO), ("2022–24", JUICIO)):
        y = ev.loc[(ev.fecha >= r[0]) & (ev.fecha < r[1])]
        for nombre, z in (("todas", y), ("menos de 0,5", y[y.lejos < 0.5]), ("0,5 a 1", y[(y.lejos >= 0.5) & (y.lejos < 1)]),
                          ("más de 1", y[y.lejos >= 1])):
            if len(z):
                txt.append(f"| {tramo} | {nombre} | {len(z)} | {100 * z.toca.mean():.1f} % | {100 * z.esperado.mean():.1f} % |")
    txt += ["", "## Solo QQQ, el fondo del Nasdaq 100 (descriptivo, no decide)", "", *tabla(solo_qqq), "",
            "## Diferencia por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.1f}" for a, x in v["anios"].items()) for h, v in res.items()]
    txt += ["", "## Datos", "", f"- Velas de 1 minuto SIP de {', '.join(lab72.SIMBOLOS)}, sesión regular, 2016–2024", ""]
    return "\n".join(txt)


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng, partes = np.random.default_rng(SEMILLA), []
    for s in lab72.SIMBOLOS:
        partes.append(eventos(mn.panel(lab72.descargar(s, Path(carpeta)), s), rng))
        print(f"{s}: {len(partes[-1])} POC intactos", flush=True)
    ev = pd.concat(partes, ignore_index=True)
    res, pasa = juzgar({k: (x, True) for k, x in pruebas(ev).items()})
    qqq, _ = juzgar({k: (x, True) for k, x in pruebas(ev.loc[ev.activo == "QQQ"]).items()})
    txt = informe(res, pasa, ev, qqq)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "qqq": qqq}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
