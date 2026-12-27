"""Práctica a ciegas de operaciones completas (LAB-GB1): entrar o esperar, lado, stop, objetivo y salida.

Usa el motor de `probable.gimnasio` (vidas remuestreadas, aprender solo cuando el resultado ya se conoce) con una columna
por lado y plan. Cada fila es un activo en un cierre; nada de lo que lee viene de después de ese cierre.
Protocolo: investigacion/LAB_GB1.md. Es simulación.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

from probable import dias, intradia
from probable import estrategias_diarias as ed
from probable import experimentador as ex
from probable import gimnasio as gm
from probable import indicadores_tv as tv


@dataclass(frozen=True)
class Plan:
    nombre: str
    stop: float  # en ATR
    objetivo: float | None  # en veces lo arriesgado
    plazo: int  # sesiones
    movil: bool = False


PLANES = (Plan("fecha", 2.0, None, 2), Plan("corto", 1.0, 1.5, 5), Plan("medio", 2.0, 2.0, 10),
          Plan("tendencia", 2.5, None, 20, True))
COLUMNAS = [(lado, p) for p in PLANES for lado in (1, -1)]
NOMBRES = [f"{'compra' if s > 0 else 'venta'} · {p.nombre}" for s, p in COLUMNAS]
MARGEN = 0.05  # R exigido por cada unidad de `gimnasio.UMBRALES` (0, 1 o 3)
ACTIVOS_VIDA = 20
TOPE_R = 5.0
MINIMO = 200  # sesiones antes de la primera decisión (media de 200)
DEFECTO = ("todo", 0.99995, 2000.0, 0.0)

BONOS = {"TLT", "IEF", "LQD"}
SIN_LADO = {"HYG", "GLD", "SLV", "USO", "UNG", "CPER"}  # ni acciones ni bonos del Tesoro: las fechas no les ponen lado
CLASICOS = list(ed.ESTRATEGIAS)
TV = [f"tv_{n}" for n in tv.INDICADORES]
PLAZOS = ["mes", "semana", "día"]
FECHAS = ["empleo", "fed", "subasta", "fin_mes"]
FUERZA = [f"f_{n}" for n in dias.RASGOS]  # con prefijo: «hueco» también es una estrategia
FAMILIAS = ["voz_grafico", "voz_clasicos", "voz_tv", "inclina"]
CONJUNTOS = {
    "todo": [*CLASICOS, *TV, *PLAZOS, *FUERZA, *FECHAS, *FAMILIAS],
    "gráficos clásicos": [*CLASICOS, *PLAZOS],
    "TradingView": TV,
    "fuerza y volumen": FUERZA,
    "fechas": FECHAS,
    "voces de trader": [*FAMILIAS, *FECHAS],
}
RASGOS = CONJUNTOS["todo"]


# ---------------------------------------------------------------- resultado de cada operación posible
def operar(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, atr: np.ndarray, lado: int, p: Plan,
           costo: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Para cada cierre t, la operación que entra en la apertura t+1: (R neto, sesiones que dura, riesgo en fracción)."""
    n = len(c)
    entra = np.r_[o[1:], np.nan]
    d = p.stop * atr
    stop = entra - lado * d
    meta = entra + lado * p.objetivo * d if p.objetivo else np.full(n, np.nan)
    sale, dura = np.full(n, np.nan), np.zeros(n, int)
    viva = np.isfinite(entra) & np.isfinite(d) & (d > 0) & (np.arange(n) + p.plazo < n)

    def mover(x: np.ndarray, j: int) -> np.ndarray:
        return np.r_[x[j:], np.full(min(j, n), np.nan)]
    for j in range(1, p.plazo + 1):
        oj, cj = mover(o, j), mover(c, j)
        contra, favor = (mover(lo, j), mover(h, j)) if lado > 0 else (mover(h, j), mover(lo, j))
        salto = viva & (lado * (oj - stop) <= 0)
        toca = viva & ~salto & (lado * (contra - stop) <= 0)
        llega = viva & ~salto & ~toca & (lado * (favor - meta) >= 0)
        fin = viva & ~salto & ~toca & ~llega & (j == p.plazo)
        for m, precio in ((salto, oj), (toca, stop), (llega, meta), (fin, cj)):
            sale[m], dura[m] = precio[m], j
        viva &= ~(salto | toca | llega | fin)
        if p.movil:
            stop = np.where(viva, lado * np.maximum(lado * stop, lado * (cj - lado * d)), stop)
    riesgo = d / entra
    return (lado * (sale / entra - 1) - costo) / riesgo, dura, riesgo


