"""Lo aprendido llega a su cerebro, y sus experimentos usan momentos del mercado sin mirar el futuro (28-dic-2026)."""

import itertools
import json
from dataclasses import asdict
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

from probable import consejo as co
from probable import conversacion, integracion, mente
from probable import experimentador as ex
from probable import sombra_mente as sm
from tests.test_experimentador import _mercado


def test_nada_queda_suelto():
    s = mente.conocer()
    x = {k: v for k, v in integracion.sueltas(s, mente.RAIZ).items() if v}
    assert not x, ("Hay algo aprendido sin conectar a su cerebro. Dale veredicto en errores.json, una pieza en calibraciones/piezas, "
                   f"o escribe dónde se usa en probable/integracion.py: {x}")


def test_avisa_lo_suelto():
    s = mente.conocer()
    s.errores = {**s.errores, "errores": [*s.errores["errores"], {"id": "LAB-NUEVO", "resultado": "pasa"}]}
    assert integracion.sueltas(s, mente.RAIZ)["buenas sin usar"] == ["LAB-NUEVO"]
    assert any("LAB-NUEVO" in p.texto for p in mente.contradicciones(s))


def test_veredictos_agrupados():
    v = integracion.veredictos({"LAB-16/17": "falla", "LAB-17": "mixto", "G01": "falla"})
    assert v["LAB-16"] == "falla" and v["LAB-17"] == "mixto"
    assert integracion.veredicto("G01-v2", v) == "falla" and integracion.veredicto("LAB-16-X", v) == "falla"
    assert integracion.veredicto("LAB-MM3-X", v) == ""


def test_responde_que_tiene_conectado():
    assert conversacion.intencion("¿qué tienes conectado?") == "conectado"
    assert "piezas" in conversacion.contestar(mente.conocer(), "conectado", "", datetime.now(UTC))[0][0]


@pytest.fixture(scope="module")
def m():
    return _mercado()


@pytest.mark.parametrize("ev", sorted(ex.ESTADOS))
def test_un_momento_solo_mira_hacia_atras(ev):
    rng = np.random.default_rng(3)
    ses = [d.date() for d in pd.bdate_range("2019-01-01", periods=600)]
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (600, 6)), 0)), index=ses, columns=["AAA", *ex.CONTEXTO])
    otro = c.copy()
    otro.iloc[450:] *= np.exp(rng.normal(0, 0.05, (150, 6)))
    a, b = (ex.Mercado(x, {}).anclas(ev, "AAA") for x in (c, otro))
    corte = ses[450]
    assert [d for d in a if d < corte] == [d for d in b if d < corte]
    assert a and all(ses.index(y) - ses.index(x) >= ex.SEPARACION for x, y in itertools.pairwise(a))


@pytest.mark.parametrize("filtro", sorted(ex.FILTROS))
def test_los_filtros_solo_miran_hacia_atras(filtro):
    rng = np.random.default_rng(4)
    ses = [d.date() for d in pd.bdate_range("2019-01-01", periods=600)]
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (600, 6)), 0)), index=ses, columns=["AAA", *ex.CONTEXTO])
    otro = c.copy()
    otro.iloc[450:] *= 3
    a, b = (ex.Mercado(x, {}).condicion("AAA", filtro) for x in (c, otro))
    assert (a[:450] == b[:450]).all()


def test_entra_despues_de_ver_el_cierre(m):
    assert min(ex.desfases("*max20")) == 2  # el cierre de entrada es el siguiente al que mostró el momento
    e = ex.Espec("*max20", "AAA", 2, 1, "largo")
    g, p = ex.ganancias(m, e), m.cierres["AAA"]
    i = m.ses.index(g.index[5])
    assert abs(g.iloc[5] - (p.iloc[i + 2] / p.iloc[i + 1] - 1 - 2e-4)) < 1e-12
    assert "después de que cierra en su máximo" in e.describir()


def test_sin_el_mercado_de_contexto_no_hay_casos(m):
    assert m.anclas("petroleo_salta", "AAA") == [] and not m.condicion("AAA", "credito_sano").any()


def test_sortea_fechas_y_momentos_validos():
    acts = ["SPY", "TLT", "AAA"]
    x = ex.sortear(acts, np.random.default_rng(1), set(), 400)
    assert len({e.id for e in x}) == len(x) == 400 and all(ex.vale(e, acts) for e in x)
    assert 100 < sum(e.evento in ex.ESTADOS for e in x) < 300
    assert not ex.vale(ex.Espec("*max20", "AAA", 0, 1, "largo"), acts)  # entraría antes de verlo


def test_encuentra_un_momento_plantado(m):
    c = m.cierres.copy()
    r = c.pct_change().fillna(0.0)
    for d in m.anclas("*min20", "BBB"):
        i = m.ses.index(d) + 2
        if i < len(r):
            r.iloc[i, r.columns.get_loc("BBB")] += 0.02
    e = ex.Espec("*min20", "BBB", 2, 1, "largo")
    m2 = ex.Mercado((1 + r).cumprod() * 100, m.costos)
    m2.eventos["*min20"] = m.anclas("*min20", "BBB")
    out, _ = ex.probar(m2, ex.estado_vacio(), [{"id": e.id, "preregistrado": "x", "espec": asdict(e), "descripcion": ""}], 1)
    assert out[0]["veredicto"].startswith("PASA")


