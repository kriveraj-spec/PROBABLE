"""Control descriptivo para LAB-2/3. Se barajan fechas, conservando las señales conjuntas."""

import numpy as np
import pandas as pd

from probable.impulso import DESDE, HASTA
from probable.laboratorio import costo_lado


def control_mensual(datos, capital=1000.0, replicas=1000, semilla=20261208):
    """Reasigna en bloque cada jornada dentro del mes y de su patrón de cobertura."""
    claves = ["activo", "estrategia", "sesion"]
    if datos.empty or datos[claves].isna().any().any() or datos.duplicated(claves).any():
        raise ValueError("faltan datos o hay sesiones duplicadas")
    if not datos.sesion.between(DESDE, HASTA).all():
        raise ValueError("solo se admite diseño 2016–2021")
    if not pd.api.types.is_bool_dtype(datos.operar) or datos.operar.isna().any():
        raise ValueError("señales inválidas")
    if replicas < 2 or not np.isfinite(capital) or capital <= 0:
        raise ValueError("revisar capital o número de réplicas")
    col = "neto_todos_los_dias" if "neto_todos_los_dias" in datos else "referencia"
    if not np.isfinite(datos[col]).all() or not np.allclose(
        datos.r, datos[col].where(datos.operar, 0), rtol=1e-10, atol=1e-12
    ):
        raise ValueError("el neto no cuadra con las entradas")
    rend = datos.pivot(index="sesion", columns=["estrategia", "activo"], values=col).sort_index(
        axis=1
    )
    estrategias = sorted(datos.estrategia.unique())
    activos = sorted(datos.activo.unique())
    columnas = pd.MultiIndex.from_product([estrategias, activos])
    if len(rend.columns) != len(columnas):
        raise ValueError("falta una combinación de estrategia y activo")
    rend = rend.reindex(columns=columnas)
    # Conversión al nominal del adaptador. El rendimiento del laboratorio incluye el
    # costo de entrada en el denominador y el comparador fija el nominal antes del costo.
    ajuste = np.array([capital * (1 + costo_lado(a)) for _, a in columnas])
    valores = rend.fillna(0).to_numpy() * ajuste
    mask = datos.pivot(index="sesion", columns=["estrategia", "activo"], values="operar")
    mask = mask.reindex(index=rend.index, columns=columnas).eq(True).to_numpy(dtype=bool)
    forma = (len(rend), len(estrategias), len(activos))
    jornadas = (valores * mask).reshape(forma).sum(axis=2)
    grupos = {}
    for i, (dia, cobertura) in enumerate(zip(rend.index, rend.notna().to_numpy(), strict=True)):
        grupos.setdefault((dia.year, dia.month, cobertura.tobytes()), []).append(i)
    rng = np.random.default_rng(semilla)
    controles = np.zeros((replicas, len(estrategias)))
    for dias in grupos.values():
        # La misma permutación para todos los ETF preserva los días de actividad conjunta.
        perm = rng.random((replicas, len(dias))).argsort(axis=1)
        x, y = mask[dias], valores[dias]
        for k in range(len(dias)):
            controles += (
                (x[perm[:, k]] * y[k]).reshape(replicas, len(estrategias), len(activos)).sum(axis=2)
            )
    neto = jornadas.sum(axis=0)
    media = controles.mean(axis=0)
    return pd.DataFrame(
        {
            "estrategia": estrategias,
            "neto": neto,
            "control_medio": media,
            "diferencia": neto - media,
            "p05_control": np.quantile(controles, 0.05, axis=0),
            "p95_control": np.quantile(controles, 0.95, axis=0),
            "mejor_fecha_propia": rend.index[jornadas.argmax(axis=0)],
            "sin_mejor_propio": neto - jornadas.max(axis=0),
        }
    )
