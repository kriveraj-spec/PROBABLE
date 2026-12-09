import json
import sqlite3
from datetime import date

import pandas as pd
from requests.exceptions import Timeout

from herramientas import rango_spy, sesion_spy


def test_festivo_y_horarios_de_cierre_reducido():
    assert sesion_spy.horarios(date(2026, 12, 25)) == []
    ny = [
        t.tz_convert("America/New_York").strftime("%H:%M")
        for t in sesion_spy.horarios(date(2026, 11, 27))
    ]
    assert ny == ["10:45", "11:45"]


def test_reintento_y_auditoria_separan_fuentes(tmp_path):
    f = date(2026, 12, 24)
    primero, segundo = sesion_spy.horarios(f)
    ahora = primero - pd.Timedelta(seconds=2)
    db = tmp_path / "d.sqlite"
    intentos = []

    def dormir(s):
        nonlocal ahora
        ahora += pd.Timedelta(seconds=s)

    pro = rango_spy.PROTOCOLO + "-observado-sip"

    def proveedor(ruta, t):
        intentos.append(t)
        if len(intentos) == 1:
            raise Timeout()
        if t >= segundo and t < segundo + sesion_spy.MINUTO * 2:
            return  # Ventana perdida aun con reintentos.
        with sqlite3.connect(ruta) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS diario(protocolo,tipo,desde,registrado,datos,primary key(protocolo,tipo,desde))"
            )
            p = {
                "desde": primero.isoformat(),
                "hasta": segundo.isoformat(),
                "accion": "esperar",
                "n": 0,
                "contexto": {"volatilidad_relativa": None},
            }
            conn.execute(
                "INSERT OR IGNORE INTO diario VALUES(?,?,?,?,?)",
                (pro, "pronostico", primero.isoformat(), t.isoformat(), json.dumps(p)),
            )
            conn.execute(
                "INSERT OR IGNORE INTO diario VALUES(?,?,?,?,?)",
                (
                    pro + "-otro",
                    "pronostico",
                    segundo.isoformat(),
                    t.isoformat(),
                    json.dumps(p),
                ),
            )
            if t >= segundo:
                conn.execute(
                    "INSERT OR IGNORE INTO diario VALUES(?,?,?,?,?)",
                    (
                        pro,
                        "resultado",
                        primero.isoformat(),
                        t.isoformat(),
                        json.dumps({"desde": p["desde"], "retorno": 0}),
                    ),
                )

    sesion_spy.observar(db, f, proveedor, lambda: ahora, dormir)
    d = sesion_spy.auditoria(db, f, ahora)
    assert d.estado.tolist() == ["registrada", "perdida"]
    assert d.segundos_hasta_registro.iloc[0] == 5
    assert d.calificada.tolist() == [True, False]
    assert intentos[-1] == segundo + pd.Timedelta(hours=1)
