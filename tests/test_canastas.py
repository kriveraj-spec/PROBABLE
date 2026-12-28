"""Una idea en muchas empresas a la vez (probable/canastas.py)."""

from datetime import UTC, date, datetime, time

import numpy as np
import pandas as pd
import pytest

from herramientas import labpo1
from probable import canastas as ca
from probable import experimentador as ex
from probable import memoria_larga as ml
from probable import retador as rt
from probable import sombra_mente as sm
from probable.dias import EMPRESAS


def _mercado(semilla: int = 0, efecto: float = 0.0, hasta: str = "2024-12-31") -> ex.Mercado:
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2015-01-02", hasta)]
    nombres = [*EMPRESAS[:20], *ex.CONTEXTO]
    r = rng.normal(0, 0.012, (len(ses), len(nombres))) + rng.normal(0.0003, 0.01, (len(ses), 1))
    c = pd.DataFrame(100 * np.cumprod(1 + r, 0), index=ses, columns=nombres)
    m = ex.Mercado(c, dict.fromkeys(nombres, 4e-4))
    if efecto:
        pos = {d: i for i, d in enumerate(ses)}
        for j, a in enumerate(EMPRESAS[:20]):
            for d in m.anclas("*min20", a):
                if pos[d] + 2 < len(ses):
                    r[pos[d] + 2, j] += efecto
        m2 = ex.Mercado(pd.DataFrame(100 * np.cumprod(1 + r, 0), index=ses, columns=nombres), m.costos)
        m2._cond["*min20", "@acciones"] = ca._momento(m, "*min20", "@acciones")
        return m2
    return m


@pytest.fixture(scope="module")
def m():
    return _mercado()


E1 = ex.Espec("*min20", "@acciones", 2, 1, "largo")
E2 = ex.Espec("fomc", "@acciones:peor5", 0, 2, "largo", "spy_arriba")


def test_cuenta_a_mano(m):
    g = ex.ganancias(m, E2)
    d = g.index[7]
    i = m.ses.index(d)
    c = m.cierres[EMPRESAS[:20]]
    peores = (c.iloc[i - 2] / c.iloc[i - 7]).nsmallest(4).index  # visto un cierre antes de entrar
    r = c.iloc[i + 1] / c.iloc[i - 1] - 1
    assert abs(g[d] - (r[peores].mean() - r.mean() - 8e-4)) < 1e-12
    corto = ex.Espec(*[*E2.__dict__.values()][:4], "corto", E2.filtro)
    assert abs(ex.ganancias(m, corto)[d] + g[d] + 2 * 8e-4) < 1e-12


@pytest.mark.parametrize("e", [E1, E2, ex.Espec("bolsa_cae", "@acciones:movido", 2, 5, "corto")])
def test_no_mira_el_futuro(m, e):
    corte = 1500
    otro = m.cierres.copy()
    otro.iloc[corte:] *= np.exp(np.random.default_rng(1).normal(0, 0.1, otro.iloc[corte:].shape))
    a, b = (x[x.index < m.ses[corte - 8]] for x in (ex.ganancias(m, e), ex.ganancias(ex.Mercado(otro, m.costos), e)))
    assert len(a) > 10 and a.equals(b)


def test_el_mercado_entero_se_cancela(m):
    r = m.cierres.pct_change().fillna(0.0)
    c = (1 + r.add(np.random.default_rng(2).normal(0, 0.03, len(r)), axis=0)).cumprod()
    m2 = ex.Mercado(c, m.costos)
    m2._cond["*min20", "@acciones"] = ca._momento(m, "*min20", "@acciones")
    assert ex.ganancias(m2, E1).std() < 1.2 * ex.ganancias(m, E1).std()


def test_encuentra_una_ganancia_chica_que_un_activo_solo_no_ve():
    x = _mercado(3, 0.004)
    v = ex.medir(x, E1, ex.VERIFICACION, np.random.default_rng(0))
    sola = ex.medir(x, ex.Espec("*min20", EMPRESAS[0], 2, 1, "largo"), ex.VERIFICACION, np.random.default_rng(0))
    assert v["p"] < 1e-5 < sola["p"] and v["media_pb"] > 0 and v["acierto"] > v["acierto_base"]


