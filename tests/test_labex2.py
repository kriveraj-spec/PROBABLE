from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import consejo as cli
from herramientas import labex1 as ex
from herramientas import labex2 as e2
from probable import consejo as co
from probable import sombra_mente as sm
from tests.test_labex1 import h  # noqa: F401  (precios inventados)


def _barras(c: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({"fecha": list(c.index), "high": 1.002 * c.to_numpy(), "low": 0.998 * c.to_numpy(), "close": c.to_numpy()})


def test_mira_antes_de_entrar_y_sin_el_cierre_del_dia(h):  # noqa: F811
    x, c = h
    c = c.assign(DIA=c.SPY)
    diarias = {a: _barras(c[a]) for a in c}
    o = e2.operaciones(x, diarias)
    assert set(o.pieza) == set(e2.PIEZAS) and len(o) == sum(x.n[p].sum() for p in e2.PIEZAS)
    q = o.loc[o.pieza == "rebalanceo_pares"].iloc[60]
    i = q.dia - 5
    tocado = c.copy()
    tocado.iloc[i:] *= 3  # cambiar el día de entrada o lo que sigue no cambia la lectura
    lado = {"SPY": 1}
    ahora = datetime.combine(x.dias[i], datetime.min.time().replace(hour=13), co.NY)
    a, b = (co.mirar_plazos(list(lado.items()), {"SPY": _barras(z.SPY)}, ahora) for z in (c, tocado))
    assert a == b and a["lecturas"] == 3
    # tampoco la cambia que el cierre de entrada dé vuelta al mes: el sentido se decide con los cierres de hasta ayer
    vuelta = c.copy()
    vuelta.loc[vuelta.index[i], ["TLT", "IEF"]] *= 5
    vuelta.loc[vuelta.index[i], ["SPY", "QQQ", "IWM", "EFA"]] /= 5
    r = e2.operaciones(x, {z: _barras(vuelta[z]) for z in vuelta})
    lee = ["lecturas", "a_favor", "en_contra", "pegadas", "con_extremo", *e2.FRENOS.values()]
    assert r.loc[q.name, lee].tolist() == q[lee].tolist()
    assert o.loc[o.pieza == "rebalanceo_pares", "neto_pb"].mean() == pytest.approx(
        1e4 * (x.u["rebalanceo_pares"].sum() / x.n["rebalanceo_pares"].sum() - x.costos["rebalanceo_pares"]))


def test_detecta_un_freno_que_sirve_y_no_uno_al_azar():
    rng = np.random.default_rng(0)
    n = 200
    malo = rng.random(n) < 0.3
    o = pd.DataFrame({"pieza": rng.choice(e2.PIEZAS, n), "sale": [date(2016 + i % 9, 1, 5) for i in range(n)],
                      "neto_pb": np.where(malo, -60, 30) + rng.normal(0, 40, n), "bueno": malo, "azar": rng.random(n) < 0.3})
    tam = dict.fromkeys(e2.PIEZAS, 0.1)
    assert e2.probar(o, "bueno", tam, 2000)["pasa"] and not e2.probar(o, "azar", tam, 2000)["pasa"]


def test_estudio_completo(h):  # noqa: F811
    x, c = h
    c = c.assign(DIA=c.SPY)
    s = e2.estudio(x, {a: _barras(c[a]) for a in c}, 40)
    t = e2.informe(s)
    assert "¿pasa?" in t and "nan" not in t and s["examen"]["general"]["cerebro"]["dif_media_us"] == 0
    assert ex.PIEZAS  # las piezas que no se frenan siguen igual


def test_la_revision_se_anota_el_dia_de_la_entrada_y_una_vez(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "REGISTRO", tmp_path / "consejo.jsonl")
    monkeypatch.setattr(cli, "INFORME", tmp_path / "Consejo.md")
    cli.decidir(datetime(2027, 1, 4, 9, 3, tzinfo=UTC))

    def barras(activos, ahora):
        f = [d.date() for d in pd.bdate_range("2025-06-02", ahora.date())]
        return {a: _barras(pd.Series(100 + (1 if a == "SPY" else -0.1) * np.arange(len(f)), index=f)) for a in activos}
    assert cli.revisar(datetime(2027, 1, 6, 9, 3, tzinfo=UTC), barras) == []
    dia = datetime(2027, 1, 7, 9, 3, tzinfo=UTC)
    r = cli.revisar(dia, barras)
    assert [x["pieza"] for x in r] == ["empleo"] and r[0]["a_favor"] == 6 and r[0]["en_contra"] == 0
    assert r[0]["detalle"]["TLT"]["lado"] == "vende" and cli.revisar(dia, barras) == []
    regs = sm.leer(tmp_path / "consejo.jsonl")
    assert "6 de 6 lecturas a favor" in co.informe(co.leer_piezas(), co.pesos(co.leer_piezas(), regs), [], regs, dia)
    assert co.vivido(regs) == {}


def test_frena_si_compra_pegado_al_maximo_y_lo_mide():
    f = [d.date() for d in pd.bdate_range("2025-06-02", "2027-01-25")]
    sube = {a: _barras(pd.Series(np.linspace(100, 200, len(f)), index=f)) for a in ("SPY", "QQQ", "IWM", "DIA")}
    p = next(x for x in co.leer_piezas() if x["id"] == "fed")
    d = {"clave": "f", "pieza": "fed", "accion": "APOSTAR", "tamano": 0.2, "regla": p["regla"], "entrada": "2027-01-26",
         "salida": "2027-01-27", "hora_entra": "14:00"}
    r = co.revisar([d], [], sube, datetime(2027, 1, 26, 9, 3, tzinfo=UTC))
    assert r[0]["frena"] and "No entro" in co.frase_plazos(r[0])
    q = co.aplicar_freno(d, r)
    assert (q["accion"], q["tamano"]) == ("FRENADA", 0.0) and co.aplicar_freno(d, []) == d
    m = [{"tipo": "calificada", "accion": q["accion"], "tamano": 0.0, "neto_pb": -20.0, "pieza": "fed"}]
    assert co.marcador(m)["apostadas"] == 0 and "Frené 1" in co.frase_marcador(m)


def test_sigue_la_operacion_abierta_con_el_lado_que_tomo(tmp_path):
    f = [d.date() for d in pd.bdate_range("2025-06-02", "2026-12-29") if d.date() != date(2026, 12, 25)]
    sube = np.where([d <= date(2026, 12, 23) for d in f], 1.0, -5.0).cumsum() + 100
    barras = {a: _barras(pd.Series(sube if a not in ("TLT", "IEF") else np.full(len(f), 100.0), index=f)) for a in
              ("SPY", "QQQ", "IWM", "EFA", "TLT", "IEF")}
    p = next(x for x in co.leer_piezas() if x["id"] == "rebalanceo_pares")
    d = {"clave": "c", "pieza": p["id"], "accion": "APOSTAR", "regla": p["regla"], "entrada": "2026-12-23",
         "salida": "2026-12-31", "hora_entra": "cierre"}
    ahora = datetime(2026, 12, 29, 9, 3, tzinfo=UTC)
    r = co.revisar([d], [], barras, ahora)
    # hasta la entrada las acciones subían: vende acciones; después cayeron y el lado no cambia
    assert r[0]["momento"] == "seguimiento" and r[0]["detalle"]["SPY"]["lado"] == "vende" and r[0]["va_pb"] > 0
    assert co.revisar([d], r, barras, ahora) == [] and "Con la operación abierta" in co.frase_plazos(r[0])
    assert co.revisar([d], [], barras, datetime(2027, 1, 4, 9, 3, tzinfo=UTC)) == []


def test_habla_sigue_y_califica_siempre_la_misma_apuesta():
    f = [d.date() for d in pd.bdate_range("2025-06-02", "2026-12-29") if d.date() != date(2026, 12, 25)]
    entra = f.index(date(2026, 12, 23))

    def barras(ultimo, hasta):
        # las acciones bajan en el mes; `ultimo` es el cierre del día de entrada
        c = np.where([d.month == 12 and d.year == 2026 for d in f], 95.0, 100.0)
        c[entra:] = ultimo
        return {a: _barras(pd.Series(c if a == "SPY" else np.full(len(f), 100.0), index=f).loc[:hasta]) for a in ("SPY", "TLT")}
    p = next(x for x in co.leer_piezas() if x["id"] == "rebalanceo")
    d = {"tipo": "decision", "clave": "c", "pieza": p["id"], "accion": "APOSTAR", "tamano": 0.1, "regla": p["regla"],
         "entrada": "2026-12-23", "salida": "2026-12-28", "hora_entra": "cierre", "hora_sale": "cierre"}
    antes = co.revisar([d], [], barras(105.0, date(2026, 12, 22)), datetime(2026, 12, 23, 14, 0, tzinfo=UTC))
    assert antes[0]["lados"] == [["SPY", 1], ["TLT", -1]] and not antes[0]["definitivo"]
    assert co.lados_definitivos("c", antes) is None
    # el cierre de entrada da vuelta al mes: se fija el lado nuevo y se dice
    fija = co.revisar([d], antes, barras(105.0, date(2026, 12, 23)), datetime(2026, 12, 24, 9, 3, tzinfo=UTC))
    assert fija[0]["lados"] == [["SPY", -1], ["TLT", 1]] and "dio vuelta al mes" in co.frase_plazos(fija[0])
    # aunque los precios se ajusten después, el lado anotado no cambia
    regs = antes + fija
    sigue = co.revisar([d], regs, barras(95.0, date(2026, 12, 24)), datetime(2026, 12, 28, 9, 3, tzinfo=UTC))
    assert sigue[0]["lados"] == fija[0]["lados"]
    precio = {("SPY", date(2026, 12, 28)): 90.0}
    n = co.calificar({**d, "lados": co.lados_definitivos("c", regs)}, f, lambda a, x, _: precio.get((a, x), 100.0), lambda a: 0.0)
    assert n["neto_pb"] == pytest.approx(1000)
