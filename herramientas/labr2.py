"""LAB-R2: las tres ideas de redes que quedaron en cola (protocolo en investigacion/LAB_R2.md).

S1 «bala de plata» de ICT en velas de 1 minuto, S2 Smash Day de Larry Williams y S3 lunes de caída en acciones con
tendencia. Diseño 2016–21, juicio 2022–24 con Holm sobre tres. 2025+ sellado.
Uso: uv run python -m herramientas.labr2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab65, lab72
from herramientas.lab76 import DISENO, JUICIO
from herramientas.labfd1 import PRESTAMO, juzgar
from herramientas.labr1 import FONDOS, paneles, por_dia
from probable import minutos as mn

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr2_resumen.json"
OTROS_FONDOS = ["TLT", "IEF", "HYG", "LQD", "GLD", "SLV", "USO", "UNG", "CPER"]
DESDE, HASTA, FIN = 30, 90, 150  # minutos desde las 9:30: ventana 10:00–11:00 y salida a las 12:00
PLACEBOS, SEMILLA = 20, 2026
LADO_SMASH, MAX_ACCIONES, MAX_SESIONES = 8, 10, 10
PRUEBAS_ACUMULADAS = 37


# ---------------- S1: bala de plata ----------------

def recorrer(h: np.ndarray, lo: np.ndarray, c: np.ndarray, j: int, entra: float, stop: float, meta: float, s: int) -> float:
    """Precio de salida: stop u objetivo, lo que llegue primero desde el minuto j; si una vela toca los dos, el stop. En
    la vela de entrada solo cuenta el stop (no se sabe si el objetivo se tocó antes). Si no, el cierre de las 11:59."""
    for k in range(j, FIN):
        if (lo[k] <= stop) if s > 0 else (h[k] >= stop):
            return stop
        if k > j and ((h[k] >= meta) if s > 0 else (lo[k] <= meta)):
            return meta
    return float(c[FIN - 1])


def bala(h: np.ndarray, lo: np.ndarray, c: np.ndarray, max_ayer: float, min_ayer: float) -> tuple[int, int, float, float, float] | None:
    """Primera operación del día: (lado, minuto de entrada, precio, stop, objetivo) o None. Solo usa velas ya cerradas.
    Compra: barre el mínimo de ayer o el de 9:30–10:00, cierra sobre el máximo de las 5 velas previas al barrido dejando
    un hueco (mínimo de la vela sobre el máximo de dos velas antes) y vuelve a tocar el borde del hueco antes de las 11."""
    alto, bajo = h[:DESDE].max(), lo[:DESDE].min()
    mejor = None
    for s in (1, -1):
        # En espejo, vender es comprar con los precios cambiados de signo.
        H, L, C = (h, lo, c) if s > 0 else (-lo, -h, -c)
        piso, techo = ((bajo, min_ayer), (alto, max_ayer)) if s > 0 else ((-alto, -max_ayer), (-bajo, -min_ayer))
        barre = None
        for i in range(DESDE, HASTA):
            if any(L[i] < x <= L[i - 1] for x in piso):
                barre = i
                break
        if barre is None:
            continue
        giro = H[barre - 5:barre + 1].max()
        hueco = next((k for k in range(barre + 2, HASTA) if L[k] > H[k - 2] and C[k] > giro), None)
        if hueco is None:
            continue
        entra, stop = L[hueco], L[barre:hueco + 1].min()
        metas = [x for x in techo if x > entra]
        toca = next((j for j in range(hueco + 1, HASTA) if L[j] <= entra), None)
        if toca is None or not metas or stop >= entra:
            continue
        if mejor is None or toca < mejor[1]:
            mejor = (s, toca, s * entra, s * stop, s * min(metas))
    return mejor


def s1_bala(p: mn.Panel, rng: np.random.Generator) -> pd.DataFrame:
    """Una operación por día y activo. El azar de comparación entra a la misma hora y lado en otros días del mismo
    periodo, con el mismo stop y objetivo en porcentaje."""
    f, cst, filas = p.fechas, mn.costo(p, p.simbolo), []
    for t0, t1 in (DISENO, JUICIO):
        dias = [d for d in range(1, len(f)) if t0 <= f[d] < t1]
        for d in dias:
            op = bala(p.h[d], p.lo[d], p.c[d], p.h[d - 1].max(), p.lo[d - 1].min())
            if op is None:
                continue
            s, j, entra, stop, meta = op
            g = s * (recorrer(p.h[d], p.lo[d], p.c[d], j, entra, stop, meta, s) / entra - 1)
            azar = []
            for q in rng.choice(dias, PLACEBOS):
                e = p.c[q, j - 1]
                azar.append(s * (recorrer(p.h[q], p.lo[q], p.c[q], j, e, e * stop / entra, e * meta / entra, s) / e - 1))
            k = float(cst[d, j])
            filas.append((f[d], p.simbolo, g - k, g - np.mean(azar) - k, k, g > 0, np.mean(np.array(azar) > 0)))
    return pd.DataFrame(filas, columns=["fecha", "activo", "neto", "x", "costo", "acierto", "esperado"])


# ---------------- S2 y S3: posiciones de varios días ----------------

def s2_smash(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Posición al cierre de cada día y precio al que cambió (vacío si no cambió). Cierra bajo los mínimos de los 8 días
    previos y al día siguiente supera el máximo de ese día → compra en ese máximo (o en la apertura si abre más arriba);
    al revés vende. Sale solo con la señal contraria."""
    n = len(c)
    pos, precio = np.zeros(n), np.full(n, np.nan)
    for t in range(LADO_SMASH + 1, n):
        pos[t] = pos[t - 1]
        previos = slice(t - 1 - LADO_SMASH, t - 1)
        if not np.isfinite([o[t], h[t], lo[t], h[t - 1], lo[t - 1], c[t - 1]]).all() or not np.isfinite(lo[previos]).all():
            continue
        if c[t - 1] < lo[previos].min() and h[t] > h[t - 1] and pos[t - 1] <= 0:
            pos[t], precio[t] = 1, max(o[t], h[t - 1])
        elif c[t - 1] > h[previos].max() and lo[t] < lo[t - 1] and pos[t - 1] >= 0:
            pos[t], precio[t] = -1, min(o[t], lo[t - 1])
    return pos, precio


