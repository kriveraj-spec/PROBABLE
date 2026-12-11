"""Ensayo cronológico del filtro direccional, sin conexión al bróker."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from herramientas.direccion_dos_horas import flujos
from herramientas.entrenar_entradas import FIN, INICIO, leer_bloques
from probable.direccion_adaptativa import Memoria, contextos
from probable.g01 import DURACION, ET


def propuestas(bruto):
    largo, corto = flujos(bruto)
    return np.select([largo > 0, corto > 0], [1, -1], default=0)


def consultar(estado, barras, ahora, ocupado_hasta=None):
    """Reconstruye una decisión de laboratorio con la última vela completa y memoria de ayer."""
    hora = pd.Timestamp(ahora)
    if hora.tz is None:
        raise ValueError("Indicar zona horaria")
    hora = hora.tz_convert("UTC")
    decision = hora.floor("15min")
    memoria = Memoria.restaurar(estado)
    espera = {
        "accion": "esperar",
        "activo": memoria.activo,
        "decision": decision.isoformat(),
    }
    if ocupado_hasta is not None and pd.Timestamp(ocupado_hasta) > decision:
        return {**espera, "motivo": "posicion_abierta"}
    if memoria.sesiones < 60:
        return {**espera, "motivo": "calentamiento"}
    conocidas = barras.loc[
        pd.to_datetime(barras.timestamp, utc=True) + DURACION <= decision
    ]
    if conocidas.empty:
        return {**espera, "motivo": "faltan_velas"}
    fecha = decision.tz_convert(ET).date()
    calendario = mcal.get_calendar("NYSE").schedule(
        start_date=fecha - pd.Timedelta(days=45), end_date=fecha
    )
    if calendario.empty or calendario.index[-1].date() != fecha or len(calendario) < 21:
        return {**espera, "motivo": "sin_sesion"}
    if pd.Timestamp(memoria.ultima) != calendario.market_close.iloc[-2]:
        return {**espera, "motivo": "memoria_desfasada"}
    cierres = calendario.market_close.iloc[-21:-1] - DURACION
    if not cierres.isin(pd.to_datetime(conocidas.timestamp, utc=True)).all():
        return {**espera, "motivo": "faltan_velas"}
    x = contextos(conocidas)
    if decision not in x.index:
        return {**espera, "motivo": "sin_ventana_completa"}
    p = memoria.pronosticar(x.loc[[decision]]).iloc[0]
    lado = int(propuestas(p.ajustado))
    accion = {1: "largo_simulado", -1: "corto_simulado", 0: "esperar"}[lado]
    motivo = "margen_positivo"
    if not lado:
        motivo = (
            "correccion_por_errores"
            if propuestas(p.bruto_estimado)
            else "sin_margen_estimado"
        )
    return {
        **espera,
        "accion": accion,
        "motivo": motivo,
        "entrada": x.at[decision, "entrada"].isoformat(),
        "salida": x.at[decision, "salida"].isoformat(),
        "bruto_estimado": float(p.bruto_estimado),
        "factor": float(p.factor),
        "ajustado": float(p.ajustado),
        "principal": p.principal,
        "aporte_principal": float(p.aporte_principal),
    }


def simular(d, columna):
    """Mantiene una posición como máximo. Solo el beneficio previsto elige la dirección."""
    propuesta = propuestas(d[columna].to_numpy())
    lado = propuesta.copy()
    libre = d.index[0]
    for i, hora in enumerate(d.index):
        if hora < libre:
            lado[i] = 0
        elif lado[i]:
            libre = d.salida.iloc[i]
    return propuesta, lado


def entrenar(barras, estado=None):
    """Reanuda desde un cierre con las barras de contexto y todas las jornadas posteriores."""
    x = contextos(barras)
    if estado is not None:
        memoria = Memoria.restaurar(estado)
        ultimo = pd.Timestamp(memoria.ultima)
        if not x.cierre_sesion.eq(ultimo).any():
            raise ValueError("Falta el cierre de referencia para reanudar")
        x = x.loc[x.cierre_sesion > ultimo]
    else:
        memoria = Memoria(barras.symbol.iloc[0])
    if x.empty:
        raise ValueError("Sin contextos de entrenamiento")
    aperturas = barras.set_index(pd.to_datetime(barras.timestamp, utc=True)).open
    entrada = aperturas.reindex(x.entrada).to_numpy()
    salida = aperturas.reindex(x.salida).to_numpy()
    if not np.isfinite(entrada).all() or not np.isfinite(salida).all():
        raise ValueError("Falta una apertura exacta para evaluar la sesión")
    bruto = pd.Series(salida / entrada - 1, index=x.index)
    if not (x.cierre_sesion - DURACION).isin(aperturas.index).all():
        raise ValueError("El lote contiene una sesión incompleta")
    predicciones = []
    for cierre, dia in x.groupby("cierre_sesion"):
        predicciones.append(memoria.cerrar(dia, bruto.loc[dia.index], cierre))
    p = pd.concat(predicciones)
    d = x[["activo", "entrada", "salida", "cierre_sesion", "riesgo"]].join(p)
    d["bruto"] = bruto
    demorada = aperturas.reindex(x.entrada + DURACION).to_numpy()
    d["bruto_demora"] = salida / demorada - 1
    return d, memoria.estado()


def reproducir(barras):
    hora = pd.to_datetime(barras.timestamp, utc=True)
    d, estado = entrenar(barras.loc[(hora >= INICIO) & (hora < FIN)])
    d = d.loc[
        (d.sesiones_previas >= 60) & (d.index.year >= 2018) & (d.index.year < 2022)
    ].copy()
    if set(d.index.year) != set(range(2018, 2022)):
        raise ValueError("Se necesita cobertura en cada año de 2018 a 2021")
    d["largo"], d["corto"] = flujos(d.bruto)
    d["minuto"] = d.index.tz_convert(ET).hour * 60 + d.index.tz_convert(ET).minute
    for nombre, campo in (("base", "bruto_estimado"), ("memoria", "ajustado")):
        propuesta, lado = simular(d, campo)
        d["propuesta_" + nombre] = propuesta
        d["lado_" + nombre] = lado
        d["neto_" + nombre] = np.select([lado > 0, lado < 0], [d.largo, d.corto], 0.0)
    d["motivo"] = np.select(
        [
            d.lado_memoria > 0,
            d.lado_memoria < 0,
            d.propuesta_memoria != 0,
            d.propuesta_base != 0,
        ],
        ["largo", "corto", "posicion_abierta", "correccion_por_errores"],
        default="sin_margen_estimado",
    )
    return d, estado


def control(d, lado, repeticiones=10000, *, salida_temprana=None):
    """Permuta jornadas completas del mismo mes con idéntico calendario elegible."""
    rng = np.random.default_rng(107)
    total = np.zeros(repeticiones)
    grupos = {}
    for fecha, dia in d.groupby("cierre_sesion"):
        clave = (fecha.year, fecha.month, tuple(dia.minuto))
        grupos.setdefault(clave, []).append(dia)
    for dias in grupos.values():
        acciones = np.stack([dia[lado].to_numpy() for dia in dias])
        largos = np.stack([dia.largo.to_numpy() for dia in dias])
        cortos = np.stack([dia.corto.to_numpy() for dia in dias])
        # La celda i,j ejecuta el plan del día i a precios del día j.
        if salida_temprana is None:
            beneficios = (acciones > 0) @ largos.T + (acciones < 0) @ cortos.T
        else:
            temprano = np.stack([dia[salida_temprana].to_numpy() for dia in dias])
            largo60 = np.stack([dia.largo60.to_numpy() for dia in dias])
            corto60 = np.stack([dia.corto60.to_numpy() for dia in dias])
            beneficios = (
                ((acciones > 0) & temprano) @ largo60.T
                + ((acciones < 0) & temprano) @ corto60.T
                + ((acciones > 0) & ~temprano) @ largos.T
                + ((acciones < 0) & ~temprano) @ cortos.T
            )
        indices = np.arange(len(dias))
        orden = rng.permuted(np.tile(indices, (repeticiones, 1)), axis=1)
        total += beneficios[indices, orden].sum(axis=1)
    return total * 1e4 / d.cierre_sesion.nunique()


def intervalo(delta):
    rng = np.random.default_rng(107)
    n = len(delta)
    if n < 20:
        return np.nan, np.nan
    inicios = rng.integers(n, size=(4000, (n + 19) // 20, 1))
    indices = (inicios + np.arange(20)).reshape(4000, -1)[:, :n] % n
    return np.quantile(delta.to_numpy()[indices].mean(axis=1), [0.025, 0.975])


def resumen(d):
    filas = []
    for nombre, campo in (("base", "bruto_estimado"), ("memoria", "ajustado")):
        lado = "lado_" + nombre
        neto = "neto_" + nombre
        azar = control(d, lado)
        for periodo, f in [("total", d), *d.groupby(d.index.year)]:
            sesiones = f.cierre_sesion.nunique()
            ops = f.loc[f[lado] != 0]
            largo, corto = flujos(ops.bruto, costo=0.001, prestamo=0.0004)
            doble = largo.where(ops[lado] > 0, corto)
            largo_tarde, corto_tarde = flujos(ops.bruto_demora)
            demora = largo_tarde.where(ops[lado] > 0, corto_tarde)
            mensual = ops[neto].groupby(ops.index.strftime("%Y-%m")).sum()
            mejor_mes = mensual.max() if len(ops) else 0.0
            mejor_op = ops[neto].max() if len(ops) else 0.0
            fila = {
                "activo": f.activo.iloc[0],
                "periodo": periodo,
                "modelo": nombre,
                "sesiones": sesiones,
                "ventanas": len(f),
                "operaciones": len(ops),
                "largos": int(ops[lado].gt(0).sum()),
                "cortos": int(ops[lado].lt(0).sum()),
                "largos_pb_total": ops.loc[ops[lado] > 0, neto].sum() * 1e4,
                "cortos_pb_total": ops.loc[ops[lado] < 0, neto].sum() * 1e4,
                "meses_activos": len(mensual),
                "sin_mejor_mes_pb_sesion": (ops[neto].sum() - max(0, mejor_mes))
                * 1e4
                / sesiones,
                "sin_mejor_operacion_pb_sesion": (ops[neto].sum() - max(0, mejor_op))
                * 1e4
                / sesiones,
                "aciertos_netos": int(ops[neto].gt(0).sum()),
                "neto_pb_sesion": ops[neto].sum() * 1e4 / sesiones,
                "demora_15_pb_sesion": demora.sum() * 1e4 / sesiones,
                "doble_costo_pb_sesion": doble.sum() * 1e4 / sesiones,
                "error_absoluto_pb": (f[campo] - f.bruto).abs().mean() * 1e4,
                "error_predecir_cero_pb": f.bruto.abs().mean() * 1e4,
                "efectivo_pb_sesion": 0.0,
            }
            if periodo == "total":
                por_sesion = f[neto].groupby(f.cierre_sesion).sum() * 1e4
                fila["ic025_neto"], fila["ic975_neto"] = intervalo(por_sesion)
                fila["azar_pb_sesion"] = azar.mean()
                fila["azar_p95"] = np.quantile(azar, 0.95)
                fila["fraccion_azar_iguala_o_supera"] = (
                    1 + (azar >= fila["neto_pb_sesion"] - 1e-12).sum()
                ) / (1 + len(azar))
            filas.append(fila)
    return pd.DataFrame(filas)


def comparar(d):
    cambio = d.lado_memoria.ne(d.lado_base)
    delta = (d.neto_memoria - d.neto_base).groupby(d.cierre_sesion).sum() * 1e4
    bajo, alto = intervalo(delta)
    return {
        "activo": d.activo.iloc[0],
        "decisiones_distintas": int(cambio.sum()),
        "propuestas_rechazadas": int(d.motivo.eq("correccion_por_errores").sum()),
        "mejora_pb_sesion": delta.mean(),
        "ic025": bajo,
        "ic975": alto,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument(
        "--salidas", type=Path, default=Path("salidas/direccion_adaptativa")
    )
    args = parser.parse_args()
    diarios, metricas, diferencias, estados = [], [], [], {}
    for simbolo, barras in leer_bloques(args.parquet):
        if simbolo in estados:
            raise ValueError(f"Histórico repetido para {simbolo}")
        d, estados[simbolo] = reproducir(barras)
        diarios.append(d)
        metricas.append(resumen(d))
        diferencias.append(comparar(d))
    if not diarios:
        raise ValueError("Sin barras en el período de diseño")
    args.salidas.mkdir(exist_ok=True, parents=True)
    tabla = pd.concat(metricas)
    pd.concat(diarios).to_csv(args.salidas / "decisiones.csv")
    tabla.to_csv(args.salidas / "resultados.csv", index=False)
    pd.DataFrame(diferencias).to_csv(args.salidas / "cambios.csv", index=False)
    (args.salidas / "memoria.json").write_text(
        json.dumps(estados, allow_nan=False), encoding="utf-8"
    )
    print(tabla.loc[tabla.periodo.eq("total")].round(5).to_string(index=False))
    print(pd.DataFrame(diferencias).round(5).to_string(index=False))


if __name__ == "__main__":
    main()
