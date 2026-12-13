"""Pruebas sintéticas de la cronología de las señales de dos horas."""

from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from herramientas import intradia_vivo as iv


def mercado(activo, n=4):
    cripto = activo in iv.CRIPTO
    dias = pd.date_range("2026-12-09", periods=n, freq="D" if cripto else "B")
    longitud = 96 if cripto else 26
    apertura = pd.Timedelta(0) if cripto else pd.Timedelta("14h30min")
    reloj = [
        t
        for d in dias
        for t in pd.date_range(d + apertura, periods=longitud, freq="15min", tz="UTC")
    ]
    barras = pd.DataFrame(
        {
            "symbol": activo,
            "timestamp": reloj,
            "close": 100 + np.sin(np.arange(len(reloj))),
            "trade_count": 1,
            "volume": 1,
            "sintetica": False,
        }
    )
    perfil = pd.Series(1 / (longitud - 1), index=range(longitud))
    perfil.iloc[0] = 0
    escala = None if cripto else iv.ESCALA_SESION
    cal = {activo: {"perfil": perfil, "escala": escala, "z": np.linspace(-2, 3, 101)}}
    return barras, pd.Series(20.0, index=dias), cal


@pytest.mark.parametrize(("activo", "n"), [("SPY", 26), ("BTC/USD", 96)])
def test_interrumpe_al_detectar_el_hueco_y_no_reescribe_el_pasado(activo, n):
    b, vix, cal = mercado(activo)
    corte = n + 3
    antes = iv.actualizar([], b.iloc[:corte], vix, cal)
    assert len(antes) == 3
    incompleta = b.iloc[: corte + 2].drop(index=corte)
    d = iv.actualizar(deepcopy(antes), incompleta, vix, cal)
    assert d == iv.actualizar([], incompleta, vix, cal)
    detectado = b.timestamp[corte + 1] + iv.VELA
    assert d == [dict(p, bloqueado_desde=detectado.isoformat()) for p in antes]
    assert iv.vigentes(d, detectado - pd.Timedelta("1ns")) == {activo: antes[-1]}
    assert not iv.vigentes(d, detectado)
    assert iv.actualizar(deepcopy(d), incompleta, vix, cal) == d
    # El prefijo se conserva y se puntúa en su extremo real. El siguiente día carece
    # de sesión previa completa. Se retoma al día posterior, sin inventar observaciones.
    final = iv.actualizar(d, b.drop(index=corte), vix, cal)
    assert [p["fecha"] for p in final] == ["2026-12-10"] * 3 + [str(vix.index[3].date())] * (n - 8)
    for i, p in enumerate(final[:3]):
        assert p["resultado"]["r"] == pytest.approx(b.close[n + i + 8] / b.close[n + i] - 1)


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("sintetica", True),
        ("trade_count", 0),
        ("volume", 0),
        ("close", np.nan),
        ("close", -1),
        ("close", np.inf),
    ],
)
def test_no_cotiza_ni_califica_con_un_relleno(campo, valor):
    b, vix, cal = mercado("SPY", 2)
    mala = b.copy()
    mala.loc[34, campo] = valor
    d = iv.actualizar([], mala, vix, cal)
    assert len(d) == 8 and "resultado" not in d[0]
    assert "resultado" in d[1]
    reparado = iv.actualizar(d, b, vix, cal)
    assert len(reparado) == 18 and "resultado" in reparado[0]
    assert len({p["inicio"] for p in reparado}) == 18


@pytest.mark.parametrize(("activo", "n"), [("SPY", 26), ("ETH/USD", 96)])
def test_ayer_ausente_no_equivale_al_ultimo_dia_recibido(activo, n):
    b, vix, cal = mercado(activo)
    sin_ayer = b.drop(index=range(n, 2 * n))
    d = iv.actualizar([], sin_ayer, vix, cal)
    assert [p["fecha"] for p in d] == [str(vix.index[3].date())] * (n - 8)
    sin_apertura = b.drop(index=n)
    assert iv.actualizar([], sin_apertura, vix, cal) == d


def test_rv_no_arrastra_un_salto_sobre_una_laguna():
    b, vix, cal = mercado("AAPL", 10)
    b = b.drop(index=29)
    d = iv.actualizar([], b, vix, cal)
    assert len(d) == 36 and d[0]["fecha"] == str(vix.index[8].date())
    b.loc[30:51, "close"] *= 1000
    assert iv.actualizar([], b, vix, cal) == d


