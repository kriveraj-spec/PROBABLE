"""Memoria de jornadas comparables y revisión al cierre de la tercera vela de la posición."""

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

CAMPOS = [
    "salto",
    "sesion_actual",
    "impulso",
    "aceleracion",
    "ubicacion",
    "distancia",
    "actividad",
    "rango",
    "riesgo_relativo",
]
VECINOS = 40


def escenarios(x):
    riesgo = x.groupby("cierre_sesion").riesgo.first()
    mediana = riesgo.shift().rolling(63).median()
    x = x.copy()
    x["riesgo_relativo"] = np.log(x.riesgo / x.cierre_sesion.map(mediana))
    x["escenario"] = np.select(
        [
            x.riesgo_relativo.isna(),
            x.riesgo_relativo >= np.log(2),
            x.sesion_actual > 1,
            x.sesion_actual < -1,
        ],
        ["calentamiento", "tension", "subida", "bajada"],
        default="lateral",
    )
    return x


def _vecinos(distancias, inicios):
    """Toma un único activo por día para evitar que una crisis cuente 16 veces."""
    minimos = np.minimum.reduceat(distancias, inicios, axis=1)
    dias = np.argsort(minimos, axis=1, kind="stable")[:, :VECINOS]
    if len(inicios) == distancias.shape[1]:
        return dias
    fila = np.arange(distancias.shape[0])[:, None]
    # Las filas están ordenadas por fecha y símbolo. Los empates favorecen al primero.
    longitud = np.diff(np.r_[inicios, distancias.shape[1]])
    indices = np.arange(distancias.shape[1])
    mejor = np.where(
        distancias == np.repeat(minimos, longitud, axis=1), indices, len(indices)
    )
    return np.minimum.reduceat(mejor, inicios, axis=1)[fila, dias]


def _franja(f, calendario):
    """Todas las consultas de una misma hora local se puntúan por sesión completa."""
    x = f[CAMPOS].to_numpy()
    avance = f.avance45.to_numpy() / f.riesgo.to_numpy()
    y = np.clip(f.bruto.to_numpy() / f.riesgo.to_numpy(), -4, 4)
    restante = np.clip((f.bruto - f.bruto60).to_numpy() / f.riesgo.to_numpy(), -4, 4)
    fechas = calendario.get_indexer(f.cierre_sesion)
    cortes = np.r_[0, np.flatnonzero(np.diff(fechas)) + 1, len(f)]
    salida = np.full((len(f), 4), np.nan)
    for i in range(VECINOS, len(cortes) - 1):
        inicio, fin = cortes[i : i + 2]
        primer_dia = np.searchsorted(fechas[cortes[:-1]], fechas[inicio] - 252)
        if i - primer_dia < VECINOS:
            continue
        base = cortes[primer_dia]
        anteriores = cortes[primer_dia:i] - base
        dist = cdist(x[inicio:fin], x[base:inicio], "sqeuclidean")
        similares = _vecinos(dist, anteriores) + base
        salida[inicio:fin, 0] = y[similares].mean(axis=1)
        salida[inicio:fin, 1] = (y[similares] > 0).mean(axis=1)
        salida[inicio:fin, 2] = np.sqrt(np.min(dist, axis=1))
        # Esta estimación se consulta en el minuto 45, nunca para decidir la entrada.
        dist += (avance[inicio:fin, None] - avance[None, base:inicio]) ** 2
        revisados = _vecinos(dist, anteriores) + base
        salida[inicio:fin, 3] = restante[revisados].mean(axis=1)
    return salida


def recordar(panel):
    if panel.empty or panel.duplicated(["activo", "cierre_sesion", "minuto"]).any():
        raise ValueError("Se requiere una fila por activo, fecha y franja")
    d = panel.rename_axis("decision").reset_index().sort_values(["decision", "activo"])
    calendario = pd.Index(d.cierre_sesion.unique()).sort_values()
    campos = ["estimado", "frecuencia_sube", "distancia_minima", "restante45"]
    d[campos] = np.nan
    utiles = d.loc[d.riesgo_relativo.notna()]
    datos = utiles[CAMPOS + ["avance45", "bruto", "bruto60", "riesgo"]]
    if not np.isfinite(datos).all().all() or (utiles.riesgo <= 0).any():
        raise ValueError("Faltan contextos o resultados históricos")
    for _, grupo in utiles.groupby("minuto"):
        if not grupo.cierre_sesion.is_monotonic_increasing:
            raise ValueError("Sesiones desordenadas")
        d.loc[grupo.index, campos] = _franja(grupo, calendario)
    d["estimado"] *= d.riesgo
    d["restante45"] *= d.riesgo
    return d.set_index("decision")


