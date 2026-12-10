"""Reproduce pronósticos y liquida ventanas a su hora en el laboratorio de memoria."""

import heapq

import numpy as np
import pandas as pd

from herramientas.direccion_dos_horas import flujos
from probable.aprendizaje_tres_resultados import (
    CLASES,
    EXPERTOS,
    aprender,
    iniciar,
    pronosticar,
)


def reproducir(panel):
    if (
        panel.empty
        or panel.activo.nunique() != 1
        or not panel.index.is_unique
        or not panel.index.is_monotonic_increasing
    ):
        raise ValueError("Se requiere un historial cronológico único por activo")
    if not np.isfinite(panel.bruto).all() or not (panel.salida > panel.index).all():
        raise ValueError("Resultado histórico o vencimiento inválido")
    estado, filas, pendientes = iniciar(), [], []

    def liquidar(hasta):
        while pendientes and (hasta is None or pendientes[0][0] <= hasta):
            _, indice, bruto, pred = heapq.heappop(pendientes)
            largo, corto = flujos(bruto)
            clase = "largo" if largo > 0 else "corto" if corto > 0 else "sin_margen"
            aprender(estado, pred, clase)
            filas[indice]["resultado"] = clase

    for i, (hora, f) in enumerate(panel.iterrows()):
        liquidar(hora)
        pred = pronosticar(estado, tarde=f.tarde, impulso=f.impulso, riesgo=f.riesgo)
        fila = {
            "decision": hora,
            "activo": f.activo,
            "vence": f.salida,
            "vencidos": pred["vencidos"],
        }
        for k, c in enumerate(CLASES):
            fila[c] = pred["prob"][k]
            fila["base_" + c] = pred["componentes"][0][k]
            fila["solo_riesgo_" + c] = pred["componentes"][EXPERTOS.index("riesgo")][k]
        filas.append(fila)
        heapq.heappush(pendientes, (f.salida, i, f.bruto, pred))
    liquidar(None)
    estado["activo"] = str(panel.activo.iloc[0])
    estado["ultimo_vencimiento"] = panel.salida.max().isoformat()
    return pd.DataFrame(filas).set_index("decision"), estado


def puntajes(diario):
    d = diario.loc[(diario.index.year >= 2018) & (diario.index.year < 2022)].copy()
    partes = []
    for prefijo in ("", "base_", "solo_riesgo_"):
        p = d[[prefijo + c for c in CLASES]].to_numpy()
        y = np.column_stack([d.resultado.eq(c) for c in CLASES])
        margen = ~y[:, 2]
        dir_largo = p[:, 0] / (p[:, 0] + p[:, 1])
        filas = pd.DataFrame(
            {
                "brier": ((p - y.astype(float)) ** 2).sum(axis=1),
                "log_loss": -np.log(p[y]),
                "brier_sin_margen": (p[:, 2] - y[:, 2].astype(float)) ** 2,
                "brier_direccion": np.where(
                    margen, (dir_largo - y[:, 0].astype(float)) ** 2, np.nan
                ),
            },
            index=d.index,
        )
        for periodo, grupo in [("total", filas), *filas.groupby(filas.index.year)]:
            partes.append(
                {
                    "modelo": prefijo.rstrip("_") or "mezcla",
                    "periodo": str(periodo),
                    "turnos": len(grupo),
                    "con_margen": int(grupo.brier_direccion.count()),
                    **grupo.mean().to_dict(),
                }
            )
    return pd.DataFrame(partes)
