"""Memoria larga de la mente (LAB-ML1): sustitutos, p conjunta, LORD++ y búsqueda en lo viejo."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labml1
from probable import experimentador as ex
from probable import memoria_larga as ml


def _mercado(efecto: float = 0.0, semilla: int = 1) -> ex.Mercado:
    """Paseo al azar 1993–2024 con un empujón a SPY el último día hábil de cada mes."""
    ses = [d.date() for d in pd.bdate_range("1993-01-04", "2024-12-31")]
    rng = np.random.default_rng(semilla)
    r = pd.DataFrame(rng.normal(0, 0.01, (len(ses), len(ml.REPRESENTANTES))), index=ses,
                     columns=list(ml.REPRESENTANTES))
    r.loc[ex.calendarios(ses)["fin_mes"], "SPY"] += efecto
    return ml.armar(100 * (1 + r).cumprod(), {a: 2e-4 for a in r})


@pytest.fixture(autouse=True)
def _fechas(tmp_path, monkeypatch):
    import json
    import shutil
    (tmp_path / "calibraciones").mkdir()
    for n in ("empleo_1994_2015.json", "ipc_1994_2015.json"):
        shutil.copy(ml.RAIZ / "calibraciones" / n, tmp_path / "calibraciones" / n)
    (tmp_path / "calibraciones" / ml.FECHAS.name).write_text(json.dumps(
        {"fomc": ["1994-02-04"], "subasta_larga": ["1994-02-09"]}))
    real = ml.armar
    monkeypatch.setattr(ml, "armar", lambda c, k, raiz=tmp_path: real(c, k, raiz))


def test_tabla_french_lee_solo_la_primera_tabla_y_quita_huecos():
    tabla = ("texto\n\n  Average Value Weighted Returns -- Daily\n,A ,B\n19930104,  1.00, -99.99\n19930105, -2.00, 0.50\n"
             "\n  Average Equal Weighted\n,A ,B\n19930104, 9.00, 9.00\n")
    d = ml.tabla_french(tabla)
    assert list(d.columns) == ["A", "B"] and len(d) == 2
    assert d["A"].tolist() == [0.01, -0.02] and np.isnan(d["B"].iloc[0])


def test_fisher_conocido():
    assert ml.fisher(0.05, 0.05) == pytest.approx(0.01748, abs=1e-4)
    assert ml.fisher(1.0, 1.0) == 1.0


def test_fechas_fed_ignora_llamadas():
    t = "February 3-4 Meeting - 1994 April 18 Conference Call - 1994 January 31-February 1 Meeting - 1994 March 22 Meeting - 1994"
    assert labml1.fomc_del_anio(t, 1994) == [date(1994, 2, 1), date(1994, 2, 4), date(1994, 3, 22)]


def test_juzgar_mismo_nivel_lord_y_exige_ganar_en_las_dos():
    v = {"n": 200, "media_pb": 20.0, "acierto": 0.6, "acierto_base": 0.5, "p": 1e-5}
    r = {"n": 20, "media_pb": 50.0, "acierto": 0.6, "acierto_base": 0.5, "p": 0.02}
    rech: list[int] = []
    j = ml.juzgar(v, r, 1, rech)
    assert j["nivel"] == ex.nivel_lord(1, []) and j["veredicto"] == "confirmada" and rech == [1]
    assert ml.juzgar(v, {**r, "media_pb": -1.0}, 2, [])["veredicto"] == "no alcanza"
    assert ml.juzgar({**v, "p": 0.8}, r, 2, [])["veredicto"] == "se cae"
    assert ml.juzgar(None, {**r, "p": 1e-9}, 1, [])["veredicto"] == "sin sustituto"


def test_revisar_encuentra_lo_real_no_repite_y_exige_parecido():
    m = _mercado(0.006)
    e = ex.Espec("fin_mes", "SPY", 0, 1, "largo")
    r = {"id": e.id, "espec": ex.asdict(e), "descripcion": e.describir(),
         "verificacion": {"n": 36, "media_pb": 50.0, "acierto": 0.7, "acierto_base": 0.5, "p": 0.01, "prueba": 1}}
    estado: dict = {}
    n = ml.revisar([r], estado, m, {"SPY": 0.99}, 1)
    assert n[0]["veredicto"] == "confirmada" and n[0]["viejo"]["n"] > 250
    assert ml.revisar([r], estado, m, {"SPY": 0.99}, 1) == []
    assert ml.revisar([r], {}, m, {"SPY": 0.3}, 1)[0]["veredicto"] == "sin sustituto"


def test_descubrir_halla_el_efecto_y_no_mira_2016_al_elegir():
    m = _mercado(0.006)
    d = {x["evento"]: x for x in ml.descubrir(m, 1)}
    assert d["fin_mes"]["pasa"] and d["fin_mes"]["espec"]["activo"] == "SPY"
    c = m.cierres.copy()
    c.loc[c.index >= date(2016, 1, 1)] *= 3.7
    c.loc[c.index >= date(2020, 1, 1)] /= 9
    m2 = ex.Mercado(c, m.costos)
    m2.eventos = m.eventos
    assert ml.mejor_por_evento(m, ["fin_mes", "opex"]) == ml.mejor_por_evento(m2, ["fin_mes", "opex"])


def test_la_tabla_rapida_da_lo_mismo_que_la_medicion_normal():
    m = _mercado()
    e, z, n = ml.mejor_por_evento(m, ["opex"])["opex"]
    g = ex._tramo(ex.ganancias(m, e), ml.VIEJO, m, e)
    assert abs(len(g) - n) <= 1 and z > 0 and g.mean() > 0


def test_holm():
    assert ml.holm([0.001, 0.04, 0.02]) == [True, True, True]
    assert ml.holm([0.03, 0.04, 0.001]) == [False, False, True]


def test_fechas_nuevas_de_flujo_obligado():
    ses = [d.date() for d in pd.bdate_range("2023-01-02", "2023-12-29")]
    c = ex.calendarios(ses)
    assert c["cupones"] == [date(2023, 2, 15), date(2023, 5, 15), date(2023, 8, 15), date(2023, 11, 15)]
    assert date(2023, 4, 14) in c["quincena"]  # el 15 es sábado: la nómina se adelanta
    assert c["opex_trimestral"] == [date(2023, 3, 17), date(2023, 6, 16), date(2023, 9, 15), date(2023, 12, 15)]
    assert c["silencio"][0] == date(2023, 3, 17) and c["fin_japon"] == [date(2023, 3, 31)]
    assert c["dividendo_spy"][0] == date(2023, 1, 31) and c["fin_anio"] == [date(2023, 12, 29)]


def test_lo_anual_no_gasta_pruebas_de_noche():
    evs = {e.evento for e in ex.gramatica(["SPY"])}
    assert not evs & ex.SOLO_MEMORIA_LARGA and {"cupones", "quincena", "silencio"} <= evs
