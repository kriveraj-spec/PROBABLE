"""LAB-R11: la estrategia «SMC de 5 pasos» de Lewis Kelly (YouTube) en divisas (protocolo en investigacion/LAB_R11.md).

Rompe el máximo o mínimo de Asia, cambia de estructura a 1 minuto a favor de la tendencia de 15 y entra en el retroceso a un hueco
o bloque de 5 minutos. Euro, libra y yen contra el dólar, 2010–2022; 2023–2024, los años del autor, solo se describen.

Uso: uv run python -m herramientas.labr11 CARPETA_DATOS (SONDEO=1: solo revisar los datos)"""

from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labfd1 import resumir
from herramientas.labr1 import por_dia
from herramientas.labr10 import bajar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R11_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr11_resumen.json"
ANIOS = range(2010, 2025)
PARES = {"eurusd": 1.0e-4, "gbpusd": 1.5e-4, "usdjpy": 1.0e-2}  # costo de ida y vuelta, en precio
TRAMOS = ((date(2010, 1, 1), date(2016, 7, 1)), (date(2016, 7, 1), date(2023, 1, 1)))
AUTOR = (date(2023, 1, 1), date(2025, 1, 1))
K1, K2 = "K1 Londres (02:00–05:00)", "K2 Nueva York (07:00–10:00)"
VENTANAS = {K1: (120, 300), K2: (420, 600)}
DIA, ESPERA = 960, 60  # minutos de 00:00 a 16:00 de Nueva York; paciencia para el cambio de estructura y para el retroceso
PLACEBOS, SEMILLA = 20, 2026


def pivotes(h: np.ndarray, k: int) -> np.ndarray:
    """Velas cuyo máximo es el mayor de las k anteriores y las k siguientes. Solo se conocen k velas después."""
    if len(h) < 2 * k + 1:
        return np.array([], int)
    v = np.lib.stride_tricks.sliding_window_view(h, 2 * k + 1)
    return np.flatnonzero((h[k:-k] == v.max(1)) & (h[k:-k] > v[:, :k].max(1))) + k


