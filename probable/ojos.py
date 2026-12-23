"""Ojos de PROBABLE (LAB-OJ1, protocolo en investigacion/LAB_OJ1.md): mirar el gráfico de la sesión y estimar si el
máximo y el mínimo del día ya se hicieron, y hasta dónde podrían llegar.

Funciones puras sobre velas de 15 minutos. Cada activo es una matriz (sesión × vela) y todo rasgo de la vela k usa
solo velas ≤ k. El mínimo se trata como el máximo del gráfico puesto de cabeza (se cambia el signo del logaritmo de
los precios), así los dos lados comparten el mismo código.

Tres estimaciones de «ya se hizo», de menos a más vista:
- `hora`: con qué frecuencia el extremo ya estaba hecho a esa hora (solo mira el reloj).
- `distancia`: además, a cuánto está el precio del extremo en unidades de lo que falta por moverse.
- `ojos`: además, los detalles del gráfico (tendencia, VWAP, volumen, mechas, toques, ayer, SPY y los demás activos).

Saber que el máximo ya se hizo NO dice si conviene comprar o vender: es información de riesgo, no una señal."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import intradia

VELAS = 26  # sesión regular de 9:30 a 16:00
VELAS_CORTA = 14  # cierre anticipado a las 13:00
DESDE, HASTA = 1, 24  # primera decisión 10:00, última 15:45
LAM = 0.94  # memoria de la volatilidad entre sesiones (la de LAB-25)
MIN_PREVIAS, PREVIAS = 3, 20
TOPE = 5.0
LADOS = {"max": 1, "min": -1}
NUDOS = (0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0)  # curva por tramos de la distancia
CUANTILES = (0.1, 0.5, 0.9)
DETALLES = ["d_opuesto", "ap", "r1", "r4", "dvwap", "edad", "edad_op", "toques", "mecha", "cuerpo", "vrel", "vrel_dia",
            "gap", "ayer", "rompio_ayer", "dia_previo", "vol_hoy", "spy_ap", "spy_d", "amplitud", "nuevos"]
CERCA = ["ap", "r1", "r4", "dvwap", "edad", "toques", "mecha", "vrel", "spy_ap", "spy_d", "nuevos"]
NOMBRES = {
    "d_opuesto": "distancia al extremo contrario", "ap": "tendencia del día", "r1": "última vela",
    "r4": "última hora", "dvwap": "precio frente al medio del día (VWAP)", "edad": "tiempo desde que se hizo el extremo",
    "edad_op": "tiempo desde el extremo contrario", "toques": "veces que volvió al extremo", "mecha": "rechazo en la última vela",
    "cuerpo": "cuerpo de la última vela", "vrel": "volumen de la última vela", "vrel_dia": "volumen del día",
    "gap": "salto de la apertura", "ayer": "distancia al extremo de ayer", "rompio_ayer": "ya superó el extremo de ayer",
    "dia_previo": "lo que hizo ayer", "vol_hoy": "agitación de hoy frente a lo normal", "spy_ap": "tendencia del mercado (SPY)",
    "spy_d": "SPY frente a su propio extremo", "amplitud": "cuántos activos van en ese sentido",
    "nuevos": "cuántos activos hicieron nuevo extremo en la última media hora",
}


@dataclass
class Panel:
    """Velas de un activo: `fechas` (n) y matrices (n × 26) con NaN donde no hay vela. `velas_dia` = 26 o 14."""
    activo: str
    fechas: pd.DatetimeIndex
    o: np.ndarray
    h: np.ndarray
    lo: np.ndarray
    c: np.ndarray
    v: np.ndarray
    vw: np.ndarray
    velas_dia: np.ndarray

    @property
    def completa(self) -> np.ndarray:
        """Sesiones con todas sus velas."""
        return np.isfinite(self.c).sum(axis=1) == self.velas_dia


def panel(barras: pd.DataFrame, activo: str, cortas: set | None = None) -> Panel:
    """barras de Alpaca de UN activo (timestamp = apertura de la vela) → Panel. `cortas`: fechas con cierre 13:00."""
    t = pd.to_datetime(barras["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    m = (t.dt.hour * 60 + t.dt.minute - 570).to_numpy()
    fecha = t.dt.normalize().dt.tz_localize(None)
    precios = barras[["open", "high", "low", "close"]].to_numpy(float)
    ok = (m >= 0) & (m < 390) & (m % 15 == 0) & np.isfinite(precios).all(axis=1) & (precios > 0).all(axis=1)
    b = barras.loc[ok].assign(fecha=fecha[ok], k=m[ok] // 15)
    fechas = pd.DatetimeIndex(np.sort(b.fecha.unique()))
    i, k = fechas.searchsorted(b.fecha), b.k.to_numpy(int)
    cortas = cortas or set()
    velas_dia = np.array([VELAS_CORTA if f.date() in cortas else VELAS for f in fechas], int)
    dentro = k < velas_dia[i] if len(fechas) else np.zeros(0, bool)  # fuera de hora en los días cortos

    def matriz(col: str) -> np.ndarray:
        x = np.full((len(fechas), VELAS), np.nan)
        x[i[dentro], k[dentro]] = b[col].to_numpy(float)[dentro]
        return x

    vw = matriz("vwap") if "vwap" in b else np.full((len(fechas), VELAS), np.nan)
    o, h, lo, c, v = (matriz(x) for x in ("open", "high", "low", "close", "volume"))
    vw = np.where(np.isfinite(vw) & (vw > 0), vw, (h + lo + c) / 3)
    return Panel(activo, fechas, o, h, lo, c, v, vw, velas_dia)


# ---------------------------------------------------------------- volatilidad
def r2(p: Panel) -> np.ndarray:
    """Rendimientos² de cada vela dentro de la sesión (la primera, desde su apertura)."""
    x = np.log(p.c)
    antes = np.concatenate([np.log(p.o[:, :1]), x[:, :-1]], axis=1)
    return (x - antes) ** 2


def perfil(paneles: list[Panel], hasta: str) -> np.ndarray:
    """Parte de la varianza de la sesión que cae en cada vela (media de los activos, suma 1)."""
    partes = []
    for p in paneles:
        usa = p.completa & (p.velas_dia == VELAS) & (p.fechas <= hasta)
        if usa.sum() >= 100:
            q = r2(p)[usa]
            partes.append(q.mean(axis=0) / q.mean(axis=0).sum())
    x = np.mean(partes, axis=0)
    return x / x.sum()


def _hecho(p: Panel, prf: np.ndarray) -> np.ndarray:
    """Fracción de la varianza de la sesión ya transcurrida al cierre de cada vela. En los días cortos el perfil se
    recorta a sus 14 velas y se vuelve a normalizar (aproximación: el laboratorio solo usa días de 26)."""
    corta = np.concatenate([prf[:VELAS_CORTA] / prf[:VELAS_CORTA].sum(), np.zeros(VELAS - VELAS_CORTA)])
    return np.where((p.velas_dia == VELAS_CORTA)[:, None], np.cumsum(corta)[None, :], np.cumsum(prf)[None, :])


def _previo(p: Panel, x: np.ndarray) -> np.ndarray:
    """Valor de `x` (por sesión) en la última sesión COMPLETA anterior a cada sesión."""
    s = pd.Series(np.where(p.completa, x, np.nan)).ffill().shift(1)
    return s.to_numpy(float)


def escalas(p: Panel, prf: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(s_dia, s_resta, vol_hoy) por sesión y vela: movimiento típico de la sesión entera, el de lo que falta, y
    cuánto más agitado (log) va hoy. Misma mezcla que LAB-38: lo previo pesa menos a medida que avanza el día."""
    q = r2(p)
    dias = pd.Series(np.where(p.completa, q.sum(axis=1), np.nan))
    n = dias.notna().cumsum().shift(1).fillna(0)
    prev = dias.ewm(alpha=1 - LAM, ignore_na=True).mean().ffill().shift(1).where(n >= MIN_PREVIAS).to_numpy(float)
    hecho = np.clip(_hecho(p, prf), 1e-6, 1)
    hoy = np.cumsum(q, axis=1) / hecho
    var = (1 - hecho) * prev[:, None] + hecho * hoy
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.sqrt(var), np.sqrt(var * np.clip(1 - hecho, 0, 1)), np.log(hoy / prev[:, None]) / 2


