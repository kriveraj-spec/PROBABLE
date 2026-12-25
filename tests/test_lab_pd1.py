import numpy as np
import pandas as pd
import pytest

from herramientas import lab_pd1 as pd1


def test_hora_y_nunca_mezclar_fuentes():
    r = {
        "competitiveAuctionCloseDate": "2019-01-10",
        "competitiveAuctionCloseTime": "01:00 PM",
        "updatedTimestamp": "2019-01-10T13:03:00",
        **dict.fromkeys(pd1.BASES[1], 5),
        pd1.BASES[0][0]: 90,
    }
    assert pd1.publicacion(r) == pytest.approx(1 / 3)
    for hora in ["13:30:01", "12:59:59", "13:00:00+03:00"]:
        assert pd1.publicacion({**r, "updatedTimestamp": "2019-01-10T" + hora}) is None
    assert pd1.publicacion({**r, "updatedTimestamp": "2019-01-11T13:02:00"}) is None
    for mal in [0, -1, "nan", "inf"]:
        assert pd1.cuota(dict.fromkeys(pd1.BASES[1], mal)) is None


def test_no_anticipa_y_separa_plazos():
    fechas = pd.date_range("2016-01-01", periods=14)
    m = pd.DataFrame({"plazo": [10, 30] * 7, "cuota": [0.1, 0.9] * 6 + [0.3, 0.6]}, index=fechas)
    z = pd1.predecir(m)
    assert z.lado.isna().sum() == 12
    assert z.lado.iloc[-2:].tolist() == [-1, 1]
    assert z.mediana.iloc[-2:].tolist() == [0.1, 0.9]
    m.iloc[-1, 1] = np.nan
    assert pd1.predecir(m).lado.iloc[-1] == -1
    with pytest.raises(ValueError):
        pd1.predecir(m.iloc[::-1])


def test_barras_de_entrada_y_salida_horario_ny():
    h = pd1.horarios().loc[["2022-07-01", "2022-11-25", "2022-12-02"]]
    b = pd.DataFrame(
        {"open": [10, 50, 10, 50], "close": [80, 11, 80, 9]},
        index=pd.to_datetime(
            ["2022-07-01 18:00", "2022-07-01 19:45", "2022-12-02 19:00", "2022-12-02 20:45"],
            utc=True,
        ),
    )
    assert pd1.ventana(b, h).to_numpy() == pytest.approx([1000, np.nan, -1000], nan_ok=True)


def test_pareado_no_confunde_acierto_y_dinero():
    dias = pd.date_range("2021-01-01", periods=48, freq="MS")
    m = pd.DataFrame({"plazo": 10, "cuota": np.arange(48) / 60}, index=dias)
    r = pd.Series(-2.0, index=dias)
    r.iloc[-1] = 0
    d = pd1.medir(m, r)
    assert not d["pasa"]
    j = d["juicio"]
    assert j["aciertos"] == 35 and j["siempre_sube"] == 0 and j["neto_pb"] < 0
    r[:] = -10.0
    assert pd1.medir(m, r)["pasa"] is False  # sólo seis observaciones de diseño
    r.iloc[-5:] = np.nan
    assert pd1.medir(m, r)["juicio"]["cobertura"] == pytest.approx(31 / 36)
