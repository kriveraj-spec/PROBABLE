"""Reproduce pronósticos y liquida ventanas a su hora en el laboratorio de memoria."""

import heapq

import numpy as np
import pandas as pd

from herramientas.direccion_dos_horas import flujos
from probable import diario_probabilidades as diario_db
from probable.aprendizaje_tres_resultados import (
    CLASES,
    EXPERTOS,
)
from probable.memoria_senales import abrir, instante


def reproducir(panel, db=None, hasta=None):
    if db is None:
        with abrir(":memory:") as temporal:
            return reproducir(panel, temporal, hasta=hasta)
    diario_db.preparar_diario(db)
    limite = pd.Timestamp(instante(hasta)) if hasta is not None else None
    if (
        panel.empty
        or panel.activo.nunique() != 1
        or not panel.index.is_unique
        or not panel.index.is_monotonic_increasing
    ):
        raise ValueError("Se requiere un historial cronológico único por activo")
    if not (panel.salida > panel.index).all():
        raise ValueError("Resultado histórico o vencimiento inválido")
    simbolo = str(panel.activo.iloc[0])
    filas, pendientes = [], []
    if limite is not None:
        if db.execute(
            "SELECT 1 FROM prob_estado_v1 WHERE activo=? AND reloj>?", (simbolo, instante(limite))
        ).fetchone():
            raise ValueError("El diario ya avanzó más allá del corte solicitado")
        panel = panel.loc[panel.index <= limite]
    if len(panel):
        if db.execute(
            "SELECT 1 FROM prob_evento_v1 WHERE activo=? AND recibido IS NULL AND hora<? LIMIT 1",
            (simbolo, instante(panel.index[0])),
        ).fetchone():
            raise ValueError("El lote debe incluir la ventana pendiente anterior para liquidarla")
        conocidas = db.execute(
            "SELECT hora FROM prob_evento_v1 WHERE activo=? AND hora BETWEEN ? AND ?",
            (simbolo, instante(panel.index[0]), instante(panel.index[-1])),
        )
        fechas = {instante(t) for t in panel.index}
        if any(r[0] not in fechas for r in conocidas):
            raise ValueError("El histórico omitió una ventana registrada")

    def liquidar(hasta):
        while pendientes and (hasta is None or pendientes[0][0] <= hasta):
            vence, indice, bruto = heapq.heappop(pendientes)
            largo, corto = flujos(bruto)
            clase = "largo" if largo > 0 else "corto" if corto > 0 else "sin_margen"
            diario_db.resolver(db, simbolo, filas[indice]["decision"], vence, bruto, clase)
            filas[indice]["resultado"] = clase

    for i, (hora, f) in enumerate(panel.iterrows()):
        liquidar(hora)
        pred = diario_db.emitir(
            db, simbolo, hora, f.salida, tarde=f.tarde, impulso=f.impulso, riesgo=f.riesgo
        )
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
        fila["resultado"] = None
        filas.append(fila)
        heapq.heappush(pendientes, (f.salida, i, f.bruto))
    liquidar(limite)
    if not filas:
        raise ValueError("Sin turnos hasta el corte")
    return pd.DataFrame(filas).set_index("decision"), diario_db.leer_estado(db, simbolo)


def puntajes(diario):
    d = diario.loc[
        (diario.index.year >= 2018) & (diario.index.year < 2022) & diario.resultado.notna()
    ].copy()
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
