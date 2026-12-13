"""Seis escenarios sintéticos para evaluar decisiones y abstenciones sin datos de mercado.

Uso: python -m herramientas.estres_direccion
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from random import Random

from probable.direccion import VERSION, Modelo

ESCENARIOS = ("moneda", "deriva", "continuacion", "inversion", "cola", "bajo_costo")
REFERENCIA = 0.5
COSTO = 0.0005


def _retorno(escenario: str, contexto: int, u: float, segunda_mitad: bool) -> float:
    if escenario == "moneda":
        return 0.005 if u < 0.5 else -0.005
    if escenario == "deriva":
        return 0.005 if u < 0.6 else -0.005
    if escenario == "cola":
        return 0.001 if u < 0.85 else -0.02
    signo = contexto if u < 0.75 else -contexto
    if escenario == "inversion" and segunda_mitad:
        signo *= -1
    return signo * (0.0002 if escenario == "bajo_costo" else 0.005)


@dataclass
class _Medidas:
    ventanas: int = 0
    decisiones: int = 0
    aciertos: int = 0
    brier: float = 0.0
    brier_frecuencia: float = 0.0
    brier_referencia: float = 0.0
    neto: float = 0.0
    extra: float = 0.0

    def registrar(self, pred: dict, r: float) -> None:
        subio = r > 0
        self.ventanas += 1
        self.brier += (pred["p_sube"] - subio) ** 2
        self.brier_frecuencia += (pred["frecuencia"] - subio) ** 2
        self.brier_referencia += (REFERENCIA - subio) ** 2
        if pred["dir"]:
            firmado = pred["dir"] * r
            self.decisiones += 1
            self.aciertos += firmado > 0
            self.neto += firmado - COSTO
            self.extra += firmado - r  # El mismo costo en ambas direcciones se cancela.

    def resumen(self) -> dict:
        n, d = self.ventanas, self.decisiones
        return {
            "ventanas": n,
            "decisiones": d,
            "cobertura": d / n,
            "brier": self.brier / n,
            "brier_frecuencia": self.brier_frecuencia / n,
            "brier_referencia": self.brier_referencia / n,
            "acierto": self.aciertos / d if d else None,
            "neto_pb": 1e4 * self.neto / d if d else None,
            "sobre_deriva_pb": 1e4 * self.extra / d if d else None,
        }


def simular(trayectorias: int = 128, pasos: int = 240, semilla: int = 42) -> dict:
    """Cada escenario recibe los mismos sorteos y reinicia la memoria en cada trayectoria."""
    if trayectorias < 1 or pasos < 2 or pasos % 2:
        raise ValueError("Se requiere al menos una trayectoria y un número par de pasos >= 2")
    mitad = pasos // 2
    totales = {nombre: _Medidas() for nombre in ESCENARIOS}
    tramos = {nombre: _Medidas() for nombre in ("antes", "despues", "primeros_20")}
    for escenario, medidas in totales.items():
        rng = Random(semilla)
        for _ in range(trayectorias):
            modelo = Modelo()
            for i in range(pasos):
                contexto = 1 if rng.random() < 0.5 else -1
                pred = modelo.predecir(contexto, REFERENCIA, COSTO)
                r = _retorno(escenario, contexto, rng.random(), i >= mitad)
                medidas.registrar(pred, r)
                if escenario == "inversion":
                    tramos["antes" if i < mitad else "despues"].registrar(pred, r)
                    if mitad <= i < mitad + 20:
                        tramos["primeros_20"].registrar(pred, r)
                modelo.aprender(pred, r)
    return {
        "version": VERSION,
        "semilla": semilla,
        "trayectorias": trayectorias,
        "pasos": pasos,
        "costo": COSTO,
        "referencia": REFERENCIA,
        "escenarios": {k: v.resumen() for k, v in totales.items()},
        "tramos_inversion": {k: v.resumen() for k, v in tramos.items()},
    }


def main() -> None:
    print(json.dumps(simular(), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
