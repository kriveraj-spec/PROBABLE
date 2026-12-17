"""Casos sintéticos de calendario y causalidad de LAB-59."""

import numpy as np
import pandas as pd
import pytest

from probable import cerebro_integrado as cb

NY = "America/New_York"


def velas(fecha, n=26):
    t = pd.date_range(f"{fecha} 09:30", periods=n, freq="15min", tz=NY)
    c = 100.0 + np.arange(n)
    return pd.DataFrame({"symbol": "SPY", "timestamp": t, "close": c, "high": c + 1, "low": c - 1})


def decision(fecha, hora="10:15"):
    t = pd.Timestamp(f"{fecha} {hora}", tz=NY)
    return {"activo": "SPY", "fecha": pd.Timestamp(fecha), "decision": t, "close": 102.0,
            "fin": t + pd.Timedelta(hours=2), "r": 0.01}


def historia():
    b = pd.concat([velas(f.date()) for f in pd.bdate_range("2024-08-01", "2024-11-27")],
                  ignore_index=True)
    b["close"] += np.sin(np.arange(len(b)))
    return b


def test_cierre_oficial_aun_con_desorden_premarket_festivo_y_postmercado():
    previo = velas("2024-11-27", 1)
    previo["timestamp"] -= pd.Timedelta(minutes=15)
    previo["high"] = 999.0
    b = pd.concat([previo, velas("2024-11-27"), velas("2024-11-28"), velas("2024-11-29")])
    d = cb.diario(b.sample(frac=1, random_state=59))
    assert d.fecha.tolist() == [pd.Timestamp("2024-11-27"), pd.Timestamp("2024-11-29")]
    assert d.close.tolist() == [125.0, 113.0]
    assert d.high.tolist() == [126.0, 114.0]


@pytest.mark.parametrize("fallo", ["sin_cierre", "hueco", "duplicado", "desfase", "nulo"])
def test_sesion_incompleta_o_ambigua_no_produce_cierre(fallo):
    b = velas("2024-11-27")
    if fallo == "sin_cierre":
        b = b.iloc[:-1]
    elif fallo == "hueco":
        b = b.drop(4)
    elif fallo == "duplicado":
        b.loc[4, "timestamp"] = b.loc[5, "timestamp"]
    elif fallo == "desfase":
        b.loc[4, "timestamp"] += pd.Timedelta(seconds=1)
    else:
        b.loc[25, "close"] = np.nan
    assert cb.diario(b).empty


def test_la_primera_decision_no_depende_de_las_velas_futuras():
    b = historia()
    hoy = velas("2024-11-29")
    x = pd.DataFrame([decision("2024-11-29")])
    corto = cb.preparar(x, cb.diario(pd.concat([b, hoy.iloc[:3]], ignore_index=True)))
    largo = cb.preparar(x, cb.diario(pd.concat([b, hoy], ignore_index=True)))
    assert len(corto) == 1
    cols = ["fecha", "activo", "decision", "sigma", *cb.RASGOS_DIARIOS]
    pd.testing.assert_frame_equal(corto[cols], largo[cols])
    assert pd.isna(corto.loc[0, "R_al cierre de hoy"])
    assert largo.loc[0, "R_al cierre de hoy"] == pytest.approx(113 / 102 - 1)


def test_sin_cierre_anterior_no_se_reutiliza_un_rasgo_antiguo():
    d = cb.diario(pd.concat([historia(), velas("2024-12-02")]))
    assert pd.Timestamp("2024-12-02") not in set(cb.rasgos_diarios(d).fecha)


def test_objetivos_nyse_no_se_corren_si_faltan_sesiones():
    x = pd.DataFrame([decision("2024-11-27")])
    b = pd.concat([velas("2024-11-27"), velas("2024-11-29", 14), velas("2024-12-05"),
                   velas("2024-12-06")])
    d = cb.diario(b)
    r = cb.objetivos(x, d).iloc[0]
    assert r["fin_al cierre de mañana"] == pd.Timestamp("2024-11-29 13:00", tz=NY)
    assert r["fin_a 5 días"] == pd.Timestamp("2024-12-05 16:00", tz=NY)
    faltante = cb.objetivos(x, d.loc[d.fecha != "2024-11-29"]).iloc[0]
    assert pd.isna(faltante["R_al cierre de mañana"])
    assert pd.isna(faltante["fin_al cierre de mañana"])
    assert faltante["fin_a 5 días"] == r["fin_a 5 días"]


def test_decisiones_en_jornada_corta_admiten_solo_dos_horas_completas():
    d = cb.diario(historia())
    x = pd.DataFrame([decision("2024-11-29", h) for h in ["11:15", "09:15", "13:15", "10:45", "10:15"]])
    y = cb.preparar(x, d)
    assert y.decision.dt.strftime("%H:%M").tolist() == ["10:15", "10:45"]
