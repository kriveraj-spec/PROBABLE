"""Gimnasio a ciegas del cerebro (LAB-64): el cerebro revive la historia de aprendizaje miles de veces, en mundos
remuestreados, sin saber qué viene; decide antes de ver cada resultado, aprende en línea y, entre corrida y corrida,
aprende QUÉ forma de aprender funciona (cuánto olvidar, cuánto desconfiar, qué mirar, cuándo esperar).

Lo que aprende entre corridas nunca ve 2022 en adelante: el gimnasio solo usa sesiones anteriores a `CORTE`. La
verificación recorre 2016–2024 en orden de reloj una sola vez con lo elegido. 2025+ sigue sellado.

Motor rápido y sin pandas en el bucle: rasgos estandarizados con media y desvío del tramo de aprendizaje, regresión
bayesiana por plazo con olvido (la misma de `cerebro_integrado`), aprendizaje por sesión y resultados que llegan
con su retraso real (2 h y cierre de hoy al terminar la sesión, mañana una sesión después, 5 días cinco después).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import cerebro_integrado as cb
from probable import graficos, intradia, velas

CORTE = pd.Timestamp("2022-01-01")  # el gimnasio no ve nada desde aquí
PLAZOS = list(cb.PLAZOS)
RETRASO = np.array([0 if k is None else k for k in cb.PLAZOS.values()])  # sesiones hasta saber el resultado
TOPE = cb.TOPE
BLOQUE = 20  # sesiones seguidas por bloque del mundo remuestreado
BLOQUES = 25  # bloques por corrida (≈ 2 años de historia)
CALENTAR = 100  # sesiones de cada corrida que no cuentan para la nota (todavía no sabe nada)
ACTIVOS_POR_MUNDO = 8
CONSISTENCIA = 0.9  # un rasgo es «robusto» si su signo se repite en ≥ 90 % de los mundos en ≥ 2 plazos
MIN_ROBUSTOS = 300  # corridas antes de fijar la lista de rasgos robustos

CONJUNTOS = {
    "todo": cb.RASGOS,
    "sin gráficos": cb.SIN_GRAFICOS,
    "solo gráficos": graficos.RASGOS,
    "velas y volumen": velas.TODOS,
    "gráfico diario": cb.RASGOS_DIARIOS,
}
OLVIDOS = [0.9999, 0.99995, 0.99999, 1.0]
PREVIAS = [200.0, 2000.0, 20000.0]
UMBRALES = [0.0, 1.0, 3.0]  # exige ventaja esperada > costo × (1 + umbral)
DEFECTO = ("todo", 0.99995, 2000.0, 0.0)  # cerebro-v1 sin exploración: la referencia


@dataclass
class Datos:
    F: np.ndarray  # rasgos estandarizados (n × q)
    Y: np.ndarray  # resultado en desvíos del plazo (n × 4), nan si no hay
    R: np.ndarray  # retorno del plazo (n × 4)
    E: np.ndarray  # escala del plazo (n × 4)
    costo: np.ndarray
    sesion: np.ndarray  # número de sesión en orden de reloj
    activo: np.ndarray  # número de activo
    fechas: np.ndarray  # fecha de cada sesión
    activos: list[str]
    nombres: list[str]
    filas: list[np.ndarray]  # filas de cada sesión
    plazos: list[str] = None  # nombres de los plazos (columnas de Y, R, E)
    retraso: np.ndarray = None  # sesiones hasta conocer el resultado de cada plazo
    conjuntos: dict = None  # formas de mirar: nombre → lista de rasgos

    def __post_init__(self):
        self.plazos = list(self.plazos or PLAZOS)
        self.retraso = np.asarray(RETRASO if self.retraso is None else self.retraso)
        self.conjuntos = dict(self.conjuntos or CONJUNTOS)


def matrices(x: pd.DataFrame, nombres: list[str] | None = None) -> Datos:
    """Prepara todo una vez. La media y el desvío salen solo del tramo de aprendizaje (antes de CORTE)."""
    nombres = list(nombres or cb.RASGOS)
    x = x.sort_values(["decision", "activo"]).reset_index(drop=True)
    fecha = pd.to_datetime(x.fecha)
    m = x[nombres].to_numpy(float)
    aprende = (fecha < CORTE).to_numpy()
    mu = np.nanmean(m[aprende], axis=0)
    sd = np.nanstd(m[aprende], axis=0)
    sd = np.where(np.isfinite(sd) & (sd > 0), sd, 1.0)
    F = np.clip(np.nan_to_num((m - np.nan_to_num(mu)) / sd), -TOPE, TOPE).astype(np.float32)
    sigma = x.sigma.to_numpy(float)
    R = np.column_stack([x[f"R_{k}"].to_numpy(float) for k in PLAZOS])
    E = np.column_stack([cb.escala(k, sigma) for k in PLAZOS])
    Y = np.clip(R / E, -TOPE, TOPE)
    Y[~np.isfinite(Y)] = np.nan
    fechas, sesion = np.unique(fecha.to_numpy(), return_inverse=True)
    activos, activo = np.unique(x.activo.to_numpy(), return_inverse=True)
    costo = x.activo.map(intradia.costo_ida_vuelta).to_numpy(float)
    orden = np.argsort(sesion, kind="stable")
    cortes = np.searchsorted(sesion[orden], np.arange(len(fechas) + 1))
    filas = [orden[cortes[i]:cortes[i + 1]] for i in range(len(fechas))]
    return Datos(F, Y, R, E, costo, sesion, activo, fechas, list(activos), nombres, filas)


def columnas(d: Datos, conjunto: str, robustos: list[str] | None = None) -> np.ndarray:
    lista = robustos if conjunto == "robustos" else d.conjuntos[conjunto]
    return np.array([d.nombres.index(n) for n in lista if n in d.nombres], int)


def vivir(d: Datos, sesiones: np.ndarray, cols: np.ndarray, olvido: float, previa: float,
          activos: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Recorre las sesiones en el orden dado: predice cada sesión con lo aprendido hasta antes y aprende cuando el
    resultado ya se conocería. Devuelve (filas, predicciones n × 4 en desvíos del plazo)."""
    p = len(cols) + 1
    P = previa * np.eye(p)
    q = len(d.plazos)
    A = [P.copy() for _ in range(q)]
    b = [np.zeros(p) for _ in range(q)]
    W = np.zeros((p, q))
    pend = [deque() for _ in range(q)]
    todas, preds = [], []
    for paso, s in enumerate(sesiones):
        for k in range(q):
            cambio = False
            while pend[k] and pend[k][0][0] <= paso:
                _, X, y = pend[k].popleft()
                f = olvido ** len(y)
                A[k] = f * (A[k] - P) + P + X.T @ X
                b[k] = f * b[k] + X.T @ y
                cambio = True
            if cambio:
                W[:, k] = np.linalg.solve(A[k], b[k])
        idx = d.filas[s]
        if activos is not None:
            idx = idx[activos[d.activo[idx]]]
        if not len(idx):
            continue
        X = np.empty((len(idx), p))
        X[:, 0] = 1.0
        X[:, 1:] = d.F[idx][:, cols]
        todas.append(idx)
        preds.append(X @ W)
        for k in range(q):
            y = d.Y[idx, k]
            ok = np.isfinite(y)
            if ok.any():
                pend[k].append((paso + d.retraso[k] + 1, X[ok], y[ok]))
    if not todas:
        return np.zeros(0, int), np.zeros((0, q))
    return np.concatenate(todas), np.vstack(preds)