def estructura(d: pd.DataFrame) -> pd.DataFrame:
    """Por vela de 15 minutos ya cerrada (índice: hora de cierre): tendencia y últimos máximo y mínimo confirmados."""
    v = d.resample("15min").agg({"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
    n = len(v)
    alto, bajo = np.full(n, np.nan), np.full(n, np.nan)
    for q, x, s in ((alto, v.h.to_numpy(), 1), (bajo, v.l.to_numpy(), -1)):
        i = pivotes(s * x, 2)
        q[i + 2] = x[i]
    alto, bajo = pd.Series(alto).ffill().to_numpy(), pd.Series(bajo).ffill().to_numpy()
    c = v.c.to_numpy()
    lado = pd.Series(np.where(c > alto, 1.0, np.where(c < bajo, -1.0, np.nan))).ffill().fillna(0).to_numpy()
    return pd.DataFrame({"lado": lado, "alto": alto, "bajo": bajo}, index=v.index + pd.Timedelta(minutes=15))


def orden(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, asia: float, a: int, b: int, tendencia, techo) -> tuple | None:
    """Compra: (minuto en que se llena, precio, stop, objetivo). `tendencia(t)` y `techo(t)` solo usan velas de 15 cerradas en t."""
    if o[a] <= asia:
        return None
    rompe = np.flatnonzero(lo[a:b] < asia)
    if not len(rompe):
        return None
    u = a + int(rompe[0])
    if tendencia(u) != 1:
        return None
    altos = pivotes(h[:b], 3)
    for t in range(u + 1, min(u + ESPERA, b)):
        m = u + int(lo[u:t + 1].argmin())
        previos = altos[(altos <= m) & (altos + 3 <= t)]
        if not len(previos) or c[t] <= h[previos[-1]]:
            continue
        zona = retroceso(o, h, lo, c, m, t)
        stop, meta = lo[m], techo(u)
        if zona is None or not stop < zona < min(c[t], meta):
            return None
        llena = np.flatnonzero(lo[t + 1:min(t + 1 + ESPERA, b)] <= zona)
        if not len(llena):
            return None
        j = t + 1 + int(llena[0])
        precio = min(zona, o[j])
        return (j, precio, stop, meta) if precio > stop else None
    return None


def retroceso(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, m: int, t: int) -> float | None:
    """Borde alto del último hueco alcista de 5 minutos del impulso; si no hay, el máximo de la última vela bajista antes de él."""
    n = (t + 1) // 5
    h5, l5 = h[:5 * n].reshape(n, 5).max(1), lo[:5 * n].reshape(n, 5).min(1)
    k0 = m // 5
    for k in range(n - 1, max(k0, 1), -1):
        if l5[k] > h5[k - 2]:
            return float(l5[k])
    for k in range(min(k0, n - 1), max(k0 - 6, -1), -1):
        if c[5 * k + 4] < o[5 * k]:
            return float(h5[k])
    return None


def sale(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, j: int, stop: float, meta: float, en_apertura: bool = False) -> float:
    """Stop desde el minuto de entrada; objetivo desde el siguiente, o desde el mismo si se entró en su apertura (el azar). Si una vela toca los dos, el stop. Si nada, el cierre de las 16:00."""
    pierde, gana = lo[j:] <= stop, h[j:] >= meta
    gana[0] &= en_apertura
    a = int(pierde.argmax()) if pierde.any() else len(pierde)
    b = int(gana.argmax()) if gana.any() else len(gana)
    if a == b == len(pierde):
        return float(c[-1])
    if b < a:
        return float(meta)
    return float(stop if a == 0 else min(stop, o[j + a]))


def dias(d: pd.DataFrame) -> tuple[list, list, list]:
    """Días con al menos 900 de los 960 minutos y una sesión de Asia con 200 de 240."""
    fechas, mats, asia = [], [], []
    for f, g in d.groupby(d.index.normalize()):
        g = g[g.index < f + pd.Timedelta(minutes=DIA)]
        z = d[f - pd.Timedelta(hours=4):f - pd.Timedelta(minutes=1)]
        if len(g) < 900 or len(z) < 200:
            continue
        g = g.reindex(pd.date_range(f, periods=DIA, freq="min"))
        cierre = g.c.ffill().bfill()
        mats.append(np.array([g[x].fillna(cierre).to_numpy() for x in "ohlc"]))
        fechas.append(f)
        asia.append((z.h.max(), z.l.min()))
    return fechas, mats, asia


def espejo(m: np.ndarray, s: int) -> np.ndarray:
    return m if s > 0 else -m[[0, 2, 1, 3]]


def operar(d: pd.DataFrame, par: str, rng: np.random.Generator) -> pd.DataFrame:
    fechas, mats, asia = dias(d)
    e = estructura(d)
    ini = pd.DatetimeIndex(fechas)
    filas = []
    bloques = [np.flatnonzero((ini >= pd.Timestamp(a)) & (ini < pd.Timestamp(b))) for a, b in (*TRAMOS, AUTOR)]
    for i, f in enumerate(fechas):
        otros = next((x for x in bloques if len(x) and x[0] <= i <= x[-1]), None)
        if otros is None:
            continue
        for regla, (a, b) in VENTANAS.items():
            hechas = []
            for s in (1, -1):
                v = espejo(mats[i], s)

                def fila(t, f=f):
                    return e.iloc[e.index.searchsorted(f + pd.Timedelta(minutes=t), side="right") - 1]
                r = orden(*v, asia[i][1] if s > 0 else -asia[i][0], a, b, lambda t, s=s: s * fila(t).lado,
                          lambda t, s=s: fila(t).alto if s > 0 else -fila(t).bajo)
                if r:
                    hechas.append((r[0], s, r))
            if not hechas:
                continue
            j, s, (_, entra, stop, meta) = min(hechas)
            riesgo, premio = (entra - stop) / abs(entra), (meta - entra) / abs(entra)
            g, azar = (sale(*espejo(mats[i], s), j, stop, meta) - entra) / abs(entra), []
            for q in rng.choice(otros, PLACEBOS):
                w = espejo(mats[q], s)
                x = w[0][j]
                azar.append((sale(*w, j, x - riesgo * abs(x), x + premio * abs(x), True) - x) / abs(x))
            k = PARES[par] / abs(entra)
            filas.append((f.date(), par, regla, s, riesgo, premio / riesgo, g - k, g - np.mean(azar) - k, k, g > 0, np.mean(np.array(azar) > 0), g / riesgo, (g - k) / riesgo))
    return pd.DataFrame(filas, columns=["fecha", "par", "regla", "lado", "riesgo", "premio", "neto", "x", "costo", "acierto", "esperado", "r", "r_neto"])


def juicio(ops: pd.DataFrame) -> dict:
    antes, suyas = ops[ops.fecha < AUTOR[0]], ops[ops.fecha >= AUTOR[0]]
    ev = por_dia(antes)

    def pinta(o: pd.DataFrame) -> dict:
        return {"operaciones": len(o), "acierto": 100 * o.acierto.mean(), "esperado": 100 * o.esperado.mean(), "premio": o.premio.median(), "riesgo": 1e4 * o.riesgo.median(),
                "costo": 1e4 * o.costo.mean(), "r": o.r.mean(), "r_neto": o.r_neto.mean()}
    return {**{n: resumir(ev[(ev.fecha >= a) & (ev.fecha < b)]) for n, (a, b) in zip(("mitad1", "mitad2"), TRAMOS, strict=True)}, "todo": resumir(ev), **pinta(antes),
            "autor": pinta(suyas), "anios": {str(a): 1e4 * g.x.mean() for a, g in ops.groupby([x.year for x in ops.fecha])}, "pares": {a: 1e4 * g.x.mean() for a, g in antes.groupby("par")}}


def veredicto(res: dict) -> dict[str, bool]:
    """Holm al 5 % sobre dos; la que no gana en las dos mitades, o no gana neto, entra con p = 1."""
    return holm({k: v["todo"]["p"] if min(v["mitad1"]["x"], v["mitad2"]["x"], v["todo"]["neto"]) > 0 else 1.0 for k, v in res.items()})


def informe(res: dict, pasa: dict[str, bool]) -> str:
    t = ["# LAB-R11 · resultados: la estrategia de 5 pasos de Lewis Kelly en divisas", "",
         ("Generado por `herramientas/labr11.py` con el protocolo de `investigacion/LAB_R11.md` (subido antes de la corrida). 2010–2022, en pb por día con "
          "operaciones. «Exceso» resta el costo y lo que da entrar a la misma hora y lado otro día, con el mismo stop y objetivo."), "",
         "| ventana | operaciones | acierta | al azar | exceso 1.ª mitad | exceso 2.ª mitad | exceso | neto | p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['operaciones']} | {v['acierto']:.1f} % | {v['esperado']:.1f} % | {v['mitad1']['x']:+.2f} | {v['mitad2']['x']:+.2f} | {v['todo']['x']:+.2f} | "
          f"{v['todo']['neto']:+.2f} | {v['todo']['p']:.4f} |" for k, v in res.items()]
    t += ["", "## Veredicto (Holm al 5 % sobre dos)", "", *[f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**" for k in res]]
    t += ["", "## Contra lo que dice el autor (solo describe)", "", "Él dice: 33 % de acierto, 6,23 veces lo arriesgado, 230 operaciones, 2023–2025.", "",
          "| ventana | años | operaciones | acierta | al azar | premio típico (veces el riesgo) | stop (pb) | costo (pb) | resultado sin costos (R) | con costos (R) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {n} | {w['operaciones']} | {w['acierto']:.1f} % | {w['esperado']:.1f} % | {w['premio']:.2f} | {w['riesgo']:.1f} | {w['costo']:.2f} | {w['r']:+.3f} | {w['r_neto']:+.3f} |"
          for k, v in res.items() for n, w in (("2010–2022", v), ("2023–2024", v["autor"]))]
    t += ["", "## Exceso por año y por par (pb; solo describe)", "", *[f"- {k}: " + " · ".join(f"{a}: {x:+.1f}" for a, x in (v["anios"] | v["pares"]).items()) for k, v in res.items()]]
    return "\n".join([*t, ""])


def cargar(par: str, carpeta: Path) -> pd.DataFrame:
    return pd.concat([bajar(par, a, carpeta) for a in ANIOS]).sort_index()


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(carpeta) / "labr11"
    datos.mkdir(parents=True, exist_ok=True)
    velas = {p: cargar(p, datos) for p in PARES}
    for p, d in velas.items():
        f, _, _ = dias(d)
        print("datos", p, "días útiles por año", pd.Series(pd.DatetimeIndex(f).year).value_counts().sort_index().to_dict(), flush=True)
    if os.environ.get("SONDEO"):
        return
    rng = np.random.default_rng(SEMILLA)
    ops = pd.concat([operar(d, p, rng) for p, d in velas.items()], ignore_index=True)
    res = {k: juicio(ops[ops.regla == k]) for k in VENTANAS}
    pasa = veredicto(res)
    txt = informe(res, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
