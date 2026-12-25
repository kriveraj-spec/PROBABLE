"""Pruebas de potencia de MENTE-02 sobre trayectorias sintéticas, sin datos externos."""

from dataclasses import asdict
from functools import lru_cache
from math import sqrt
from statistics import NormalDist
from unittest.mock import patch

import numpy as np
import pandas as pd

from probable import experimentador as ex

SEMILLA = 233
MUNDOS = 500
EFECTOS_PB = (0, 25, 50, 60, 65, 70, 75, 80, 100)
COSTE_PB = 4
SIGMA_PB = 100
IDEA = ex.Espec("fin_mes", "SINT", 0, 1, "largo")


@lru_cache
def calendario():
    """Sólo lunes a viernes. No se carga ningún calendario de mercado."""
    semanas = pd.bdate_range("2016-01-01", "2024-12-31")
    fines = ~semanas.to_period("M").duplicated(keep="last")
    return pd.Index(semanas.date), fines, semanas.year < 2022


def trayectoria(diseno_pb, juicio_pb, semilla=SEMILLA):
    indice, fines, diseno = calendario()
    ruido = np.random.default_rng(semilla).normal(0, SIGMA_PB, len(indice))
    efecto = fines * np.where(diseno, diseno_pb, juicio_pb)
    precios = 100 * np.cumprod(1 + (ruido + efecto) / 1e4)
    tabla = pd.DataFrame({"SINT": precios}, index=indice)
    with patch.object(ex, "calendarios", return_value={"fin_mes": indice[fines].tolist()}):
        return ex.Mercado(tabla, {"SINT": COSTE_PB / 1e4})


def probar(diseno_pb, juicio_pb, semilla=SEMILLA, *, prueba=1):
    """Misma idea sin rechazos previos. Los efectos se fijan externamente."""
    m = trayectoria(diseno_pb, juicio_pb, semilla)
    registro = {
        "id": IDEA.id,
        "version": ex.VERSION,
        "espec": asdict(IDEA),
        "descripcion": IDEA.describir(),
        "preregistrado": "sintético",
        "semilla": semilla + 1_000_000,
    }
    estado = ex.estado_vacio()
    estado["lord"]["pruebas"] = prueba - 1
    filas, _ = ex.probar(m, estado, [registro], registro["semilla"])
    return filas[0]


def fuera_de_resolucion():
    """Primer turno sin rechazos donde ni el menor p de Monte Carlo basta."""
    suelo = 1 / (ex.SORTEOS_VERIFICACION + 1)
    turno = next(i for i in range(1, 10_001) if ex.nivel_lord(i, []) < suelo)
    r = probar(150, 150, prueba=turno)
    return {"suelo": suelo, **r["verificacion"], "veredicto": r["veredicto"]}


def wilson(exitos, total):
    """Intervalo de Wilson marginal del 95 % para una frecuencia de Monte Carlo."""
    z = 1.959963984540054
    p = exitos / total
    centro = (exitos + z * z / 2) / (total + z * z)
    radio = z * sqrt(total * p * (1 - p) + z * z / 4) / (total + z * z)
    return max(0.0, centro - radio), min(1.0, centro + radio)


def potencia(pb, mundos=MUNDOS):
    """Aprobación incondicional de ambas puertas, con mundos pareados entre escalones."""
    if mundos < 1:
        raise ValueError("Se necesita al menos un mundo.")
    diseno = aprobo = 0
    for i in range(mundos):
        r = probar(pb, pb, SEMILLA + i)
        diseno += r["verificacion"] is not None
        aprobo += r["veredicto"].startswith("PASA")
    return diseno, aprobo, wilson(aprobo, mundos)


def tasas_teoricas(pb):
    """Dirección, ganancia y ganancia de la referencia en la población sintética."""
    _, evento, diseno = calendario()
    f = NormalDist(0, SIGMA_PB).cdf
    en_evento = f(pb - COSTE_PB)
    frecuencia = evento[~diseno].mean()
    base = frecuencia * en_evento + (1 - frecuencia) * f(-COSTE_PB)
    return f(pb), en_evento, base


def main():
    for modelo, diseno, juicio in [("ruido", 0, 0), ("espuria", 150, 0), ("real", 150, 150)]:
        print(modelo, probar(diseno, juicio), flush=True)
    print("nivel inicial", ex.nivel_lord(1, []))
    print("fuera de resolución", fuera_de_resolucion())
    print("efecto pb | llega a juicio | pasa | % | IC95 | dirección % | neto % | referencia %")
    for pb in EFECTOS_PB:
        n, x, (a, b) = potencia(pb)
        tasas = " | ".join(f"{100 * t:.2f}" for t in tasas_teoricas(pb))
        print(
            f"{pb} | {n} | {x} | {100 * x / MUNDOS:.1f} | {100 * a:.1f} a {100 * b:.1f} | {tasas}",
            flush=True,
        )


if __name__ == "__main__":
    main()
