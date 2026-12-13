import json
from datetime import date

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from herramientas import lab44, verificar_fomc
from probable import calendario


def _barras(simbolo, fomc, semilla, desde="2020-06-01", hasta="2024-12-20", salto=4.0, previa=0.0):
    """Sesiones reales del NYSE. En días FOMC la vela de las 14:00 se mueve `salto` veces más; la víspera sube `previa`."""
    rng = np.random.default_rng(semilla)
    dias = mcal.get_calendar("XNYS").schedule(desde, hasta)
    dias = dias.loc[(dias.market_close.dt.tz_convert("America/New_York").dt.hour == 16)]
    filas, p = [], 100.0
    for d in dias.index:
        es = d in fomc
        for k in range(26):
            t = pd.Timestamp(d.date()).tz_localize("America/New_York") + pd.Timedelta(minutes=570 + 15 * k)
            paso = rng.normal(0, 0.0015 * (salto if es and k == 18 else 1))
            if es and k <= 16:
                paso += previa / 17
            p *= 1 + paso
            filas.append({"symbol": simbolo, "timestamp": t.tz_convert("UTC"), "close": p})
    return pd.DataFrame(filas)


def test_h1_ve_que_el_rango_normal_se_queda_corto_en_dias_fomc():
    fomc = {pd.Timestamp(d) for d in calendario.FOMC}
    t = pd.concat([lab44.ventanas(_barras(a, fomc, i), fomc) for i, a in enumerate(["SPY", "QQQ"])], ignore_index=True)
    r = lab44.h1(t)
    assert r["ancho_evento_vs_normal"] > 1.3 and r["cob_a_evento"] < 0.85 and r["dif_pb"] > 0 and r["p"] < 0.05


def test_h2_mide_la_deriva_previa():
    fomc = {pd.Timestamp(d) for d in calendario.FOMC}
    p = lab44.previa(_barras("SPY", fomc, 3, salto=1.0, previa=0.01))
    r = lab44.h2(p, fomc)
    assert r["reuniones"] >= 25 and r["fomc_pb"] > 50 and r["p_neto"] < 0.05


def test_verificador_reconoce_formatos_de_la_fed():
    assert verificar_fomc.aparece("January 26-27 Meeting", date(2016, 1, 27))
    assert verificar_fomc.aparece("April 30-May 1 Meeting", date(2019, 5, 1))
    assert verificar_fomc.aparece("April/May 30-1", date(2024, 5, 1))
    assert not verificar_fomc.aparece("January 26-27 Meeting", date(2016, 1, 26))


def test_sin_verificacion_no_hay_fechas(tmp_path, monkeypatch):
    monkeypatch.setattr(lab44, "VERIFICADAS", tmp_path / "no.json")
    assert lab44.fechas_fomc() == set()
    (tmp_path / "v.json").write_text(json.dumps({"confirmadas": ["2016-01-27"], "sin_confirmar": []}))
    monkeypatch.setattr(lab44, "VERIFICADAS", tmp_path / "v.json")
    assert lab44.fechas_fomc() == {pd.Timestamp("2016-01-27")}


def test_calendario_sin_reuniones_extraordinarias_y_en_dias_habiles():
    assert date(2020, 3, 15) not in calendario.FOMC and date(2020, 3, 3) not in calendario.FOMC
    assert all(d.weekday() < 5 for d in calendario.FOMC) and len(set(calendario.FOMC)) == len(calendario.FOMC) == 71


def test_lee_reuniones_del_calendario_vigente_de_la_fed():
    t = ("2027 FOMC Meetings January 26-27 Minutes: Released February 17, 2027 March 16-17* April 27-28 June 15-16* "
         "July 27-28 September 21-22* Oct/Nov 2-3 December 14-15* 2026 FOMC Meetings")
    r = verificar_fomc.reuniones(verificar_fomc._bloque(t, 2027), 2027)
    assert date(2027, 1, 27) in r and date(2027, 2, 17) not in r and date(2027, 11, 3) in r and len(r) == 8


def test_aviso_fomc_el_dia_y_la_vispera():
    from datetime import UTC, datetime
    fechas = [date(2027, 1, 27)]
    assert "Hoy anuncia" in calendario.aviso_fomc(datetime(2027, 1, 27, 15, tzinfo=UTC), fechas)
    assert "Mañana anuncia" in calendario.aviso_fomc(datetime(2027, 1, 26, 15, tzinfo=UTC), fechas)
    assert calendario.aviso_fomc(datetime(2027, 1, 20, 15, tzinfo=UTC), fechas) is None
    assert "vencido" in calendario.aviso_fomc(datetime(2027, 2, 20, 15, tzinfo=UTC), fechas)
    assert calendario.aviso_fomc(datetime(2027, 1, 27, 15, tzinfo=UTC), []) is None
