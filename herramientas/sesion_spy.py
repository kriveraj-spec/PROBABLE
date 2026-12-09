"""Observación horaria SIP durante una sesión regular o auditoría de una fecha."""

import argparse
import sqlite3
import time
from datetime import date

import pandas as pd
import pandas_market_calendars as mcal
from alpaca.common.exceptions import APIError
from requests.exceptions import ConnectionError, Timeout

from herramientas import fuente_spy, rango_spy
from herramientas.informe_spy import seccion_spy

MINUTO = pd.Timedelta(minutes=1)


def horarios(fecha):
    cal = mcal.get_calendar("NYSE").schedule(fecha, fecha)
    if cal.empty:
        return []
    sesion = cal.iloc[0]
    return list(
        pd.date_range(
            sesion.market_open + 5 * rango_spy.PASO,
            sesion.market_close - 4 * rango_spy.PASO,
            freq="1h",
        )
    )


def registros(ruta, horarios):
    if not horarios or not ruta.exists():
        return {}
    with sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro", uri=True) as db:
        if not db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='diario'"
        ).fetchone():
            return {}
        filas = db.execute(
            """SELECT desde,tipo,registrado FROM diario WHERE protocolo=?
            AND desde BETWEEN ? AND ?""",
            (
                rango_spy.PROTOCOLO + "-observado-sip",
                horarios[0].isoformat(),
                horarios[-1].isoformat(),
            ),
        )
        return {(pd.Timestamp(t), tipo): pd.Timestamp(reg) for t, tipo, reg in filas}


def auditoria(ruta, fecha, ahora):
    horas = horarios(fecha)
    eventos = registros(ruta, horas)
    filas = []
    for inicio in horas:
        registro = eventos.get((inicio, "pronostico"))
        cierre = eventos.get((inicio, "resultado"))
        if registro is not None and registro <= ahora:
            demora = (registro - inicio).total_seconds()
            estado = "registrada" if 0 <= demora <= 60 else "fuera de plazo"
        else:
            demora = None
            estado = (
                "perdida"
                if ahora > inicio + MINUTO
                else "abierta"
                if ahora >= inicio
                else "futura"
            )
        filas.append(
            {
                "inicio_lima": inicio.tz_convert("America/Lima").strftime("%H:%M"),
                "estado": estado,
                "segundos_hasta_registro": demora,
                "calificada": cierre is not None and cierre <= ahora,
            }
        )
    return pd.DataFrame(filas)


def observar(
    ruta,
    fecha,
    sincronizar=fuente_spy.sincronizar,
    reloj=lambda: pd.Timestamp.now(tz="UTC"),
    dormir=time.sleep,
):
    horas = horarios(fecha)
    if not horas:
        return
    # El último vencimiento también necesita una consulta, aun sin otra señal nueva.
    puntos = horas + [horas[-1] + pd.Timedelta(hours=1)]
    for punto in puntos:
        fin = punto + MINUTO
        if reloj() > fin:
            continue
        while (espera := (punto - reloj()).total_seconds()) > 0:
            dormir(min(60, espera))
        while reloj() <= fin:
            instante = reloj()
            try:
                sincronizar(ruta, instante)
            except (ConnectionError, Timeout, fuente_spy.SinBarras) as exc:
                print(f"Pendiente de datos ({type(exc).__name__})", flush=True)
                dormir(5)
                continue
            except APIError as exc:
                if exc.status_code not in (408, 429, 500, 502, 503, 504):
                    raise
                print(
                    f"Proveedor temporalmente no disponible (HTTP {exc.status_code})",
                    flush=True,
                )
                dormir(5)
                continue
            eventos = registros(ruta, horas)
            necesita_pronostico = (
                punto in horas and (punto, "pronostico") not in eventos
            )
            anterior = punto - pd.Timedelta(hours=1)
            necesita_cierre = (anterior, "pronostico") in eventos and (
                anterior,
                "resultado",
            ) not in eventos
            if not (necesita_pronostico or necesita_cierre):
                print(seccion_spy(ruta, reloj()), flush=True)
                break
            dormir(5)
    # Recupera calificaciones pendientes si se inicia después de la última ventana.
    if reloj() > puntos[-1] + MINUTO:
        eventos = registros(ruta, horas)
        if any(
            (h, "pronostico") in eventos and (h, "resultado") not in eventos
            for h in horas
        ):
            sincronizar(ruta, reloj())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--auditar",
        type=date.fromisoformat,
        metavar="AAAA-MM-DD",
        help="Solo lectura del diario local",
    )
    args = parser.parse_args()
    hoy = pd.Timestamp.now(tz="America/New_York").date()
    fecha = args.auditar or hoy
    if not args.auditar:
        observar(rango_spy.DIARIO, fecha)
    d = auditoria(rango_spy.DIARIO, fecha, pd.Timestamp.now(tz="UTC"))
    print(d.to_string(index=False) if not d.empty else "Sin sesión regular NYSE.")


if __name__ == "__main__":
    main()
