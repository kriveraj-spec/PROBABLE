"""Simulación de una posición larga en SPY. Barras Alpaca de 15 min, inicio en UTC."""

import argparse
import json
import sqlite3
from collections import defaultdict, deque
from datetime import UTC, datetime
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from probable.riesgo_corto import PASO, ventanas

CORTE = pd.Timestamp("2021-12-31 16:00", tz="America/New_York")
Z = NormalDist().inv_cdf(0.90)
COSTE = 0.0005  # Por lado, sobre el nominal efectivamente negociado.
DIARIO = Path(__file__).resolve().parents[1] / "salidas" / "rango_spy.sqlite"
PROTOCOLO = "spy-rango80-contexto-v2"


def reproducir(barras, corte):
    """Emite primero, registra el resultado después. Los retornos se expresan en fracciones."""
    if (
        not np.isfinite(barras[["open", "close"]].to_numpy()).all()
        or (barras[["open", "close"]] <= 0).any().any()
    ):
        raise ValueError("precios ausentes o inválidos")
    memoria = deque(maxlen=120)
    por_hora = defaultdict(lambda: deque(maxlen=20))
    for desde, hasta, sigma, r in ventanas(barras.close, "hora", corte).itertuples(
        index=False, name=None
    ):
        precio = float(barras.at[desde - PASO, "close"])
        ny = desde.tz_convert("America/New_York")
        previas = por_hora[(ny.hour, ny.minute)]
        apertura = ny.normalize() + pd.Timedelta(hours=9, minutes=30)
        inicio = barras.open.get(apertura)
        contexto = {
            "hora_ny": ny.strftime("%H:%M"),
            "retorno_ultima_hora": precio / barras.at[desde - 5 * PASO, "close"] - 1,
            "retorno_desde_apertura": None if pd.isna(inicio) else precio / inicio - 1,
            "volatilidad_estimada_hora": sigma,
            "sesiones_previas_misma_hora": len(previas),
            "volatilidad_relativa": sigma / float(np.median(previas))
            if len(previas) >= 5
            else None,
            "coste_supuesto_pb_por_lado": COSTE * 10000,
        }
        previas.append(sigma)
        p = {
            "desde": desde.isoformat(),
            "hasta": hasta.isoformat(),
            "precio": precio,
            "n": len(memoria),
            "accion": "esperar",
            "contexto": contexto,
        }
        if len(memoria) >= 20:
            bajo, alto = np.quantile(memoria, [0.10, 0.90]) * sigma
            exposicion = 0 if bajo <= -0.01 else 0.5 if bajo <= -0.005 else 1
            p.update(
                bajo=bajo,
                alto=alto,
                base_bajo=-Z * sigma,
                base_alto=Z * sigma,
                precio_bajo=precio * (1 + bajo),
                precio_alto=precio * (1 + alto),
                accion={0: "salir", 0.5: "reducir", 1: "mantener"}[exposicion],
            )
        yield "pronostico", p
        if hasta > corte or pd.isna(r):
            continue
        q = {"desde": desde.isoformat(), "retorno": float(r)}
        if p["accion"] != "esperar":
            for prefijo, l, u in [("modelo", bajo, alto), ("base", -Z * sigma, Z * sigma)]:
                q[prefijo + "_cubre"] = int(l <= r <= u)
                q[prefijo + "_ancho"] = u - l
                q[prefijo + "_score"] = u - l + 10 * (max(l - r, 0) + max(r - u, 0))
            apertura = barras.at[desde, "open"]
            final = precio * (1 + r)
            # Misma posición inicial y final: vender una fracción y recomprarla al cierre.
            q["mantener"] = float(r)
            for nombre, fraccion in [("reducir", 0.5), ("salir", 1)]:
                q[nombre] = r + fraccion * (apertura * (1 - COSTE) - final * (1 + COSTE)) / precio
            q["elegida"] = q[p["accion"]]
        yield "resultado", q
        memoria.append(float(r / sigma))


