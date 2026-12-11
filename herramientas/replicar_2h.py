"""Reproduce las carteras de dos horas y genera el relevo agregado para Claude y Codex."""

import argparse
import hashlib
import json
import platform
import tempfile
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal

from herramientas.autocritica_2h import cartera, ejecutar, preparar
from herramientas.buscar_reglas_2h import resultado
from herramientas.compartir_replica import compartir
from herramientas.direccion_adaptativa import intervalo, reproducir
from herramientas.direccion_dos_horas import flujos
from herramientas.entrenar_entradas import leer_bloques
from herramientas.senales_negociacion import CLAUDE
from probable.episodios_2h import recordar
from probable.selector_cartera_2h import aplicar, seleccionar

RAIZ = Path(__file__).resolve().parents[1]


def huella_datos(barras):
    """Identifica exclusivamente el bloque de diseño, sin incluir rutas locales."""
    b = barras.sort_values("timestamp")
    tiempos = pd.to_datetime(b.timestamp, utc=True).astype("datetime64[ns, UTC]")
    huella = hashlib.sha256(tiempos.astype("int64").to_numpy(dtype="<i8").tobytes())
    huella.update(
        b[["open", "high", "low", "close", "volume"]].to_numpy(dtype="<f8").tobytes()
    )
    return huella.hexdigest()


def huella_codigo():
    huella = hashlib.sha256()
    modulos = {
        "herramientas": [
            "replicar_2h",
            "autocritica_2h",
            "buscar_reglas_2h",
            "direccion_adaptativa",
            "direccion_dos_horas",
            "entrenar_entradas",
            "senales_negociacion",
        ],
        "probable": [
            "selector_cartera_2h",
            "direccion_adaptativa",
            "entradas_dos_horas",
            "episodios_2h",
            "g01",
        ],
    }
    for carpeta, nombres in modulos.items():
        for nombre in nombres:
            archivo = RAIZ / carpeta / (nombre + ".py")
            huella.update(archivo.read_text(encoding="utf-8").encode())
    return huella.hexdigest()


def plan(d, lado, estimado, revisar=False):
    """Solo los candidatos de la estrategia. El ranking desconoce la liquidación."""
    f = d.loc[d[lado].ne(0)]
    posiciones = f[["activo", "cierre_sesion", "entrada", "salida"]].copy()
    posiciones["lado_final"] = f[lado]
    largo, corto = flujos(f[estimado])
    posiciones["margen"] = largo.where(f[lado] > 0, corto)
    bruto = f.bruto
    if revisar:
        bruto = bruto.where(~f.temprana, f.bruto60)
    posiciones["neto"] = resultado(f[lado], bruto)
    posiciones["doble"] = resultado(f[lado], bruto, costo=0.001, prestamo=0.0004)
    return posiciones


def registrar_episodios(planes, tipo, panel):
    for _, grupo in recordar(panel).groupby("activo"):
        d = ejecutar(grupo)
        planes[tipo].append(plan(d, "lado_final", "estimado", revisar=True))
        planes[tipo + "_base"].append(plan(d, "lado_base", "estimado"))


def liquidar(planes, calendario):
    netos, dobles, operaciones = {}, {}, {}
    for nombre, activos in planes.items():
        candidatos = pd.concat(activos)
        elegidas = cartera(candidatos) if len(candidatos) else candidatos
        grupo = elegidas.groupby("cierre_sesion")
        netos[nombre] = grupo.neto.sum().reindex(calendario, fill_value=0.0)
        dobles[nombre] = grupo.doble.sum().reindex(calendario, fill_value=0.0)
        operaciones[nombre] = grupo.size().reindex(calendario, fill_value=0)
    return pd.DataFrame(netos), pd.DataFrame(dobles), pd.DataFrame(operaciones)


def evaluar(planes, calendario):
    netos, dobles, operaciones = liquidar(planes, calendario)
    eleccion = seleccionar(netos, operaciones.gt(0))
    for tabla in [netos, dobles, operaciones]:
        tabla["selector"] = aplicar(eleccion, tabla)
        tabla["efectivo"] = 0
    filas = []
    for nombre, serie in netos.items():
        acumulado = serie.cumsum()
        meses = serie.groupby(serie.index.strftime("%Y-%m")).sum()
        inferior, superior = intervalo(serie * 1e4)
        filas.append(
            {
                "modelo": nombre,
                "operaciones": int(operaciones[nombre].sum()),
                "meses_activos": int(
                    operaciones.index[operaciones[nombre] > 0]
                    .strftime("%Y-%m")
                    .nunique()
                ),
                "neto_pb": float(serie.mean() * 1e4),
                "doble_pb": float(dobles[nombre].mean() * 1e4),
                "sin_mejor_mes_pb": float(
                    (serie.sum() - max(0, meses.max())) * 1e4 / len(serie)
                ),
                "caida_maxima_pb": float(
                    (acumulado.cummax().clip(lower=0) - acumulado).max() * 1e4
                ),
                "ic95_pb": [float(inferior), float(superior)],
            }
        )
    contraste = None
    if "compartida" in netos:
        delta = (netos.compartida - netos.individual) * 1e4
        contraste = {"delta_pb": float(delta.mean()), "ic95_pb": list(intervalo(delta))}
    diario = eleccion.join(netos.add_prefix("neto_")).join(
        operaciones.add_prefix("operaciones_")
    )
    return filas, contraste, diario


