import numpy as np
import pandas as pd
import pytest

from herramientas.autocritica_2h import cartera
from herramientas.direccion_adaptativa import control
from probable.episodios_2h import CAMPOS, auditar, dictamen, recordar


def panel():
    t = pd.date_range(
        "2018-01-02 15:00", periods=45, freq="B", tz="UTC", name="decision"
    )
    d = pd.DataFrame(0.0, columns=CAMPOS, index=t)
    d["activo"] = "A"
    d["minuto"] = 600
    d["cierre_sesion"] = t + pd.Timedelta("6h")
    d["riesgo"] = 0.01
    d["bruto"] = np.arange(len(t)) * 0.0005
    d["avance45"] = d.bruto
    d["bruto60"] = d.bruto / 2
    return d


def test_un_solo_vecino_por_fecha_sin_informacion_del_futuro():
    a = panel()
    b = a.assign(activo="B", bruto=-0.02, salto=1.0)
    b.iloc[-1, b.columns.get_loc("salto")] = 0.0
    d = recordar(pd.concat([b, a]))
    pred = d[d.activo == "B"]
    assert pred.estimado.iloc[:40].isna().all()
    assert pred.estimado.iloc[40] == pytest.approx(-0.02)
    assert pred.estimado.iloc[-1] == pytest.approx(a.bruto.iloc[:40].mean())
    a.loc[a.index[-1], ["bruto", "bruto60", "avance45"]] = -0.3
    nuevo = recordar(pd.concat([a, b]))
    pd.testing.assert_series_equal(nuevo.estimado, d.estimado)
    assert (
        nuevo[nuevo.activo == "A"].restante45.iloc[-1]
        != d[d.activo == "A"].restante45.iloc[-1]
    )


def test_veto_se_recupera_y_no_usa_el_resultado_de_hoy():
    d = panel().assign(lado_base=1, propuesta=1, neto_base=0.001, estimado=0.002)
    d.iloc[10, d.columns.get_loc("neto_base")] = -0.02
    d.iloc[12, d.columns.get_loc("lado_base")] = -1
    v = auditar(d)
    assert v.lado_final.iloc[:10].eq(0).all()
    assert v.lado_final.iloc[10] == 1
    assert v.motivo.iloc[11] == "saldo_fragil"
    assert v.motivo.iloc[12] == "poca_evidencia"
    assert v.lado_final.iloc[-1] == 1


def test_salida_temprana_viaja_con_el_plan_en_el_control():
    t = pd.date_range("2018-01-02", periods=2, tz="UTC")
    d = pd.DataFrame(
        {
            "cierre_sesion": t,
            "minuto": 600,
            "lado": [1, 0],
            "temprana": [True, False],
            "largo": 0.5,
            "corto": -0.2,
            "largo60": [0.01, 0.02],
            "corto60": 0.0,
        },
        index=t,
    )
    assert set(control(d, "lado", 100, salida_temprana="temprana")) == {50.0, 100.0}


def test_cartera_elige_un_activo_y_reserva_toda_la_ventana():
    t = pd.date_range("2018-01-02", periods=4, freq="1h", tz="UTC")
    a = pd.DataFrame(
        {
            "activo": "A",
            "lado_final": 1,
            "margen": 0.001,
            "neto_final": 0.4,
            "salida": t + pd.Timedelta("135min"),
        },
        index=t,
    )
    b = a.assign(activo="B", margen=[0.002, 0.004, 0.009, 0.001], neto_final=-0.3)
    elegidas = cartera(pd.concat([b, a]))
    assert elegidas.activo.tolist() == ["B", "A"]
    assert elegidas.index.tolist() == [t[0], t[3]]
    assert cartera(a.assign(lado_final=0)).empty


def test_el_dictamen_detecta_concentracion_y_falla_sin_evidencia():
    t = pd.date_range("2018-01-02", periods=3, freq="MS", tz="UTC")
    netos = pd.Series([0.4, -0.1, 0], index=t)
    informe = dictamen(netos, netos, 0.01, 0.02)
    assert informe["estado"] == "esperar"
    assert "sin_ventaja_al_retirar_mejor_mes" in informe["motivos"]
    assert dictamen(netos, netos, np.nan, 0.02)["estado"] == "esperar"
    assert (
        dictamen(netos.abs(), netos.abs(), 0.01, 0.02)["estado"] == "requiere_replica"
    )


def test_explicacion_reconstruye_pronostico_sin_ver_resultado():
    from probable.episodios_2h import ejemplos

    a = panel().assign(escenario="lateral")
    b = a.assign(activo="B", salto=0.1, bruto=-0.005)
    d = recordar(pd.concat([a, b]))
    hora = a.index[-1]
    oculto = d.copy()
    oculto.loc[hora, ["bruto", "avance45", "bruto60"]] = np.nan
    casos = ejemplos(oculto, hora, "B")
    assert casos.activo_ejemplo.eq("B").all()
    assert casos.fecha_ejemplo.nunique() == 40
    assert casos.fecha_ejemplo.max() < hora
    assert casos.movimiento_normalizado.mean() * 0.01 == pytest.approx(-0.005)