# ---------------------------------------------------------------- rasgos
def _mediana_previa(p: Panel, x: np.ndarray) -> np.ndarray:
    d = pd.DataFrame(np.where(p.completa[:, None], x, np.nan))
    return d.rolling(PREVIAS, min_periods=MIN_PREVIAS).median().shift(1).ffill().to_numpy(float)


def _atras(x: np.ndarray, n: int, inicio: np.ndarray) -> np.ndarray:
    """x n velas antes dentro de la sesión; si no hay tantas, la apertura."""
    y = np.repeat(inicio[:, None], VELAS, axis=1)
    if n < VELAS:
        y[:, n:] = x[:, :-n]
    return y


def rasgos(p: Panel, prf: np.ndarray, lado: int) -> dict[str, np.ndarray]:
    """Matrices (sesión × vela). `lado` +1 mira el máximo; −1, el mínimo (gráfico de cabeza)."""
    s_dia, s_resta, vol_hoy = escalas(p, prf)
    c = lado * np.log(p.c)
    o = lado * np.log(p.o)
    h = np.log(p.h) if lado > 0 else -np.log(p.lo)
    lo = np.log(p.lo) if lado > 0 else -np.log(p.h)
    k = np.arange(VELAS)[None, :]
    falta = ~np.isfinite(c)
    ext = np.maximum.accumulate(np.where(falta, -np.inf, h), axis=1)
    opu = np.minimum.accumulate(np.where(falta, np.inf, lo), axis=1)
    nuevo = np.where(falta, False, h >= ext)
    nuevo_op = np.where(falta, False, lo <= opu)
    # Vela en la que se hizo por primera vez el extremo vigente.
    previo = np.concatenate([np.full((len(c), 1), -np.inf), ext[:, :-1]], axis=1)
    previo_op = np.concatenate([np.full((len(c), 1), np.inf), opu[:, :-1]], axis=1)
    i_ext = np.maximum.accumulate(np.where(nuevo & (ext > previo), k, 0), axis=1)
    i_op = np.maximum.accumulate(np.where(nuevo_op & (opu < previo_op), k, 0), axis=1)
    ap0 = o[:, 0]
    alto = p.h - p.lo
    cum_v = np.cumsum(np.nan_to_num(p.v), axis=1)
    vwap = lado * np.log(np.cumsum(np.nan_to_num(p.vw * p.v), axis=1) / np.where(cum_v > 0, cum_v, np.nan))
    cerca = np.zeros_like(c)
    for j in range(VELAS):
        cerca[:, j] = np.sum(np.nan_to_num(h[:, :j + 1], nan=-np.inf) >= (ext[:, j] - 0.1 * s_dia[:, j])[:, None], axis=1)
    fin = p.velas_dia - 1
    cierre = c[np.arange(len(c)), fin]
    ext_dia, c_prev = _previo(p, ext[np.arange(len(c)), fin]), _previo(p, cierre)
    with np.errstate(divide="ignore", invalid="ignore"):
        f = {
            "d": (ext - c) / s_resta,
            "d_opuesto": (c - opu) / s_resta,
            "ap": (c - ap0[:, None]) / (s_dia * np.sqrt((k + 1) / VELAS)),
            "r1": (c - _atras(c, 1, ap0)) / (s_dia * np.sqrt(1 / VELAS)),
            "r4": (c - _atras(c, 4, ap0)) / (s_dia * np.sqrt(4 / VELAS)),
            "dvwap": (c - vwap) / (s_dia * np.sqrt((k + 1) / VELAS)),
            "edad": np.log1p(k - i_ext),
            "edad_op": np.log1p(k - i_op),
            "toques": np.log(np.maximum(cerca, 1)),
            "mecha": np.where(alto > 0, (h - np.maximum(o, c)) / np.where(h > lo, h - lo, 1), 0.0),
            "cuerpo": np.where(alto > 0, (c - o) / np.where(h > lo, h - lo, 1), 0.0),
            "vrel": np.log(p.v / _mediana_previa(p, p.v)),
            "vrel_dia": np.log(cum_v / _mediana_previa(p, cum_v)),
            "gap": (ap0 - c_prev)[:, None] / s_dia,
            "ayer": (ext_dia[:, None] - c) / s_dia,
            "rompio_ayer": (ext > ext_dia[:, None]).astype(float),
            "dia_previo": ((c_prev - _previo(p, ap0))[:, None] / s_dia),
            "vol_hoy": vol_hoy,
        }
    vale = np.isfinite(f["d"]) & ~falta & (s_resta > 0) & np.isfinite(ext_dia)[:, None]
    # Exige la sesión sin huecos hasta la vela k: un hueco podría esconder el extremo.
    vale &= np.cumsum(~falta, axis=1) == k + 1
    out = {n: np.where(vale, np.clip(np.nan_to_num(x, nan=0.0, posinf=TOPE, neginf=-TOPE), -TOPE, TOPE), np.nan)
           for n, x in f.items()}
    out["s"] = np.where(vale, s_resta, np.nan)
    out["s_dia"] = np.where(vale, s_dia, np.nan)
    out["c"], out["ext"], out["i_ext"] = c, np.where(np.isfinite(ext), ext, np.nan), i_ext
    return out


