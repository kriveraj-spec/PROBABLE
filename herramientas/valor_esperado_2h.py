"""Evalúa en el laboratorio el tamaño de los movimientos aprendidos por clase."""

from collections import deque
from heapq import heappop, heappush

import numpy as np
import pandas as pd

from herramientas.buscar_reglas_2h import control_azar, resultado
from herramientas.direccion_dos_horas import flujos
from probable.aprendizaje_tres_resultados import CLASES


def decidir(historial, probabilidades, riesgo):
    """Calcula el valor de cada lado usando exclusivamente experiencias ya liquidadas."""
    if any(len(grupo) < 10 for grupo in historial):
        return np.nan, 0
    bruto = float(np.dot(probabilidades, [np.mean(g) for g in historial]) * riesgo)
    largo, corto = flujos(bruto)
    lado = 1 if largo > 0 else -1 if corto > 0 else 0
    return bruto, lado


def evaluar(panel, pron):
    if (
        panel.empty
        or not panel.index.equals(pron.index)
        or not panel.index.is_unique
        or not panel.index.is_monotonic_increasing
        or panel.activo.nunique() != 1
        or not panel.activo.equals(pron.activo)
        or not panel.salida.equals(pron.vence)
        or not (panel.salida > panel.index).all()
    ):
        raise ValueError("Se requiere un historial cronológico alineado de un activo")
    p = pron[list(CLASES)].to_numpy()
    if (
        not np.isfinite(p).all()
        or (p < 0).any()
        or not np.allclose(p.sum(axis=1), 1)
        or not np.isfinite(panel[["bruto", "riesgo"]]).all().all()
        or not panel.riesgo.gt(0).all()
    ):
        raise ValueError("Probabilidades, riesgo o retornos inválidos")

    historial = [deque(maxlen=60) for _ in CLASES]
    pendientes, filas = [], []
    for probs, f in zip(p, panel.itertuples(), strict=True):
        while pendientes and pendientes[0][0] <= f.Index:
            _, _, clase, magnitud = heappop(pendientes)
            historial[clase].append(magnitud)
        estimado, lado = decidir(historial, probs, f.riesgo)
        listo = np.isfinite(estimado)
        lado_prob = (1, -1, 0)[np.argmax(probs)] if listo else 0
        filas.append((estimado, lado, lado_prob, *(len(g) for g in historial)))
        largo, corto = flujos(f.bruto)
        clase = 0 if largo > 0 else 1 if corto > 0 else 2
        heappush(pendientes, (f.salida, f.Index, clase, f.bruto / f.riesgo))

    d = panel[["activo", "salida", "tarde", "bruto"]].copy()
    campos = ["bruto_esperado", "lado", "lado_prob", *["n_" + c for c in CLASES]]
    d[campos] = pd.DataFrame(filas, columns=campos, index=d.index)
    d["neto"] = resultado(d.lado, d.bruto)
    d["neto_prob"] = resultado(d.lado_prob, d.bruto)
    d["neto_esperado"] = np.where(
        d.bruto_esperado.notna(), resultado(d.lado, d.bruto_esperado), np.nan
    )
    largo, corto = flujos(d.bruto)
    d["diagnostico"] = np.select(
        [
            d.bruto_esperado.isna(),
            d.lado.eq(0) & ((largo > 0) | (corto > 0)),
            d.lado.eq(0),
            d.neto.gt(0),
            (d.lado * d.bruto) <= 0,
        ],
        [
            "calentamiento",
            "oportunidad_omitida",
            "espera_correcta",
            "ganancia",
            "direccion_errada",
        ],
        default="movimiento_insuficiente",
    )
    return d


def resumir(d):
    m = d.loc[(d.index.year >= 2018) & (d.index.year < 2022)]
    if m.empty:
        raise ValueError("Sin turnos de evaluación en 2018–2021")
    azar = control_azar(m)
    neto = m.neto.mean() * 1e4
    operaciones = m.loc[m.lado.ne(0)]
    return {
        "activo": m.activo.iloc[0],
        "turnos": len(m),
        "largos": int(m.lado.eq(1).sum()),
        "cortos": int(m.lado.eq(-1).sum()),
        "esperas": int(m.lado.eq(0).sum()),
        "aciertos_netos": int(operaciones.neto.gt(0).sum()),
        "ganancia_media_pb": operaciones.loc[operaciones.neto.gt(0), "neto"].mean() * 1e4,
        "perdida_media_pb": operaciones.loc[operaciones.neto.lt(0), "neto"].mean() * 1e4,
        "esperado_pb_operacion": operaciones.neto_esperado.mean() * 1e4,
        "realizado_pb_operacion": operaciones.neto.mean() * 1e4,
        "neto_pb_turno": neto,
        "clase_mas_probable_pb_turno": m.neto_prob.mean() * 1e4,
        "efectivo_pb_turno": 0.0,
        "azar_pb_turno": azar.mean(),
        "azar_p95_pb_turno": np.quantile(azar, 0.95),
        "fraccion_azar_iguala_o_supera": (np.count_nonzero(azar >= neto) + 1)
        / (len(azar) + 1),
    }
