"""Persistencia del aprendizaje de tres clases: cada evento y su estado se confirman juntos."""

import json
import math

from probable.aprendizaje_tres_resultados import CLASES, aprender, iniciar, pronosticar
from probable.memoria_senales import instante


def preparar_diario(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS prob_estado_v1 (
          activo TEXT PRIMARY KEY, reloj TEXT NOT NULL, fase INTEGER NOT NULL,
          origen TEXT NOT NULL, estado TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS prob_evento_v1 (
          activo TEXT NOT NULL, hora TEXT NOT NULL, vence TEXT NOT NULL, contexto TEXT NOT NULL,
          pred TEXT NOT NULL, recibido TEXT, bruto REAL, clase TEXT,
          PRIMARY KEY(activo,hora));
    """)


def _estado(db, activo, reloj, fase, origen):
    fila = db.execute(
        "SELECT reloj,fase,origen,estado FROM prob_estado_v1 WHERE activo=?", (activo,)
    ).fetchone()
    if fila is None:
        return iniciar()
    if (reloj, fase, origen) <= tuple(fila[:3]):
        raise ValueError("Evento fuera de orden; registrar la hora efectiva de recepción")
    return json.loads(fila[3])


def _guardar(db, activo, reloj, fase, origen, estado):
    db.execute(
        """INSERT INTO prob_estado_v1 VALUES(?,?,?,?,?)
               ON CONFLICT(activo) DO UPDATE SET reloj=excluded.reloj, fase=excluded.fase,
               origen=excluded.origen, estado=excluded.estado""",
        (activo, reloj, fase, origen, json.dumps(estado, allow_nan=False)),
    )


def emitir(db, activo, hora, vence, *, tarde, impulso, riesgo):
    hora, vence = instante(hora), instante(vence)
    if vence <= hora:
        raise ValueError("Vencimiento inválido")
    contexto = json.dumps([float(tarde), float(impulso), float(riesgo)], allow_nan=False)
    with db:
        db.execute("BEGIN IMMEDIATE")
        anterior = db.execute(
            "SELECT vence,contexto,pred FROM prob_evento_v1 WHERE activo=? AND hora=?",
            (activo, hora),
        ).fetchone()
        if anterior:
            if tuple(anterior[:2]) != (vence, contexto):
                raise ValueError("Cambió una ventana ya emitida")
            return json.loads(anterior[2])
        estado = _estado(db, activo, hora, 1, hora)
        pred = pronosticar(estado, tarde=tarde, impulso=impulso, riesgo=riesgo)
        db.execute(
            "INSERT INTO prob_evento_v1(activo,hora,vence,contexto,pred) VALUES(?,?,?,?,?)",
            (activo, hora, vence, contexto, json.dumps(pred, allow_nan=False)),
        )
        _guardar(db, activo, hora, 1, hora, estado)
        return pred


def resolver(db, activo, hora, recibido, bruto, clase):
    hora, recibido = instante(hora), instante(recibido)
    if clase not in CLASES or not math.isfinite(bruto):
        raise ValueError("Resultado inválido")
    with db:
        db.execute("BEGIN IMMEDIATE")
        fila = db.execute(
            """SELECT vence,pred,recibido,bruto,clase FROM prob_evento_v1
                          WHERE activo=? AND hora=?""",
            (activo, hora),
        ).fetchone()
        if fila is None or recibido < fila[0]:
            raise ValueError("Sin pronóstico vencido")
        if fila[2] is not None:
            if tuple(fila[2:]) != (recibido, bruto, clase):
                raise ValueError("Cambió un resultado ya aprendido")
            return
        estado = _estado(db, activo, recibido, 0, hora)
        aprender(estado, json.loads(fila[1]), clase)
        estado["ultimo_vencimiento"] = max(estado.get("ultimo_vencimiento", fila[0]), fila[0])
        db.execute(
            "UPDATE prob_evento_v1 SET recibido=?, bruto=?, clase=? WHERE activo=? AND hora=?",
            (recibido, bruto, clase, activo, hora),
        )
        _guardar(db, activo, recibido, 0, hora, estado)


def leer_estado(db, activo):
    r = db.execute("SELECT estado FROM prob_estado_v1 WHERE activo=?", (activo,)).fetchone()
    estado = json.loads(r[0]) if r else iniciar()
    if "ultimo_vencimiento" in estado:
        # La exportación original usaba ISO sin exigir seis decimales.
        from datetime import datetime

        estado["ultimo_vencimiento"] = datetime.fromisoformat(
            estado["ultimo_vencimiento"]
        ).isoformat()
    return {**estado, "activo": activo}