# ---------------------------------------------------------------- lo que se sabe al cierre
def _signo(x: pd.Series) -> pd.Series:
    return np.sign(x).fillna(0.0)


def tendencias(c: pd.Series) -> pd.DataFrame:
    """Cierre contra su media de 10 velas de mes, semana y día; la vela en curso termina hoy, no después."""
    f = pd.DatetimeIndex(c.index)
    out = {"día": _signo(c - c.rolling(10, min_periods=10).mean())}
    for nombre, clave in (("semana", f.to_period("W")), ("mes", f.to_period("M"))):
        cerradas = c.groupby(clave).last()
        previas = cerradas.shift(1).rolling(9, min_periods=9).sum()  # las 9 ya cerradas; la décima es hoy
        out[nombre] = _signo(c - (pd.Series(previas.reindex(clave).to_numpy(), index=c.index) + c) / 10)
    return pd.DataFrame(out)


def fechas(cierres: pd.DataFrame, cal: dict[str, list[date]] | None = None) -> pd.DataFrame:
    """Lado de cada señal con fecha, por sesión y clase («acc», «bono»), al cierre anterior a la entrada."""
    ses = [t.date() for t in pd.DatetimeIndex(cierres.index)]
    pos = {d: i for i, d in enumerate(ses)}
    # Las fechas se publican con meses de anticipación. Fin de mes: los días de bolsa del calendario son conocidos.
    cal = ex.calendarios(ses) if cal is None else cal
    n = len(ses)
    spy, tlt = cierres["SPY"], cierres["TLT"]
    alza = (spy > spy.rolling(50, min_periods=50).mean()).to_numpy()
    mes = np.array([d.year * 100 + d.month for d in ses])
    previo = np.searchsorted(mes, mes, side="left") - 1
    s, b = spy.to_numpy(), tlt.to_numpy()
    out = {f"{k}_{x}": np.zeros(n) for k in FECHAS for x in ("acc", "bono")}
    for k, evento, antes in (("empleo", "empleo", 2), ("fed", "fomc", 2), ("subasta", "subasta_larga", 5), ("fin_mes", "fin_mes", 5)):
        for d in cal.get(evento, []):
            t = pos.get(d, -1) - antes
            if t < 0:
                continue
            if k == "empleo" and alza[t]:
                out["empleo_acc"][t], out["empleo_bono"][t] = 1, -1
            elif k == "fed":
                out["fed_acc"][t] = 1
            elif k == "subasta":
                out["subasta_bono"][t] = -1
            elif k == "fin_mes" and t < n - 5 and previo[t] >= 0:  # el último mes puede estar cortado
                gana = np.sign(s[t] / s[previo[t]] - b[t] / b[previo[t]])
                out["fin_mes_acc"][t], out["fin_mes_bono"][t] = -gana, gana
    return pd.DataFrame(out, index=cierres.index)


def lecturas(a: str, x: pd.DataFrame, f: pd.DataFrame) -> pd.DataFrame:
    """Votos de un activo por sesión. `x`: velas diarias con índice de fecha; `f`: lo que devuelve `fechas`."""
    v = ed.senales(x)[CLASICOS].astype(float)
    for n in tv.INDICADORES:
        v[f"tv_{n}"] = tv.calcular(n, x).aviso.replace(0, np.nan).ffill().fillna(0.0).astype(float)
    v = v.join(tendencias(x.close))
    clase = "bono" if a in BONOS else "acc"
    for k in FECHAS:
        v[k] = 0.0 if a in SIN_LADO else f[f"{k}_{clase}"].reindex(x.index).fillna(0.0)
    v["voz_grafico"] = _signo(v[PLAZOS].sum(axis=1))
    v["voz_clasicos"] = _signo(v[CLASICOS].sum(axis=1))
    v["voz_tv"] = _signo(v[TV].sum(axis=1))
    voces = v[["voz_grafico", "voz_clasicos", "voz_tv"]]
    v["inclina"] = _signo(voces.sum(axis=1)).where((voces != 0).sum(axis=1) >= 2, 0.0)
    return v


@dataclass
class Datos:
    d: gm.Datos
    dura: np.ndarray  # filas × columnas
    riesgo: np.ndarray


