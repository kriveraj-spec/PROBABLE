import numpy as np
import pandas as pd
import pytest

from probable import lab5


def _serie(inicio="2005-06-01", fin="2007-06-30", semilla=0):
    dias = pd.bdate_range(inicio, fin)
    rng = np.random.default_rng(semilla)
    return pd.Series(rng.normal(0.0003, 0.01, len(dias)), index=dias)


def test_tom_suma_exactamente_las_sesiones_de_la_ventana():
    r = _serie()
    op = lab5.tom(lab5.Variante("T", "TOM", 1, 3), r)
    fila = op[op["fecha"].dt.month == 2].iloc[0]  # ventana que termina en febrero de 2006
    mes = r.index.to_period("M")
    u = np.flatnonzero(mes[:-1] != mes[1:])
    u = u[r.index[u].month == 1][0]  # última sesión de enero de 2006
    esperado = np.prod(1 + r.iloc[u:u + 4].to_numpy()) - 1
    assert fila["bruto"] == pytest.approx(esperado)
    assert (op["neto"] < op["bruto"]).all()


def test_tom_marca_cruces_de_periodo():
    op = lab5.tom(lab5.Variante("T", "TOM", 1, 3), _serie())
    cruce = op[op["periodo"] == "cruce"]
    assert len(cruce) == 1 and cruce["fecha"].iloc[0].year == 2006


def test_tom_sin_efecto_da_exceso_medio_cercano_a_cero():
    r = _serie("2006-01-02", "2015-12-31", semilla=3)
    op = lab5.tom(lab5.Variante("T", "TOM", 1, 3), r)
    assert abs(op["x"].mean()) < 0.002


def test_industria_elige_la_de_mayor_pasado_sin_mirar_el_mes_siguiente():
    dias = pd.bdate_range("2006-01-02", "2008-12-31")
    rng = np.random.default_rng(1)
    r = pd.DataFrame(rng.normal(0, 0.01, (len(dias), 4)), index=dias, columns=list("ABCD"))
    r["A"] += 0.004  # siempre la mejor en el pasado
    op = lab5.industria(lab5.Variante("I", "IND", meses=6, saltar=1, n=1), r)
    assert (op["elegidas"] == "A").all()
    r2 = r.copy()
    r2.loc["2008-12"] = r2.loc["2008-12"] * -5  # alterar el último mes
    op2 = lab5.industria(lab5.Variante("I", "IND", meses=6, saltar=1, n=1), r2)
    pd.testing.assert_series_equal(op["elegidas"].iloc[:-1], op2["elegidas"].iloc[:-1])


def test_fechas_fuera_de_los_periodos_se_rechazan():
    with pytest.raises(ValueError):
        lab5.periodo(pd.Timestamp("2025-01-02"))
    assert lab5.periodo(pd.Timestamp("2018-05-01")) == "visto_en_lab4"
    assert lab5.periodo(pd.Timestamp("1950-05-01")) == "diseno"


def test_french_lee_secciones_y_corta_en_2024(tmp_path):
    import zipfile

    from probable import french
    texto = ("Cabecera\n\n  Average Value Weighted Returns -- Daily\n,A ,B\n20241231, 1.0, 2.0\n"
             "20250102, 3.0, 4.0\n\n  Average Equal Weighted Returns -- Daily\n,A,B\n20241231,9,9\n")
    with zipfile.ZipFile(tmp_path / "10_Industry_Portfolios_Daily_CSV.zip", "w") as z:
        z.writestr("x.csv", texto)
    df = french.industrias(10, tmp_path)
    assert list(df.columns) == ["A", "B"] and len(df) == 1 and df.iloc[0, 0] == pytest.approx(0.01)


def test_tom_rechaza_precios_en_lugar_de_rendimientos():
    precios = 100 * (1 + _serie()).cumprod()
    with pytest.raises(ValueError):
        lab5.tom(lab5.Variante("T", "TOM", 4, 3), precios)