def revisar_esperas(diario):
    """Descompone las esperas después de decidir, sin escoger el ganador de cada sesión."""
    pausas = diario.loc[
        diario.elegida.eq("efectivo") & diario.motivo.ne("calentamiento")
    ]
    alternativas = pausas.filter(regex="^neto_").drop(
        columns=["neto_selector", "neto_efectivo"]
    )
    gana = alternativas.gt(0).any(axis=1)
    pierde = alternativas.lt(0).any(axis=1)
    return {
        "total": len(pausas),
        "solo_perdidas": int((pierde & ~gana).sum()),
        "solo_ganancias": int((gana & ~pierde).sum()),
        "mixtas": int((gana & pierde).sum()),
        "sin_cambio": int((~gana & ~pierde).sum()),
    }


def revisar_cobertura(barras, esperadas):
    """Cuenta aperturas esperadas sin rellenar huecos ni leer precios posteriores."""
    horas = pd.DatetimeIndex(pd.to_datetime(barras.timestamp, utc=True))
    faltantes = esperadas.difference(horas)
    if faltantes.empty:
        return None
    return {
        "velas_ausentes": len(faltantes),
        "sesiones_afectadas": faltantes.normalize().nunique(),
    }


def replicar(archivos, *, parcial=False):
    # El orden también decide los empates entre estrategias.
    planes = {"lineal": [], "individual": [], "individual_base": []}
    paneles, datos = {}, {}
    sesiones = mcal.get_calendar("NYSE").schedule(
        start_date="2016-01-01", end_date="2021-12-31"
    )
    calendario = pd.DatetimeIndex(
        sesiones.loc["2018":].market_close, name="cierre_sesion"
    )
    esperadas = mcal.date_range(
        sesiones, frequency="15min", closed="left", force_close=False
    )
    excluidos = {}
    for simbolo, barras in leer_bloques(archivos):
        if simbolo not in CLAUDE or simbolo in datos or simbolo in excluidos:
            raise ValueError(f"Símbolo inesperado o duplicado: {simbolo}")
        print(f"Revisando {simbolo}...", flush=True)
        if parcial:
            incidencia = revisar_cobertura(barras, esperadas)
            if incidencia:
                excluidos[simbolo] = incidencia
                print(f"{simbolo} excluido: {incidencia}", flush=True)
                continue
        datos[simbolo] = huella_datos(barras)
        d, _ = reproducir(barras)
        fechas = pd.DatetimeIndex(d.cierre_sesion.unique(), name="cierre_sesion")
        if not calendario.equals(fechas):
            raise ValueError(f"Calendario incompatible para {simbolo}")
        planes["lineal"].append(plan(d, "lado_memoria", "ajustado"))
        paneles[simbolo] = preparar(barras)
        registrar_episodios(planes, "individual", paneles[simbolo])
    if not datos:
        raise ValueError("Sin datos de diseño")
    if len(datos) > 1:
        print(f"Comparando memorias de {len(datos)} activos...", flush=True)
        planes.update(compartida=[], compartida_base=[])
        registrar_episodios(planes, "compartida", pd.concat(paneles.values()))
    filas, contraste, diario = evaluar(planes, calendario)
    informe = {
        "protocolo": 1,
        "codigo": huella_codigo(),
        "barras": datos,
        "faltan": sorted(CLAUDE - set(datos)),
        "excluidos_por_cobertura": excluidos,
        "sesiones": len(calendario),
        "python": platform.python_version(),
        "versiones": {
            k: version(k)
            for k in ["pandas", "numpy", "scipy", "pandas-market-calendars"]
        },
        "carteras": filas,
        "transferencia": contraste,
        "motivos_selector": diario.motivo.value_counts().to_dict(),
        "esperas": revisar_esperas(diario),
    }
    return informe, diario