def guardar(eventos, ruta, observacion=False):
    with sqlite3.connect(ruta) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS diario
                   (protocolo TEXT, tipo TEXT, desde TEXT, registrado TEXT, datos TEXT,
                    PRIMARY KEY(protocolo,tipo,desde))""")
        protocolo = PROTOCOLO + ("-observado" if observacion else "-historico")
        filas = []
        for tipo, fila in eventos:
            ahora = datetime.now(UTC)
            datos = json.dumps(fila, sort_keys=True, allow_nan=False)
            clave = (protocolo, tipo, fila["desde"])
            anterior = db.execute(
                "SELECT datos FROM diario WHERE protocolo=? AND tipo=? AND desde=?", clave
            ).fetchone()
            if anterior and anterior[0] != datos:
                raise ValueError(
                    f"El histórico cambió en {clave}; conservar el diario y usar otro archivo"
                )
            if observacion:
                if tipo == "pronostico":
                    demora = ahora - pd.Timestamp(fila["desde"])
                    if not pd.Timedelta(0) <= demora <= pd.Timedelta(minutes=1):
                        continue
                elif not db.execute(
                    "SELECT 1 FROM diario WHERE protocolo=? AND tipo='pronostico' AND desde=?",
                    (protocolo, fila["desde"]),
                ).fetchone():
                    continue
            if not anterior:
                db.execute(
                    "INSERT INTO diario VALUES(?,?,?,?,?)",
                    (*clave, ahora.isoformat(), datos),
                )
            if tipo == "resultado" and "modelo_score" in fila:
                (original,) = db.execute(
                    "SELECT datos FROM diario WHERE protocolo=? AND tipo='pronostico' AND desde=?",
                    (protocolo, fila["desde"]),
                ).fetchone()
                filas.append({**fila, "accion": json.loads(original)["accion"]})
    return pd.DataFrame(filas)


def comparar_decisiones(d):
    """Mismo número de cada acción, redistribuido al azar sobre las mismas horas."""
    acciones = ["mantener", "reducir", "salir"]
    conteo = d.accion.value_counts().reindex(acciones, fill_value=0)
    pesos = conteo / len(d)
    # Esperanza exacta de la permutación, con el coste de cada acción en cada ventana.
    referencia = d[acciones].mul(pesos, axis="columns").sum(axis=1)
    diferencia = (d.elegida - d.mantener) * 10000
    tabla = pd.DataFrame(
        {"horas": conteo, "delta_vs_mantener_pb": diferencia.groupby(d.accion).mean()}
    )
    return tabla.reindex(acciones), float((d.elegida - referencia).mean() * 10000)


def actualizar(parquet, diario, corte, observacion):
    filtros = [("symbol", "==", "SPY"), ("timestamp", "<=", (corte - PASO).to_pydatetime())]
    if observacion:
        filtros.append(
            ("timestamp", ">=", pd.Timestamp("2026-12-09", tz="America/New_York").to_pydatetime())
        )
    barras = pd.read_parquet(
        parquet,
        columns=["timestamp", "open", "close"],
        filters=filtros,
    ).set_index("timestamp")
    if barras.empty:
        raise ValueError("sin barras de SPY antes del corte")
    diario.parent.mkdir(parents=True, exist_ok=True)
    return guardar(reproducir(barras, corte), diario, observacion=observacion)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("parquet", type=Path)
    ap.add_argument("--diario", default=DIARIO, type=Path)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--corte", default=None)
    modo.add_argument(
        "--observar",
        action="store_true",
        help="Registrar la ventana al abrirse, con barras locales posteriores al periodo sellado",
    )
    args = ap.parse_args()
    corte = pd.Timestamp.now(tz="UTC") if args.observar else pd.Timestamp(args.corte or CORTE)
    if corte.tz is None or (not args.observar and corte > CORTE):
        ap.error("usar corte con zona horaria dentro del tramo de diseño (hasta 2021)")
    d = actualizar(args.parquet, args.diario, corte, args.observar)
    if args.observar:
        with sqlite3.connect(args.diario) as db:
            ultima = db.execute(
                "SELECT datos FROM diario WHERE protocolo=? AND tipo='pronostico' ORDER BY desde DESC LIMIT 1",
                (PROTOCOLO + "-observado",),
            ).fetchone()
        aviso = json.loads(ultima[0]) if ultima else {}
        if aviso and pd.Timestamp(aviso["hasta"]) > pd.Timestamp.now(tz="UTC"):
            print("Observación vigente:", json.dumps(aviso, ensure_ascii=False))
        else:
            print("Sin observación vigente")
    print("Ventanas evaluadas:", len(d))
    if not d.empty:
        print(d.drop(columns=["desde", "accion"]).mean().to_string())
        tabla, delta = comparar_decisiones(d)
        print(tabla.to_string())
        print(f"Diferencia media frente a igual frecuencia de decisiones: {delta:.4f} pb/hora")


if __name__ == "__main__":
    main()
