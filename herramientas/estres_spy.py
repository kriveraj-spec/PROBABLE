"""Prueba pareada de demora y costos sobre decisiones congeladas de SPY."""

import argparse

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from herramientas.rango_spy import CORTE, COSTE, PASO, calificar, reproducir


def escenarios(barras, corte):
    if corte.tz is None or corte > CORTE:
        raise ValueError("el estrés retrospectivo usa solo el periodo de diseño")
    filas = []
    for tipo, fila in reproducir(barras, corte):
        if tipo == "pronostico":
            p = fila
            continue
        if p["accion"] == "esperar":
            continue
        inicio = pd.Timestamp(p["desde"])
        final = barras.at[pd.Timestamp(p["hasta"]) - PASO, "close"]
        for minutos in (0, 15, 30):
            apertura = barras.at[inicio + pd.Timedelta(minutes=minutos), "open"]
            for coste in (COSTE, 2 * COSTE):
                q = calificar(p, fila["retorno"], apertura, final, coste)
                filas.append(
                    {
                        "desde": inicio,
                        "accion": p["accion"],
                        "demora_min": minutos,
                        "coste_pb_lado": coste * 10000,
                        "delta_salida_pb": (q["salir"] - q["mantener"]) * 10000,
                        "delta_pb": (q["elegida"] - q["mantener"]) * 10000,
                        "retorno_real": fila["retorno"],
                        "retorno_previo": p["contexto"]["retorno_ultima_hora"],
                    }
                )
    return pd.DataFrame(filas)


def riesgo_y_costo(d):
    """Referencia descriptiva a igual reducción media. Cada ventana parte de una posición larga."""
    x = d[(d.demora_min == 15) & (d.coste_pb_lado == 5)]
    if x.empty:
        return pd.DataFrame()
    retorno = x.retorno_real * 10000
    reduccion_media = x.accion.map(
        {"mantener": 0.0, "reducir": 0.5, "salir": 1.0}
    ).mean()
    escenarios_pb = pd.DataFrame(
        {
            "mantener": retorno,
            "regla": retorno + x.delta_pb,
            "reduccion_constante": retorno + reduccion_media * x.delta_salida_pb,
        }
    )
    k = int(np.ceil(len(x) * 0.05))
    return pd.DataFrame(
        {
            "media_pb": escenarios_pb.mean(),
            "media_peor_5pct_pb": escenarios_pb.apply(lambda v: v.nsmallest(k).mean()),
        }
    )


def tendencia(d):
    # Una evaluación por ventana, aunque se simulen seis formas de ejecutarla.
    ventanas = d.drop_duplicates("desde")
    con_senal = ventanas[ventanas.retorno_previo.ne(0)]
    real = np.sign(con_senal.retorno_real)
    return {
        "horas": len(con_senal),
        "sin_senal": len(ventanas) - len(con_senal),
        "cierres_planos": int(real.eq(0).sum()),
        "aciertos_continuacion": int(np.sign(con_senal.retorno_previo).eq(real).sum()),
        "aciertos_siempre_sube": int(real.eq(1).sum()),
    }


def apertura_y_cierre(barras, corte):
    """Diagnóstico direccional inspirado en Gao et al. Una fila por sesión regular completa."""
    if corte.tz is None or corte > CORTE:
        raise ValueError("corte fuera del periodo de diseño")
    precios = barras.close.loc[barras.index + PASO <= corte]
    columnas = ["desde", "retorno_previo", "retorno_real"]
    if precios.empty:
        return pd.DataFrame(columns=columnas)
    cal = mcal.get_calendar("NYSE").schedule(
        precios.index.min().date(), precios.index.max().date()
    )
    previo = None
    filas = []
    for abre, cierra in cal[["market_open", "market_close"]].itertuples(index=False):
        final = precios.get(cierra - PASO)
        primera = precios.get(abre + PASO)
        inicio_final = precios.get(cierra - 3 * PASO)
        if cierra - abre == pd.Timedelta(hours=6, minutes=30) and all(
            pd.notna(x) and x > 0 for x in (previo, primera, inicio_final, final)
        ):
            filas.append(
                (cierra - 2 * PASO, primera / previo - 1, final / inicio_final - 1)
            )
        previo = final
    return pd.DataFrame(filas, columns=columnas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet")
    parser.add_argument("--corte", default=CORTE.isoformat())
    args = parser.parse_args()
    corte = pd.Timestamp(args.corte)
    if corte.tz is None or corte > CORTE:
        parser.error("corte fuera del periodo de diseño")
    barras = pd.read_parquet(
        args.parquet,
        columns=["timestamp", "open", "close"],
        filters=[
            ("symbol", "==", "SPY"),
            ("timestamp", "<=", (corte - PASO).to_pydatetime()),
        ],
    ).set_index("timestamp")
    print("Apertura y última media hora:", tendencia(apertura_y_cierre(barras, corte)))
    d = escenarios(barras, corte)
    if d.empty:
        print("Sin ventanas evaluables.")
        return
    print(
        d.groupby(["accion", "demora_min", "coste_pb_lado"])
        .delta_pb.agg(["count", "mean"])
        .to_string()
    )
    print("Dirección del siguiente cierre:", tendencia(d))
    print("Riesgo y costo por hora (15 min, 5 pb por lado):")
    print(riesgo_y_costo(d).to_string())
    intervenciones = d[
        (d.accion != "mantener") & (d.demora_min == 15) & (d.coste_pb_lado == 5)
    ]
    print(
        "Intervenciones según el movimiento de la hora anterior (15 min, 5 pb por lado):"
    )
    print(
        intervenciones.groupby(
            intervenciones.retorno_previo.map(
                lambda r: "baja" if r < 0 else "sube" if r > 0 else "plano"
            )
        )
        .delta_pb.agg(["count", "mean"])
        .to_string()
    )


if __name__ == "__main__":
    main()
