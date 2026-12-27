import json
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd

from probable import experimentador as ex
from probable import libro_mente as lm
from probable import sombra_mente as sm

DIA_TLT = ex.Espec("empleo", "DIA", 0, 1, "vs_TLT", "tend_arriba")


def _ses():
    return sm.sesiones_nyse(date(2026, 11, 1), date(2027, 3, 15))


def test_calendario_futuro_tiene_el_empleo_y_la_fed_oficiales():
    ses = _ses()
    ev = sm.calendarios_futuros(ses)
    assert date(2027, 1, 8) in ev["empleo"] and date(2027, 1, 13) in ev["ipc"] and date(2027, 1, 27) in ev["fomc"]
    assert ev["reembolso"] == [] and ev["russell"] == []  # sin fecha futura publicada: no se adivina
    assert ses[0] not in ev["subasta_larga"]  # fechas viejas no se pegan a la primera sesión


def test_anota_solo_entradas_futuras_dentro_del_horizonte_y_sin_repetir():
    ses = _ses()
    ev = sm.calendarios_futuros(ses)
    ahora = datetime(2027, 1, 4, 9, 3, tzinfo=UTC)
    ya: set[str] = set()
    a = sm.agendar([(DIA_TLT, "prometedora")], ses, ev, date(2027, 1, 4), ahora, ya)
    assert [(x["entrada"], x["salida"]) for x in a] == [("2027-01-07", "2027-01-08")]
    assert a[0]["registrada"] < a[0]["entrada"]
    assert sm.agendar([(DIA_TLT, "prometedora")], ses, ev, date(2027, 1, 4), ahora, ya) == []
    # el día de la entrada todavía se anota (entra al cierre); un día después ya no
    assert sm.agendar([(DIA_TLT, "prometedora")], ses, ev, date(2027, 1, 8), ahora, set()) == []


def _mercado(ses, dia_sube=True):
    n = len(ses)
    dia = 100 * np.cumprod(np.full(n, 1.001))  # tendencia alcista: sobre su media de 50
    tlt = np.full(n, 100.0)
    k = ses.index(date(2027, 1, 8))
    dia[k:] *= 1.01 if dia_sube else 0.99
    c = pd.DataFrame({"DIA": dia, "TLT": tlt, "SPY": tlt}, index=ses)
    return ex.Mercado(c, {"DIA": 1e-4, "TLT": 1e-4, "SPY": 1e-4})


def _anotada(ses):
    return sm.agendar([(DIA_TLT, "prometedora")], ses, sm.calendarios_futuros(ses), date(2027, 1, 4),
                      datetime(2027, 1, 4, 9, 3, tzinfo=UTC), set())


def test_califica_con_la_misma_regla_del_experimentador():
    ses = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    a = _anotada(ses)
    c = sm.calificar(a, set(), _mercado(ses))
    assert c[0]["resultado"] == "acierto" and c[0]["neto_pb"] > 100
    c = sm.calificar(a, set(), _mercado(ses, dia_sube=False))
    assert c[0]["resultado"] == "fallo"
    assert sm.calificar(a, {a[0]["clave"]}, _mercado(ses)) == []  # nunca se califica dos veces


def test_no_califica_antes_de_que_cierre_la_salida_y_respeta_el_filtro():
    ses = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    a = _anotada(ses)
    corto = ses[: ses.index(date(2027, 1, 8))]  # la salida todavía no cerró
    assert sm.calificar(a, set(), _mercado(ses).__class__(_mercado(ses).cierres.loc[corto], {})) == []
    m = _mercado(ses)
    m.cierres["DIA"] = m.cierres["DIA"].to_numpy()[::-1].copy()  # tendencia bajista: el filtro no se cumple
    m._cond.clear()
    c = sm.calificar(a, set(), m)
    assert c[0]["resultado"].startswith("no aplica")


def test_la_que_sale_antes_de_su_evento_espera_a_que_exista_y_se_califica():
    ses = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    antes = ex.Espec("empleo", "DIA", -1, 1, "vs_TLT", "ninguno")
    a = sm.agendar([(antes, "prometedora")], ses, sm.calendarios_futuros(ses), date(2027, 1, 4),
                   datetime(2027, 1, 4, 9, 3, tzinfo=UTC), set())
    assert a[0]["salida"] < a[0]["evento_fecha"]
    m = _mercado(ses)
    hasta_salida = ex.Mercado(m.cierres.loc[[d for d in ses if d.isoformat() <= a[0]["salida"]]], {"DIA": 1e-4, "TLT": 1e-4})
    assert sm.calificar(a, set(), hasta_salida) == []  # antes quedaba «sin datos» para siempre
    assert sm.calificar(a, set(), m)[0]["resultado"] == "acierto"


