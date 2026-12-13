"""Diario local de solo inserción. Complementa las fases de cerebro.Registro."""

import hashlib
import json
import sqlite3
from contextlib import closing, contextmanager
from uuid import uuid4


def canon(valor):
    return json.dumps(
        valor, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")
    )


def huella(valor):
    return hashlib.sha256(canon(valor).encode()).hexdigest()


class Intento:
    def __init__(self, db):
        self.db = db
        self.id = uuid4().hex
        self.clave = None
        self.cerrado = False

    def evento(self, fase, contenido):
        self.db.execute(
            "INSERT INTO eventos(intento,clave,fase,contenido,sha) VALUES (?,?,?,?,?)",
            (self.id, self.clave, fase, canon(contenido), huella(contenido)),
        )

    def fijar(self, manifiesto):
        if self.clave is not None:
            raise ValueError("Especificación ya fijada")
        self.clave = huella(manifiesto)
        with self.db:
            self.evento("protocolo", manifiesto)

    def terminar(self, resultado):
        if self.clave is None or self.cerrado:
            raise ValueError("Falta el protocolo o ya existe resultado")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            previo = self.db.execute(
                "SELECT contenido,sha FROM eventos WHERE clave=? AND fase='resultado' ORDER BY n LIMIT 1",
                (self.clave,),
            ).fetchone()
            coincide = previo is None or previo == (canon(resultado), huella(resultado))
            self.evento("resultado" if coincide else "divergencia", resultado)
        self.cerrado = True
        if not coincide:
            raise ValueError("La réplica difiere del primer resultado registrado")
        return "primera" if previo is None else "idéntica"


@contextmanager
def registrar(ruta, solicitud):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(ruta, timeout=30)) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS eventos(
            n INTEGER PRIMARY KEY, fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            intento TEXT NOT NULL, clave TEXT, fase TEXT NOT NULL,
            contenido TEXT NOT NULL, sha TEXT NOT NULL, UNIQUE(intento,fase));
        CREATE INDEX IF NOT EXISTS por_clave ON eventos(clave,fase);
        CREATE TRIGGER IF NOT EXISTS sin_borrar BEFORE DELETE ON eventos
            BEGIN SELECT RAISE(ABORT,'solo inserción'); END;
        CREATE TRIGGER IF NOT EXISTS sin_editar BEFORE UPDATE ON eventos
            BEGIN SELECT RAISE(ABORT,'solo inserción'); END;
        """)
        intento = Intento(db)
        with db:
            intento.evento("inicio", solicitud)
        try:
            yield intento
            if not intento.cerrado:
                raise RuntimeError("Intento sin resultado")
        except BaseException as e:
            with db:
                intento.evento("fallo", {"tipo": type(e).__name__, "detalle": str(e)})
            raise
