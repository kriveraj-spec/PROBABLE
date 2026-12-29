"""Muchas cuentas simuladas a la vez (LAB-CM1, protocolo en investigacion/LAB_CM1.md). Funciones puras.

Cada cuenta es un libro virtual de US$ 1.000 con un estilo. En cada vela de 5 minutos mira todos los gráficos y puede
entrar, salir, darse la vuelta o quedarse. Escribe su razón ANTES de saber qué pasa y, al cerrar la operación, se
contrasta: ¿acertó por su razón, porque se movió todo el mercado, o acertó y el costo se lo comió?

La memoria guarda cómo le fue a cada razón en cada situación del mercado. La cuenta `cerebro` decide con ella. Cuentas
hijas nacen durante el día a partir de las mejores y se retiran con reglas escritas de antemano.

No manda órdenes a ningún lado: todo es simulación en estos libros."""

from __future__ import annotations

import math
import random
import zlib
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from probable import temporalidades
from probable.intradia import ZONA, costo_ida_vuelta

ACTIVOS = ("SPY", "QQQ", "IWM", "DIA", "XLK", "SMH", "NVDA", "AAPL", "MSFT", "AMD", "TSLA", "GLD", "TLT", "FCX")
INDICES = ("SPY", "QQQ", "IWM", "DIA", "XLK", "SMH")
VELA = pd.Timedelta(minutes=5)
PREVIAS = 10  # sesiones que definen lo normal (volatilidad, volumen, relación con SPY)
CAPITAL = 1000.0
# LAB-CM3: además siguen la operación mientras está abierta. Pierden la mayoría a favor → reducen a la mitad (una vez);
# la mayoría se pone en contra → salen, o se dan la vuelta si la revisión aprueba el otro lado.
PUESTOS = 3  # posiciones a la vez; cada una usa un tercio de la cuenta
DESDE = 2  # primera vela en la que se puede entrar (cierra 9:45)
SIN_ENTRAR, CERRAR = 6, 2  # velas que faltan para el cierre: ya no se entra / se sale de todo
PAUSA = 6  # velas sin repetir la misma apuesta después de que el gráfico la desmintió
HORA = math.sqrt(12)  # de volatilidad de 5 min a la de una hora

# Fundadoras: parámetros fijados antes de ver un solo resultado (redondos, sin búsqueda).
FUNDADORAS = {
    "tendencia": {"estilo": "tendencia", "z": 0.5, "stop": 1.0},
    "rebote": {"estilo": "rebote", "z": 2.0, "stop": 1.0},
    "ruptura": {"estilo": "ruptura", "rvol": 1.5, "stop": 1.0},
    "giro": {"estilo": "giro", "giro": 1.0},
    "fuerza": {"estilo": "fuerza", "cada": 6, "stop": 1.5},
    "noticias": {"estilo": "noticias", "z": 1.0, "stop": 1.0},
    "cerebro": {"estilo": "cerebro"},
    "azar-1": {"estilo": "azar", "p": 0.12},
    "azar-2": {"estilo": "azar", "p": 0.12},
    "azar-3": {"estilo": "azar", "p": 0.12},
    "mantener-spy": {"estilo": "mantener"},
}
ESTILOS = ("tendencia", "rebote", "ruptura", "giro", "fuerza", "noticias")  # los que aprenden y tienen hijas
# LAB-CM2: las mismas cuentas, pero solo entran si la revisión de las 7 temporalidades lo aprueba. Todas la hacen y la
# escriben antes de entrar; estas además la obedecen. Así se ve si sirve.
FUNDADORAS |= {f"{n}-7t": {**FUNDADORAS[n], "filtro": True} for n in (*ESTILOS, "cerebro")}
FUNDADORAS |= {f"{n}-7s": {**FUNDADORAS[n], "filtro": True, "sigue": True} for n in (*ESTILOS, "cerebro")}
RANGOS = {"z": (0.25, 3.0), "stop": (0.5, 3.0), "rvol": (1.0, 4.0), "giro": (0.5, 3.0), "cada": (3, 24)}

# Nacer y retirarse (mismas reglas para todas las hijas; las fundadoras no se retiran: son la vara de medir).
NACE_CADA = 6  # velas: una cuenta nueva cada media hora
MAX_HIJAS = 30
OPS_MADRE = 5
RETIRO_CAIDA = 0.03
RETIRO_OPS = 20

# Memoria: una sesión vale una observación. Con ~30 pb de ruido por sesión y ventajas posibles de ~3–4 pb, el peso
# de la duda es (30/4)² ≈ 60 sesiones. Se parte de que toda razón pierde el costo.
DUDA, PREVIA_PB = 60.0, -4.0
EXPLORA_DESDE = -8.0
REGLA_7T = "todas las operaciones"  # en la memoria: cómo les va según lo que dijo la revisión de temporalidades


