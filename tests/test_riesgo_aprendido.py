import pandas as pd
import pytest

from probable.riesgo_aprendido import entrenar, evidencia


def datos():
    return pd.DataFrame(
        {"vol": [0.15, 0.25, 0.15, 0.15], "exceso": [0.1, -0.1, 0.1, -0.1]},
        index=pd.period_range("2016-01", periods=4, freq="M"),
    )


def test_madura_antes_del_siguiente_pronostico():
    x = datos()
    d = entrenar(x, x.index[-1])
    assert d.meses_aprendidos.tolist() == [0, 1, 2, 3]
    assert d.p_modelo[0] == pytest.approx(0.1)
    assert d.p_modelo[1] > 0.1 and d.p_base[1] == pytest.approx(2 / 11)
    assert d.caida[:3].tolist() == [1, 0, 1]
    assert pd.isna(d.caida[3])
    assert d.brier_modelo[0] == pytest.approx(0.81)


def test_futuro_no_cambia_predicciones_anteriores():
    x = datos()
    antes = entrenar(x, x.index[1])
    x.loc[x.index[2] :] = 12.0
    pd.testing.assert_frame_equal(antes, entrenar(x, x.index[1]))
    assert pd.isna(antes.iloc[-1].caida)


def test_huecos_no_se_convierten_en_etiquetas():
    x = datos().drop(datos().index[1])
    d = entrenar(x, x.index[-1])
    assert d.meses_aprendidos.tolist() == [0, 0, 1]
    assert pd.isna(d.caida[0])
    x.loc[x.index[-1], "vol"] = float("nan")
    assert "pendiente" in evidencia(x, x.index[-1])["estado"]


def test_doble_mes_rechazado():
    x = datos()
    with pytest.raises(ValueError, match="duplicado"):
        entrenar(pd.concat([x, x]), x.index[-1])


def test_decisor_entrega_pronostico_y_errores():
    from probable import contexto, decisor
    from tests.test_contexto import _datos

    diario, mensual = _datos(400)
    ind = contexto.indicadores(diario, mensual)
    t = ind.index[300]
    d = decisor.riesgo_de_mercado(ind, contexto.regimenes(ind), t)
    e = d.evidencia["modelo progresivo de caída"]
    assert e["mes objetivo"] == str(t + 1)
    assert e["meses aprendidos"] > e["meses evaluados"] > 0
    assert 0 <= e["Brier progresivo"] <= 1
