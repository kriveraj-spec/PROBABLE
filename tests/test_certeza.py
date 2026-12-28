"""La medida de la certeza: usa la cuenta real del consejo, no mira el futuro y reconoce promesas honestas y exageradas."""

import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labcal1 as lab
from herramientas import labcal2 as lab2
from probable import certeza as ce
from probable import consejo as co
from probable import experimentador as ex
from probable import memoria_larga as ml
from probable import mente
from probable import retador as rt
from probable.conversacion import senales


def test_es_la_misma_cuenta_del_consejo():
    for media, error in ((83.2, 37.9), (30.0, 12.0), (5.0, 20.0)):
        w = co.pesar({"id": "x", "papel": "direccion", "paso": True, "lab": "L", "evidencia": {"media_pb": media, "error_pb": error}})
        mu, _, prob = ce.creer(media, error, co.TAU)
        assert w["espero_pb"] == pytest.approx(mu, abs=0.06) and w["prob"] == pytest.approx(prob, abs=0.001)


def _inventados(verdad_sd: float, n=6000, semilla=0) -> pd.DataFrame:
    """Reglas con ventaja verdadera N(0, verdad_sd): si es la previa de 20 pb, la certeza es honesta por construcción."""
    rng = np.random.default_rng(semilla)
    v, e = rng.normal(0, verdad_sd, n), np.full(n, 20.0)
    d = pd.DataFrame({"causa": rng.choice([f"c{i}" for i in range(9)], n), "inicio": rng.choice(list(ce.INICIOS), n),
                      "media": v + rng.normal(0, e), "error": e, "futuro": v + rng.normal(0, e), "error_futuro": e, "elegida": True})
    return d.assign(evento=d.causa).loc[d.media / d.error > 1.645]


def test_reconoce_promesas_honestas_y_exageradas():
    honesta, falsa = ce.medir(_inventados(20.0), "una"), ce.medir(_inventados(4.0), "una")
    assert abs(honesta["dif_acierto"][0]) < 0.04 and honesta["veredicto"] != "exagera"
    assert falsa["veredicto"] == "exagera" and falsa["dif_pb"][2] < 0
    p = ce.previa_mejor(_inventados(4.0, 20000))
    assert p["tau"] <= 5 and p["mejora"]


@pytest.fixture(scope="module")
def mercado():
    ses = [d.date() for d in pd.bdate_range("1993-06-01", "2016-06-30")]
    rng = np.random.default_rng(1)
    m = ex.Mercado(pd.DataFrame({"SPY": 1.0, "TLT": 1.0}, index=ses), {"SPY": 0.0, "TLT": 0.0})
    meses = pd.Series(ses, index=[f"{d:%Y-%m}" for d in ses]).groupby(level=0).last().tolist()
    m.eventos = {"fin_mes": meses, "opex": meses[:]}
    r = rng.normal(0, 0.005, (len(ses), 2))
    r[pd.Index(ses).get_indexer(meses), 0] += 0.004
    m.cierres = pd.DataFrame((1 + r).cumprod(0), index=ses, columns=["SPY", "TLT"])
    return m


def test_encuentra_el_efecto_y_lo_que_cree_no_depende_del_futuro(mercado, monkeypatch):
    monkeypatch.setattr(ex, "DIAS", (1,))
    d = ce.casos(mercado, ("SPY",), range(1994, 1996))
    q = d.loc[(d.evento == "fin_mes") & (d.modo == "largo") & (d.desfase == 0) & (d.filtro == "ninguno")]
    assert len(q) == 2 and q.elegida.all() and (q.futuro > 20).all() and q.media.between(25, 55).all()
    otro = ex.Mercado(mercado.cierres.copy(), mercado.costos)
    otro.eventos = mercado.eventos
    k = [x >= date(2003, 1, 1) for x in otro.ses]
    otro.cierres.loc[k] = otro.cierres.loc[k].to_numpy()[::-1]
    a, b = (ce.casos(z, ("SPY",), range(1994, 1995)).set_index(["evento", "modo", "desfase", "filtro"]) for z in (mercado, otro))
    igual = a.index.intersection(b.index)
    assert len(igual) and np.allclose(a.loc[igual, ["media", "error"]], b.loc[igual, ["media", "error"]])


