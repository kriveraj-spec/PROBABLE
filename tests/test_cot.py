"""Informe COT: índice, fecha en que se conoce, futuros continuos y el estudio LAB-COT1 sin mirar adelante."""

import io
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import cot_vivo, lab39
from herramientas import labcot1 as lab
from probable import cot, mente, trader


def semanas(n: int, inicio: str = "2010-01-05") -> pd.DatetimeIndex:
    return pd.date_range(inicio, periods=n, freq="7D")  # martes


def test_indice_va_de_cero_a_cien_y_espera_su_ventana():
    s = pd.Series([1.0, 3, 2, 5, 0], semanas(5))
    assert cot.indice(s, 3).tolist() == pytest.approx([np.nan, np.nan, 50, 100, 0], nan_ok=True)
    assert cot.lado(pd.Series([100.0, 80, 79.9, 20.1, 20, 0, np.nan])).tolist() == [1, 1, 0, 0, -1, -1, 0]


@pytest.mark.parametrize(("posicion", "listo"), [
    ("2015-03-03", "2015-03-06"), ("2015-12-28", "2016-01-01"),  # martes normal; lunes por feriado
    ("1999-03-02", "1999-03-12"),  # antes de octubre de 2000 salía cada dos semanas
    ("2019-01-08", "2019-03-15"), ("2013-10-08", "2013-11-15"), ("2023-02-07", "2023-03-24")])
def test_dia_en_que_se_conoce(posicion, listo):
    assert cot.publicado(pd.Timestamp(posicion)) == pd.Timestamp(listo)


def test_el_viernes_todavia_no_se_usa_y_la_lectura_vieja_caduca():
    ses = pd.bdate_range("2015-03-02", "2015-04-10")
    s = cot.en_sesiones(pd.Series([1.0], [pd.Timestamp("2015-03-03")]), ses)
    assert s.loc[:"2015-03-06"].isna().all() and s["2015-03-09"] == 1
    assert s["2015-03-27"] == 1 and s.loc["2015-03-30":].isna().all()


def respuesta(filas: dict):
    return lambda url, timeout: io.BytesIO(pd.DataFrame(filas).to_csv(index=False).encode())


def test_lee_los_datos_abiertos_de_la_cftc(tmp_path, monkeypatch):
    filas = {cot.FECHA: ["2015-03-03T00:00:00.000", "2015-03-10T00:00:00.000"], cot.CODIGO: ["088691"] * 2}
    for k, (a, b) in enumerate(cot.GRUPOS.values()):
        filas |= {a: [100 + k, 200], b: [1040, 50]}
    monkeypatch.setattr(cot.time, "sleep", lambda s: None)
    monkeypatch.setattr(cot.urllib.request, "urlopen", respuesta(filas))
    t = cot.guardados(["088691"], "2015-01-01", "2016-01-01", tmp_path / "x" / "cot.csv")
    n = cot.netos(t, ("088691",))
    assert n.comerciales.tolist() == [-940, 150] and n["especuladores"].iloc[0] == -939
    assert n.index[0] == pd.Timestamp("2015-03-03")
    monkeypatch.setattr(cot.urllib.request, "urlopen", respuesta({k: [] for k in cot.COLUMNAS}))
    with pytest.raises(ValueError, match="vacío"):
        cot.descargar("088691", "2015-01-01", "2016-01-01")
    monkeypatch.setattr(cot.urllib.request, "urlopen", respuesta({"error": ["x"]}))
    with pytest.raises(ValueError, match="otras columnas"):
        cot.descargar("088691", "2015-01-01", "2016-01-01")


def test_futuro_continuo_compara_el_mismo_contrato():
    ses = pd.bdate_range("2015-01-01", "2015-03-31")
    # El segundo contrato vale siempre 10 % más; al vencer el primero, pasa a ser el primero sin moverse.
    for producto in ("PETROLEO", "GAS", "CALEFACCION"):
        k = lab.cambios_de_contrato(producto, ses)
        escalon = np.zeros(len(ses))
        escalon[k] = 1
        c1 = pd.Series(100 * 1.1 ** np.cumsum(escalon), ses)
        assert len(k) == (2 if producto == "CALEFACCION" else 3)
        assert lab.futuro_continuo(producto, c1, c1 * 1.1).to_numpy() == pytest.approx(1)


def test_vencimiento_del_petroleo():
    ses = pd.bdate_range("2015-01-01", "2015-03-31")
    # Tres días hábiles antes del 25: el 25 de enero de 2015 es domingo, así que se cuenta desde el viernes 23.
    assert [f"{ses[k - 1]:%m-%d}" for k in lab.cambios_de_contrato("PETROLEO", ses)] == ["01-20", "02-20", "03-20"]


def test_la_decision_cuenta_desde_el_dia_siguiente_y_paga_costos():
    ses = pd.bdate_range("2015-01-01", periods=100)
    p = pd.Series(100 * np.cumprod(1 + np.tile([0.001, -0.001], 50)), ses)
    p.iloc[80:] *= 1.05
    d = pd.Series(0.0, ses)
    d.iloc[80:] = 1.0  # se decide el mismo día del salto: el salto no se gana
    r = lab.rendimiento(p, d, 0.0)
    assert r.iloc[:81].abs().sum() == 0 and abs(r.iloc[81:].sum()) < 0.01
    assert lab.rendimiento(p, d, 0.01).sum() < r.sum()


