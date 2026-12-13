"""Lectura del diario de observaciones horarias para el informe común."""

import json
import sqlite3

import pandas as pd

from herramientas.rango_spy import PROTOCOLO


def seccion_spy(ruta, ahora):
    titulo = "## SPY a una hora · simulación experimental\n\n"
    if not ruta.exists():
        return titulo + "Pendiente de la primera observación horaria.\n"
    protocolo = PROTOCOLO + "-observado"
    try:
        with sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro", uri=True) as db:
            # Una sola instantánea si otra rutina está registrando el cierre.
            db.execute("BEGIN")

            reciente = db.execute(
                "SELECT protocolo FROM diario WHERE protocolo IN (?,?) AND tipo='pronostico' "
                "ORDER BY desde DESC, registrado DESC LIMIT 1",
                (protocolo, protocolo + "-sip"),
            ).fetchone()
            if not reciente:
                return titulo + "Pendiente de la primera observación horaria.\n"
            protocolo = reciente[0]

            def ultima(tipo):
                fila = db.execute(
                    "SELECT datos FROM diario WHERE protocolo=? AND tipo=? "
                    "ORDER BY desde DESC LIMIT 1",
                    (protocolo, tipo),
                ).fetchone()
                return json.loads(fila[0]) if fila else None

            p, q = ultima("pronostico"), ultima("resultado")
            if not p:
                return titulo + "Pendiente de la primera observación horaria.\n"
            hasta = pd.Timestamp(p["hasta"])
            vigente = pd.Timestamp(p["desde"]) <= ahora < hasta
            estado = "Vigente" if vigente else "Vencida"
            fin = hasta.tz_convert("America/Lima").strftime("%Y-%m-%d %H:%M")
            fuente = "SIP de Alpaca" if protocolo.endswith("-sip") else "parquet local"
            lineas = [f"{estado}. Fuente: {fuente}. Fin de la ventana: {fin} (Lima)."]
            if p["accion"] == "esperar":
                lineas.append(f"En formación, con {p['n']} resultados previos.")
            else:
                lineas.append(
                    f"Rango estimado al cierre: {p['precio_bajo']:.2f}–{p['precio_alto']:.2f} USD. "
                    f"Decisión simulada al inicio: {p['accion']}."
                )
            rel = p["contexto"]["volatilidad_relativa"]
            if rel is not None:
                lineas.append(
                    f"La volatilidad era {rel:.2f} veces la mediana de esa hora."
                )
            if q:
                fecha = (
                    pd.Timestamp(q["desde"])
                    .tz_convert("America/Lima")
                    .strftime("%Y-%m-%d %H:%M")
                )
                lineas.append(
                    f"Última ventana calificada, iniciada el {fecha} (Lima): retorno {q['retorno']:+.2%}."
                )
                if "modelo_cubre" in q:
                    acierto = "dentro" if q["modelo_cubre"] else "fuera"
                    lineas.append(
                        f"El cierre quedó {acierto} del rango. Diferencia simulada frente a mantener, "
                        f"después de costos: {(q['elegida'] - q['mantener']) * 10000:+.2f} pb."
                    )
                    if q.get("demora_apertura_min") == 15:
                        lineas.append(
                            "La simulación permite ajustar la posición desde la apertura de la barra siguiente, 15 minutos después del inicio."
                        )
                    else:
                        lineas.append(
                            "Esta calificación usó la apertura inicial según el criterio anterior."
                        )
            if not q or q["desde"] != p["desde"]:
                lineas.append("Última observación pendiente de calificación.")
        return titulo + " ".join(lineas) + "\n"
    except (sqlite3.Error, ValueError, TypeError, KeyError) as exc:
        return titulo + f"Diario horario ilegible ({type(exc).__name__}).\n"
