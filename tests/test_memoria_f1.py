"""Pruebas locales de la memoria de riesgo. Nunca acceden a cotizaciones."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pytest

from probable.memoria_f1 import calendario, memoria

DIA = "2018-01-02"
SIGUIENTE = "2018-01-03"
CIERRE = pd.Timestamp("2018-01-02T21:00Z")


def test_recupera_pendiente_y_no_aprende_dos_veces(tmp_path):
    ruta = tmp_path / "local.sqlite"
    with memoria(ruta, "SPY", "v1") as m:
        inicial = m.abrir(DIA)
        assert inicial["reciente"] == 0.1 and inicial["estado"] == "calentamiento"
    with memoria(ruta, "SPY", "v1") as m:
        assert m.abrir(DIA) == inicial
        with pytest.raises(ValueError, match="pendiente"):
            m.abrir(SIGUIENTE)
        m.cerrar(DIA, 18, 18, CIERRE)
        m.cerrar(DIA, 18, 18, CIERRE)
        segunda = m.abrir(SIGUIENTE)
        assert segunda["reciente"] == 3 / 21 and segunda["sesiones"] == 1
        assert m.abrir(DIA) == inicial
        with pytest.raises(ValueError, match="contradictorio"):
            m.cerrar(DIA, 0, 18, CIERRE)
        with pytest.raises(ValueError, match="contradictorio"):
            m.cerrar(DIA, 18, 18, CIERRE + pd.Timedelta(seconds=1))
        assert m.abrir(SIGUIENTE) == segunda
        for sql in [
            "DELETE FROM cierres",
            "UPDATE aperturas SET reciente=1",
            "INSERT OR REPLACE INTO cierres SELECT * FROM cierres",
        ]:
            with pytest.raises(sqlite3.IntegrityError):
                m.db.execute(sql)
            m.db.rollback()
    for activo, version in [("SPY", "v2"), ("GLD", "v1")]:
        with memoria(ruta, activo, version) as m:
            assert m.abrir(DIA) == inicial


@pytest.mark.parametrize("dia", ["2018-01-01", "2018-01-03", "2022-01-03", "2025-01-02"])
def test_no_salta_sesiones_ni_admite_fechas_ajenas(tmp_path, dia):
    with memoria(tmp_path / "m.sqlite", "SPY", "v1") as m, pytest.raises(ValueError):
        m.abrir(dia)


@pytest.mark.parametrize(
    "fallos, ventanas, momento",
    [
        (1, 17, CIERRE),
        (0, 6, CIERRE),
        (19, 18, CIERRE),
        (-1, 18, CIERRE),
        (True, 18, CIERRE),
        (2.0, 18, CIERRE),
        (1, 18, pd.NaT),
        (1, 18, CIERRE.tz_localize(None)),
        (1, 18, CIERRE - pd.Timedelta(seconds=1)),
    ],
)
def test_rechaza_etiquetas_incompletas_y_anticipadas(tmp_path, fallos, ventanas, momento):
    with memoria(tmp_path / "m.sqlite", "SPY", "v1") as m:
        with pytest.raises(ValueError, match="pronóstico"):
            m.cerrar(DIA, 2, 18, CIERRE)
        m.abrir(DIA)
        with pytest.raises(ValueError):
            m.cerrar(DIA, fallos, ventanas, momento)
        m.cerrar(DIA, 0, 18, CIERRE)
        assert m.abrir(SIGUIENTE)["reciente"] == 2 / 21


def test_etiqueta_tardia_no_se_conocia_al_abrir(tmp_path):
    with memoria(tmp_path / "m.sqlite", "SPY", "v1") as m:
        m.abrir(DIA)
        m.cerrar(DIA, 1, 18, pd.Timestamp("2018-01-03T14:31Z"))
        with pytest.raises(ValueError, match="disponible"):
            m.abrir(SIGUIENTE)


def test_empate_y_sesion_corta_pesan_un_voto(tmp_path):
    with memoria(tmp_path / "m.sqlite", "SPY", "v1") as m:
        for i, (dia, (_, fin, n)) in enumerate(calendario().items()):
            pred = m.abrir(dia)
            if i == 20:
                assert pred["reciente"] == 0.15 and pred["estado"] == "cautela"
            if dia == "2018-07-03":
                assert n == 6
                with pytest.raises(ValueError):
                    m.cerrar(dia, 0, 18, fin)
                m.cerrar(dia, 6, 6, fin)
                assert m.abrir("2018-07-05")["reciente"] == 3 / 40
                break
            m.cerrar(dia, 18 if i < 4 else 0, n, fin)
        else:
            pytest.fail("Sesión corta ausente")


def test_dos_escritores_no_duplican_ni_reemplazan(tmp_path):
    ruta = tmp_path / "m.sqlite"
    with memoria(ruta, "SPY", "v1") as m:
        m.abrir(DIA)

    def cerrar(n):
        with memoria(ruta, "SPY", "v1") as m:
            try:
                m.cerrar(DIA, n, 18, CIERRE)
            except ValueError as exc:
                assert "contradictorio" in str(exc)
                return False
            return True

    with ThreadPoolExecutor(2) as participantes:
        assert sum(participantes.map(cerrar, [0, 18])) == 1