def resultado(p: Panel, lado: int) -> tuple[np.ndarray, np.ndarray]:
    """(hecho, sube): si el extremo vigente en k fue el del día (1/0) y cuánto superó después al cierre de k (log,
    con signo del lado). NaN en las sesiones incompletas y en la última vela."""
    h = np.log(p.h) if lado > 0 else -np.log(p.lo)
    c = lado * np.log(p.c)
    h0 = np.where(np.isfinite(h), h, -np.inf)
    ext = np.maximum.accumulate(h0, axis=1)
    futuro = np.full_like(h, -np.inf)
    futuro[:, :-1] = np.maximum.accumulate(h0[:, ::-1], axis=1)[:, ::-1][:, 1:]
    vale = p.completa[:, None] & np.isfinite(futuro) & np.isfinite(c)
    return np.where(vale, (futuro <= ext).astype(float), np.nan), np.where(vale, futuro - c, np.nan)


def tabla(paneles: list[Panel], prf: np.ndarray, lado: int, solo_ultima: bool = False) -> pd.DataFrame:
    """Una fila por activo, sesión y vela de decisión, con los rasgos del conjunto en el mismo instante."""
    partes = []
    for p in paneles:
        if not len(p.fechas):
            continue
        f = rasgos(p, prf, lado)
        y, sube = resultado(p, lado)
        n = len(p.fechas)
        # En los días cortos la hora equivalente es la que deja las mismas velas por delante.
        eq = np.arange(VELAS)[None, :] + (VELAS - p.velas_dia)[:, None]
        filas = np.isfinite(f["d"]) & (np.arange(VELAS) >= DESDE)[None, :] & (eq <= HASTA)
        if solo_ultima:
            ultima = np.isfinite(p.c).sum(axis=1) - 1
            filas &= (np.arange(VELAS)[None, :] == ultima[:, None]) & (np.arange(n) == n - 1)[:, None]
        i, k = np.nonzero(filas)
        partes.append(pd.DataFrame({
            "activo": p.activo, "fecha": p.fechas[i], "k": k, "franja": eq[i, k], "y": y[i, k], "sube": sube[i, k],
            **{c: x[i, k] for c, x in f.items()}}))
    if not partes:
        return pd.DataFrame()
    t = pd.concat(partes, ignore_index=True)
    g = t.groupby(["fecha", "k"])
    t["amplitud"] = np.sign(t.ap).groupby([t.fecha, t.k]).transform("mean")
    t["nuevos"] = (t.edad < 0.7).astype(float).groupby([t.fecha, t.k]).transform("mean")
    # `nuevos`: hicieron el extremo en esta vela o en la anterior (edad 0 o 1).
    spy = t.loc[t.activo == "SPY", ["fecha", "k", "ap", "d"]].rename(columns={"ap": "spy_ap", "d": "spy_d"})
    t = t.merge(spy, on=["fecha", "k"], how="left")
    t[["spy_ap", "spy_d"]] = t[["spy_ap", "spy_d"]].fillna(0.0)
    t["n_activos"] = g["activo"].transform("size").to_numpy()
    return t