def test_vix_ausente_y_fecha_adulterada_no_entran_en_la_memoria():
    b, vix, cal = mercado("SPY")
    sin_vix = iv.actualizar([], b, vix.drop(vix.index[1]), cal)
    # Un VIX faltante se cubre con el de la sesión anterior (VIX_RELLENO = 1); dos seguidos apagan el día.
    assert {p["fecha"] for p in sin_vix} == {"2026-12-10", "2026-12-11", "2026-12-14"}
    sin_dos = iv.actualizar([], b, vix.drop(vix.index[1:3]), cal)
    assert {p["fecha"] for p in sin_dos} == {"2026-12-10", "2026-12-11"}  # el 14 necesitaría el VIX del 11
    completo = iv.actualizar([], b, vix, cal)
    falsa = dict(completo[-1], fecha="2026-12-09", ajuste_memoria=500)
    assert iv.agregados([falsa])["excluidos"] == 1
    prefijo = iv.actualizar([falsa], b.iloc[:52], vix, cal)
    assert prefijo[1:] == completo[:18]


def test_cripto_rechaza_segundos_fuera_de_la_rejilla():
    b, vix, cal = mercado("BTC/USD", 2)
    b.loc[100, "timestamp"] += pd.Timedelta(seconds=1)
    d = iv.actualizar([], b, vix, cal)
    assert len(d) == 4 and all("resultado" in p for p in d)
    assert not iv._cabe(b.timestamp[100], "BTC/USD")


@pytest.mark.parametrize(("activo", "n"), [("SPY", 26), ("BTC/USD", 96)])
def test_falta_terminal_se_marca_al_recibir_y_no_al_corte(activo, n):
    b, vix, cal = mercado(activo, 2)
    prefijo = b.iloc[: n + 2]
    inicial = iv.actualizar([], prefijo, vix, cal)
    d = deepcopy(inicial)
    cierre = b.timestamp[n + 2] + iv.VELA
    recibido = cierre + pd.Timedelta("20min")
    # Si la vela no ha cerrado en el intervalo pedido, no está atrasada.
    iv.revisar_entrega(d, prefijo, cierre - pd.Timedelta("1ns"), recibido)
    assert d == inicial
    iv.revisar_entrega(d, prefijo, cierre, recibido)
    assert iv.vigentes(d, recibido - pd.Timedelta("1ns"))[activo] == inicial[-1]
    assert not iv.vigentes(d, recibido)
    # Una corrección posterior no borra la incidencia.
    iv.revisar_entrega(d, b, cierre, recibido + pd.Timedelta("1min"))
    assert all(p["bloqueado_desde"] == recibido.isoformat() for p in d)


def test_entrega_vacia_fechas_y_aislamiento():
    b, vix, cal = mercado("SPY", 2)
    prefijo = b.iloc[:28]
    d = iv.actualizar([], prefijo, vix, cal)
    corte = prefijo.timestamp.iloc[-1] + iv.VELA
    with pytest.raises(ValueError):
        iv.revisar_entrega(d, prefijo, corte.tz_localize(None), corte)
    with pytest.raises(ValueError):
        iv.revisar_entrega(d, prefijo, corte, corte - pd.Timedelta(seconds=1))
    ajeno = dict(d[-1], activo="QQQ")
    iv.revisar_entrega(d + [ajeno], prefijo, corte, corte)
    assert not iv.vigentes([ajeno], corte)
    assert iv.vigentes(d, corte)
    iv.revisar_entrega(d, pd.DataFrame(), corte, corte)
    assert not iv.vigentes(d, corte)


def test_vix_atrasado_una_sesion_no_apaga_el_dia():
    """Si Cboe falla y FRED va un día atrás, se usa el VIX de la sesión anterior; dos sesiones, no."""
    import numpy as np
    import pandas as pd

    from herramientas import intradia_vivo as iv
    fechas = pd.to_datetime(["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14"])
    s = pd.DataFrame([{"fecha": f, "franja": k, "close": 700 * (1 + 0.001 * np.sin(k + f.day))}
                      for f in fechas for k in range(26)])
    completas = pd.Series(True, index=fechas)
    uno = iv._sigma_previa(s, "SPY", completas, pd.Series([20.0, 21.0], index=fechas[:2]))
    assert uno.loc["2026-12-14"] == 0.21  # VIX del 10 arrastrado una sesión al 11
    dos = iv._sigma_previa(s, "SPY", completas, pd.Series([20.0], index=fechas[:1]))
    assert np.isnan(dos.loc["2026-12-14"])  # dos sesiones de atraso: no se pronostica