def preparar(barras: pd.DataFrame, cal: dict[str, list[date]] | None = None) -> Datos:
    """Barras diarias (symbol, timestamp, open, high, low, close, volume) → la forma del gimnasio."""
    b = barras.assign(fecha=pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert(intradia.ZONA).dt.normalize().dt.tz_localize(None))
    cierres = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    f = fechas(cierres, cal)
    t = dias.tabla(barras).set_index(["activo", "fecha"])[dias.RASGOS].add_prefix("f_") / 2.0
    partes, R, dura, riesgo = [], [], [], []
    for a, x in b.groupby("symbol"):
        x = x.drop_duplicates("fecha").set_index("fecha").sort_index()
        if a not in t.index.get_level_values(0) or len(x) <= MINIMO:
            continue
        v = lecturas(a, x, f).join(t.loc[a], how="left").fillna(0.0)
        atr = ed._atr(x.high, x.low, x.close, 14).to_numpy()
        ops = [operar(*(x[k].to_numpy(float) for k in ("open", "high", "low", "close")), atr, s, p, intradia.costo_ida_vuelta(a))
               for s, p in COLUMNAS]
        partes.append(v[RASGOS].iloc[MINIMO:].assign(activo=a).reset_index())
        for lista, i in ((R, 0), (dura, 1), (riesgo, 2)):
            lista.append(np.column_stack([op[i] for op in ops])[MINIMO:])
    x = pd.concat(partes, ignore_index=True)
    R, dura, riesgo = np.vstack(R), np.vstack(dura), np.vstack(riesgo)
    orden = np.lexsort((x.activo.to_numpy(), x.fecha.to_numpy()))
    x, R, dura, riesgo = x.iloc[orden].reset_index(drop=True), R[orden], dura[orden], riesgo[orden]
    dias_, sesion = np.unique(x.fecha.to_numpy(), return_inverse=True)
    activos, activo = np.unique(x.activo.to_numpy(), return_inverse=True)
    cortes = np.searchsorted(sesion, np.arange(len(dias_) + 1))
    d = gm.Datos(x[RASGOS].to_numpy(np.float32), np.clip(R, -TOPE_R, TOPE_R), R, np.ones_like(R), np.zeros(len(x)), sesion, activo,
                 dias_, list(activos), list(RASGOS), [np.arange(cortes[i], cortes[i + 1]) for i in range(len(dias_))],
                 NOMBRES, np.array([p.plazo for _, p in COLUMNAS]), CONJUNTOS)
    return Datos(d, dura, riesgo)


# ---------------------------------------------------------------- decidir y poner nota
def pasos(d: gm.Datos, sesiones: np.ndarray, activos: np.ndarray | None = None) -> np.ndarray:
    n = [len(d.filas[s]) if activos is None else int(activos[d.activo[d.filas[s]]].sum()) for s in sesiones]
    return np.repeat(np.arange(len(sesiones)), n)


def seguir(p: Datos, filas: np.ndarray, paso: np.ndarray, quiere: np.ndarray, espera: np.ndarray) -> pd.DataFrame:
    """Recorre en orden: con una operación abierta mantiene; libre, entra si `quiere` ≥ 0 (columna) y se puede."""
    R = p.d.R[filas, np.maximum(quiere, 0)]
    ok = np.flatnonzero((quiere >= 0) & np.isfinite(R))
    hasta = np.full(len(p.d.activos), -1)
    act, dura = p.d.activo[filas], p.dura[filas, np.maximum(quiere, 0)]
    toma = []
    for i in ok:
        if paso[i] >= hasta[act[i]]:
            hasta[act[i]] = paso[i] + dura[i]
            toma.append(i)
    i = np.array(toma, int)
    return pd.DataFrame({"fila": filas[i], "paso": paso[i], "sesion": p.d.sesion[filas[i]], "activo": act[i], "col": quiere[i],
                         "dura": dura[i], "R": R[i], "espera": espera[i], "riesgo": p.riesgo[filas[i], quiere[i]]})


def elegir(pred: np.ndarray, umbral: float) -> tuple[np.ndarray, np.ndarray]:
    k = pred.argmax(1)
    v = pred[np.arange(len(pred)), k]
    return np.where(v > umbral * MARGEN, k, -1), v


