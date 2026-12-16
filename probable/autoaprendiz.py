"""Autoaprendiz: el modelo propio de PROBABLE que dice SIEMPRE «sube» o «baja» y aprende solo de cada error
(LAB-54, protocolo en investigacion/LAB54.md).

Es una regresión logística en línea: para cada decisión calcula P(sube en las próximas 2 h) con los rasgos de
`probable.velas`; cuando la ventana vence, compara lo que dijo con lo que pasó y corrige sus pesos en la dirección
de su error (descenso de gradiente). No hay reentrenamiento a mano ni pesos elegidos mirando resultados: los
hiperparámetros están fijos en el protocolo.

`recorrer` procesa los eventos en orden de reloj: una ventana solo enseña cuando ya venció, y una decisión solo usa
lo aprendido de ventanas vencidas antes (si coinciden, primero se aprende y luego se decide). Igual en el
laboratorio y en el vivo."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

VERSION = "autoaprendiz-v1"
ETA, L2, TOPE_Z = 0.01, 1e-4, 5.0
BASE = 0.52  # prior: la deriva de las ventanas de 2 h (LAB-41)

# v2 (LAB-55): v1 perseguía el ruido. Con paso 0,01 y 16 activos que vencen a la vez, cada media hora empujaba sus
# pesos 16 veces en el mismo sentido que el último movimiento del mercado, y el mercado a 2 h no sigue (AUC 0,48).
# v2 da un solo paso por hora de vencimiento (gradiente promedio de los activos), con paso 5 veces menor, más L2, y una
# tasa base que se mueve 10 veces más despacio. Valores fijados por ese razonamiento, sin buscarlos en los datos.
CONFIG = {"autoaprendiz-v1": {"eta": ETA, "l2": L2, "eta_b": ETA, "por_lote": False},
          "autoaprendiz-v2": {"eta": 0.002, "l2": 1e-3, "eta_b": 0.0002, "por_lote": True},
          # v3 (LAB-56): igual que v2, más los rasgos de análisis técnico de `probable.graficos`.
          "autoaprendiz-v3": {"eta": 0.002, "l2": 1e-3, "eta_b": 0.0002, "por_lote": True}}


class Autoaprendiz:
    def __init__(self, nombres: list[str], version: str = VERSION):
        self.version = version
        c = CONFIG[version]
        self.eta, self.l2, self.eta_b, self.por_lote = c["eta"], c["l2"], c["eta_b"], c["por_lote"]
        self.nombres = list(nombres)
        k = len(self.nombres)
        self.w = np.zeros(k)
        self.b = math.log(BASE / (1 - BASE))
        self.n = 0
        self.mu = np.zeros(k)
        self.m2 = np.ones(k)  # varianza inicial 1 (los rasgos ya vienen en escala)

    def _z(self, x: np.ndarray) -> np.ndarray:
        var = self.m2 / max(self.n, 1) if self.n > 1 else np.ones_like(self.m2)
        return np.clip((x - self.mu) / np.sqrt(np.maximum(var, 1e-8)), -TOPE_Z, TOPE_Z)

    def prob(self, x: np.ndarray) -> float:
        s = float(self.b + self.w @ self._z(x))
        return 1 / (1 + math.exp(-max(min(s, 30), -30)))

    def _observar(self, x: np.ndarray) -> None:
        self.n += 1
        delta = x - self.mu
        self.mu += delta / self.n
        self.m2 += delta * (x - self.mu)

    def aprender(self, x: np.ndarray, sube: bool) -> float:
        """Un paso: el error es (lo que pasó − lo que creía). Devuelve el error antes de corregir."""
        return self.aprender_lote(x[None, :], np.array([sube]))[0]

    def aprender_lote(self, xs: np.ndarray, sube: np.ndarray) -> np.ndarray:
        """Un paso con el error promedio de varias ventanas que vencen a la misma hora (v2). En v1, uno por ventana."""
        if not self.por_lote and len(xs) > 1:
            return np.array([self.aprender(x, s) for x, s in zip(xs, sube)])
        for x in xs:
            self._observar(x)
        z = np.array([self._z(x) for x in xs]).reshape(len(xs), -1)
        p = 1 / (1 + np.exp(-np.clip(self.b + z @ self.w, -30, 30)))
        err = sube.astype(float) - p
        self.w += self.eta * ((err[:, None] * z).mean(axis=0) - self.l2 * self.w)
        self.b += self.eta_b * float(err.mean())
        return err

    def a_dict(self) -> dict:
        return {"version": self.version, "nombres": self.nombres, "w": self.w.tolist(), "b": self.b, "n": self.n,
                "mu": self.mu.tolist(), "m2": self.m2.tolist()}

    @classmethod
    def de_dict(cls, d: dict) -> Autoaprendiz:
        m = cls(d["nombres"], d.get("version", VERSION))
        m.w, m.b, m.n = np.array(d["w"], float), float(d["b"]), int(d["n"])
        m.mu, m.m2 = np.array(d["mu"], float), np.array(d["m2"], float)
        return m

    def pesos(self) -> pd.Series:
        """Peso de cada rasgo en P(sube): positivo = cuando el rasgo sube, el modelo cree más en «sube»."""
        return pd.Series(self.w, index=self.nombres)


def recorrer(x: pd.DataFrame, modelo: Autoaprendiz) -> np.ndarray:
    """P(sube) de cada fila de `x` (columnas: decision, fin, r y los rasgos del modelo), aprendiendo en orden de
    reloj. Modifica `modelo`. Las filas sin `r` (no vencidas o con hueco) se predicen pero no enseñan."""
    if x.empty:
        return np.array([])
    m = x[modelo.nombres].to_numpy(float)
    dec = pd.to_datetime(x["decision"], utc=True).to_numpy()
    fin = pd.to_datetime(x["fin"], utc=True).to_numpy()
    r = x["r"].to_numpy(float)
    ok = np.isfinite(r) & (r != 0)
    n = len(x)
    # Eventos: (hora, tipo, fila); tipo 0 = aprender (va primero en empates), 1 = decidir.
    horas = np.concatenate([fin[ok], dec])
    tipos = np.concatenate([np.zeros(ok.sum(), int), np.ones(n, int)])
    filas = np.concatenate([np.flatnonzero(ok), np.arange(n)])
    orden = np.lexsort((filas, tipos, horas))
    p = np.full(n, np.nan)
    lote: list[int] = []

    def vaciar() -> None:
        if lote:
            modelo.aprender_lote(m[lote], r[lote] > 0)
            lote.clear()

    for k, j in enumerate(orden):
        i = filas[j]
        if tipos[j] == 1:
            vaciar()
            p[i] = modelo.prob(m[i])
        else:
            lote.append(i)
            sig = orden[k + 1] if k + 1 < len(orden) else None
            if sig is None or tipos[sig] == 1 or horas[sig] != horas[j]:
                vaciar()
    return p