def texto(informe):
    activos = ", ".join(sorted(informe["barras"]))
    faltan = ", ".join(informe["faltan"]) or "ninguno"
    lineas = [
        "# Réplica de carteras de dos horas",
        "",
        f"Activos incluidos en la simulación — {activos}.",
        f"Activos pendientes — {faltan}.",
        f"Evaluación de 2018 a 2021 sobre {informe['sesiones']} sesiones. Una posición simultánea.",
        "Los promedios incluyen el efectivo. Los importes se expresan en puntos básicos sobre nominal fijo.",
        "",
        "| Cartera | Operaciones | Meses activos | Neto/sesión | Costo doble/sesión | Sin mejor mes/sesión | Caída máxima |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in informe["carteras"]:
        lineas.append(
            f"| {r['modelo']} | {r['operaciones']} | {r['meses_activos']} | {r['neto_pb']:.4f} | "
            f"{r['doble_pb']:.4f} | {r['sin_mejor_mes_pb']:.4f} | {r['caida_maxima_pb']:.4f} |"
        )
    if informe.get("excluidos_por_cobertura"):
        lineas.extend(
            ["", "Réplica parcial. Faltan barras regulares en estos activos.", ""]
        )
        for simbolo, detalle in sorted(informe["excluidos_por_cobertura"].items()):
            lineas.append(
                f"- {simbolo} con {detalle['velas_ausentes']} velas ausentes "
                f"en {detalle['sesiones_afectadas']} sesiones."
            )
    t = informe["transferencia"]
    lineas.append("")
    if t is None:
        lineas.append(
            "Con un solo activo queda pendiente medir el efecto de compartir experiencias."
        )
    else:
        bajo, alto = t["ic95_pb"]
        lineas.append(
            f"Memoria compartida menos individual por sesión, {t['delta_pb']:+.4f} pb "
            f"(intervalo descriptivo del 95 % de {bajo:+.4f} a {alto:+.4f})."
        )
    motivos = informe["motivos_selector"]
    lineas.append(
        f"El selector asignó una estrategia en {motivos.get('puntuacion_positiva', 0)} sesiones. "
        f"Hubo {motivos.get('calentamiento', 0)} de calentamiento, "
        f"{motivos.get('pocas_sesiones_activas', 0)} con actividad insuficiente y "
        f"{motivos.get('sin_ventaja_reciente', 0)} sin ventaja reciente."
    )
    pausas = informe["esperas"]
    lineas.extend(
        [
            "",
            "## Revisión posterior de las esperas",
            "",
            (
                f"En {pausas['total']} jornadas de espera después del calentamiento, los resultados "
                "netos de las demás estrategias se distribuyeron así."
            ),
            "",
            f"- Solo pérdidas o efectivo, con alguna pérdida en {pausas['solo_perdidas']} jornadas.",
            f"- Solo ganancias o efectivo, con alguna ganancia en {pausas['solo_ganancias']} jornadas.",
            f"- Ganancias y pérdidas simultáneas en {pausas['mixtas']} jornadas.",
            f"- Ninguna variación en {pausas['sin_cambio']} jornadas.",
            "",
            (
                "Estas cifras describen alternativas conocidas al cierre. Contar una oportunidad "
                "omitida no implica que se pudiera anticipar la dirección."
            ),
        ]
    )
    lineas.extend(
        [
            "",
            "Las variantes con sufijo `_base` mantienen las dos horas y omiten el filtro de autocrítica.",
            "El selector permanece en efectivo durante las primeras 126 sesiones de evaluación.",
            "El archivo JSON adjunto permite cotejar las huellas, versiones y resultados de la réplica.",
            "",
        ]
    )
    return "\n".join(lineas)


def serializar(informe):
    return (
        json.dumps(
            informe, allow_nan=False, ensure_ascii=False, indent=2, sort_keys=True
        )
        + "\n"
    )


def guardar(informe, diario, salida, destino):
    """Publica primero el diario local y solo entonces la pareja de archivos agregados."""
    contenido = serializar(informe)
    identificador = hashlib.sha256(contenido.encode()).hexdigest()[:16]
    registros = diario.to_csv(float_format="%.17g", lineterminator="\n")
    for carpeta, archivos in [
        (salida, {"diario.csv": registros}),
        (destino, {"resumen.md": texto(informe), "resultados.json": contenido}),
    ]:
        carpeta.mkdir(exist_ok=True, parents=True)
        final = carpeta / identificador
        with tempfile.TemporaryDirectory(dir=carpeta) as temporal:
            nuevo = Path(temporal) / identificador
            nuevo.mkdir()
            for nombre, valor in archivos.items():
                (nuevo / nombre).write_text(valor, encoding="utf-8", newline="\n")
            try:
                nuevo.rename(final)
            except OSError:
                if not final.is_dir():
                    raise
                if any(
                    (final / nombre).read_text(encoding="utf-8") != valor
                    for nombre, valor in archivos.items()
                ):
                    raise ValueError(
                        "La réplica existente difiere de la calculada"
                    ) from None
    return destino / identificador


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", nargs="*", type=Path, default=[RAIZ / "datos"])
    parser.add_argument(
        "--salidas", type=Path, default=RAIZ / "salidas" / "replicas_2h"
    )
    parser.add_argument(
        "--destino", type=Path, default=RAIZ / "coordinacion" / "replicas_2h"
    )
    parser.add_argument(
        "--compartir",
        action="store_true",
        help="Publicar solo los dos agregados en una rama nueva de PROBABLE",
    )
    parser.add_argument(
        "--parcial",
        action="store_true",
        help="Excluir y documentar activos con huecos en las sesiones regulares de 2016–2021",
    )
    args = parser.parse_args()
    informe, diario = replicar(args.parquet, parcial=args.parcial)
    ruta = guardar(informe, diario, args.salidas, args.destino)
    print(texto(informe))
    print(f"Informe compartible en {ruta}")
    if args.compartir:
        rama = compartir(RAIZ, ruta.name, texto(informe), serializar(informe))
        print(
            f"Informe disponible en https://github.com/kriveraj-spec/PROBABLE/tree/{rama}"
        )


if __name__ == "__main__":
    main()
