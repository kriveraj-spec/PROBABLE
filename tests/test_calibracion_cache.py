import numpy as np
import pandas as pd
import pytest

from herramientas import pronostico_diario as pdx


def test_la_nube_usa_la_distribucion_guardada(tmp_path, monkeypatch):
    fechas = pd.bdate_range("2010-01-01", periods=300)
    rng = np.random.default_rng(1)
    cierre = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(fechas)))), index=fechas)
    monkeypatch.setattr(pdx, "fred", lambda s: pd.Series(20.0, index=fechas))
    monkeypatch.setattr(pdx.stooq, "leer", lambda a: pd.DataFrame({"cierre": cierre}))
    cache = tmp_path / "cal.npz"
    local = pdx.calibracion(5, cache)
    assert cache.exists() and set(local) == set(pdx.ACTIVOS)

    def sin_datos(*a):
        raise FileNotFoundError("datos/fred/VIXCLS.csv")
    monkeypatch.setattr(pdx, "fred", sin_datos)
    nube = pdx.calibracion(5, cache)
    for a in pdx.ACTIVOS:  # misma distribución: los pronósticos salen idénticos
        p1 = pdx.pn.pronosticar(local[a], 18.0, 600.0, "2026-12-10", a)
        p2 = pdx.pn.pronosticar(nube[a], 18.0, 600.0, "2026-12-10", a)
        assert p1 == p2
    with pytest.raises(KeyError):
        pdx.calibracion(1, cache)  # un horizonte que nunca se calibró no se inventa
    with pytest.raises(FileNotFoundError):
        pdx.calibracion(5, tmp_path / "no_hay.npz")


def test_vix_sale_de_cboe_sin_esperar_a_fred(monkeypatch):
    """22-dic-2026: FRED dejaba colgada cada corrida ~108 s antes de publicar; con Cboe sano no se consulta."""
    cboe = "DATE,OPEN,HIGH,LOW,CLOSE\n12/08/2026,19,21,18,19.5\n12/09/2026,20,22,19,20.7\n12/10/2026,21,24,20,23.4\n"
    pedidas = []

    def baja(url):
        pedidas.append(url)
        return cboe.encode()
    monkeypatch.setattr(pdx, "_bajar", baja)
    v = pdx.vix_vivo()
    assert list(v) == [20.7, 23.4]  # desde el inicio de la vigilancia
    assert pedidas == [pdx.CBOE_VIX]

    def falla_cboe(url):
        if "cboe" in url:
            raise OSError("sin red")
        return b"observation_date,VIXCLS\n2026-12-09,20.7\n2026-12-10,\n"
    monkeypatch.setattr(pdx, "_bajar", falla_cboe)
    assert list(pdx.vix_vivo().index) == [pd.Timestamp("2026-12-09")]


def test_sin_fred_el_vix_sale_entero_de_cboe(monkeypatch):
    """18-dic-2026: FRED empezó a responder 403 y el pronóstico a 2 h se detuvo. Cboe basta."""
    cboe = "DATE,OPEN,HIGH,LOW,CLOSE\n12/09/2026,20,22,19,20.5\n12/10/2026,21,24,20,23.4\n"

    def falla_fred(url):
        if "cboe" in url:
            return cboe.encode()
        raise OSError("HTTP Error 403: Forbidden")
    monkeypatch.setattr(pdx, "_bajar", falla_fred)
    v = pdx.vix_vivo()
    assert v[pd.Timestamp("2026-12-10")] == 23.4

    def falla_todo(url):
        raise OSError("sin red")
    monkeypatch.setattr(pdx, "_bajar", falla_todo)
    with pytest.raises(RuntimeError):
        pdx.vix_vivo()
