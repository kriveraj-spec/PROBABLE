"""Ensaya 2160 reglas por activo y congela anualmente la elegida para el siguiente año."""

import argparse
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.direccion_dos_horas import flujos, preparar
from herramientas.entrenar_entradas import leer_bloques
from probable.entradas_dos_horas import muestras

CAMPOS = ["patron", "lado", "turno", "impulso_min", "ubicacion_min", "volumen_min"]
REGLAS = tuple(
    product(
        ("continuacion", "reversion"),
        ("ambos", "largo", "corto"),
        ("ambos", "manana", "tarde"),
        (0.0, 0.1, 0.25, 0.5, 0.75),
        (-1.0, 0.0, 0.25, 0.5),
        (0.0, 0.5, 0.75, 1.0, 1.25, 1.5),
    )
)


def acciones(p):
    """Filas temporales y columnas de reglas; solo consulta rasgos disponibles al decidir."""
    signo = np.sign(p.impulso.to_numpy()).astype("int8")
    fuerza = p.impulso.abs().to_numpy() / p.riesgo.to_numpy()
    extremo = signo * (2 * p.ubicacion.to_numpy() - 1)
    volumen = np.expm1(p.vol_rel.to_numpy())
    tarde = p.tarde.to_numpy(dtype=bool)
    matriz = np.empty((len(p), len(REGLAS)), dtype="int8")
    for j, (patron, lado, turno, minimo, ubicacion, vol) in enumerate(REGLAS):
        sentido = signo if patron == "continuacion" else -signo
        aplica = (fuerza >= minimo) & (extremo >= ubicacion) & (volumen >= vol)
        if lado != "ambos":
            aplica &= sentido == (1 if lado == "largo" else -1)
        if turno != "ambos":
            aplica &= tarde == (turno == "tarde")
        matriz[:, j] = np.where(aplica, sentido, 0)
    return matriz


def resultado(lado, bruto, **costos):
    largo, corto = flujos(bruto, **costos)
    return np.where(lado > 0, largo, np.where(lado < 0, corto, 0.0))


def buscar(p):
    if not p.index.is_unique or not p.index.is_monotonic_increasing:
        raise ValueError("Se espera un turno único y ordenado por activo")
    if not np.isfinite(p.bruto).all():
        raise ValueError("Falta el precio exacto para liquidar un turno")
    a = acciones(p)
    neto = resultado(a, p.bruto.to_numpy()[:, None])
    historial, diario = [], []
    calendario = p.index.tz_localize(None).to_period("W-FRI")
    for anio in range(2018, 2022):
        previo = (p.salida < pd.Timestamp(f"{anio}-01-01", tz="UTC")).to_numpy()
        prueba = p.index.year == anio
        if not previo.any() or not prueba.any():
            raise ValueError(f"Falta histórico o evaluación en {anio}")
        activo = a[previo] != 0
        semanas = calendario[previo]
        inicios = np.r_[0, np.flatnonzero(semanas[1:] != semanas[:-1]) + 1]
        n = activo.sum(axis=0)
        ns = np.logical_or.reduceat(activo, inicios, axis=0).sum(axis=0)
        media = neto[previo].mean(axis=0)
        candidatas = (n >= 40) & (ns >= 12) & (media > 0)
        j = int(np.argmax(np.where(candidatas, media, -np.inf))) if candidatas.any() else -1
        tabla = pd.DataFrame(REGLAS, columns=CAMPOS).assign(
            anio=anio,
            regla=np.arange(len(REGLAS)),
            compras_o_cortos=n,
            semanas=ns,
            media_previa_pb=media * 1e4,
            candidata=candidatas,
        )
        tabla["seleccionada"] = tabla.regla == j
        # Diagnóstico posterior a congelar j; estas columnas nunca entran en la selección.
        tabla["operaciones_anio_siguiente"] = (a[prueba] != 0).sum(axis=0)
        tabla["media_anio_siguiente_pb"] = neto[prueba].mean(axis=0) * 1e4
        historial.append(tabla)
        f = p.loc[prueba, ["activo", "entrada", "salida", "tarde", "bruto"]].copy()
        f["regla"] = j
        f["lado"] = a[prueba, j] if j >= 0 else 0
        f["neto"] = resultado(f.lado, f.bruto)
        diario.append(f)
    return pd.concat(diario), pd.concat(historial, ignore_index=True)


def control_azar(d, repeticiones=10000, semilla=84):
    """Baraja las acciones dentro de mes y turno; preserva su número y los costos de cada lado."""
    rng = np.random.default_rng(semilla)
    total = np.zeros(repeticiones)
    mes = d.index.tz_localize(None).to_period("M")
    for _, f in d.groupby([mes, "tarde"], sort=True):
        lados = f.lado.to_numpy()
        if np.all(lados == lados[0]):
            total += f.neto.sum()
            continue
        bruto = f.bruto.to_numpy()
        for i in range(0, repeticiones, 256):
            lote = min(256, repeticiones - i)
            opciones = rng.permuted(np.tile(lados, (lote, 1)), axis=1)
            total[i : i + lote] += resultado(opciones, bruto).sum(axis=1)
    return total * 1e4 / len(d)


def estresar(d, aperturas):
    f = d.copy()
    demora = pd.Timedelta("15min")
    entrada = aperturas.reindex(f.entrada + demora).to_numpy()
    salida = aperturas.reindex(f.salida).to_numpy()
    f["demora_15"] = resultado(f.lado, salida / entrada - 1)
    f["doble_costo"] = resultado(f.lado, f.bruto, costo=0.001)
    f["sin_costos"] = resultado(f.lado, f.bruto, costo=0.0, prestamo=0.0)
    return f


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/busqueda_2h"))
    args = parser.parse_args()
    decisiones, ensayos, resumen = [], [], []
    vistos = set()
    for simbolo, b in leer_bloques(args.parquet):
        if simbolo in vistos:
            raise ValueError(f"Se requiere un histórico único por símbolo: {simbolo}")
        vistos.add(simbolo)
        p = preparar(muestras(b).assign(activo=simbolo))
        d, h = buscar(p)
        d = estresar(d, b.set_index("timestamp").open)
        aleatorio = control_azar(d)
        media = d.neto.mean() * 1e4
        resumen.append(
            {
                "activo": simbolo,
                "turnos": len(d),
                "operaciones": int(d.lado.ne(0).sum()),
                "neto_pb_turno": media,
                "doble_costo_pb": d.doble_costo.mean() * 1e4,
                "sin_costos_pb": d.sin_costos.mean() * 1e4,
                "demora_15_pb": d.demora_15.mean(skipna=False) * 1e4,
                "demoras_sin_precio": int(d.demora_15.isna().sum()),
                "azar_p025": np.quantile(aleatorio, 0.025),
                "azar_media": aleatorio.mean(),
                "azar_p975": np.quantile(aleatorio, 0.975),
                "replicas": len(aleatorio),
                "fraccion_azar_igual_o_mejor": np.mean(aleatorio >= media - 1e-12),
            }
        )
        decisiones.append(d)
        ensayos.append(h.assign(activo=simbolo))
    if not vistos:
        raise ValueError("Sin barras de diseño")
    args.salidas.mkdir(parents=True, exist_ok=True)
    pd.concat(decisiones).to_csv(args.salidas / "decisiones.csv")
    pd.concat(ensayos).to_csv(args.salidas / "ensayos.csv", index=False)
    tabla = pd.DataFrame(resumen)
    tabla.to_csv(args.salidas / "resumen.csv", index=False)
    print(tabla.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