def auditar(d):
    """Evalúa el plan de referencia aun si el filtro está en pausa."""
    if (
        d.activo.nunique() != 1
        or not d.index.is_unique
        or not d.index.is_monotonic_increasing
    ):
        raise ValueError("Diario cronológico de un solo activo requerido")
    d = d.copy()
    d["sesiones_lado"] = 0
    d["saldo_sin_mejor"] = np.nan
    for lado in (1, -1):
        opera = d.lado_base.eq(lado)
        diarios = d.neto_base.where(opera).groupby(d.cierre_sesion).sum(min_count=1)
        ventana = diarios.shift().rolling(63, min_periods=1)
        saldo = ventana.sum() - ventana.max().clip(lower=0)
        d.loc[opera, "saldo_sin_mejor"] = d.loc[opera, "cierre_sesion"].map(saldo)
        cantidad = ventana.count().fillna(0).astype(int)
        d.loc[opera, "sesiones_lado"] = d.loc[opera, "cierre_sesion"].map(cantidad)
    d["motivo"] = np.select(
        [
            d.estimado.isna(),
            d.propuesta.eq(0),
            d.lado_base.eq(0),
            d.sesiones_lado.lt(10),
            ~d.saldo_sin_mejor.gt(0),
        ],
        ["calentamiento", "sin_margen", "ocupado", "poca_evidencia", "saldo_fragil"],
        default="aceptada",
    )
    d["lado_final"] = d.lado_base.where(d.motivo.eq("aceptada"), 0)
    return d


def dictamen(netos, doble_costo, inferior, fraccion_azar):
    """Diagnóstico posterior al cierre de un ensayo. Nunca modifica su propia muestra."""
    motivos = []
    if not netos.index.equals(doble_costo.index) or not netos.index.is_unique:
        raise ValueError("Resultados sin fechas comunes y únicas")
    if (
        netos.empty
        or not np.isfinite(netos).all()
        or not np.isfinite(doble_costo).all()
        or not np.isfinite(inferior)
        or not 0 <= fraccion_azar <= 1
    ):
        return {"estado": "esperar", "motivos": ["evaluacion_incompleta"]}
    if netos.sum() <= 0:
        motivos.append("neto_no_positivo")
    if doble_costo.sum() <= 0:
        motivos.append("fragil_ante_costos")
    meses = netos.groupby(netos.index.strftime("%Y-%m")).sum()
    if meses.drop(meses.idxmax()).sum() <= 0:
        motivos.append("sin_ventaja_al_retirar_mejor_mes")
    if inferior <= 0:
        motivos.append("incertidumbre_frente_a_efectivo")
    if fraccion_azar >= 0.05:
        motivos.append("sin_ventaja_clara_frente_al_azar")
    return {"estado": "esperar" if motivos else "requiere_replica", "motivos": motivos}


def ejemplos(panel, hora, activo):
    """Recupera las fechas históricas que justificaron una entrada, sin consultar su resultado."""
    actual = panel.loc[(panel.index == hora) & panel.activo.eq(activo)]
    if len(actual) != 1:
        raise ValueError("Se necesita una decisión única")
    dia = actual.cierre_sesion.iloc[0]
    calendario = pd.Index(panel.cierre_sesion.unique()).sort_values()
    limite = calendario[calendario < dia][-252:]
    candidatos = panel.loc[
        panel.cierre_sesion.isin(limite)
        & panel.minuto.eq(actual.minuto.iloc[0])
        & panel.riesgo_relativo.notna()
    ].sort_values(["cierre_sesion", "activo"])
    if candidatos.cierre_sesion.nunique() < VECINOS:
        raise ValueError("Experiencias anteriores insuficientes")
    dist = cdist(actual[CAMPOS], candidatos[CAMPOS], "sqeuclidean")
    inicios = np.flatnonzero(~candidatos.cierre_sesion.duplicated())
    indices = _vecinos(dist, inicios)[0]
    f = candidatos.iloc[indices][["activo", "escenario", "bruto", "riesgo"]].copy()
    f["distancia"] = np.sqrt(dist[0, indices])
    f["movimiento_normalizado"] = (f.bruto / f.riesgo).clip(-4, 4)
    f = (
        f.rename_axis("fecha_ejemplo")
        .reset_index()
        .rename(columns={"activo": "activo_ejemplo"})
    )
    return f.assign(decision=hora, activo=activo)
