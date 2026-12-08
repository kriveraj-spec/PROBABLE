"""Verificación del entorno local de PROBABLE.

No descarga datos, no usa credenciales y no se conecta a ningún servicio.
Comprueba que las librerías funcionan y que las convenciones de tiempo del README se cumplen.
"""

import importlib
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

RAIZ = Path(__file__).resolve().parents[1]

LIBRERIAS = [
    "numpy", "pandas", "pyarrow", "polars", "duckdb", "scipy", "statsmodels",
    "sklearn", "arch", "river", "matplotlib",
    "pandas_market_calendars", "alpaca", "dotenv", "pydantic", "hypothesis",
]


def test_version_python():
    assert sys.version_info[:2] == (3, 12)


def test_entorno_aislado():
    # El intérprete debe ser el del entorno del proyecto, no el Python global.
    assert sys.prefix != sys.base_prefix
    assert Path(sys.prefix).resolve() == (RAIZ / ".venv").resolve()


@pytest.mark.parametrize("nombre", LIBRERIAS)
def test_importa(nombre):
    importlib.import_module(nombre)


def test_zonas_horarias():
    # Registros en UTC, usuario en Lima, mercado de EE. UU. en Nueva York.
    t = datetime(2026, 12, 7, 15, 45, tzinfo=UTC)
    assert t.astimezone(ZoneInfo("America/Lima")).hour == 10
    assert t.astimezone(ZoneInfo("America/New_York")).hour == 10
    # Tras el cambio de horario de EE. UU. (8-mar-2026) Lima y Nueva York difieren una hora.
    v = datetime(2026, 6, 1, 15, 45, tzinfo=UTC)
    assert v.astimezone(ZoneInfo("America/New_York")).hour == 11
    assert v.astimezone(ZoneInfo("America/Lima")).hour == 10


def test_calendario_nyse_cierres_anticipados():
    import pandas_market_calendars as mcal

    nyse = mcal.get_calendar("NYSE")
    sesiones = nyse.schedule(start_date="2026-11-27", end_date="2026-11-27")
    cierre = sesiones["market_close"].iloc[0].tz_convert("America/New_York")
    assert (cierre.hour, cierre.minute) == (13, 0)


def test_velas_sin_fuga_de_informacion():
    # Una vela de 1 h construida con barras de 15 min cerradas solo está disponible al cierre.
    import pandas as pd

    idx = pd.date_range("2026-12-07 14:30", periods=8, freq="15min", tz="UTC")
    barras = pd.DataFrame({"close": range(8)}, index=idx)  # marca = inicio de la barra
    barras["disponible_desde"] = barras.index + pd.Timedelta("15min")
    decision = pd.Timestamp("2026-12-07 15:45", tz="UTC")
    usables = barras[barras["disponible_desde"] <= decision]
    assert usables.index.max() == pd.Timestamp("2026-12-07 15:30", tz="UTC")


def test_duckdb_lee_parquet(tmp_path):
    import duckdb
    import pandas as pd

    ruta = tmp_path / "prueba.parquet"
    pd.DataFrame({"x": [1, 2, 3]}).to_parquet(ruta)
    assert duckdb.execute(f"SELECT sum(x) FROM '{ruta.as_posix()}'").fetchone()[0] == 6


def test_aprendizaje_incremental():
    # river aprende una observación a la vez, como pedirá el aprendizaje continuo.
    from river import linear_model

    modelo = linear_model.LogisticRegression()
    for x, y in [({"v": 1.0}, True), ({"v": -1.0}, False)] * 20:
        modelo.learn_one(x, y)
    assert modelo.predict_proba_one({"v": 1.0})[True] > 0.5


def test_gitignore_protege_secretos():
    for ruta in [".env", "datos/spy.parquet", ".venv/x", "modelos/m.pkl", "logs/a.log"]:
        r = subprocess.run(["git", "check-ignore", "-q", ruta], cwd=RAIZ, check=False)
        assert r.returncode == 0, f"{ruta} no está ignorado"
    for ruta in [".env.example", "investigacion/Diario.csv"]:
        r = subprocess.run(["git", "check-ignore", "-q", ruta], cwd=RAIZ, check=False)
        assert r.returncode == 1, f"{ruta} no debería ignorarse"