def inventado(semilla: int, sesgo: float = 0.0):
    rng = np.random.default_rng(semilla)
    ses = pd.bdate_range("1993-01-04", "2015-12-31")
    mar = pd.date_range("1993-01-05", "2015-12-29", freq="7D")
    p, n = {}, {}
    for a in ("A", "B", "C", "D"):
        neto = pd.Series(np.cumsum(rng.normal(size=len(mar))), mar)
        lado = cot.en_sesiones(cot.lado(cot.indice(neto, 26)), ses).shift(1).fillna(0)
        p[a] = 100 * (1 + pd.Series(rng.normal(0, 0.01, len(ses)), ses) + sesgo * lado).cumprod()
        n[a] = pd.DataFrame({g: neto for g in cot.GRUPOS})
    return p, n, {a: 5e-4 for a in p}


def test_sin_relacion_no_gana():
    carteras = []
    for s in range(6):
        p, n, c = inventado(s)
        carteras.append(lab.sharpe(lab.cartera(p, lab.decisiones(p, n, 26), dict.fromkeys(c, 0.0), lab.DISENO).mean(axis=1)))
    assert abs(np.mean(carteras)) < 0.3  # seis tiradas de 23 años: error típico cercano a 0,09


def test_con_relacion_la_encuentra(monkeypatch):
    monkeypatch.setattr(lab, "bootstrap", lambda x, semilla: lab39.bootstrap(x, replicas=300, semilla=semilla))
    si = lab.estudio({"diseño": (*inventado(1, 0.001), lab.DISENO), "juicio": (*inventado(2, 0.001), lab.DISENO)})
    assert si["elegida"] == 26 and si["pasa_h1"] and si["pasa_h2"]
    assert "Veredicto: PASA" in lab.informe(si)


def test_no_mira_adelante():
    p, n, c = inventado(4)
    corte = pd.Timestamp("2010-06-30")
    todo = lab.cartera(p, lab.decisiones(p, n, 26), c, lab.DISENO).loc[:corte]
    antes = {a: x.loc[:corte] for a, x in p.items()}
    parte = lab.cartera(antes, lab.decisiones(antes, {a: x.loc[:corte] for a, x in n.items()}, 26), c, lab.DISENO)
    pd.testing.assert_frame_equal(todo, parte)


def test_suma_el_mismo_futuro_en_dos_bolsas():
    lados = [c for g in cot.GRUPOS.values() for c in g]
    filas = [("2017-07-11", "A", 10, 4), ("2017-07-11", "B", 100, 30), ("2017-07-18", "A", 5, 0)]
    t = pd.DataFrame([{cot.FECHA: f, cot.CODIGO: c} | {x: str(v) for x, v in zip(lados, (a, b) * 3, strict=True)}
                      for f, c, a, b in filas])
    assert cot.netos(t, ("A", "B")).comerciales.tolist() == [76, 5]


HISTORIA = {"pasa": False, "diseño": -0.14, "juicio": 0.19}


def _leido(lado, indice, publicado="2027-01-08"):
    return {"posicion": "2027-01-05", "publicado": publicado, "indice": indice, "lado": lado}


def test_la_lectura_va_con_su_historial_y_caduca():
    d = {"semanas": 52, "historia": HISTORIA, "lectura": {"GLD": _leido(-1, 5.0), "USO": _leido(1, 93.0), "SPY": _leido(0, 50.0)}}
    hoy = date(2027, 1, 11)
    assert "leen que baja" in cot.contar(d, "GLD", hoy) and "no pasó" in cot.contar(d, "GLD", hoy)
    assert cot.contar(d, "NVDA", hoy) is None and cot.contar({}, "GLD", hoy) is None
    assert "caducó" in cot.contar(d, "GLD", date(2027, 2, 15))
    t = " ".join(cot.extremos(d, hoy))
    assert "USO (93)" in t and "GLD (5)" in t and "SPY" not in t and "No es motivo" in t
    assert "No tengo" in cot.extremos({}, hoy)[0]


def test_en_vivo_anota_cada_informe_una_vez(monkeypatch):
    lados = [c for g in cot.GRUPOS.values() for c in g]
    fechas = pd.date_range("2025-06-03", periods=60, freq="7D")
    t = pd.DataFrame([{cot.FECHA: f"{f:%Y-%m-%d}", cot.CODIGO: "088691"} | {x: str(k if i % 2 == 0 else 0) for i, x in enumerate(lados)}
                      for k, f in enumerate(fechas)])
    x = cot_vivo.lectura(t, 52, fechas[-1] + pd.Timedelta(days=1))
    assert all(len(c) == 1 for c in cot_vivo.CODIGOS.values())
    assert list(x) == ["GLD"] and x["GLD"]["indice"] == 100 and x["GLD"]["lado"] == 1
    assert x["GLD"]["publicado"] == f"{fechas[-1] + pd.Timedelta(days=1):%Y-%m-%d}"  # ya se bajó: es público
    f = cot_vivo.nuevos([], x, "ahora")
    assert len(f) == 1 and not cot_vivo.nuevos(f, x, "luego")


def test_la_mente_contesta_por_el_cot_sin_que_cuente_como_voz():
    ahora = datetime(2027, 1, 11, 19, 0, tzinfo=UTC)
    s = mente.Saber(cot={"semanas": 52, "historia": HISTORIA, "lectura": {"GLD": _leido(-1, 5.0)}})
    r = mente.responder(s, "¿qué dice el smart money del oro?", ahora)["respuesta"]
    assert "5 de 100" in r and "no pasó" in r
    assert "GLD (5)" in mente.responder(s, "¿qué dice el COT?", ahora)["respuesta"]
    for q in ("prueba comprar QQQ cuando el COT esté en 80", "investiga comprar QQQ cuando el COT esté en 80",
              "experimenta con el smart money en QQQ"):
        assert mente.intencion(q) == "pedido"
    assert not trader.voces(s, "GLD", ahora) and "smart money" in " ".join(trader.contar(s, "GLD", ahora))