# ---------------------------------------------------------------- modelos
def diseno(t: pd.DataFrame, vista: str) -> np.ndarray:
    """Matriz del modelo. `distancia` está contenida en `ojos`: la diferencia entre ambos es lo que aportan los detalles."""
    franja = t.franja.to_numpy(int)
    d = np.clip(t.d.to_numpy(float), 0, NUDOS[-1])
    hora = (franja - DESDE) / (HASTA - DESDE)
    cols = [(franja == j).astype(float) for j in range(DESDE, HASTA + 1)]
    tramos = [np.maximum(d - n, 0) for n in NUDOS[:-1]]
    cols += tramos + [x * hora for x in tramos]
    if vista == "ojos":
        peso = np.exp(-d)  # los detalles importan más cuando el precio está cerca del extremo
        cols += [t[c].to_numpy(float) for c in DETALLES]
        cols += [t[c].to_numpy(float) * peso for c in CERCA]
        cols += [t[c].to_numpy(float) * hora for c in ("ap", "r4", "dvwap", "vol_hoy")]
    elif vista != "distancia":
        raise ValueError(vista)
    return np.column_stack(cols)


def sigmoide(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


def ajustar(t: pd.DataFrame, vista: str, l2: float = 10.0, vueltas: int = 30, lote: int = 200_000) -> dict:
    """Regresión logística con penalización L2 por Newton, por lotes (millones de filas sin llenar la memoria).
    Guarda la media y la desviación de cada columna."""
    y = t.y.to_numpy(float)
    trozos = [slice(i, i + lote) for i in range(0, len(t), lote)]
    n, s1, s2 = 0, 0.0, 0.0
    for q in trozos:
        x = diseno(t.iloc[q], vista)
        n, s1, s2 = n + len(x), s1 + x.sum(axis=0), s2 + (x**2).sum(axis=0)
    mu = s1 / n
    sd = np.sqrt(np.maximum(s2 / n - mu**2, 0))
    sd = np.where(sd > 1e-6, sd, 1.0)
    b, pen = np.zeros(len(mu) + 1), np.full(len(mu) + 1, l2)
    pen[0] = 0.0
    for _ in range(vueltas):
        hess, grad = np.diag(pen + 1e-9), -pen * b
        for q in trozos:
            x = diseno(t.iloc[q], vista)
            z = np.column_stack([np.ones(len(x)), (x - mu) / sd])
            p = sigmoide(z @ b)
            hess = hess + z.T @ (z * np.maximum(p * (1 - p), 1e-6)[:, None])
            grad = grad + z.T @ (y[q] - p)
        paso = np.linalg.solve(hess, grad)
        b = b + paso
        if np.abs(paso).max() < 1e-5:
            break
    return {"mu": mu.tolist(), "sd": sd.tolist(), "b": b.tolist()}


def aplicar(m: dict, x: np.ndarray) -> np.ndarray:
    return sigmoide(m["b"][0] + ((x - np.array(m["mu"])) / np.array(m["sd"])) @ np.array(m["b"][1:]))


def entrenar(t: pd.DataFrame) -> dict:
    """Todo lo que hace falta para mirar un lado: las tres vistas y los cuantiles de lo que falta."""
    t = t.loc[t.y.notna()]
    por = t.assign(z=t.sube / t.s).groupby("franja")
    return {
        "hora": {str(k): float(v) for k, v in por.y.mean().items()},
        "distancia": ajustar(t, "distancia"),
        "ojos": ajustar(t, "ojos"),
        # Recorrido futuro del extremo sobre el precio actual, en unidades de lo que falta por moverse.
        "z": {str(k): [float(q) for q in np.quantile(g.z, CUANTILES)] for k, g in por},
        # Base simple para el rango: cuánto se extendió el extremo desde esa hora, en porcentaje y por activo.
        "extra": {a: {str(k): [float(q) for q in np.quantile(np.maximum(g.extra, 0), CUANTILES)]
                      for k, g in ga.groupby("franja")}
                  for a, ga in t.assign(extra=t.sube - (t.ext - t.c)).groupby("activo")},
    }


def mirar(t: pd.DataFrame, m: dict) -> pd.DataFrame:
    """Añade las tres probabilidades de «ya se hizo» y la banda del extremo final del día (log, con signo del lado)."""
    fr = t.franja.astype(str)
    out = t.assign(p_hora=fr.map(m["hora"]).to_numpy(float),
                   p_distancia=aplicar(m["distancia"], diseno(t, "distancia")),
                   p_ojos=aplicar(m["ojos"], diseno(t, "ojos")))
    for j, q in enumerate(CUANTILES):
        z = fr.map({k: v[j] for k, v in m["z"].items()}).to_numpy(float)
        out[f"q{int(100 * q)}"] = np.maximum(t.ext.to_numpy(float), t.c.to_numpy(float) + z * t.s.to_numpy(float))
        extra = np.array([m["extra"].get(a, {}).get(f, [np.nan] * 3)[j] for a, f in zip(t.activo, fr)], float)
        out[f"base{int(100 * q)}"] = t.ext.to_numpy(float) + extra
    return out


def empujes(fila: pd.DataFrame, m: dict, n: int = 3) -> list[tuple[str, float]]:
    """Qué detalles movieron más la opinión de `ojos` en una fila (suma de su efecto directo, cerca y por hora)."""
    x = (diseno(fila, "ojos")[0] - np.array(m["ojos"]["mu"])) / np.array(m["ojos"]["sd"]) * np.array(m["ojos"]["b"][1:])
    inicio = (HASTA - DESDE + 1) + 2 * (len(NUDOS) - 1)
    nombres = [*DETALLES, *CERCA, "ap", "r4", "dvwap", "vol_hoy"]
    suma: dict[str, float] = {}
    for nombre, v in zip(nombres, x[inicio:], strict=True):
        suma[nombre] = suma.get(nombre, 0.0) + float(v)
    return sorted(suma.items(), key=lambda kv: -abs(kv[1]))[:n]