def decidir(d: Datos, filas: np.ndarray, pred: np.ndarray, umbral: float) -> pd.DataFrame:
    """Elige el plazo con más ventaja esperada tras costo×(1+umbral); si ninguno la tiene, espera."""
    esperado = np.abs(pred) * d.E[filas] - (d.costo[filas] * (1 + umbral))[:, None]
    esperado[~np.isfinite(d.Y[filas])] = -np.inf
    k = np.argmax(esperado, axis=1)
    entra = esperado[np.arange(len(filas)), k] > 0
    direc = np.where(entra, np.sign(pred[np.arange(len(filas)), k]), 0.0)
    R = d.R[filas, k]
    neto = np.where(direc != 0, direc * R - d.costo[filas], 0.0)
    extra = np.where(direc != 0, direc * R - R, 0.0)
    return pd.DataFrame({"fila": filas, "sesion": d.sesion[filas], "plazo": k, "dir": direc, "R": R,
                         "neto": np.nan_to_num(neto), "extra": np.nan_to_num(extra)})


class Gimnasio:
    """Aprende entre corridas qué configuración del cerebro rinde (muestreo de Thompson) y qué rasgos tienen un signo
    estable entre mundos. El estado se guarda y la siguiente corrida sigue desde ahí («aprende con cada corrida»)."""

    def __init__(self, nombres: list[str], semilla: int = 64, objetivo: str = "neto",
                 conjuntos: list[str] | None = None, n_plazos: int = len(PLAZOS)):
        if objetivo not in ("neto", "sobre_deriva"):
            raise ValueError(objetivo)
        self.nombres = list(nombres)
        self.semilla = semilla
        # neto (LAB-64): pb netos por oportunidad. sobre_deriva (LAB-64b): pb por oportunidad por encima de
        # «siempre sube» en el mismo plazo; comprar siempre vale 0, solo puntúa la dirección.
        self.objetivo = objetivo
        self.conjuntos = list(conjuntos or CONJUNTOS)
        self.corridas = 0
        self.stats: dict[str, list[float]] = {}  # config → [n, Σ nota, Σ nota²]
        q = len(nombres)
        self.signo = np.zeros((q, n_plazos))  # mundos en que el rasgo apuntó hacia arriba
        self.mundos = 0
        self.robustos: list[str] | None = None
        self.historia: list[dict] = []  # una línea por corrida: config, nota, mejor hasta ese momento

    @staticmethod
    def clave(c: tuple) -> str:
        return f"{c[0]}|{c[1]}|{c[2]}|{c[3]}"

    @staticmethod
    def de_clave(s: str) -> tuple:
        a, b, c, e = s.split("|")
        return a, float(b), float(c), float(e)

    def configuraciones(self) -> list[tuple]:
        conj = [*self.conjuntos, *(["robustos"] if self.robustos else [])]
        return [(c, o, p, u) for c in conj for o in OLVIDOS for p in PREVIAS for u in UMBRALES]

    def _dispersion(self) -> float:
        n = sum(s[0] for s in self.stats.values())
        if n < 5:
            return 5.0
        m = sum(s[1] for s in self.stats.values()) / n
        v = sum(s[2] for s in self.stats.values()) / n - m * m
        return float(np.sqrt(max(v, 1e-6)))

    def elegir(self, rng: np.random.Generator) -> tuple:
        sd = self._dispersion()
        mejor, valor = None, -np.inf
        for c in self.configuraciones():
            n, s1, _ = self.stats.get(self.clave(c), (0, 0.0, 0.0))
            # Previa escéptica: media 0 pb con el peso de 2 corridas.
            muestra = rng.normal(s1 / (n + 2), sd / np.sqrt(n + 2))
            if muestra > valor:
                mejor, valor = c, muestra
        return mejor

    def anotar(self, c: tuple, nota: float) -> None:
        s = self.stats.setdefault(self.clave(c), [0, 0.0, 0.0])
        s[0] += 1
        s[1] += nota
        s[2] += nota * nota

    def mejor(self, minimo: int = 10) -> tuple:
        """La configuración con mejor media (contraída hacia 0) entre las que corrieron al menos `minimo` veces."""
        cand = [(s[1] / (s[0] + 2), k) for k, s in self.stats.items() if s[0] >= minimo]
        if not cand:
            return DEFECTO
        return self.de_clave(max(cand)[1])

    def sumar_signos(self, sube: np.ndarray) -> None:
        self.signo += sube
        self.mundos += 1
        if self.robustos is None and self.mundos >= MIN_ROBUSTOS:
            self.robustos = self.lista_robustos()

    def consistencia(self) -> np.ndarray:
        f = self.signo / max(self.mundos, 1)
        return np.maximum(f, 1 - f)

    def lista_robustos(self) -> list[str]:
        ok = (self.consistencia() >= CONSISTENCIA).sum(1) >= 2
        return [n for n, v in zip(self.nombres, ok) if v] or [self.nombres[int(np.argmax(self.consistencia().mean(1)))]]

    def a_dict(self) -> dict:
        return {"nombres": self.nombres, "semilla": self.semilla, "objetivo": self.objetivo, "conjuntos": self.conjuntos, "corridas": self.corridas, "stats": self.stats,
                "signo": self.signo.tolist(), "mundos": self.mundos, "robustos": self.robustos, "historia": self.historia}

    @classmethod
    def de_dict(cls, e: dict) -> Gimnasio:
        signo = np.array(e["signo"])
        g = cls(e["nombres"], e.get("semilla", 64), e.get("objetivo", "neto"), e.get("conjuntos"), signo.shape[1])
        g.corridas, g.stats, g.mundos = e["corridas"], {k: list(v) for k, v in e["stats"].items()}, e["mundos"]
        g.signo, g.robustos, g.historia = signo, e.get("robustos"), list(e.get("historia", []))
        return g