def test_marcador_y_seccion():
    ses = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    a = _anotada(ses)
    regs = a + sm.calificar(a, set(), _mercado(ses))
    mk = sm.marcador(regs)
    assert mk["prometedora"]["calificadas"] == 1 and mk["prometedora"]["aciertos"] == 1
    assert "Seguimiento en sombra" in sm.seccion(regs) and "| prometedora | 1 | 1 | 1 (100 %) | 0 | 0 |" in sm.seccion(regs)


def test_candidatos_por_nivel(monkeypatch):
    monkeypatch.setattr(sm, "halladas_en_lo_viejo", list)
    libro = [{"espec": {"evento": "empleo", "activo": "DIA", "desfase": 0, "dias": 1, "modo": "vs_TLT",
                        "filtro": "tend_arriba"}, "verificacion": {"p": 0.03},
              "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"},
             {"espec": {"evento": "fomc", "activo": "XLB", "desfase": 0, "dias": 5, "modo": "corto"},
              "verificacion": {"p": 0.3}, "veredicto": "pasó el diseño, no la verificación"},
             {"espec": {"evento": "fomc", "activo": "SPY", "desfase": 0, "dias": 5, "modo": "corto"},
              "verificacion": None, "veredicto": "descartada en el diseño"},
             {"tipo": "amplio", "espec": {"evento": "silencio", "desfase": -3, "dias": 1}, "verificacion": {"p_direccion": 0.4},
              "veredicto": "pasó el diseño, no la verificación"}]  # sin activo: del 25 al 27-dic esto tumbó la sombra y su libro
    estado = {"pistas": [{"id": "x", "espec": {"evento": "opex", "activo": "QQQ", "desfase": 1, "dias": 2,
                                                "modo": "largo"}, "p": 0.02}]}
    c = sm.candidatos(libro, estado)
    assert [n for _, n in c] == ["prometedora", "pasó el diseño", "pista"]


def test_las_pistas_se_prueban_tambien_en_activos_hermanos():
    v = {(x.activo, x.modo) for x in ex.vecinos_de(DIA_TLT)}
    assert ("SPY", "vs_TLT") in v and ("QQQ", "vs_TLT") in v and ("IWM", "vs_TLT") in v
    assert all(not (x.modo == "vs_SPY" and x.activo == "SPY") for x in ex.vecinos_de(
        ex.Espec("fomc", "DIA", 0, 1, "vs_SPY")))


def test_una_corrida_por_la_tarde_no_anota_la_entrada_de_ese_dia_y_lo_tardio_se_anula():
    ses = _ses()
    ev = sm.calendarios_futuros(ses)
    tarde = datetime(2027, 1, 7, 23, 5, tzinfo=UTC)  # 18:05 NY, después del cierre de entrada
    assert sm.agendar([(DIA_TLT, "prometedora")], ses, ev, date(2027, 1, 7), tarde, set()) == []
    ses2 = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    a = _anotada(ses2)
    a[0]["registrada"] = tarde.isoformat()
    c = sm.calificar(a, set(), _mercado(ses2))
    assert c[0]["resultado"].startswith("anulada")


def test_regla_2_mira_el_filtro_la_sesion_anterior_y_respeta_las_viejas():
    ses = sm.sesiones_nyse(date(2026, 6, 1), date(2027, 1, 20))
    a = _anotada(ses)
    assert a[0]["regla"] == 2
    m = _mercado(ses)
    k = ses.index(date(2027, 1, 7))  # sesión de entrada
    d = m.cierres["DIA"].to_numpy().copy()
    d[k - 1] = 1.0  # el día anterior DIA cae bajo su media; el día de entrada vuelve arriba
    m.cierres["DIA"] = d
    m._cond.clear()
    assert sm.calificar(a, set(), m)[0]["resultado"].startswith("no aplica")
    vieja = [{k2: v for k2, v in a[0].items() if k2 != "regla"}]  # anotada con la regla 1
    assert sm.calificar(vieja, set(), m)[0]["resultado"] in ("acierto", "fallo")


def test_lo_hallado_en_lo_viejo_se_sigue_solo_si_resistio(tmp_path):
    cal = tmp_path / "calibraciones"
    cal.mkdir()
    e = ex.Espec("cupones", "TLT", -3, 2, "revierte5", "tend_abajo")
    fila = {"id": e.id, "espec": e.__dict__, "pasa": True, "ya_conocido": False}
    (cal / "labml1.json").write_text(json.dumps({"descubrir": [fila]}), encoding="utf-8")

    def reto(**x):
        (cal / "labrt1.json").write_text(json.dumps([{"id": e.id, **x}]), encoding="utf-8")
        return sm.halladas_en_lo_viejo(tmp_path)
    assert sm.halladas_en_lo_viejo(tmp_path) == []  # sin reto no entra
    assert reto(resistencia=7, eco={"propia": False}) == [] and reto(resistencia=3, eco={"propia": True}) == []
    assert reto(resistencia=4, eco={"propia": True}) == [e]
    assert "pasó el diseño" not in lm.PROMOVER  # y así nunca llega a su libro