def s3_lunes(o: pd.DataFrame, c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(tiene en la noche previa, tiene durante el día) por sesión y acción. El lunes que cierra más de 1 % bajo su
    apertura y sobre la media de 200 días compra en la apertura siguiente; sale en la apertura que sigue a un cierre
    mayor que el de dos días antes, o a los 10 días. Máximo 10 acciones; primero las que más cayeron en 5 días."""
    lunes = np.array([d.weekday() == 0 for d in c.index])
    sig = ((c < 0.99 * o) & (c > c.rolling(200).mean().shift(1))).to_numpy() & lunes[:, None]
    roc, sale = (c / c.shift(5) - 1).to_numpy(), (c > c.shift(2)).to_numpy()
    n, m = c.shape
    noche, dia = np.zeros((n, m)), np.zeros((n, m))
    edad = np.zeros(m, int)  # cierres vividos con la posición; 0 = sin posición
    for t in range(1, n):
        noche[t] = edad > 0
        fuera = (edad > 0) & (sale[t - 1] | (edad >= MAX_SESIONES))
        edad[fuera] = 0
        libres = MAX_ACCIONES - int((edad > 0).sum())
        cand = [a for a in np.flatnonzero(sig[t - 1] & (edad == 0) & ~fuera) if np.isfinite(roc[t - 1, a]) and np.isfinite(o.iat[t, a])]
        for a in sorted(cand, key=lambda a: roc[t - 1, a])[:libres]:
            edad[a] = -1  # entra en esta apertura
        dia[t] = edad != 0
        edad = np.where(edad < 0, 1, np.where(edad > 0, edad + 1, 0))
    return pd.DataFrame(noche, c.index, c.columns), pd.DataFrame(dia, c.index, c.columns)


def diario(noche: pd.DataFrame, r_noche: pd.DataFrame, dia: pd.DataFrame, r_dia: pd.DataFrame, cambios: pd.DataFrame,
           base_noche: pd.DataFrame, base_dia: pd.DataFrame) -> pd.DataFrame:
    """Resultado de cada sesión, promedio de los activos con posición. `cambios`: unidades compradas o vendidas ese día
    (cada una paga medio viaje de ida y vuelta). El exceso resta lo que gana tener ese activo un día cualquiera."""
    f = np.array(noche.index)
    out = []
    medio = np.array([lab39.costo(a) / 2 for a in noche.columns])
    for t0, t1 in (DISENO, JUICIO):
        t = (f >= t0) & (f < t1)
        n_, d_ = noche.loc[t], dia.loc[t]
        activa = (n_ != 0) | (d_ != 0)
        bruto = (n_ * r_noche.loc[t]).fillna(0) + (d_ * r_dia.loc[t]).fillna(0)
        media = n_ * base_noche.loc[t].mean() + d_ * base_dia.loc[t].mean()
        costo = cambios.loc[t].mul(medio, axis=1) + PRESTAMO / 252 * (n_ < 0)
        cuantos = activa.sum(axis=1)
        x = pd.DataFrame({"neto": (bruto - costo).where(activa).sum(axis=1), "x": (bruto - media - costo).where(activa).sum(axis=1),
                          "costo": costo.where(activa).sum(axis=1)}).loc[cuantos > 0]
        out.append(x.div(cuantos[cuantos > 0], axis=0))
    r = pd.concat(out)
    return r.rename_axis("fecha").reset_index()


def medir_smash(p: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, int]:
    o, c = p["open"], p["close"]
    pos, precio = pd.DataFrame(0.0, c.index, c.columns), pd.DataFrame(np.nan, c.index, c.columns)
    for a in c:
        pos[a], precio[a] = s2_smash(*(p[k][a].to_numpy(float) for k in ("open", "high", "low", "close")))
    antes, cambia = pos.shift(1, fill_value=0.0), precio.notna()
    corte = precio.where(cambia, o)  # con cambio, la posición vieja vive hasta ese precio y la nueva desde ahí
    ev = diario(antes, corte / c.shift(1) - 1, pos, c / corte - 1, (pos - antes).abs(), o / c.shift(1) - 1, c / o - 1)
    return ev, int(cambia.sum().sum())


def medir_lunes(p: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, int]:
    acciones = [a for a in p["close"] if a not in {*FONDOS, *OTROS_FONDOS}]
    o, c = p["open"][acciones], p["close"][acciones]
    noche, dia = s3_lunes(o, c)
    rn, rd = o / c.shift(1) - 1, c / o - 1
    return diario(noche, rn, dia, rd, (dia - noche).abs(), rn, rd), int(((dia - noche) > 0).sum().sum())


# ---------------- informe ----------------

def informe(res: dict, pasa: dict[str, bool], ops: dict[str, int], s1: pd.DataFrame, notas: list[str]) -> str:
    txt = ["# LAB-R2 · resultados", "",
           ("Generado por `herramientas/labr2.py` con el protocolo de `investigacion/LAB_R2.md` (subido antes de la corrida). "
            "En pb por día con operación o posición (promedio de los activos de ese día). «Exceso» resta lo que da el azar "
            "comparable, y el costo; «neto» solo el costo."), "",
           "| idea | tramo | días | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for h, v in res.items():
        for k, tramo in (("diseno", "2016–21"), ("juicio", "2022–24")):
            a = v[k]
            txt.append(f"| {h} | {tramo} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['doble']:+.1f} | "
                       f"{a['sin_mejor']:+.1f} | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    txt += ["", "## Veredicto (Holm al 5 % sobre tres)", ""]
    for h, v in res.items():
        extra = f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[h] else ""
        txt.append(f"- {h}: **{'PASA' if pasa[h] else 'no pasa'}**{extra} · {ops[h]} entradas en total")
    txt += ["", "## Acierto de la bala de plata (antes de costos)", ""]
    for tramo, r in (("2016–21", DISENO), ("2022–24", JUICIO)):
        y = s1.loc[(s1.fecha >= r[0]) & (s1.fecha < r[1])]
        txt.append(f"- {tramo}: {len(y)} operaciones; termina ganando {100 * y.acierto.mean():.1f} %; el azar con el mismo stop y "
                   f"objetivo, {100 * y.esperado.mean():.1f} %; promedio por operación {1e4 * y.neto.mean():+.1f} pb netos")
    txt += ["", "## Exceso medio por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.1f}" for a, x in v["anios"].items()) for h, v in res.items()]
    return "\n".join([*txt, "", "## Datos", "", *[f"- {n}" for n in notas]]) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = paneles(lab65.barras(Path(carpeta)))
    rng = np.random.default_rng(SEMILLA)
    partes = []
    for s in lab72.SIMBOLOS:
        partes.append(s1_bala(mn.panel(lab72.descargar(s, Path(carpeta)), s), rng))
        print(f"{s}: {len(partes[-1])} operaciones", flush=True)
    s1 = pd.concat(partes, ignore_index=True)
    smash, n2 = medir_smash(p)
    lunes, n3 = medir_lunes(p)
    nombres = ("S1 bala de plata (ICT)", "S2 Smash Day de Larry Williams", "S3 lunes de caída en acciones con tendencia")
    res, pasa = juzgar(dict(zip(nombres, ((por_dia(s1), True), (smash, True), (lunes, True)), strict=True)))
    notas = [f"S1: velas de 1 minuto SIP de {', '.join(lab72.SIMBOLOS)}", f"S2: {p['close'].shape[1]} activos, barras diarias SIP",
             ("S3: las acciones del universo de 79, que son empresas que siguen existiendo hoy; por eso el juicio es contra "
             "tener la misma acción un día cualquiera")]
    txt = informe(res, pasa, dict(zip(nombres, (len(s1), n2, n3), strict=True)), s1, notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
