"""Dirección en sombra. Un modelo por activo y horizonte, sin reloj, red ni órdenes.

El llamador decide cuándo venció cada ventana y evita solapamientos de entrenamiento.
Se aprende del pronóstico que se emitió, sin recalcularlo al conocer el desenlace.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, isfinite, sqrt

VERSION = "codex-v1"
RETENCION = 0.98
PREVIOS = 8
MINIMOS = 12
CONTROLES = ("referencia", "frecuencia", "neutral")


def _numero(x: float) -> bool:
    return type(x) in (int, float) and isfinite(x)


def _validar(contexto: int, referencia: float, costo: float) -> None:
    if type(contexto) is not int or contexto not in (-1, 0, 1):
        raise ValueError("Contexto inválido")
    if not _numero(referencia) or not 0 <= referencia <= 1:
        raise ValueError("Referencia inválida")
    if not _numero(costo) or not 0 <= costo < 1:
        raise ValueError("Costo inválido")


def perdidas(pred: dict, retorno: float) -> dict[str, float]:
    """Pérdidas de Brier en la misma observación, incluso si el voto fue cero."""
    if pred["version"] != VERSION or type(pred["dir"]) is not int or pred["dir"] not in (-1, 0, 1):
        raise ValueError("Versión o voto inválido")
    _validar(pred["contexto"], pred["referencia"], pred["costo"])
    if not _numero(retorno) or retorno <= -1:
        raise ValueError("Retorno inválido")
    ps = {k: pred[k] for k in ("p_sube", "referencia", "frecuencia")}
    if any(not _numero(v) or not 0 <= v <= 1 for v in ps.values()):
        raise ValueError("Probabilidad inválida")
    return {k: (p - (retorno > 0)) ** 2 for k, p in (ps | {"neutral": 0.5}).items()}


@dataclass
class _Evidencia:
    masa: float = 0.0
    cuadrados: float = 0.0
    subidas: float = 0.0
    media: float = 0.0
    dispersion: float = 0.0

    def olvidar(self):
        self.masa *= RETENCION
        self.cuadrados *= RETENCION**2
        self.subidas *= RETENCION
        self.dispersion *= RETENCION

    def sumar(self, r: float):
        self.masa += 1
        self.cuadrados += 1
        self.subidas += r > 0
        delta = r - self.media
        self.media += delta / self.masa
        self.dispersion += delta * (r - self.media)

    def margen(self) -> float:
        # Dispersión de la media ponderada. Es una cautela, sin nivel de confianza.
        n_efectivo = self.masa**2 / self.cuadrados
        return sqrt(max(0, self.dispersion) / self.masa / n_efectivo)


class Modelo:
    """Frecuencia condicional regularizada y mezcla con la referencia y la frecuencia global."""

    def __init__(self):
        self.n = 0
        self._global = _Evidencia()
        self._grupos = {s: _Evidencia() for s in (-1, 0, 1)}
        self._ventajas = dict.fromkeys(CONTROLES, 0.0)

    def aprender(self, pred: dict, retorno: float) -> None:
        errores = perdidas(pred, retorno)
        self.n += 1
        for registro in (self._global, *self._grupos.values()):
            registro.olvidar()
        self._global.sumar(retorno)
        self._grupos[pred["contexto"]].sumar(retorno)
        for nombre in CONTROLES:
            diferencia = errores[nombre] - errores["p_sube"]
            self._ventajas[nombre] = RETENCION * self._ventajas[nombre] + diferencia

    def predecir(self, contexto: int, referencia: float, costo: float) -> dict:
        _validar(contexto, referencia, costo)
        grupo = self._grupos[contexto]
        frecuencia = (1 + self._global.subidas) / (2 + self._global.masa)
        condicional = (grupo.subidas + PREVIOS * frecuencia) / (grupo.masa + PREVIOS)
        # Si el pronóstico publicado perdió frente a algún control, se reduce
        # el peso del contexto. Ninguna predicción modifica el modelo.
        ventaja = min(self._ventajas.values())
        peso = 1 / (1 + exp(-ventaja))
        p = peso * condicional + (1 - peso) * (referencia + frecuencia) / 2
        signo = int(p > 0.5) - int(p < 0.5)
        margen = grupo.margen() if grupo.masa >= MINIMOS else None
        voto = 0
        if margen is None:
            motivo = "Falta experiencia reciente en este contexto"
        elif ventaja <= 0:
            motivo = "El Brier reciente no mejora a todos los controles"
        elif not signo or signo * (condicional - frecuencia) <= 0:
            motivo = "El contexto no respalda el sentido frente a la frecuencia base"
        elif signo * grupo.media <= costo + margen:
            motivo = "El retorno firmado no cubre costos y margen de incertidumbre"
        else:
            voto = signo
            motivo = "El contexto mejora la estimación y cubre costos y margen en simulación"
        return {
            "version": VERSION, "n": self.n, "contexto": contexto, "costo": costo,
            "p_sube": p, "referencia": referencia, "frecuencia": frecuencia,
            "condicional": condicional, "peso": peso, "masa": grupo.masa,
            "ventajas_brier": self._ventajas.copy(), "retorno_medio": grupo.media if margen is not None else None,
            "margen": margen, "dir": voto, "motivo": motivo,
        }