def test_la_sombra_anota_un_momento_recien_visto():
    ses = sm.sesiones_nyse(date(2026, 12, 1), date(2027, 2, 1))
    e = ex.Espec("*max20", "SPY", 2, 3, "largo")
    ahora = datetime(2026, 12, 29, 10, 0, tzinfo=UTC)
    x = sm.agendar([(e, "pista")], ses, {}, date(2026, 12, 29), ahora, set(), momentos={e.id: [date(2026, 12, 10), date(2026, 12, 28)]})
    assert [(r["evento_fecha"], r["entrada"]) for r in x] == [("2026-12-28", "2026-12-29")]
    assert sm.agendar([(e, "pista")], ses, {}, date(2026, 12, 29), ahora, set()) == []


def _enero():
    return next(p for p in co.leer_piezas() if p["id"] == "enero")


def test_enero_se_anota_a_tiempo_y_solo_este_anio():
    ses = sm.sesiones_nyse(date(2026, 11, 2), date(2028, 2, 1))
    x = co.agenda([_enero()], ses, {"fin_anio": [date(2026, 12, 31), date(2027, 12, 31)]}, date(2026, 12, 28), date(2027, 12, 31))
    assert [(v["entrada"], v["salida"]) for v in x] == [("2026-12-30", "2027-01-07")]
    lista = json.loads((mente.RAIZ / "calibraciones" / "enero_vivo_2027.json").read_text(encoding="utf-8"))
    patas = _enero()["regla"]["patas"]
    assert set(patas) - {"SPY"} == set(lista["perdedoras"]) and abs(sum(v for a, v in patas.items() if a != "SPY") - 1) < 1e-9
    w = co.pesar(_enero())
    assert not w["vota"]  # escucha: su evidencia reciente no alcanza


def test_enero_se_califica_como_su_protocolo():
    from herramientas import enero_vivo as ev
    ses = sm.sesiones_nyse(date(2026, 12, 1), date(2027, 1, 8))
    v = co.agenda([_enero()], ses, {"fin_anio": [date(2026, 12, 31)]}, date(2026, 12, 28), date(2026, 12, 31))[0]
    d = {**v, "accion": "ESCUCHAR", "tamano": 0.0}
    lista = json.loads(ev.LISTA.read_text(encoding="utf-8"))
    rng = np.random.default_rng(2)
    acts = ["SPY", *lista["perdedoras"], *lista["resto"]]
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.03, (len(ses), len(acts))), 0)), index=ses, columns=acts)
    c.loc[date(2027, 1, 5):, lista["perdedoras"][:3]] = np.nan  # tres dejan de cotizar

    def nota(x):
        return co.calificar(d, ses, lambda a, dia, _: None if np.isnan(x.at[dia, a]) else x.at[dia, a], lambda a: 1.0)
    assert abs(nota(c)["neto_pb"] - ev.calificar(lista, c)["perdedoras"]["neto_pb"]) < 0.2
    c.loc[date(2027, 1, 5):, lista["perdedoras"][:11]] = np.nan
    assert nota(c)["resultado"] == "sin datos"


@pytest.mark.parametrize(("texto", "ev"), [
    ("prueba comprar QQQ cuando el RSI esté bajo y mantener 3 días", "*rsi2_bajo"),
    ("prueba comprar SPY cuando toque un máximo", "*max20"), ("prueba comprar XLE cuando suba el petróleo", "petroleo_salta"),
    ("prueba comprar SPY la víspera de la Fed", "fomc")])
def test_rivera_puede_pedir_un_momento(texto, ev):
    from probable import habilidades
    e, falta, _ = habilidades.leer_idea(texto)
    assert not falta and e.evento == ev and ex.vale(e, [e.activo])


def test_no_repite_una_pista_con_todos_sus_filtros():
    e = [ex.Espec("fomc", a, 0, 1, "largo") for a in ("SPY", "TLT")]
    x = ex.seguir_pistas({"pistas": [{"id": i.id, "espec": asdict(i), "p": 0.01} for i in e]}, 50, set())
    assert len(x) == 2 * ex.POR_PISTA


def test_la_corrida_de_la_sombra_mira_los_momentos(m, tmp_path, monkeypatch):
    from herramientas import experimentador as he
    ses = sm.sesiones_nyse(date(2026, 1, 2), date(2026, 12, 28))
    c = pd.DataFrame({a: [*np.linspace(200, 100, len(ses) - 1), 150.0] for a in ex.CONTEXTO}, index=ses)  # solo ayer tocó su máximo
    e = ex.Espec("*max20", "SPY", 2, 1, "largo")
    monkeypatch.setattr(he, "SOMBRA", tmp_path / "s.jsonl")
    monkeypatch.setattr(sm, "candidatos", lambda *_: [(e, "pista")])
    ahora = datetime(2026, 12, 29, 10, 0, tzinfo=UTC)
    x = he.sombra_agendar(ahora, lambda activos, _: ex.Mercado(c, {}))
    assert [(r["evento_fecha"], r["entrada"]) for r in x] == [("2026-12-28", "2026-12-29")]  # visto ayer, entra hoy

    def sin_red(*_):
        raise OSError("sin red")
    assert he.sombra_agendar(ahora, sin_red) == []


def test_espera_si_alpaca_dice_que_se_paso_el_cupo(monkeypatch):
    from herramientas import lectura
    pausas, vueltas = [], iter([RuntimeError('{"message": "too many requests."}'), "barras"])
    monkeypatch.setattr(lectura.reloj, "sleep", pausas.append)

    def pedir():
        x = next(vueltas)
        if isinstance(x, Exception):
            raise x
        return x
    assert lectura.con_paciencia(pedir) == "barras" and len(pausas) == 1
    with pytest.raises(ValueError, match="clave"):
        lectura.con_paciencia(lambda: (_ for _ in ()).throw(ValueError("clave inválida")))
