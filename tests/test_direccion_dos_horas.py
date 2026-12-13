import numpy as np
import pandas as pd
import pytest

from herramientas.direccion_dos_horas import elegir, flujos, liquidar, preparar


def test_costos_y_resultado_corto():
    largo, corto = flujos(0.0)
    assert [largo, corto] == pytest.approx([-0.001, -0.0012])
    assert flujos(-0.02)[1] == pytest.approx(0.9995 - 0.98 * 1.0005 - 0.0002)


def test_seleccion_por_riesgo_y_sin_resultado_futuro():
    p = pd.DataFrame(
        {
            "decision": [1, 1, 2, 3],
            "activo": ["A", "B", "B", "C"],
            "riesgo": [0.04, 0.01, 0.02, 0.01],
            "estimado": [0.15, -0.3, 0.0, 0.3],
            "bruto": [0.02, -0.015, 0.02, -0.01],
        }
    ).set_index("decision")
    e = elegir(p, True)
    assert e.lado.tolist() == ["corto", "esperar", "largo"]
    assert e.activo.tolist() == ["B", "B", "C"]
    assert elegir(p, False).loc[1, "activo"] == "A"
    assert elegir(p.drop(columns="bruto"), True).lado.equals(e.lado)
    d = liquidar(e)
    assert d.neto_ejecutado.iloc[0] > 0 and d.neto_ejecutado.iloc[2] < 0
    assert d.neto_ejecutado.iloc[1] == 0 and pd.isna(d.signo_acertado.iloc[1])


def test_escala_solo_con_resultados_vencidos():
    t = pd.date_range("2017-01-01", periods=25, tz="UTC", name="decision")
    p = pd.DataFrame(
        {
            "activo": "SPY",
            "tarde": 0,
            "bruto": np.arange(25) / 1000,
            "salida": t + pd.Timedelta("2h15min"),
        },
        index=t,
    )
    q = preparar(p)
    assert q.index[0] == t[20]
    assert q.riesgo.iloc[0] == pytest.approx(p.bruto.iloc[:20].std())
    p.loc[t[20] :, "bruto"] = 0.40
    assert preparar(p).riesgo.iloc[0] == q.riesgo.iloc[0]
    p.loc[t[10], "salida"] = t[12]
    with pytest.raises(ValueError, match="sigue abierta"):
        preparar(p)


def test_cambiar_el_resultado_del_anio_no_cambia_su_pronostico_con_riesgo_fijo():
    from herramientas.direccion_dos_horas import evaluar
    from probable.entradas_dos_horas import RASGOS

    t = pd.bdate_range("2016-01-01", "2021-12-31", tz="UTC", name="decision")
    p = pd.DataFrame(0.0, columns=RASGOS, index=t)
    p = p.assign(
        activo="SPY", salida=t + pd.Timedelta("2h15min"), riesgo=0.01, bruto=-0.003, objetivo=-0.3
    )
    a = evaluar(p)
    p.loc["2020", ["bruto", "objetivo"]] = [0.02, 2.0]
    b = evaluar(p)
    pd.testing.assert_series_equal(a.loc["2020", "bruto_estimado"], b.loc["2020", "bruto_estimado"])
    assert b.loc["2020", "lado"].eq("corto").all()
    assert b.loc["2020", "neto_ejecutado"].lt(0).all()