def comparar(p: Datos, ops: pd.DataFrame, filas: np.ndarray) -> np.ndarray:
    """Lo que da en promedio el mismo activo, lado y plan entrando cualquier día de `filas`."""
    base = np.full((len(p.d.activos), len(COLUMNAS)), np.nan)
    act = p.d.activo[filas]
    for a in np.unique(act):
        with np.errstate(all="ignore"):
            r = p.d.R[filas[act == a]]
            n = np.isfinite(r).sum(0)
            base[a] = np.where(n > 0, np.nansum(r, axis=0) / np.maximum(n, 1), np.nan)
    return base[ops.activo.to_numpy(int), ops.col.to_numpy(int)]


def vida(p: Datos, c: tuple, rng: np.random.Generator) -> dict:
    """Una vida a ciegas en un mundo de 2016–2021. Nota: el menor de R neto y R sobre un día cualquiera, por oportunidad."""
    pool = np.flatnonzero(p.d.fechas < np.datetime64(gm.CORTE - pd.Timedelta(days=35)))  # ninguna operación llega a 2022
    ini = rng.integers(0, max(len(pool) - gm.BLOQUE, 1), size=gm.BLOQUES)
    sesiones = np.concatenate([pool[i:i + gm.BLOQUE] for i in ini])
    activos = np.zeros(len(p.d.activos), bool)
    activos[rng.choice(len(activos), size=min(ACTIVOS_VIDA, len(activos)), replace=False)] = True
    filas, pred = gm.vivir(p.d, sesiones, gm.columnas(p.d, c[0]), c[1], c[2], activos)
    paso = pasos(p.d, sesiones, activos)
    cuenta = paso >= gm.CALENTAR
    filas, pred, paso = filas[cuenta], pred[cuenta], paso[cuenta]
    ops = seguir(p, filas, paso, *elegir(pred, c[3]))
    n = max(len(filas), 1)
    neto = float(ops.R.sum()) / n
    extra = float((ops.R - comparar(p, ops, filas)).sum()) / n
    return {"nota": min(neto, extra), "neto": neto, "extra": extra, "ops": len(ops), "oportunidades": n,
            "ganadas": int((ops.R > 0).sum())}


def examen(p: Datos, c: tuple, desde: pd.Timestamp = gm.CORTE) -> pd.DataFrame:
    """Una sola pasada en orden de reloj; devuelve las operaciones decididas desde `desde`."""
    filas, pred = gm.vivir(p.d, np.arange(len(p.d.fechas)), gm.columnas(p.d, c[0]), c[1], c[2])
    return examinar(p, filas, *elegir(pred, c[3]), desde)


def examinar(p: Datos, filas: np.ndarray, quiere: np.ndarray, espera: np.ndarray, desde: pd.Timestamp = gm.CORTE) -> pd.DataFrame:
    m = p.d.fechas[p.d.sesion[filas]] >= np.datetime64(desde)
    filas, quiere, espera = filas[m], quiere[m], espera[m]
    ops = seguir(p, filas, p.d.sesion[filas], quiere, espera)
    ops["extra"] = ops.R - comparar(p, ops, filas)
    ops["fecha"] = p.d.fechas[ops.sesion.to_numpy(int)]
    return ops


def cuenta(ops: pd.DataFrame, n_sesiones: int, capital: float = 10000.0, riesgo: float = 0.005, tope: float = 0.10, puestos: int = 10) -> dict:
    """Cuenta ficticia: abre primero lo que más espera. El saldo se mueve solo al cerrar cada operación."""
    saldo = pico = capital
    peor, tomadas = 0.0, 0
    abiertas: list[tuple[int, float]] = []
    por_dia = {s: g.sort_values("espera", ascending=False) for s, g in ops.groupby("sesion")}
    if not len(ops):
        return {"final": capital, "caida": 0.0, "tomadas": 0}
    ini = int(ops.sesion.min())
    for s in range(ini, ini + n_sesiones + max(pl.plazo for pl in PLANES) + 1):
        saldo += sum(g for f, g in abiertas if f <= s)
        abiertas = [z for z in abiertas if z[0] > s]
        pico = max(pico, saldo)
        peor = min(peor, saldo / pico - 1)
        for o in por_dia[s].itertuples() if s in por_dia else ():
            if len(abiertas) >= puestos:
                break
            abiertas.append((s + int(o.dura), saldo * min(riesgo, tope * o.riesgo) * o.R))
            tomadas += 1
    return {"final": saldo, "caida": peor, "tomadas": tomadas}
