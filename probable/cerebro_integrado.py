"""cerebro-v1 (LAB-59): un solo cerebro que mira el gráfico y todo lo demás y decide qué hacer en cada momento.

Observa en cada decisión (velas que cierran a :15 y :45, sin mirar el futuro):
- el gráfico de 15 min: soportes y resistencias, líneas, figuras, Fibonacci, Gann, RSI, MACD, Bollinger (graficos.py);
- las velas y el volumen: cuerpo, mechas, volumen frente a la misma hora, flujo, VWAP (velas.py);
- el gráfico diario hasta el cierre de ayer: impulso, reversión, tendencia de 50 días, fuerza frente a SPY, cierre en el
  extremo, compresión y ruptura, volatilidad y su régimen (RASGOS_DIARIOS);
- otros mercados: bonos (TLT), oro (GLD), cobre (CPER), amplitud del mercado y SPY en el día;
- eventos y noticias: día de la Fed, puntaje de titulares (solo en vivo).

Decide entre ESPERAR o apostar SUBE/BAJA a uno de cuatro plazos: 2 h, al cierre de hoy, al cierre de mañana o a 5 días.
Para cada plazo lleva una regresión bayesiana que predice el movimiento (en unidades de volatilidad del activo).
Con sus pesos medios calcula la ganancia esperada después de costos en cada plazo y elige la mejor; si ninguna supera
el costo, o si no supera su propia incertidumbre (convicción), espera. Para arriesgar y aprender, un 10 % de las veces que iba a esperar prueba lo que sortea su creencia
(muestreo de Thompson) y lo marca como exploración. Cuando vence cada plazo, aprende
del resultado (con olvido: lo reciente pesa más). Siempre deja además su inclinación (probabilidad de que suba a 2 h)
y las tres cosas del gráfico o del contexto que más empujaron la decisión.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable import graficos, intradia, velas

VERSION = "cerebro-v1"
PLAZOS = {"2 h": None, "al cierre de hoy": 0, "al cierre de mañana": 1, "a 5 días": 5}
HORAS_SESION = 6.5
RASGOS_DIARIOS = ["d_impulso5", "d_dia", "d_fuerza_spy", "d_cierre_extremo", "d_tendencia50", "d_ruptura",
                  "d_vol_regimen", "d_tlt5", "d_gld5", "d_cper5", "d_amplitud"]
NOMBRES_DIARIOS = {"d_impulso5": "impulso de 5 días", "d_dia": "lo que hizo ayer", "d_fuerza_spy": "fuerza frente a SPY (5 días)",
                   "d_cierre_extremo": "ayer cerró en el máximo o mínimo", "d_tendencia50": "tendencia de 50 días",
                   "d_ruptura": "compresión y ruptura diaria", "d_vol_regimen": "volatilidad baja frente a su año",
                   "d_tlt5": "bonos (TLT) 5 días", "d_gld5": "oro (GLD) 5 días", "d_cper5": "cobre (CPER) 5 días",
                   "d_amplitud": "cuántos activos subieron ayer"}
RASGOS = [*velas.TODOS, *graficos.RASGOS, *RASGOS_DIARIOS]
SIN_GRAFICOS = [*velas.TODOS, *RASGOS_DIARIOS]  # ablación: el mismo cerebro sin el análisis técnico
EXPLORA = 0.10  # parte de las veces que, si la evidencia dice esperar, igual prueba lo que su creencia sorteó
OLVIDO = 0.99995  # por dato aprendido en cada plazo (memoria de ~20.000 datos, unos 6 meses de 16 activos)
PREVIA = 2000.0  # precisión de la previa: los pesos parten de cero y solo crecen con evidencia repetida
CONVICCION = 1.0  # solo entra si la ventaja esperada supera el costo Y su propia incertidumbre (1 desvío)
TOPE = 5.0
SEMILLA = 59
# cerebro-v2 (LAB-60): se autocalibra. Por plazo aprende cuánto vale su propia predicción (y = a + β·s, con s la
# predicción hecha ANTES de ver el resultado) y solo entra si el límite bajo de β ya demostró que acierta.
VERSION2 = "cerebro-v2"
PREVIA_CAL = 10.0  # previa escéptica sobre β: empieza en 0 (no confía en sí mismo)
Z_CAL = 1.645  # límite bajo unilateral del 95 %
# cerebro-v3 (LAB-61): jurado de rasgos. Cada rasgo se califica solo, por plazo, con lo que predijo antes del
# resultado; solo votan los que ya demostraron acertar (límite bajo de su β > 0), y sobre su voto común vuelve a
# aplicar la autocalibración de v2.
VERSION3 = "cerebro-v3"
# Datos que no son independientes: decisiones solapadas y 16 activos que se mueven juntos (≈4 independientes).
SOLAPE = {"2 h": 4 * 4.0, "al cierre de hoy": 4 * 4.0, "al cierre de mañana": 8 * 4.0, "a 5 días": 38 * 4.0}


def nombre(k: str) -> str:
    return velas.NOMBRES.get(k) or graficos.NOMBRES.get(k) or NOMBRES_DIARIOS.get(k, k)


@lru_cache(maxsize=8)
def _horario(inicio: int, fin: int) -> pd.DataFrame:
    """Calendario NYSE con margen para los vencimientos al cruzar el año."""
    return mcal.get_calendar("NYSE").schedule(f"{inicio}-01-01", f"{fin + 1}-01-31", tz=intradia.ZONA)


def _sesiones(fechas: pd.Series) -> pd.DataFrame:
    if fechas.dropna().empty:
        return _horario(2024, 2024).iloc[:0]
    return _horario(fechas.min().year, fechas.max().year)


def diario(barras15: pd.DataFrame) -> pd.DataFrame:
    """Agrega solo sesiones NYSE completas, con una vela por intervalo regular de 15 min."""
    t = pd.to_datetime(barras15["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    fecha = t.dt.tz_localize(None).dt.normalize()
    cal = _sesiones(fecha)
    apertura, cierre = fecha.map(cal.market_open), fecha.map(cal.market_close)
    precios = barras15[["high", "low", "close"]]
    ok = np.isfinite(precios).all(axis=1) & (precios > 0).all(axis=1)
    ok &= (t - apertura) % intradia.VELA == pd.Timedelta(0)
    b = precios.assign(fecha=fecha, activo=barras15["symbol"], inicio=t, ok=ok)
    b = b.loc[(t >= apertura) & (t < cierre)].sort_values("inicio")
    d = b.groupby(["activo", "fecha"]).agg(
        high=("high", "max"), low=("low", "min"), close=("close", "last"),
        n=("inicio", "size"), unicos=("inicio", "nunique"), valido=("ok", "all"),
    ).reset_index()
    esperadas = (cal.market_close - cal.market_open) // intradia.VELA
    completa = d.valido & (d.n == d.unicos) & (d.n == d.fecha.map(esperadas))
    return d.loc[completa, ["activo", "fecha", "high", "low", "close"]].reset_index(drop=True)


def rasgos_diarios(d: pd.DataFrame, min_vol: int = 15) -> pd.DataFrame:
    """Rasgos del gráfico diario al cierre de cada día, ya desplazados al día SIGUIENTE (lo que se sabe esa mañana).
    Devuelve activo, fecha (día en que se usan), sigma (volatilidad diaria) y RASGOS_DIARIOS."""
    if d.empty:
        return d[["fecha", "activo"]].reindex(columns=["fecha", "activo", *RASGOS_DIARIOS, "sigma"])
    # La sesión siguiente existe aunque hoy aún no haya cerrado ningún activo.
    sesiones = _sesiones(d.fecha).index
    dias = sesiones[sesiones.searchsorted(d.fecha.min()):sesiones.searchsorted(d.fecha.max(), side="right") + 1]
    c = d.pivot(index="fecha", columns="activo", values="close").reindex(dias)
    h = d.pivot(index="fecha", columns="activo", values="high").reindex(dias)
    lo = d.pivot(index="fecha", columns="activo", values="low").reindex(dias)
    r1, r5 = c.pct_change(fill_method=None), c.pct_change(5, fill_method=None)
    vol = r1.rolling(20, min_periods=min_vol).std()
    rango = (h - lo).replace(0, np.nan)
    comp = rango.rolling(5).mean() / rango.rolling(20).mean()
    pmax, pmin = h.shift(1).rolling(5).max(), lo.shift(1).rolling(5).min()

    def mercado(a: str, cual: pd.DataFrame) -> pd.DataFrame:
        s = (cual[a] / vol[a]) if a in c else pd.Series(0.0, index=c.index)
        return pd.DataFrame({k: s for k in c.columns}, index=c.index)

    amplitud = (r1.gt(0).sum(axis=1) - r1.notna().sum(axis=1) / 2) / (r1.notna().sum(axis=1) / 2).replace(0, np.nan)
    f = {
        "d_impulso5": r5 / vol, "d_dia": r1 / vol,
        "d_fuerza_spy": (r5.sub(r5["SPY"], axis=0) / vol) if "SPY" in c else r5 * 0,
        "d_cierre_extremo": ((c - lo) / rango - 0.5) * 2,
        "d_tendencia50": (c / c.rolling(50, min_periods=40).mean() - 1) / vol,
        "d_ruptura": pd.DataFrame(np.where(c > pmax, 1.0, np.where(c < pmin, -1.0, 0.0)), index=c.index,
                                  columns=c.columns).where(comp < 0.7, 0.0),
        "d_vol_regimen": np.log(vol.rolling(250, min_periods=60).median() / vol),
        "d_tlt5": mercado("TLT", r5), "d_gld5": mercado("GLD", r5), "d_cper5": mercado("CPER", r5),
        "d_amplitud": pd.DataFrame({k: amplitud for k in c.columns}, index=c.index),
        "sigma": vol.where(c.notna()),
    }
    largo = pd.concat({k: v.shift(1) for k, v in f.items()}, axis=1).stack(future_stack=True)  # al día siguiente
    largo.index.names = ["fecha", "activo"]
    out = largo.reset_index()
    out[RASGOS_DIARIOS] = out[RASGOS_DIARIOS].astype(float).clip(-TOPE, TOPE).fillna(0.0)
    return out.loc[np.isfinite(out.sigma) & (out.sigma > 0)]


def objetivos(x: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    """Busca cada cierre por activo y sesión NYSE exacta, sin desplazar etiquetas sobre huecos."""
    x = x.copy()
    cal = _sesiones(x.fecha)
    cierres = d.set_index(["activo", "fecha"]).close
    x["R_2 h"], x["fin_2 h"] = x["r"], x["fin"]
    for plazo, k in PLAZOS.items():
        if k is None:
            continue
        fecha = x.fecha.map(cal.index.to_series().shift(-k))
        clave = pd.MultiIndex.from_arrays([x.activo, fecha])
        cierre = cierres.reindex(clave).to_numpy(float)
        valido = np.isfinite(cierre) & (cierre > 0)
        x[f"R_{plazo}"] = np.where(valido, cierre / x.close.to_numpy() - 1, np.nan)
        x[f"fin_{plazo}"] = fecha.map(cal.market_close).where(valido)
    return x


def preparar(x: pd.DataFrame, d: pd.DataFrame, min_vol: int = 15) -> pd.DataFrame:
    """Une rasgos intradía (velas + gráficos, ya con mercado) con los diarios y los objetivos de cada plazo.
    En vivo `min_vol` es menor porque la vigilancia solo tiene unas semanas de historia (2025+ sellado)."""
    x = x.merge(rasgos_diarios(d, min_vol), on=["activo", "fecha"], how="inner", validate="many_to_one")
    # El cerebro puede escoger 2 h en cualquier decisión. Deben caber en la sesión de hoy (Codex).
    cal = _sesiones(x.fecha)
    t = pd.to_datetime(x.decision, utc=True)
    x = x.loc[(t >= x.fecha.map(cal.market_open) + intradia.VELA)
              & (t + intradia.HORIZONTE <= x.fecha.map(cal.market_close))]
    x = objetivos(x, d)
    return x.sort_values(["decision", "activo"]).reset_index(drop=True)


def escala(plazo: str, sigma: np.ndarray) -> np.ndarray:
    """Volatilidad esperada del plazo a partir de la diaria (2 h ≈ 2/6,5 de sesión)."""
    k = PLAZOS[plazo]
    dias = 2 / HORAS_SESION if k is None else max(k, 0.5)
    return sigma * np.sqrt(dias)


class Cerebro:
    """Una regresión bayesiana por plazo con previa N(0, 1/PREVIA) y olvido; rasgos estandarizados en línea."""

    def __init__(self, nombres: list[str] | None = None, version: str = VERSION, semilla: int = SEMILLA,
                 autocalibra: bool | None = None):
        self.nombres = list(nombres or RASGOS)
        self.version, self.semilla = version, semilla
        self.autocalibra = version in (VERSION2, VERSION3) if autocalibra is None else autocalibra
        self.jurado = version == VERSION3
        q = len(self.nombres)
        # Estadísticas por rasgo y plazo (con olvido): n, Σz, Σy, Σz², Σzy, Σy².
        self.J = {k: np.zeros((6, q)) for k in PLAZOS}
        self.M = {k: np.diag([1e-3, PREVIA_CAL]) for k in PLAZOS}  # calibración y = a + β·s (ecuaciones normales)
        self.v = {k: np.zeros(2) for k in PLAZOS}
        self.ruido_cal = {k: 1.0 for k in PLAZOS}
        p = len(self.nombres) + 1
        self.A = {k: PREVIA * np.eye(p) for k in PLAZOS}
        self.b = {k: np.zeros(p) for k in PLAZOS}
        self.ruido = {k: 1.0 for k in PLAZOS}
        self.media = np.zeros(p - 1)
        self.var = np.ones(p - 1)
        self.vistos = 0.0
        self.n = {k: 0 for k in PLAZOS}

    def _z(self, m: np.ndarray) -> np.ndarray:
        z = (np.nan_to_num(m) - self.media) / np.sqrt(self.var + 1e-12)
        return np.column_stack([np.ones(len(z)), np.clip(z, -TOPE, TOPE)])

    def _estandarizar(self, m: np.ndarray) -> None:
        m = np.nan_to_num(m)
        for fila in m:  # media y varianza con olvido lento
            self.vistos = min(self.vistos + 1, 20000)
            a = 1 / self.vistos
            d = fila - self.media
            self.media += a * d
            self.var = (1 - a) * self.var + a * d * d

    def pesos(self, plazo: str) -> np.ndarray:
        return np.linalg.solve(self.A[plazo], self.b[plazo])

    def muestra(self, plazo: str, rng: np.random.Generator) -> np.ndarray:
        mu = self.pesos(plazo)
        L = np.linalg.cholesky(np.linalg.inv(self.A[plazo]) * self.ruido[plazo])
        return mu + L @ rng.standard_normal(len(mu))

    def aprender(self, m: np.ndarray, y: np.ndarray, plazo: str) -> None:
        if not len(m):
            return
        self._estandarizar(m)
        z = self._z(m)
        y = np.clip(y, -TOPE, TOPE)
        f = OLVIDO ** len(y)
        p = z.shape[1]
        self.A[plazo] = f * (self.A[plazo] - PREVIA * np.eye(p)) + PREVIA * np.eye(p) + z.T @ z
        self.b[plazo] = f * self.b[plazo] + z.T @ y
        resid = y - z @ self.pesos(plazo)
        self.ruido[plazo] = 0.99 * self.ruido[plazo] + 0.01 * float(np.mean(resid ** 2))
        self.n[plazo] += len(y)

    def juzgar(self, z: np.ndarray, y: np.ndarray, plazo: str) -> None:
        """Cada rasgo aprende, por separado, cuánto explica el resultado (regresión simple con olvido)."""
        ok = np.isfinite(y)
        z, y = z[ok, 1:], np.clip(y[ok], -TOPE, TOPE)
        if not len(y):
            return
        f = OLVIDO ** len(y)
        nuevo = np.vstack([np.full(z.shape[1], len(y)), z.sum(0), np.full(z.shape[1], y.sum()), (z * z).sum(0),
                           (z * y[:, None]).sum(0), np.full(z.shape[1], (y * y).sum())])
        self.J[plazo] = f * self.J[plazo] + nuevo

    def veredicto(self, plazo: str) -> tuple[np.ndarray, np.ndarray]:
        """(β de cada rasgo, límite bajo con datos no independientes). Sin datos: β 0 y límite −inf."""
        n, sz, sy, szz, szy, syy = self.J[plazo]
        with np.errstate(invalid="ignore", divide="ignore"):
            vz = szz - sz * sz / n
            beta = (szy - sz * sy / n) / (vz + PREVIA_CAL)
            resid = (syy - sy * sy / n) - beta * (szy - sz * sy / n)
            se = np.sqrt(np.maximum(resid, 0) / np.maximum(n - 2, 1) / (vz + PREVIA_CAL) * SOLAPE[plazo])
        beta = np.where(n > 30, np.nan_to_num(beta), 0.0)
        return beta, np.where(n > 30, np.nan_to_num(beta - Z_CAL * se, nan=-np.inf), -np.inf)

    def voto_jurado(self, z: np.ndarray, plazo: str) -> tuple[np.ndarray, np.ndarray]:
        """Predicción = promedio de lo que dicen los rasgos que ya demostraron acertar; y cuáles votaron."""
        beta, bajo = self.veredicto(plazo)
        sel = bajo > 0
        if not sel.any():
            return np.zeros(len(z)), sel
        return (z[:, 1:][:, sel] * beta[sel]).mean(1), sel

    def calibrar(self, s: np.ndarray, y: np.ndarray, plazo: str) -> None:
        """Aprende cuánto vale su predicción s (hecha antes del resultado) para explicar el resultado y."""
        ok = np.isfinite(s) & np.isfinite(y)
        s, y = s[ok], np.clip(y[ok], -TOPE, TOPE)
        if not len(s):
            return
        u = np.column_stack([np.ones(len(s)), s])
        f = OLVIDO ** len(s)
        previa = np.diag([1e-3, PREVIA_CAL])
        self.M[plazo] = f * (self.M[plazo] - previa) + previa + u.T @ u
        self.v[plazo] = f * self.v[plazo] + u.T @ y
        resid = y - u @ np.linalg.solve(self.M[plazo], self.v[plazo])
        self.ruido_cal[plazo] = 0.99 * self.ruido_cal[plazo] + 0.01 * float(np.mean(resid ** 2))

    def calibracion(self, plazo: str) -> tuple[float, float, float]:
        """(a, β, límite bajo de β): cuánto de su predicción se cumple de verdad, con datos no independientes."""
        a, beta = np.linalg.solve(self.M[plazo], self.v[plazo])
        se = np.sqrt(np.linalg.inv(self.M[plazo])[1, 1] * self.ruido_cal[plazo] * SOLAPE[plazo])
        return float(a), float(beta), float(beta - Z_CAL * se)

    def a_dict(self) -> dict:
        return {"version": self.version, "semilla": self.semilla, "nombres": list(self.nombres),
                "A": {k: v.tolist() for k, v in self.A.items()}, "b": {k: v.tolist() for k, v in self.b.items()},
                "ruido": dict(self.ruido), "media": self.media.tolist(), "var": self.var.tolist(),
                "vistos": self.vistos, "n": dict(self.n), "autocalibra": self.autocalibra,
                "M": {k: v.tolist() for k, v in self.M.items()}, "v": {k: v.tolist() for k, v in self.v.items()},
                "ruido_cal": dict(self.ruido_cal), "J": {k: v.tolist() for k, v in self.J.items()}}

    @classmethod
    def de_dict(cls, d: dict) -> Cerebro:
        c = cls(d["nombres"], d.get("version", VERSION), d.get("semilla", SEMILLA), autocalibra=d.get("autocalibra"))
        if "M" in d:
            c.M = {k: np.array(v) for k, v in d["M"].items()}
            c.v = {k: np.array(v) for k, v in d["v"].items()}
            c.ruido_cal = dict(d["ruido_cal"])
        if "J" in d:
            c.J = {k: np.array(v) for k, v in d["J"].items()}
        c.A = {k: np.array(v) for k, v in d["A"].items()}
        c.b = {k: np.array(v) for k, v in d["b"].items()}
        c.ruido, c.media, c.var = dict(d["ruido"]), np.array(d["media"]), np.array(d["var"])
        c.vistos, c.n = d["vistos"], dict(d["n"])
        return c


def _rng(c: Cerebro, t) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.blake2b(f"{c.semilla}|{c.version}|{t}".encode(),
                                                                 digest_size=8).digest(), "little"))


def decidir(c: Cerebro, x: pd.DataFrame, t, costo: np.ndarray) -> pd.DataFrame:
    """Decisiones para las filas de un mismo instante: plazo, dirección (0 = esperar), ganancia esperada (pb),
    inclinación P(sube a 2 h) y por qué (los tres rasgos que más empujaron)."""
    rng = _rng(c, t)
    rasgos = x[c.nombres].to_numpy(float)
    z = c._z(rasgos)
    sigma = x["sigma"].to_numpy(float)
    n = len(x)
    costo = np.asarray(costo, float)
    if (costo.shape != (n,) or not np.isfinite(costo).all() or (costo < 0).any()
            or not np.isfinite(rasgos).all() or not np.isfinite(sigma).all() or (sigma <= 0).any()):
        raise ValueError("Costo, escala o rasgos inválidos")
    medias = {} if c.jurado else {k: c.pesos(k) for k in PLAZOS}
    alternativas = {}

    def elegir(pesos: dict, exigir: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        mejor, plazo, dirv = np.full(n, -np.inf), np.array([""] * n, dtype=object), np.zeros(n, int)
        for k, w in pesos.items():
            mu_pb = (z @ w) * escala(k, sigma)
            neto = np.abs(mu_pb) - costo
            if exigir:  # convicción: la ventaja tiene que superar también su incertidumbre
                sd = np.sqrt(np.einsum("ij,jk,ik->i", z, np.linalg.inv(c.A[k]), z) * c.ruido[k]) * escala(k, sigma)
                alternativas[k] = (mu_pb, sd, neto)
                neto = np.where(neto > CONVICCION * sd, neto, -np.inf)
            sel = neto > mejor
            mejor[sel], plazo[sel], dirv[sel] = neto[sel], k, np.sign(mu_pb[sel]).astype(int)
        dirv[mejor <= 0] = 0
        return mejor, plazo, dirv

    pred = {f"s_{k}": (c.voto_jurado(z, k)[0] if c.jurado else z @ medias[k]) for k in PLAZOS}  # lo que predice ahora, para calibrarse cuando venza
    if c.autocalibra:
        return _decidir_calibrado(c, x, z, sigma, costo, pred)
    # Con evidencia: los pesos medios. Si dicen esperar, a veces (EXPLORA) prueba lo que sorteó su creencia.
    _mejor, plazo, dirv = elegir(medias, True)
    _, plazo_s, dir_s = elegir({k: c.muestra(k, rng) for k in PLAZOS}, False)
    explora = (dirv == 0) & (dir_s != 0) & (rng.random(n) < EXPLORA)
    plazo, dirv = np.where(explora, plazo_s, plazo), np.where(explora, dir_s, dirv)
    esperado = np.zeros(n)
    for k in PLAZOS:
        sel = (plazo == k) & (dirv != 0)
        esperado[sel] = alternativas[k][0][sel] * dirv[sel] - costo[sel]
    w2 = medias["2 h"]
    media2 = z @ w2
    sd2 = np.sqrt(np.maximum(c.ruido["2 h"], 1e-6))
    from math import erf
    p_sube = np.array([0.5 * (1 + erf(v / (sd2 * np.sqrt(2)))) for v in media2])
    out = pd.DataFrame({"dir": dirv, "plazo": np.where(dirv != 0, plazo, "esperar"), "explora": explora,
                        "esperado_pb": 1e4 * esperado,
                        "p_sube_2h": p_sube, "porque": _porque(c, z, plazo, dirv), **pred}, index=x.index)
    for k, (media, sd, neto) in alternativas.items():  # alternativas por plazo, para auditar (Codex)
        out[f"media_{k}"], out[f"sd_{k}"], out[f"neto_{k}"] = media, sd, neto
    return out


def _porque(c: Cerebro, z: np.ndarray, plazo: np.ndarray, dirv: np.ndarray) -> list[str]:
    porque = []
    for i in range(len(z)):
        if dirv[i] == 0:
            porque.append("")
            continue
        if c.jurado:
            beta, bajo = c.veredicto(plazo[i])
            aporte = np.where(bajo > 0, z[i, 1:] * beta, 0.0) * dirv[i]
        else:
            aporte = z[i, 1:] * c.pesos(plazo[i])[1:] * dirv[i]
        top = np.argsort(-aporte)[:3]
        porque.append("; ".join(nombre(c.nombres[j]) for j in top if aporte[j] > 0))
    return porque


def _decidir_calibrado(c: Cerebro, x: pd.DataFrame, z: np.ndarray, sigma: np.ndarray, costo: np.ndarray,
                       pred: dict) -> pd.DataFrame:
    """cerebro-v2: solo cuenta la parte de su predicción que ya demostró cumplirse (límite bajo de β); sin exploración."""
    from scipy.stats import norm
    n = len(x)
    mejor, plazo, dirv = np.zeros(n), np.array(["esperar"] * n, dtype=object), np.zeros(n, int)
    for k in PLAZOS:
        _, beta, bajo = c.calibracion(k)
        s = pred[f"s_{k}"]
        neto = max(bajo, 0.0) * np.abs(s) * escala(k, sigma) - costo
        # Guardar la evidencia en el momento de la decisión, antes de recalibrarse.
        pred[f"beta_{k}"], pred[f"limite_{k}"] = beta, bajo
        pred[f"neto_pb_{k}"] = neto * 1e4
        sel = neto > mejor
        mejor[sel], plazo[sel], dirv[sel] = neto[sel], k, np.sign(s[sel]).astype(int)
    a, beta, _ = c.calibracion("2 h")
    p_sube = norm.cdf((a + beta * pred["s_2 h"]) / np.sqrt(max(c.ruido_cal["2 h"], 1e-6)))
    porque = _porque(c, z, plazo, dirv)
    calibrado = any(pred[f"limite_{k}"] > 0 for k in PLAZOS)
    for i in np.flatnonzero(dirv == 0):
        porque[i] = ("El margen calibrado no cubre el costo" if calibrado
                     else "Ningún plazo tiene un límite inferior de calibración positivo")
    return pd.DataFrame({"dir": dirv, "plazo": plazo, "explora": np.zeros(n, bool), "esperado_pb": 1e4 * mejor,
                         "p_sube_2h": p_sube, "porque": porque, **pred}, index=x.index)


def recorrer(x: pd.DataFrame, c: Cerebro) -> pd.DataFrame:
    """Decide en orden de reloj y aprende de cada plazo cuando vence (aprende antes de decidir en empates)."""
    if x.empty:
        return pd.DataFrame(index=x.index)
    dec = pd.to_datetime(x["decision"], utc=True)
    if dec.isna().any() or not x.index.is_unique or x.assign(decision=dec).duplicated(["activo", "decision"]).any():
        raise ValueError("Decisiones sin fecha o duplicadas")
    costo = x["activo"].map(intradia.costo_ida_vuelta).to_numpy(float)
    m = x[c.nombres].to_numpy(float)
    sigma = x["sigma"].to_numpy(float)
    eventos = []
    for k in PLAZOS:
        R = x[f"R_{k}"].to_numpy(float)
        fin = pd.to_datetime(x[f"fin_{k}"], utc=True)
        ok = np.isfinite(R) & fin.notna().to_numpy() & np.isfinite(sigma) & (sigma > 0)
        if (ok & ((fin <= dec).to_numpy() | (R <= -1))).any():
            raise ValueError(f"Vencimiento o retorno inválido en {k}")
        eventos.append(pd.DataFrame({"t": fin[ok].to_numpy(), "tipo": 0, "plazo": k, "fila": np.flatnonzero(ok)}))
    eventos.append(pd.DataFrame({"t": dec.to_numpy(), "tipo": 1, "plazo": "", "fila": np.arange(len(x))}))
    ev = pd.concat(eventos, ignore_index=True).sort_values(["t", "tipo", "plazo", "fila"], kind="mergesort")
    partes = []
    hecha = {k: np.full(len(x), np.nan) for k in PLAZOS}  # predicción guardada al decidir
    for (t, tipo, plazo), g in ev.groupby(["t", "tipo", "plazo"], sort=False):
        filas = g.fila.to_numpy()
        if tipo == 0:
            y = x[f"R_{plazo}"].to_numpy(float)[filas] / escala(plazo, sigma[filas])
            c.calibrar(hecha[plazo][filas], y, plazo)  # primero: ¿cuánto valió lo que predije?
            if c.jurado:
                c.juzgar(c._z(m[filas]), y, plazo)
            c.aprender(m[filas], y, plazo)
        else:
            d = decidir(c, x.iloc[filas], t, costo[filas])
            for k in PLAZOS:
                hecha[k][filas] = d[f"s_{k}"].to_numpy()
            partes.append(d)
    return pd.concat(partes).reindex(x.index)