# ---------------------------------------------------------------- lo que se ve
@dataclass
class Mercado:
    """Matrices tiempo × activo. La fila t solo usa velas ya cerradas en t."""

    cierres: pd.DatetimeIndex  # hora de cierre de cada vela
    dia: np.ndarray
    k: np.ndarray  # vela dentro de la sesión
    faltan: np.ndarray  # velas que quedan para el cierre de la sesión
    x: dict[str, np.ndarray]
    noticias: dict[tuple[int, int], dict] = field(default_factory=dict)
    tf: temporalidades.Temporalidades | None = None

    def fecha(self, t: int) -> str:
        return str(self.cierres[t].tz_convert(ZONA).date())


def _ema(c: np.ndarray, n: int) -> np.ndarray:
    return pd.DataFrame(c).ewm(span=n, adjust=False, ignore_na=True).mean().to_numpy()


def mercado(barras: pd.DataFrame, sesiones: pd.DataFrame, noticias: list[dict] | None = None,
            diarias: pd.DataFrame | None = None, activos: tuple[str, ...] = ACTIVOS, quietos: tuple[str, ...] = ("SPY", "TLT", "GLD")) -> Mercado:
    """barras: symbol, timestamp (inicio, UTC), open, high, low, close, volume. sesiones: market_open, market_close.
    diarias (para revisar las temporalidades largas): symbol, fecha, high, low, close.
    El primer activo es la vara del mercado; los `quietos` no entran en la carrera de los más fuertes."""
    ini, dia, k, faltan = [], [], [], []
    for d, (a, c) in enumerate(zip(sesiones.market_open, sesiones.market_close, strict=True)):
        n = int((c - a) / VELA)
        ini.append(pd.date_range(a, periods=n, freq="5min"))
        dia += [d] * n
        k += list(range(n))
        faltan += list(range(n - 1, -1, -1))
    rejilla = ini[0].append(ini[1:]).tz_convert("UTC")
    dia, k, faltan = np.array(dia), np.array(k), np.array(faltan)
    b = barras.assign(timestamp=pd.to_datetime(barras.timestamp, utc=True))

    def campo(nombre: str) -> np.ndarray:
        return b.pivot(index="timestamp", columns="symbol", values=nombre).reindex(index=rejilla, columns=activos).to_numpy(float)

    crudo, v = campo("close"), np.nan_to_num(campo("volume"))
    c = pd.DataFrame(crudo).ffill().to_numpy()
    previo = np.vstack([np.full(c.shape[1], np.nan), c[:-1]])
    o, h, lo = (np.where(np.isfinite(y), y, previo) for y in (campo("open"), campo("high"), campo("low")))
    T, A = c.shape
    r = np.log(c / previo)
    r[k == 0] = 0.0  # el salto de la noche no cuenta como movimiento de 5 minutos
    vacio = np.full((T, A), np.nan)
    x = {n: vacio.copy() for n in ("sigma", "beta", "rvol", "vwap", "maxp", "minp", "apertura", "rmax", "rmin")}
    n_dias = dia[-1] + 1
    filas = [np.flatnonzero(dia == d) for d in range(n_dias)]
    var = np.array([np.nanmean(r[f] ** 2, axis=0) if np.isfinite(r[f]).any() else np.full(A, np.nan) for f in filas])
    cov = np.array([np.nanmean(r[f] * r[f][:, :1], axis=0) if np.isfinite(r[f]).any() else np.full(A, np.nan) for f in filas])
    K = max(len(f) for f in filas)
    vol = np.full((n_dias, K, A), np.nan)
    for d, f in enumerate(filas):
        vol[d, : len(f)] = v[f]
    for d, f in enumerate(filas):
        tp = (h[f] + lo[f] + c[f]) / 3
        vv = np.where(v[f] > 0, v[f], 0)
        ac = np.cumsum(vv, axis=0)
        x["vwap"][f] = np.where(ac > 0, np.cumsum(np.nan_to_num(tp) * vv, axis=0) / np.where(ac > 0, ac, 1), c[f])
        hm, lm = np.fmax.accumulate(h[f], axis=0), np.fmin.accumulate(lo[f], axis=0)
        x["maxp"][f[1:]], x["minp"][f[1:]] = hm[:-1], lm[:-1]
        x["apertura"][f] = o[f[0]]
        x["rmax"][f[6:]], x["rmin"][f[6:]] = hm[5], lm[5]
        if d >= PREVIAS:
            q = slice(d - PREVIAS, d)
            s2 = np.mean(var[q], axis=0)
            x["sigma"][f] = np.sqrt(s2)
            x["beta"][f] = np.mean(cov[q], axis=0) / s2[0]
            with np.errstate(invalid="ignore", divide="ignore"):
                normal = np.nanmean(vol[q, : len(f)], axis=0)
                x["rvol"][f] = v[f] / np.where(normal > 0, normal, np.nan)
    raiz = np.sqrt(k + 1)[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        x |= {"o": o, "h": h, "lo": lo, "c": c, "crudo": crudo, "ema9": _ema(c, 9), "ema21": _ema(c, 21), "previo": previo}
        x["hprev"] = np.vstack([np.full(A, np.nan), h[:-1]])
        x["lprev"] = np.vstack([np.full(A, np.nan), lo[:-1]])
        x["zvwap"] = np.log(c / x["vwap"]) / (x["sigma"] * raiz)
        x["zdia"] = np.log(c / x["apertura"]) / (x["sigma"] * raiz)
        x["zpropia"] = (np.log(c / x["apertura"]) - x["beta"] * np.log(c[:, :1] / x["apertura"][:, :1])) / (x["sigma"] * raiz)
    z = np.where(np.isfinite(x["zpropia"]), x["zpropia"], 0.0)
    z[:, [activos.index(a) for a in quietos]] = 0.0  # la carrera es entre lo que se mueve con la bolsa
    x["puesto"] = np.argsort(np.argsort(-z, axis=1, kind="stable"), axis=1)
    m = Mercado(rejilla + VELA, dia, k, faltan, x)
    m.noticias = _noticias(m, noticias or [])
    if diarias is not None:
        m.tf = temporalidades.calcular(m.cierres, dia, k, faltan, h, lo, c, diarias, activos)
    return m


def _noticias(m: Mercado, ns: list[dict]) -> dict[tuple[int, int], dict]:
    """Por vela y activo, el titular más reciente de los últimos 45 min (los que nombran >3 empresas no dicen nada)."""
    out: dict[tuple[int, int], dict] = {}
    fin = m.cierres.asi8 if m.cierres.unit == "ns" else m.cierres.as_unit("ns").asi8
    for n in sorted(ns, key=lambda q: q["publicado"]):
        sim = n.get("simbolos") or []
        if not sim or int(n.get("nombrados", len(sim))) > 3:
            continue
        t0 = int(np.searchsorted(fin, pd.Timestamp(n["publicado"]).value, side="left"))
        for t in range(t0, min(t0 + 9, len(fin))):
            if m.dia[t] != m.dia[t0] or m.k[t0] == 0 or fin[t] - pd.Timestamp(n["publicado"]).value > 45 * 60 * 10**9:
                break
            for a in sim:
                if a in ACTIVOS:
                    out[(t, ACTIVOS.index(a))] = {"titular": n["titular"], "antes": float(m.x["c"][t0 - 1, ACTIVOS.index(a)])}
    return out


def situacion(m: Mercado, t: int) -> str:
    z = m.x["zdia"][t, 0]
    lado = "SPY subiendo" if z > 0.5 else "SPY bajando" if z < -0.5 else "SPY plano"
    return f"{lado}, {'primera hora' if m.k[t] < 12 else 'última hora y media' if m.faltan[t] < 18 else 'media sesión'}"


# ---------------------------------------------------------------- estilos
# Cada uno responde: ¿qué quiero tener de este activo ahora? (dirección, razón en palabras, fuerza de la idea)
Voto = tuple[int, str, float]
NADA: Voto = (0, "", 0.0)


def _tendencia(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    x, c = m.x, m.x["c"][t, a]
    lado = 1 if x["ema9"][t, a] > x["ema21"][t, a] else -1
    z = x["zvwap"][t, a]
    if pos and pos["dir"] == lado and (c - x["vwap"][t, a]) * lado > 0:
        return lado, "", 1.0
    if z * lado > p["z"]:
        return lado, f"tendencia {'alcista' if lado > 0 else 'bajista'}: media rápida {'sobre' if lado > 0 else 'bajo'} la lenta y precio {'sobre' if lado > 0 else 'bajo'} el VWAP", abs(z)
    return 0, "la tendencia se rompió (cruzó el VWAP o las medias)", 0.0


def _rebote(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    x, c, z = m.x, m.x["c"][t, a], m.x["zvwap"][t, a]
    if pos:
        if (c - x["vwap"][t, a]) * pos["dir"] >= 0:
            return 0, "llegó al VWAP, que era el objetivo", 0.0
        peor = x["lo"][t, a] < x["minp"][t, a] if pos["dir"] > 0 else x["h"][t, a] > x["maxp"][t, a]
        return (0, "hizo un extremo nuevo del día: el rebote no era", 0.0) if peor else (pos["dir"], "", 1.0)
    if z < -p["z"] and c > x["hprev"][t, a]:
        return 1, f"muy abajo del VWAP ({z:.1f} desvíos) y la vela ya giró hacia arriba", abs(z)
    if z > p["z"] and c < x["lprev"][t, a]:
        return -1, f"muy arriba del VWAP ({z:.1f} desvíos) y la vela ya giró hacia abajo", abs(z)
    return NADA


def _ruptura(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    x, c = m.x, m.x["c"][t, a]
    if pos:
        if pos.get("nivel") is None:  # se dio la vuelta por el seguimiento: no hay nivel roto; mandan el stop y el seguimiento
            return pos["dir"], "", 1.0
        return (0, "volvió a meterse dentro: ruptura falsa", 0.0) if (c - pos["nivel"]) * pos["dir"] < 0 else (pos["dir"], "", 1.0)
    if m.k[t] < 6 or not x["rvol"][t, a] >= p["rvol"]:
        return NADA
    if c > x["maxp"][t, a]:
        return 1, f"rompió el máximo del día {x['maxp'][t, a]:.2f} con {x['rvol'][t, a]:.1f} veces el volumen normal", x["rvol"][t, a]
    if c < x["minp"][t, a]:
        return -1, f"rompió el mínimo del día {x['minp'][t, a]:.2f} con {x['rvol'][t, a]:.1f} veces el volumen normal", x["rvol"][t, a]
    return NADA


def _giro(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    """Siempre dentro: si el gráfico desmiente la apuesta, se da la vuelta en vez de esperar."""
    if ACTIVOS[a] not in ("SPY", "QQQ", "NVDA"):
        return NADA
    x, c = m.x, m.x["c"][t, a]
    if pos is None:
        lado = 1 if c >= x["apertura"][t, a] else -1
        return lado, f"siempre dentro: va {'sobre' if lado > 0 else 'bajo'} su apertura", 1.0
    contra = -pos["dir"] * math.log(c / pos["mejor"]) / (x["sigma"][t, a] * HORA)
    if contra > p["giro"]:
        return -pos["dir"], f"el gráfico me desmintió: se devolvió {contra:.1f} veces lo que se mueve en una hora", 1.0
    return pos["dir"], "", 1.0


def _fuerza(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    if (m.k[t] + 1) % int(p["cada"]):
        return (pos["dir"], "", 1.0) if pos else NADA
    q, ultimo = m.x["puesto"][t, a], len(ACTIVOS) - 1
    if pos:
        sigue = q < 4 if pos["dir"] > 0 else q > ultimo - 4
        return (pos["dir"], "", 1.0) if sigue else (0, "dejó de estar entre los extremos de la carrera", 0.0)
    z = m.x["zpropia"][t, a]
    if q < 2 and z > 0:
        return 1, "de los más fuertes del día frente a SPY", abs(z)
    if q > ultimo - 2 and z < 0:
        return -1, "de los más débiles del día frente a SPY", abs(z)
    return NADA


def _noticia(m: Mercado, t: int, a: int, pos: dict | None, p: dict) -> Voto:
    if pos:
        return (0, "pasó una hora desde la noticia", 0.0) if m.k[t] - pos["k"] >= 12 else (pos["dir"], "", 1.0)
    n = m.noticias.get((t, a))
    if not n:
        return NADA
    z = math.log(m.x["c"][t, a] / n["antes"]) / (m.x["sigma"][t, a] * math.sqrt(3))
    if abs(z) > p["z"]:
        return (1 if z > 0 else -1), f"el precio {'subió' if z > 0 else 'bajó'} con la noticia «{n['titular'][:90]}»", abs(z)
    return NADA


REGLAS: dict[str, Callable[..., Voto]] = {"tendencia": _tendencia, "rebote": _rebote, "ruptura": _ruptura, "giro": _giro,
                                          "fuerza": _fuerza, "noticias": _noticia}


# ---------------------------------------------------------------- memoria de razones
def _celda() -> dict:
    return {"dias": 0, "suma": 0.0, "suma2": 0.0, "ops": 0, "ganadas": 0, "por_su_razon": 0, "hoy": None}


def recordar(memoria: dict, razon: str, sit: str, fecha: str, neto_pb: float, por_su_razon: bool) -> None:
    for clave in (razon, f"{razon} | {sit}"):
        q = memoria.setdefault(clave, _celda())
        if q["hoy"] and q["hoy"]["fecha"] != fecha:
            _cerrar_dia(q)
        q["hoy"] = q["hoy"] or {"fecha": fecha, "suma": 0.0, "n": 0}
        q["hoy"]["suma"] += neto_pb
        q["hoy"]["n"] += 1
        q["ops"] += 1
        q["ganadas"] += neto_pb > 0
        q["por_su_razon"] += por_su_razon


def _cerrar_dia(q: dict) -> None:
    media = q["hoy"]["suma"] / q["hoy"]["n"]
    q["dias"], q["suma"], q["suma2"], q["hoy"] = q["dias"] + 1, q["suma"] + media, q["suma2"] + media**2, None


def cerrar_memoria(memoria: dict, fecha: str) -> None:
    """Las sesiones terminadas pasan a contar: el mismo día no se puede aprender de él dos veces."""
    for q in memoria.values():
        if q["hoy"] and q["hoy"]["fecha"] < fecha:
            _cerrar_dia(q)


def esperado(memoria: dict, razon: str, sit: str) -> float:
    """Pb netos que se esperan de esta razón en esta situación, encogidos hacia la razón y esta hacia «pierde el costo»."""
    m = PREVIA_PB
    for clave in (razon, f"{razon} | {sit}"):
        q = memoria.get(clave)
        if q:
            m = (q["suma"] + DUDA * m) / (q["dias"] + DUDA)
    return m


def nombre_razon(estilo: str, d: int) -> str:
    return f"{estilo} {'al alza' if d > 0 else 'a la baja'}"


# ---------------------------------------------------------------- cuentas
def abrir(nombre: str, p: dict, hora: str, madre: str | None = None) -> dict:
    return {"id": nombre, **p, "madre": madre, "nacio": hora, "caja": CAPITAL, "pos": {}, "ops": 0, "ganadas": 0, "suma_pb": 0.0,
            "bruto": 0.0, "costos": 0.0, "movs": 0, "pico": CAPITAL, "valor": CAPITAL, "pausa": {}, "retirada": None}


def fundar(hora: str) -> dict[str, dict]:
    return {n: abrir(n, dict(p), hora) for n, p in FUNDADORAS.items()}


def _regla(c: dict, pos: dict | None) -> tuple[str, dict]:
    if c["estilo"] == "cerebro":
        e = pos["estilo"]
        return e, FUNDADORAS[e]
    return c["estilo"], c


def _azar(c: dict, m: Mercado, t: int) -> dict[int, Voto]:
    rng = random.Random(zlib.crc32(f"{c['id']}|{m.cierres[t].isoformat()}".encode()))
    out: dict[int, Voto] = {ACTIVOS.index(a): (q["dir"], "", 1.0) for a, q in c["pos"].items()}
    for a in list(out):
        if rng.random() < c["p"]:
            out[a] = (0, "moneda al aire", 0.0)
    if rng.random() < c["p"] * PUESTOS:
        libres = [a for a in range(len(ACTIVOS)) if ACTIVOS[a] not in c["pos"]]
        out[rng.choice(libres)] = (rng.choice((1, -1)), "moneda al aire", 1.0)
    return out


def seguir(m: Mercado, t: int, a: int, pos: dict) -> dict:
    """La misma revisión, repetida con la operación abierta: qué cambió desde que entró y qué haría."""
    d = pos["dir"]
    r = temporalidades.revisar(m.tf, t, a, d)
    va = 1e4 * d * (m.x["c"][t, a] / pos["precio"] - 1)
    s = {"va_pb": round(float(va), 1), "a_favor": r["a_favor"], "al_entrar": (pos.get("revision") or {}).get("a_favor")}
    if r["a_favor"] is None:
        return s | {"decision": "mantener", "porque": "no hay datos para revisar todas las temporalidades"}
    desde = "" if s["al_entrar"] is None else f" (al entrar eran {s['al_entrar']})"
    if r["en_contra"] >= temporalidades.A_FAVOR:
        otra = temporalidades.revisar(m.tf, t, a, -d)["aprueba"]
        return s | {"decision": "voltear" if otra else "salir", "porque": f"{r['en_contra']} de 7 temporalidades se pusieron en contra{desde.replace('eran', 'a favor eran')}"}
    if r["a_favor"] < temporalidades.A_FAVOR:
        return s | {"decision": "reducir", "porque": f"solo {r['a_favor']} de 7 temporalidades siguen a favor{desde}"}
    return s | {"decision": "mantener", "porque": f"{r['a_favor']} de 7 temporalidades siguen a favor{desde}"}


def _fuera(m: Mercado, t: int, a: int, c: dict, pos: dict, stop: float | None) -> str | None:
    """¿El gráfico ya desmintió la apuesta?"""
    if stop is None:
        return None
    contra = -pos["dir"] * math.log(m.x["c"][t, a] / pos["precio"]) / (m.x["sigma"][t, a] * HORA)
    return f"el gráfico me desmintió: {contra:.1f} veces lo que se mueve en una hora, en contra" if contra > stop else None


def decidir(c: dict, m: Mercado, t: int, memoria: dict) -> list[dict]:
    """Órdenes simuladas de la cuenta al cierre de la vela t: [{activo, dir (nueva), razon, estilo, ...}]."""
    k, faltan, x = int(m.k[t]), int(m.faltan[t]), m.x
    if c["retirada"]:
        return [{"activo": a, "dir": 0, "razon": "la cuenta se retiró"} for a in c["pos"]]
    if c["estilo"] == "mantener":
        return [] if c["pos"] else [{"activo": "SPY", "dir": 1, "razon": "comprar y no tocar", "estilo": "mantener", "parte": 1.0}]
    if faltan < CERRAR:
        return [{"activo": a, "dir": 0, "razon": "cierra el mercado: no duerme con la posición"} for a in c["pos"]]
    ordenes, sit = [], situacion(m, t)
    ok = np.isfinite(x["crudo"][t]) & np.isfinite(x["sigma"][t]) & (x["sigma"][t] > 0) & np.isfinite(x["vwap"][t])
    azar = _azar(c, m, t) if c["estilo"] == "azar" else None
    for nombre, pos in c["pos"].items():
        a = ACTIVOS.index(nombre)
        if not ok[a]:
            continue
        if pos["dir"] * (x["c"][t, a] - pos["mejor"]) > 0:
            pos["mejor"] = float(x["c"][t, a])
        pos["seguimiento"] = seg = seguir(m, t, a, pos)
        if azar is not None:
            d, porque, _ = azar[a]
            estilo = "azar"
        else:
            estilo, p = _regla(c, pos)
            porque = _fuera(m, t, a, c, pos, p.get("stop"))
            d = 0
            if porque:
                c["pausa"][f"{nombre}{pos['dir']}"] = [int(m.dia[t]), k + PAUSA, m.fecha(t)]
            else:
                d, porque, _ = REGLAS[estilo](m, t, a, pos, p)
            if c.get("sigue") and d == pos["dir"]:
                if seg["decision"] == "reducir" and not pos.get("reducida"):
                    ordenes.append({"activo": nombre, "dir": d, "reducir": 0.5, "razon": f"seguimiento: {seg['porque']}"})
                elif seg["decision"] in ("salir", "voltear"):
                    d, porque = (-d if seg["decision"] == "voltear" else 0), f"seguimiento: {seg['porque']}"
                    c["pausa"][f"{nombre}{pos['dir']}"] = [int(m.dia[t]), k + PAUSA, m.fecha(t)]
        if d != pos["dir"]:
            rev = temporalidades.revisar(m.tf, t, a, d) if d else None
            if d and (faltan < SIN_ENTRAR or (c.get("filtro") and not rev["aprueba"])):
                d, rev = 0, None
            ordenes.append({"activo": nombre, "dir": d, "razon": porque, "estilo": estilo, "sit": sit, "k": k, "revision": rev})
    if k < DESDE or faltan < SIN_ENTRAR:
        return ordenes
    libres = PUESTOS - len(c["pos"]) + sum(q["dir"] == 0 for q in ordenes)  # reducir no libera el puesto
    if libres <= 0:
        return ordenes
    candidatas = []
    for a, nombre in enumerate(ACTIVOS):
        if nombre in c["pos"] or not ok[a]:
            continue
        if azar is not None:
            votos = [("azar", azar.get(a, NADA))]
        elif c["estilo"] == "cerebro":
            votos = [(e, REGLAS[e](m, t, a, None, FUNDADORAS[e])) for e in ESTILOS]
        else:
            votos = [(c["estilo"], REGLAS[c["estilo"]](m, t, a, None, c))]
        for estilo, (d, porque, fuerza) in votos:
            q = c["pausa"].get(f"{nombre}{d}")
            if d and c.get("solo", d) == d and not (q and q[2] == m.fecha(t) and k < q[1]) and not (
                    c.get("filtro") and not temporalidades.revisar(m.tf, t, a, d)["aprueba"]):
                candidatas.append((fuerza, a, d, porque, estilo))
    if c["estilo"] != "cerebro":
        elegidas = [(q, False, None) for q in sorted(candidatas, key=lambda q: (-q[0], q[1]))[:libres]]
    else:
        # Entra donde su memoria dice que se gana; y guarda un puesto para seguir probando (si no, deja de aprender).
        val = sorted(((esperado(memoria, nombre_razon(q[4], q[2]), sit), q) for q in candidatas), key=lambda v: (-v[0], -v[1][0], v[1][1]))
        elegidas, usados = [], set()
        explora = any(p.get("explora") for a, p in c["pos"].items() if a not in {o["activo"] for o in ordenes})
        for e, q in val:
            if len(elegidas) >= libres or q[1] in usados:
                continue
            if e > 0 or (not explora and e > EXPLORA_DESDE):
                elegidas.append((q, e <= 0, e))
                usados.add(q[1])
                explora = explora or e <= 0
    for (_, a, d, porque, estilo), prueba, e in elegidas:
        o = {"activo": ACTIVOS[a], "dir": d, "razon": porque, "estilo": estilo, "sit": sit, "k": k, "explora": prueba,
             "revision": temporalidades.revisar(m.tf, t, a, d)}
        if e is not None:
            o["esperado_pb"] = round(e, 1)
        if estilo == "ruptura":
            o["nivel"] = float(x["maxp"][t, a] if d > 0 else x["minp"][t, a])
        ordenes.append(o)
    return ordenes


def _veredicto(activo: str, bruto: float, neto: float, propio: float) -> str:
    if neto > 0:
        if activo in INDICES:
            return "acertó el mercado"
        return "acertó por su razón" if propio > 0 else "ganó porque se movió todo el mercado"
    return "acertó la dirección, pero el costo se la comió" if bruto > 0 else "falló"


def ejecutar(c: dict, o: dict, precio: float, spy: float, beta: float, hora: str, fecha: str, memoria: dict | None) -> list[dict]:
    """Ejecuta una orden simulada a un precio posterior a la decisión. Cobra medio costo por lado. Devuelve sus movimientos."""
    movs, a, pos = [], o["activo"], c["pos"].get(o["activo"])
    lado = costo_ida_vuelta(a) / 2
    parte = o.get("reducir", 1.0)
    if pos:
        acciones, entrada = pos["acciones"] * parte, pos["costo"] * parte
        monto = acciones * precio
        costo = monto * lado
        bruto = pos["dir"] * acciones * (precio - pos["precio"])
        c["caja"] += pos["dir"] * monto - costo
        base = acciones * pos["precio"]
        bruto_pb, neto_pb = 1e4 * bruto / base, 1e4 * (bruto - costo - entrada) / base
        propio = bruto_pb - 1e4 * pos["dir"] * pos["beta"] * (spy / pos["spy"] - 1)
        c["ops"] += 1
        c["ganadas"] += neto_pb > 0
        c["suma_pb"] += neto_pb
        c["bruto"] += bruto
        c["costos"] += costo
        c["movs"] += 1
        v = _veredicto(a, bruto_pb, neto_pb, propio)
        movs.append({"hora": hora, "cuenta": c["id"], "que": "reduce" if parte < 1 else "voltea" if o["dir"] else "sale", "activo": a, "precio": round(precio, 4),
                     "entro": pos["hora"], "dir": pos["dir"], "precio_entrada": round(pos["precio"], 4), "razon_entrada": pos["razon"],
                     "razon_salida": o["razon"], "situacion": pos.get("sit"), "estilo": pos["estilo"], "bruto_pb": round(bruto_pb, 2),
                     "neto_pb": round(neto_pb, 2), "propio_pb": round(propio, 2), "usd": round(bruto - costo - entrada, 3), "veredicto": v, "revision": pos.get("revision")})
        # Enseñan las cuentas sin filtro: el cerebro y las «-7t» repiten las mismas razones y contarían doble.
        if memoria is not None and pos["estilo"] in ESTILOS and c["estilo"] != "cerebro" and not c.get("filtro"):
            rev = pos.get("revision") or {}
            if rev.get("a_favor") is not None:
                recordar(memoria, REGLA_7T, "la revisión aprueba" if rev["aprueba"] else "la revisión rechaza", fecha, neto_pb, v.startswith("acertó por") or v == "acertó el mercado")
            recordar(memoria, nombre_razon(pos["estilo"], pos["dir"]), pos["sit"], fecha, neto_pb, v in ("acertó por su razón", "acertó el mercado"))
        if parte < 1:
            pos["acciones"] -= acciones
            pos["costo"] -= entrada
            pos["reducida"] = True
            return movs
        del c["pos"][a]
    if o["dir"]:
        valor = c["caja"] + sum(q["dir"] * q["acciones"] * q["ultimo"] for q in c["pos"].values())
        monto = valor * o.get("parte", 1 / PUESTOS)
        acciones, costo = monto / precio, monto * lado
        c["caja"] -= o["dir"] * monto + costo
        c["costos"] += costo
        c["movs"] += 1
        c["pos"][a] = {"dir": o["dir"], "acciones": acciones, "precio": precio, "ultimo": precio, "mejor": precio, "spy": spy,
                       "beta": beta if np.isfinite(beta) else 1.0, "costo": costo, "hora": hora, "razon": o["razon"], "estilo": o["estilo"],
                       "fecha": fecha, "sit": o.get("sit"), "k": o.get("k", 0), "nivel": o.get("nivel"), "explora": o.get("explora", False), "revision": o.get("revision")}
        movs.append({"hora": hora, "cuenta": c["id"], "que": "entra", "activo": a, "dir": o["dir"], "precio": round(precio, 4), "usd_puestos": round(monto, 2),
                     "razon_entrada": o["razon"], "estilo": o["estilo"], "situacion": o.get("sit"), "revision": o.get("revision"),
                     **({"esperado_pb": o["esperado_pb"], "explora": o["explora"]} if "esperado_pb" in o else {})})
    return movs


def valorar(c: dict, precios: dict[str, float]) -> float:
    for a, q in c["pos"].items():
        if np.isfinite(precios.get(a, np.nan)):
            q["ultimo"] = float(precios[a])
    c["valor"] = c["caja"] + sum(q["dir"] * q["acciones"] * q["ultimo"] for q in c["pos"].values())
    c["pico"] = max(c["pico"], c["valor"])
    return c["valor"]


# ---------------------------------------------------------------- nacer y retirarse
def media_pb(c: dict) -> float:
    return c["suma_pb"] / c["ops"] if c["ops"] else 0.0


def retirar(cuentas: dict[str, dict], hora: str) -> list[dict]:
    """Regla fijada antes: cae 3 % desde su punto más alto, o con ≥20 operaciones pierde y no le gana al azar."""
    azar = [c for c in cuentas.values() if c["estilo"] == "azar"]
    n = sum(c["ops"] for c in azar)
    vara = sum(c["suma_pb"] for c in azar) / n if n else 0.0
    out = []
    for c in cuentas.values():
        if c["madre"] is None or c["retirada"]:
            continue
        motivo = None
        if c["valor"] < c["pico"] * (1 - RETIRO_CAIDA):
            motivo = "cayó más de 3 % desde su punto más alto"
        elif c["ops"] >= RETIRO_OPS and media_pb(c) <= 0 and media_pb(c) <= vara:
            motivo = f"tras {c['ops']} operaciones pierde y no le gana al azar"
        if motivo:
            c["retirada"] = {"hora": hora, "motivo": motivo}
            out.append({"hora": hora, "cuenta": c["id"], "que": "se retira", "razon": motivo, "valor": round(c["valor"], 2)})
    return out


def nacer(cuentas: dict[str, dict], hora: str, numero: int) -> tuple[dict, dict]:
    """Una cuenta nueva: 7 de cada 10 veces hija de una de las tres mejores (cambia un poco); si no, un estilo al azar."""
    rng = random.Random(zlib.crc32(f"nace|{numero}|{hora}".encode()))
    buenas = sorted((c for c in cuentas.values() if c["estilo"] in ESTILOS and not c["retirada"] and c["ops"] >= OPS_MADRE and media_pb(c) > 0),
                    key=lambda c: -media_pb(c))[:3]
    madre = rng.choice(buenas) if buenas and rng.random() < 0.7 else None
    if madre is None:
        madre = cuentas[rng.choice(ESTILOS)]
        ancho = 0.6
    else:
        ancho = 0.25
    p = {"estilo": madre["estilo"], **{q: True for q in ("filtro", "sigue") if madre.get(q)}}
    for q, (lo, hi) in RANGOS.items():
        if q in madre:
            v = min(hi, max(lo, madre[q] * math.exp(rng.gauss(0, ancho))))
            p[q] = round(v) if q == "cada" else round(v, 2)
    nombre = f"{madre['estilo']}-{numero}{'-7s' if madre.get('sigue') else '-7t' if madre.get('filtro') else ''}"
    ajustes = ", ".join(f"{q} {v}" for q, v in p.items() if q not in ("estilo", "filtro", "sigue"))
    return abrir(nombre, p, hora, madre["id"]), {"hora": hora, "cuenta": nombre, "que": "nace", "razon": f"hija de {madre['id']} ({ajustes})"}
