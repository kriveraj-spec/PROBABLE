"""Diario causal de F1 a dos horas, solo para reproducir el diseño 2018–2021."""

import sqlite3
from contextlib import closing, contextmanager
from functools import cache
from types import MappingProxyType

import pandas as pd
import pandas_market_calendars as mcal

from probable.diario_experimentos import huella


@cache
def calendario():
    """Apertura, cierre UTC y ventanas esperadas según NYSE, sin inferirlas de precios."""
    sesiones = mcal.get_calendar("NYSE").schedule("2018-01-01", "2021-12-31")
    return MappingProxyType(
        {
            dia.date().isoformat(): (inicio, fin, int((fin - inicio) / pd.Timedelta("15min")) - 8)
            for dia, inicio, fin in sesiones.itertuples(name=None)
        }
    )


@contextmanager
def memoria(ruta, activo, version):
    """Una serie por activo y versión de calibración. Ningún dato futuro entra en su clave."""
    if not activo or not version or activo != activo.strip().upper() or not version.strip():
        raise ValueError("Identidad incompleta de la serie")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(ruta, timeout=30)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=NORMAL")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS aperturas(
                activo TEXT, version TEXT, dia TEXT, apertura TEXT NOT NULL,
                sesiones INTEGER NOT NULL, reciente REAL NOT NULL, acumulada REAL NOT NULL,
                estado TEXT NOT NULL, PRIMARY KEY(activo,version,dia));
            CREATE TABLE IF NOT EXISTS cierres(
                activo TEXT, version TEXT, dia TEXT, disponible TEXT NOT NULL,
                fallos INTEGER NOT NULL, ventanas INTEGER NOT NULL CHECK(ventanas IN (6,18)),
                CHECK(fallos BETWEEN 0 AND ventanas), PRIMARY KEY(activo,version,dia),
                FOREIGN KEY(activo,version,dia) REFERENCES aperturas(activo,version,dia));
        """)
        for tabla in ("aperturas", "cierres"):
            db.execute(f"""CREATE TRIGGER IF NOT EXISTS sin_reemplazar_{tabla}
                BEFORE INSERT ON {tabla} WHEN EXISTS(
                    SELECT 1 FROM {tabla}
                    WHERE activo=NEW.activo AND version=NEW.version AND dia=NEW.dia)
                BEGIN SELECT RAISE(ABORT,'solo inserción'); END""")
            for op in ("UPDATE", "DELETE"):
                db.execute(f"""CREATE TRIGGER IF NOT EXISTS proteger_{tabla}_{op}
                    BEFORE {op} ON {tabla} BEGIN SELECT RAISE(ABORT,'solo inserción'); END""")
        yield Diario(db, activo, version)


class Diario:
    def __init__(self, db, activo, version):
        self.db = db
        self.serie = (activo, version)
        self.dias = tuple(calendario())

    def huella_diario(self):
        """Control retrospectivo del informe. Nunca interviene en una apertura."""
        filas = self.db.execute(
            "SELECT dia,apertura,sesiones,reciente,acumulada,estado,disponible,fallos,ventanas "
            "FROM aperturas LEFT JOIN cierres USING(activo,version,dia) "
            "WHERE activo=? AND version=? ORDER BY dia",
            self.serie,
        ).fetchall()
        return huella([self.serie, filas])

    def _consultar(self, dia):
        return self.db.execute(
            "SELECT sesiones,reciente,acumulada,estado FROM aperturas "
            "WHERE activo=? AND version=? AND dia=?",
            (*self.serie, dia),
        ).fetchone()

    @staticmethod
    def _prediccion(fila):
        return dict(zip(("sesiones", "reciente", "acumulada", "estado"), fila, strict=True))

    def abrir(self, dia):
        """Fija la estimación antes de recibir la etiqueta. Releer no la recalcula."""
        if dia not in calendario():
            raise ValueError("Sesión ajena al diseño")
        apertura = calendario()[dia][0]
        clave = (*self.serie, dia)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            fila = self._consultar(dia)
            if fila is None:
                total, unidades, disponible = self.db.execute(
                    "SELECT count(*),coalesce(sum(fallos*(18/ventanas)),0),max(disponible) "
                    "FROM cierres WHERE activo=? AND version=? AND dia<?",
                    clave,
                ).fetchone()
                if total != self.dias.index(dia):
                    raise ValueError("Falta una sesión previa o queda un resultado pendiente")
                if disponible and pd.Timestamp(disponible) > apertura:
                    raise ValueError("El resultado anterior no estaba disponible al abrir")
                ultimas = self.db.execute(
                    "SELECT fallos*(18/ventanas) FROM cierres "
                    "WHERE activo=? AND version=? AND dia<? ORDER BY dia DESC LIMIT 20",
                    clave,
                )
                # Cada sesión pesa un voto, también cuando cierra temprano.
                suma = sum(x for (x,) in ultimas)
                reciente = (36 + suma) / (18 * (20 + min(total, 20)))
                acumulada = (36 + unidades) / (18 * (20 + total))
                if total < 20:
                    estado = "calentamiento"
                else:
                    estado = "cautela" if suma >= 72 else "seguimiento"
                fila = (total, reciente, acumulada, estado)
                self.db.execute(
                    "INSERT INTO aperturas VALUES(?,?,?,?,?,?,?,?)",
                    (*clave, apertura.isoformat(), *fila),
                )
        return self._prediccion(fila)

    def explicar(self, dia):
        """Revisión descriptiva a la apertura, aun si el diario ya contiene el futuro."""
        fila = self._consultar(dia)
        if dia not in calendario() or fila is None:
            raise ValueError("No existe un pronóstico registrado para esa sesión y versión")
        p = self._prediccion(fila)
        ultimas = self.db.execute(
            "SELECT reciente,acumulada,fallos*1.0/ventanas FROM aperturas JOIN cierres "
            "USING(activo,version,dia) WHERE activo=? AND version=? AND dia<? "
            "ORDER BY dia DESC LIMIT 20",
            (*self.serie, dia),
        ).fetchall()
        # El término común y del Brier individual se cancela en la diferencia.
        deltas = {}
        if ultimas:
            for referencia in ("nominal", "acumulada"):
                errores = []
                for reciente, acumulada, y in ultimas:
                    control = 0.1 if referencia == "nominal" else acumulada
                    errores.append((reciente - control) * (reciente + control - 2 * y))
                deltas[referencia] = sum(errores) / len(errores)
        if p["estado"] == "calentamiento":
            motivo = f"Solo hay {p['sesiones']} de 20 sesiones cerradas. Esperar."
        elif p["estado"] == "cautela":
            motivo = "Riesgo de salir del rango igual o superior al 15 %. Revisar cobertura."
        else:
            motivo = "Riesgo de salir del rango inferior al 15 %. Mantener seguimiento."
        return {
            **p,
            "motivo": motivo,
            "delta_brier_previo": deltas,
            "sesiones_revisadas": len(ultimas),
            "direccion": "sin señal",
        }

    def cerrar(self, dia, fallos, ventanas, disponible):
        """Una etiqueta completa por pronóstico. El instante es simulado, no un sello externo."""
        if dia not in calendario():
            raise ValueError("Sesión ajena al diseño")
        _, fin, n = calendario()[dia]
        if (
            type(fallos) is not int
            or type(ventanas) is not int
            or ventanas != n
            or not 0 <= fallos <= n
        ):
            raise ValueError("Se requieren conteos enteros de una sesión completa")
        t = pd.Timestamp(disponible)
        if pd.isna(t) or t.tzinfo is None or t < fin:
            raise ValueError("La etiqueta debe estar disponible desde el cierre y tener zona")
        datos = (t.tz_convert("UTC").isoformat(), fallos, ventanas)
        clave = (*self.serie, dia)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            previa = self.db.execute(
                "SELECT disponible,fallos,ventanas FROM aperturas LEFT JOIN cierres "
                "USING(activo,version,dia) WHERE activo=? AND version=? AND dia=?",
                clave,
            ).fetchone()
            if previa is None:
                raise ValueError("Falta el pronóstico de apertura")
            if previa[0] is None:
                self.db.execute("INSERT INTO cierres VALUES(?,?,?,?,?,?)", (*clave, *datos))
            elif previa != datos:
                raise ValueError("Resultado contradictorio, revisar la fuente y su versión")