def test_sin_efecto_no_da_falsas_alarmas():
    r = labpo1.estudio(_mercado(5, hasta="2021-12-31"), ideas=60, corridas=10)
    assert r["pruebas_al_azar"] > 300 and r["falsas"]["0.05"] < 0.08 and r["falsas"]["0.001"] < 0.01
    assert r["error_canasta_pb"] < r["error_sola_pb"] and "canasta" in labpo1.texto(r)


def test_sorteo_descripcion_y_memoria_larga(m):
    x = ca.sortear(np.random.default_rng(1), set(), 300)
    assert len({e.id for e in x}) == 300 and all(ex.vale(e, []) for e in x)
    assert not ex.vale(ex.Espec("fomc", "@acciones", 0, 1, "largo"), []) and not ex.vale(ex.Espec("fomc", "@acciones:peor5", 0, 1, "vs_SPY"), [])
    assert "con peor semana contra su grupo entero" in E2.describir() and ex.activos_de(E1) == set(EMPRESAS)
    viejo = ex.Mercado(m.cierres.rename(columns={a: f"I49_{a}" for a in EMPRESAS[:20]}), m.costos)
    assert ca.miembros(viejo, "@acciones") and not ca.miembros(viejo, "@sectores")
    assert ml.medir_viejo(viejo, ex.Espec("*min20", "@sectores", 2, 1, "largo"), {}, np.random.default_rng(0)) is None
    assert ex._tramo(ex.ganancias(m, E1), (date(2022, 1, 1), date(2025, 1, 1)), m, E1).size > 50


def test_la_mitad_de_cada_tanda_es_de_canasta_y_el_juez_es_uno():
    ahora = datetime(2026, 12, 28, 9, tzinfo=UTC)
    estado = ex.estado_vacio()
    estado["pistas"] = [{"id": E1.id, "espec": ex.asdict(E1), "p": 0.01}]
    regs = ex.preregistrar(list(EMPRESAS), estado, 40, ahora, 7)
    cuantas = sum(ca.es(r["espec"]["activo"]) for r in regs)
    assert len(regs) == 40 and 20 <= cuantas <= 24 and len({r["id"] for r in regs}) == 40
    assert "@sectores" in {v.activo for v in ex.vecinos_de(E1)} and all(ca.vale(v) for v in ex.vecinos_de(E1))
    x = _mercado(3, 0.01)
    nuevos, estado = ex.probar(x, ex.estado_vacio(), [{"id": E1.id, "espec": ex.asdict(E1), "descripcion": E1.describir(), "preregistrado": "x"}], 1)
    assert nuevos[0]["veredicto"].startswith("PASA") and estado["lord"]["pruebas"] == 1


def test_se_sigue_hacia_adelante_con_todas_sus_empresas(m):
    dia = [d for d in m.anclas("*min20", "@acciones") if d.year == 2024][5]
    i = m.ses.index(dia)
    antes = datetime.combine(m.ses[i + 1], time(6), UTC)
    a = sm.agendar([(E1, "candidata")], m.ses, {}, m.ses[i + 1], antes, set(), momentos={E1.id: [dia]})
    assert len(a) == 1 and rt.de_espec(E1) is None and len(ex.activos_de(E1)) == len(EMPRESAS)
    c = sm.calificar(a, set(), m)[0]
    assert c["neto_pb"] == round(1e4 * float(ex.ganancias(m, E1)[dia]), 1)


def test_las_empresas_de_hoy_no_se_apuestan_sin_los_anios_viejos():
    r = {"id": E1.id, "espec": ex.asdict(E1), "verificacion": {"n": 9}, "veredicto": "PASA (candidata, sin adoptar)"}
    s = {**r, "id": E2.id, "espec": {**ex.asdict(E2), "activo": "@sectores:peor5"}}
    niveles = {e.activo: n for e, n in sm.candidatos([r, s], {}) if ca.es(e.activo)}
    assert niveles == {"@acciones": "pasó el diseño", "@sectores:peor5": "candidata"}
    assert sm.candidatos([r], {"larga": {"ideas": {E1.id: {"veredicto": "confirmada"}}}})[0][1] == "candidata"


def test_el_eco_quita_dias_de_la_canasta(m):
    dias = m.anclas("*min20", "@acciones")
    p = ml.prueba_eco(E1, m, m, {}, np.random.default_rng(0))
    assert 0 < p["reciente"]["n"] < sum(date(2022, 1, 1) <= d < date(2025, 1, 1) for d in dias)
