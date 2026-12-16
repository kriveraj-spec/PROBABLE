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


class Autoaprendiz:
    def __init__(self, nombres: list[str]):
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

    def aprender(self, x: np.ndarray, sube: bool) -> float:
        """Un paso: el error es (lo que pasó − lo que creía). Devuelve el error antes de corregir."""
        self.n += 1
        delta = x - self.mu
        self.mu += delta / self.n
        self.m2 += delta * (x - self.mu)
        z = self._z(x)
        p = 1 / (1 + math.exp(-max(min(float(self.b + self.w @ z), 30), -30)))
        err = float(sube) - p
        self.w += ETA * (err * z - L2 * self.w)
        self.b += ETA * err
        return err

    def a_dict(self) -> dict:
        return {"version": VERSION, "nombres": self.nombres, "w": self.w.tolist(), "b": self.b, "n": self.n,
                "mu": self.mu.tolist(), "m2": self.m2.tolist()}

    @classmethod
    def de_dict(cls, d: dict) -> Autoaprendiz:
        m = cls(d["nombres"])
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
    for j in orden:
        i = filas[j]
        if tipos[j] == 1:
            p[i] = modelo.prob(m[i])
        else:
            modelo.aprender(m[i], r[i] > 0)
    return p
