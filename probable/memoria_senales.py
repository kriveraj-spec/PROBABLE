"""Memoria cronológica de propuestas simuladas. Los resultados en sombra también enseñan."""

import math
import sqlite3
from contextlib import contextmanager

import pandas as pd


def instante(valor):
    t = pd.Timestamp(valor)
    if pd.isna(t) or t.tz is None:
        raise ValueError("Se requiere una hora válida con zona horaria")
    return t.tz_convert("UTC").isoformat(timespec="microseconds")


@contextmanager
def abrir(ruta):
    db = sqlite3.connect(ruta, timeout=30)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS propuestas_v1 (
                activo TEXT, hora TEXT, vence TEXT NOT NULL, lado INTEGER NOT NULL,
                familia TEXT NOT NULL, regla INTEGER NOT NULL, n INTEGER NOT NULL,
                prob_ganar REAL NOT NULL, media REAL, accion TEXT NOT NULL,
                PRIMARY KEY(activo,hora));
            CREATE TABLE IF NOT EXISTS resultados_v1 (
                activo TEXT, hora TEXT, recibido TEXT NOT NULL, bruto REAL NOT NULL,
                neto REAL NOT NULL, diagnostico TEXT NOT NULL,
                PRIMARY KEY(activo,hora), FOREIGN KEY(activo,hora) REFERENCES propuestas_v1);
            CREATE INDEX IF NOT EXISTS por_patron_v1 ON propuestas_v1(activo,lado,familia,hora);
        """)
        yield db
    finally:
        db.close()


def proponer(db, activo, hora, vence, lado, familia, regla):
    hora, vence = instante(hora), instante(vence)
    if vence <= hora or lado not in (-1, 1) or familia not in ("continuacion", "reversion"):
        raise ValueError("Propuesta inválida")
    clave = (activo, hora)
    with db:
        db.execute("BEGIN IMMEDIATE")
        anterior = db.execute(
            "SELECT * FROM propuestas_v1 WHERE activo=? AND hora=?", clave
        ).fetchone()
        if anterior:
            if tuple(anterior[k] for k in ("vence", "lado", "familia", "regla")) != (
                vence,
                lado,
                familia,
                regla,
            ):
                raise ValueError("La propuesta histórica cambió")
            return dict(anterior)
        if db.execute(
            "SELECT 1 FROM propuestas_v1 WHERE activo=? AND hora>? LIMIT 1", clave
        ).fetchone():
            raise ValueError("Propuesta retrospectiva fuera de orden")
        ultimas = db.execute(
            """
            SELECT r.neto FROM propuestas_v1 p JOIN resultados_v1 r USING(activo,hora)
            WHERE p.activo=? AND p.lado=? AND p.familia=? AND r.recibido<=?
            ORDER BY r.recibido DESC, p.hora DESC LIMIT 30""",
            (activo, lado, familia, hora),
        ).fetchall()
        n = len(ultimas)
        valores = [r["neto"] for r in ultimas]
        prob = (1 + sum(x > 0 for x in valores)) / (n + 2)
        media = math.fsum(valores) / n if n else None
        accion = "observar"
        if n >= 5:
            accion = "simular" if media > 0 else "esperar"
        registro = {
            "activo": activo,
            "hora": hora,
            "vence": vence,
            "lado": lado,
            "familia": familia,
            "regla": regla,
            "n": n,
            "prob_ganar": prob,
            "media": media,
            "accion": accion,
        }
        db.execute(
            """INSERT INTO propuestas_v1 VALUES
                    (:activo,:hora,:vence,:lado,:familia,:regla,:n,:prob_ganar,:media,:accion)""",
            registro,
        )
        return registro


def resolver(db, activo, hora, recibido, bruto, neto):
    hora, recibido = instante(hora), instante(recibido)
    if not (math.isfinite(bruto) and math.isfinite(neto)):
        raise ValueError("Resultado inválido")
    clave = (activo, hora)
    with db:
        db.execute("BEGIN IMMEDIATE")
        p = db.execute("SELECT * FROM propuestas_v1 WHERE activo=? AND hora=?", clave).fetchone()
        if p is None or recibido < p["vence"]:
            raise ValueError("Sin propuesta vencida")
        viejo = db.execute(
            "SELECT * FROM resultados_v1 WHERE activo=? AND hora=?", clave
        ).fetchone()
        if viejo:
            if (recibido, bruto, neto) != (viejo["recibido"], viejo["bruto"], viejo["neto"]):
                raise ValueError("El resultado histórico cambió")
            return viejo["diagnostico"]
        if db.execute(
            """SELECT 1 FROM propuestas_v1 WHERE activo=? AND lado=? AND familia=?
                         AND hora>=? LIMIT 1""",
            (activo, p["lado"], p["familia"], recibido),
        ).fetchone():
            raise ValueError("El resultado se intenta fechar antes de una decisión ya registrada")
        diagnostico = (
            "ganancia"
            if neto > 0
            else (
                "movimiento_insuficiente"
                if bruto * p["lado"] > 0
                else "sin_movimiento"
                if bruto == 0
                else "direccion_errada"
            )
        )
        db.execute(
            "INSERT INTO resultados_v1 VALUES(?,?,?,?,?,?)",
            (*clave, recibido, bruto, neto, diagnostico),
        )
        return diagnostico
