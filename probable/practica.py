"""Práctica de predicciones (LAB-PR1, protocolo en investigacion/LAB_PR1.md). Rivera, 23-dic-2026: que PROBABLE practique
en todos los activos y plazos que pueda, aprenda y suba su porcentaje de acierto.

Practicar no es operar: cada predicción se escribe antes, se califica cuando vence y enseña. No cuesta dinero ni abre nada.

Tres veces por sesión y para cada activo responde dos preguntas en cinco plazos: ¿sube o baja? y ¿le gana a la media de su
grupo? Un solo modelo por pregunta y plazo (regresión con memoria que se desvanece), compartido por todos los activos: así
lo aprendido en uno sirve para los demás.

Además del modelo practica cada herramienta de la teoría de gráficos por su cuenta (medias, MACD, RSI, Ichimoku, Fibonacci,
Gann, velas, líneas de tendencia, canales, figuras…), en velas de 30 minutos y diarias, y cada una lleva su propio acierto por
activo y plazo. El modelo las escucha a todas y aprende a cuáles hacer caso. Funciones puras, sin red ni archivos."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import estrategias_diarias, indicadores_tv, lineas

# Fijados sin mirar cómo les fue: grandes del S&P 500 a fines de 2015 y fondos que ya existían.
ACCIONES = ("AMZN", "GOOGL", "XOM", "JNJ", "GE", "WFC", "JPM", "PG", "PFE", "T", "VZ", "KO", "CVX", "HD", "DIS", "MRK", "PEP", "INTC",
            "CSCO", "ORCL", "C", "BAC", "IBM", "GILD", "AMGN", "CMCSA", "UNH", "V", "WMT", "MMM", "SLB")
FONDOS = ("SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "XLI", "XLP", "XLU", "XLY", "XLB", "EEM", "EFA", "TLT", "IEF", "GLD", "SLV", "USO")
VELAS = 13  # de 30 minutos por sesión
MOMENTOS = {1: "10:30", 5: "12:30", 9: "14:30"}  # vela que acaba de cerrar → hora de Nueva York
PLAZOS = ("1 hora", "cierre", "1 día", "3 días", "5 días")
DIAS = {"1 hora": 0, "cierre": 0, "1 día": 1, "3 días": 3, "5 días": 5}
PREGUNTAS = ("sube", "gana")  # ¿sube? / ¿le gana a la media de su grupo?
MEDIDAS = ("constante", "día", "día vs grupo", "última hora", "última hora vs grupo", "hueco", "ayer", "ayer vs grupo", "5 días", "5 días vs grupo",
          "20 días", "20 días vs grupo", "lugar en 20 días", "tendencias a favor", "SPY hoy", "día vs grupo en la tarde")
FIGURAS = tuple(f for f in lineas.FIGURAS if f != "vwap")
TRADINGVIEW = tuple(i for i in indicadores_tv.INDICADORES if i not in estrategias_diarias.ESTRATEGIAS)
GRAFICOS = (*estrategias_diarias.ESTRATEGIAS, *(f"figura {f}" for f in FIGURAS), *TRADINGVIEW)
HERRAMIENTAS = tuple(f"{m} · {g}" for m in ("30 min", "diario") for g in GRAFICOS)
RASGOS = (*MEDIDAS, *HERRAMIENTAS)
DUDA = 250.0  # en sesiones: cuánto hay que ver para creerse un patrón (un año, porque son muchos a la vez)
OLVIDO = 0.999  # por sesión: media vida de ~3 años
MINIMO = 10  # activos con dato para que valga la media del grupo


@dataclass
class Datos:
    """Precios por sesión × vela de 30 min × activo. ap: apertura de la vela; ci: su cierre. NaN si no hay."""

    fechas: list[str]
    activos: tuple[str, ...]
    grupo: np.ndarray  # número de grupo de cada activo
    ap: np.ndarray
    ci: np.ndarray
    mx: np.ndarray
    mn: np.ndarray
    vol: np.ndarray


def _menos_grupo(x: np.ndarray, grupo: np.ndarray) -> np.ndarray:
    """Resta la media del grupo en el último eje; NaN si el grupo tiene pocos datos."""
    out = np.full(x.shape, np.nan)
    for g in np.unique(grupo):
        q = grupo == g
        n = np.isfinite(x[..., q]).sum(-1, keepdims=True)
        media = np.nansum(x[..., q], -1, keepdims=True) / np.maximum(n, 1)
        out[..., q] = np.where(n >= MINIMO, x[..., q] - media, np.nan)
    return out


def _ultimo(ci: np.ndarray) -> np.ndarray:
    """Cierre de cada sesión: el de su última vela con dato (las sesiones cortas tienen menos)."""
    B = ci.shape[1]
    hay = np.isfinite(ci)
    i = B - 1 - hay[:, ::-1].argmax(1)
    c = np.take_along_axis(ci, i[:, None], 1)[:, 0]
    return np.where(hay.any(1), c, np.nan)


def leer_grafico(b: pd.DataFrame) -> np.ndarray:
    """[vela, herramienta]: +1 sube, −1 baja, 0 calla, al cierre de cada vela. b: open, high, low, close, volume de un activo."""
    if len(b) < 2:
        return np.zeros((len(b), len(GRAFICOS)))
    e = estrategias_diarias.senales(b)[list(estrategias_diarias.ESTRATEGIAS)].to_numpy(float)
    f = np.zeros((len(b), len(FIGURAS)))
    for o in lineas.senales(b.open, b.high, b.low, b.close):
        if o.figura in FIGURAS:
            f[o.k : o.k + lineas.VIGENCIA, FIGURAS.index(o.figura)] = o.dir
    # Los avisos de TradingView suenan en una sola vela: valen las mismas velas que una figura.
    tv = np.column_stack([indicadores_tv.calcular(i, b).aviso.replace(0, np.nan).ffill(limit=lineas.VIGENCIA - 1).fillna(0) for i in TRADINGVIEW])
    return np.hstack([e, f, tv])


def _marco(o, h, lo, c, v) -> tuple[pd.DataFrame, np.ndarray]:
    hay = np.isfinite(o) & np.isfinite(c) & np.isfinite(h) & np.isfinite(lo)
    return pd.DataFrame({"open": o[hay], "high": h[hay], "low": lo[hay], "close": c[hay], "volume": np.nan_to_num(v[hay])}), hay


def graficos(d: Datos, diarias: dict[str, pd.DataFrame] | None = None) -> np.ndarray:
    """[sesión, momento, activo, herramienta]. En 30 minutos lee hasta la vela que acaba de cerrar; en diario, hasta ayer.
    diarias: por activo, velas diarias con índice de fecha (texto); si no vienen se arman con las de 30 minutos."""
    S, B, A = d.ap.shape
    G = len(GRAFICOS)
    out = np.zeros((S, len(MOMENTOS), A, 2 * G))
    cierre = _ultimo(d.ci)
    for a, nombre in enumerate(d.activos):
        b, hay = _marco(*(x[..., a].reshape(-1) for x in (d.ap, d.mx, d.mn, d.ci, d.vol)))
        t = np.zeros((S * B, G))
        t[hay] = leer_grafico(b)
        out[:, :, a, :G] = t.reshape(S, B, G)[:, list(MOMENTOS)]
        if diarias is None:
            with np.errstate(all="ignore"):
                q = np.isfinite(d.mx[..., a]).any(1)
                alto, bajo = (np.where(q, f(np.where(np.isfinite(x[..., a]), x[..., a], v), axis=1), np.nan) for f, x, v in ((np.max, d.mx, -np.inf), (np.min, d.mn, np.inf)))
            b, hay = _marco(d.ap[:, 0, a], alto, bajo, cierre[:, a], np.nansum(d.vol[..., a], 1))
            fechas = np.array(d.fechas)[hay]
        elif nombre in diarias:
            b = diarias[nombre]
            fechas = b.index.to_numpy().astype(str)
            b = b.reset_index(drop=True)
        else:
            continue
        t = leer_grafico(b)
        i = np.searchsorted(fechas, np.array(d.fechas), side="left") - 1  # la última diaria terminada antes de esta sesión
        out[:, :, a, G:] = np.where((i >= 0)[:, None], t[np.maximum(i, 0)] if len(t) else 0.0, 0.0)[:, None]
    return out


def rasgos(d: Datos, diarias: dict[str, pd.DataFrame] | None = None) -> np.ndarray:
    """[sesión, momento, activo, rasgo]. Solo usa velas ya cerradas en el momento y sesiones anteriores."""
    S, _, A = d.ap.shape
    cierre = _ultimo(d.ci)
    ln = np.log(cierre)

    def antes(n: int) -> np.ndarray:  # ln del cierre de hace n sesiones (1 = ayer)
        return np.vstack([np.full((min(n, S), A), np.nan), ln[: max(S - n, 0)]])

    r1 = antes(1) - antes(2)
    sigma = np.full((S, A), np.nan)
    for s in range(22, S):
        v = r1[s - 19 : s + 1]
        sigma[s] = np.where(np.isfinite(v).sum(0) >= 15, np.nanstd(np.where(np.isfinite(v), v, np.nan), axis=0) if np.isfinite(v).any() else np.nan, np.nan)
    sigma = np.where(sigma > 0, sigma, np.nan)
    X = np.full((S, len(MOMENTOS), A, len(MEDIDAS)), np.nan)
    spy = d.activos.index("SPY")
    apertura = np.log(d.ap[:, 0])
    maxi = np.full((S, A), np.nan)
    mini = maxi.copy()
    for s in range(21, S):
        with np.errstate(all="ignore"):
            maxi[s], mini[s] = np.max(ln[s - 20 : s], axis=0), np.min(ln[s - 20 : s], axis=0)
    for j, b in enumerate(MOMENTOS):
        ahora = np.log(d.ci[:, b])
        fr = np.sqrt((b + 1) / VELAS)
        dia = (ahora - apertura) / (sigma * fr)
        hora = (ahora - np.log(d.ap[:, b - 1])) / (sigma * np.sqrt(2 / VELAS))
        hueco = (apertura - antes(1)) / sigma
        cinco = (ahora - antes(5)) / (sigma * np.sqrt(5))
        veinte = (ahora - antes(20)) / (sigma * np.sqrt(20))
        arriba, abajo = np.fmax(maxi, ahora), np.fmin(mini, ahora)
        lugar = 2 * (ahora - abajo) / np.where(arriba > abajo, arriba - abajo, np.nan) - 1
        favor = (np.sign(dia) + np.sign(hora) + np.sign(cinco) + np.sign(veinte)) / 4

        def g(x: np.ndarray) -> np.ndarray:
            return _menos_grupo(x, d.grupo)

        f = [np.ones((S, A)), dia, g(dia), hora, g(hora), hueco, r1 / sigma, g(r1 / sigma), cinco, g(cinco), veinte, g(veinte), lugar, favor,
             np.repeat(dia[:, [spy]], A, 1), g(dia) * (b / 5 - 1)]
        X[:, j] = np.clip(np.stack(f, -1), -3, 3)
    X = np.concatenate([X, graficos(d, diarias)], -1)
    X[~np.isfinite(X).all(-1)] = np.nan
    return X


def resultados(d: Datos) -> np.ndarray:
    """[sesión, momento, activo, plazo]: rendimiento desde la apertura de la vela siguiente a la decisión."""
    S, B, A = d.ap.shape
    cierre = _ultimo(d.ci)
    R = np.full((S, len(MOMENTOS), A, len(PLAZOS)), np.nan)
    for j, b in enumerate(MOMENTOS):
        e = d.ap[:, b + 1]
        if b + 3 < B:
            R[:, j, :, 0] = d.ap[:, b + 3] / e - 1
        R[:, j, :, 1] = cierre / e - 1
        for h, n in ((2, 1), (3, 3), (4, 5)):
            R[:-n, j, :, h] = e[n:] / e[:-n] - 1
    return R


def verdad(d: Datos, R: np.ndarray) -> np.ndarray:
    """[..., plazo, pregunta]: +1 / −1 (NaN si no se sabe o empató)."""
    rel = np.stack([_menos_grupo(R[..., h], d.grupo) for h in range(R.shape[-1])], -1)
    y = np.stack([np.sign(R), np.sign(rel)], -1)
    return np.where(y == 0, np.nan, y)


class Maestro:
    """Un modelo por plazo × pregunta. Cada sesión pesa como una observación: sus activos se mueven juntos."""

    def __init__(self, F: int = len(RASGOS)):
        self.A = np.zeros((len(PLAZOS), len(PREGUNTAS), F, F))
        self.b = np.zeros((len(PLAZOS), len(PREGUNTAS), F))
        self.sesiones = np.zeros((len(PLAZOS), len(PREGUNTAS)))

    def pesos(self) -> np.ndarray:
        F = self.A.shape[-1]
        return np.linalg.solve(self.A + DUDA * np.eye(F), self.b[..., None])[..., 0]

    def predecir(self, X: np.ndarray) -> np.ndarray:
        """Probabilidad de «sí»: [..., plazo, pregunta]."""
        return np.clip(0.5 + np.einsum("...f,hqf->...hq", X, self.pesos()), 0.05, 0.95)

    def aprender(self, h: int, X: np.ndarray, y: np.ndarray) -> None:
        """Una sesión ya vencida. X: [n, F]; y: [n, pregunta] en ±1."""
        for q in range(len(PREGUNTAS)):
            v = np.isfinite(y[:, q]) & np.isfinite(X).all(-1)
            if v.sum() < MINIMO:
                continue
            Z, t = X[v], y[v, q] / 2
            self.A[h, q] = OLVIDO * self.A[h, q] + Z.T @ Z / len(Z)
            self.b[h, q] = OLVIDO * self.b[h, q] + Z.T @ t / len(Z)
            self.sesiones[h, q] += 1

    def estado(self) -> dict:
        return {"A": np.round(self.A, 5).tolist(), "b": np.round(self.b, 5).tolist(), "sesiones": self.sesiones.tolist(), "rasgos": list(RASGOS)}

    @classmethod
    def desde(cls, e: dict) -> Maestro:
        if tuple(e["rasgos"]) != RASGOS:
            raise ValueError("la memoria de la práctica es de otra versión de rasgos")
        m = cls()
        m.A, m.b, m.sesiones = (np.array(e[k], float) for k in ("A", "b", "sesiones"))
        return m


def practicar(X: np.ndarray, Y: np.ndarray) -> tuple[np.ndarray, Maestro]:
    """Vive las sesiones en orden: aprende solo de lo que ya venció ayer y recién entonces predice hoy."""
    S = len(X)
    P, m = np.full(Y.shape, np.nan), Maestro()
    for s in range(S):
        for h, n in enumerate(DIAS[p] for p in PLAZOS):
            v = s - 1 - n
            if v >= 0:
                m.aprender(h, X[v].reshape(-1, X.shape[-1]), Y[v, :, :, h].reshape(-1, len(PREGUNTAS)))
        P[s] = m.predecir(X[s])
    P[~np.isfinite(X).all(-1)] = np.nan
    return P, m