def sesiones_aprendizaje(d: Datos) -> np.ndarray:
    return np.flatnonzero(d.fechas < np.datetime64(CORTE))


def tramos(n: int, rng: np.random.Generator) -> np.ndarray:
    """Inicios de los bloques de una vida, sin repetir días y con otro bloque de hueco entre dos. Hasta LAB-GB1 se
    repetían: quien memorizaba un día «acertaba» la segunda vez, incluso con precios inventados. El hueco evita que una
    operación de un bloque enseñe lo que pasa en el que le sigue en el calendario."""
    paso = 2 * BLOQUE
    inicios = np.arange(rng.integers(max(min(paso, n - BLOQUE + 1), 1)), n - BLOQUE + 1, paso)
    return rng.permutation(inicios if len(inicios) else np.array([0]))[:BLOQUES]


def mundo(d: Datos, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Un mundo remuestreado: bloques de 20 sesiones del tramo de aprendizaje, en orden al azar, y 8 activos."""
    pool = sesiones_aprendizaje(d)
    inicios = tramos(len(pool), rng)
    sesiones = np.concatenate([pool[i:i + BLOQUE] for i in inicios])
    activos = np.zeros(len(d.activos), bool)
    activos[rng.choice(len(d.activos), size=min(ACTIVOS_POR_MUNDO, len(d.activos)), replace=False)] = True
    return sesiones, activos


def signos(d: Datos, filas: np.ndarray) -> np.ndarray:
    """Para cada rasgo y plazo, 1 si en este mundo se movió con el resultado (correlación > 0)."""
    F = d.F[filas].astype(float)
    out = np.zeros((F.shape[1], len(d.plazos)))
    for k in range(len(d.plazos)):
        y = d.Y[filas, k]
        ok = np.isfinite(y)
        z, y = F[ok] - F[ok].mean(0), y[ok] - y[ok].mean()
        c = z.T @ y
        # Un rasgo que no varía en este mundo (p. ej. noticias, que en la historia es 0) no apunta a ningún lado:
        # cuenta como medio mundo arriba y medio abajo, así nunca parece «robusto» (error de LAB-64).
        out[:, k] = np.where(z.std(0) > 1e-9, (c > 0).astype(float), 0.5)
    return out


def corrida(g: Gimnasio, d: Datos, rng: np.random.Generator) -> dict:
    """Una vida a ciegas en un mundo nuevo: elige cómo aprender, vive, se pone nota y aprende de la nota."""
    c = g.elegir(rng)
    sesiones, activos = mundo(d, rng)
    filas, pred = vivir(d, sesiones, columnas(d, c[0], g.robustos), c[1], c[2], activos)
    v = decidir(d, filas, pred, c[3])
    pasos = np.repeat(np.arange(len(sesiones)), [int(activos[d.activo[d.filas[s]]].sum()) for s in sesiones])
    cuenta = v.loc[pasos >= CALENTAR]
    col = "neto" if g.objetivo == "neto" else "extra"
    nota = 1e4 * float(cuenta[col].mean()) if len(cuenta) else 0.0  # pb por oportunidad (esperar = 0)
    g.anotar(c, nota)
    g.sumar_signos(signos(d, filas))
    g.corridas += 1
    fila = {"corrida": g.corridas, "config": g.clave(c), "nota_pb": round(nota, 3),
            "entra_%": round(100 * float((cuenta.dir != 0).mean()), 1) if len(cuenta) else 0.0}
    g.historia.append(fila)
    return fila


def verificar(d: Datos, c: tuple, robustos: list[str] | None) -> pd.DataFrame:
    """Una sola vida en orden de reloj 2016–2024 con todos los activos; devuelve las decisiones de 2022 en adelante."""
    filas, pred = vivir(d, np.arange(len(d.fechas)), columnas(d, c[0], robustos), c[1], c[2])
    v = decidir(d, filas, pred, c[3])
    v["fecha"] = d.fechas[v.sesion]
    return v.loc[v.fecha >= np.datetime64(CORTE)].set_index("fila").sort_index()