def test_estudio_e_informe_completos(mercado, monkeypatch):
    monkeypatch.setattr(ex, "DIAS", (1,))
    t = lab.informe(ce.estudio(mercado, ("SPY",)))
    assert "Una idea" in t and "veredicto" in t and "nan" not in t


def test_la_mente_confiesa_que_exagera_solo_si_se_midio():
    x = {"una": {"veredicto": "exagera", "casos": 121, "promete": 0.74, "cumple": 0.46}, "corregida": {"promete": 0.51, "cumple": 0.46}}
    s = mente.Saber(piezas=co.leer_piezas(), certeza=x)
    assert mente.intencion("¿exageras tu certeza?") == "senales"
    for t in ("\n".join(senales(s)), "\n".join(mente.contar_consejo(s))):
        assert "exageraba" in t and "más desconfiada" in t and "todavía exagero un poco" in t and "74 de cada 100" in t and "ganaron 46" in t
    assert "exageraba" not in "\n".join(senales(mente.Saber(piezas=co.leer_piezas())))


def test_la_cuenta_de_hoy_da_lo_mismo_que_el_consejo_y_corregirla_solo_baja():
    w1, w = co.pesos(co.leer_piezas(), [], **co.PRIMERA), co.pesos(co.leer_piezas(), [])
    ses = [d.date() for d in pd.bdate_range("1993-06-01", "2016-06-30")]
    rng = np.random.default_rng(5)
    c = pd.DataFrame((1 + rng.normal(0, 0.005, (len(ses), 7))).cumprod(0), index=ses, columns=["SPY", "TLT", "QQQ", "IWM", "DIA", "IEF", "EFA"])
    m = ml.armar(c, {})
    piezas = co.leer_piezas()
    s = {p["id"]: x for p in piezas if (x := lab2.FED if p["id"] == "fed" else rt.de_pieza(p))}
    r = {x["id"]: x for x in ce.comparar(m, piezas, s)}
    assert set(r) == {"enero", "fed", "empleo", "rebalanceo", "rebalanceo_pares"} and r["empleo"]["vieja"] is None
    assert r["rebalanceo_pares"]["vieja"]
    sin_efa = ml.armar(c.drop(columns="EFA"), {})  # con una pata menos es otra canasta: no cuenta como evidencia
    assert rt.sin_datos(sin_efa, s["rebalanceo_pares"]) == ["EFA/TLT"]
    assert next(x for x in ce.comparar(sin_efa, piezas, s) if x["id"] == "rebalanceo_pares")["vieja"] is None
    for k, x in r.items():
        assert x["hoy"]["vota"] == w1[k]["vota"] and x["hoy"]["certeza"] == pytest.approx(w1[k]["prob"], abs=0.001)
        assert x["solo_previa"]["tamano"] <= x["hoy"]["tamano"]
    una, dos = ce.cuenta([(20.0, 9.0)], 2.5, 0), ce.cuenta([(20.0, 9.0), (30.0, 9.0)], 2.5, 0)
    assert dos["certeza"] > una["certeza"]
    d = _inventados(4.0)
    pct = ce.medir(d, "una", 2.5, 0.0)
    nota = {"hoy": pct, "corregida": pct}
    assert "¿Deja de exagerar?" in lab2.informe({"piezas": list(r.values()), "comprobacion": nota})
    guardado = json.loads(lab2.SALIDA.read_text(encoding="utf-8"))["piezas"]
    for x in guardado:  # lo que calculó el laboratorio es lo que hoy usa el consejo
        assert x["corregida"]["certeza"] == pytest.approx(w[x["id"]]["prob"], abs=0.002) and x["corregida"]["vota"] == w[x["id"]]["vota"]
