from datetime import date

import pandas as pd

from herramientas import probable_real as prl


def _d(filas):
    d = pd.DataFrame(filas, columns=["libro", "estrategia", "clave", "usd", "tardia", "salida"])
    d["placebo"] = d.estrategia.str.endswith("placebo")
    return d


def test_accion_entrar_mantener_salir_y_solo_base():
    planes = [{"estrategia": "x", "entrada": date(2027, 1, 5), "salida": date(2027, 1, 8)},
              {"estrategia": "x_placebo", "entrada": date(2027, 1, 2), "salida": date(2027, 1, 3)}]
    assert prl._accion(planes, date(2027, 1, 4), False, "a", "b")[0] == "SOLO BASE"
    assert prl._accion(planes, date(2027, 1, 5), False, "a", "b")[0] == "ENTRAR"
    assert prl._accion(planes, date(2027, 1, 6), True, "a", "b")[0] == "MANTENER"
    assert prl._accion(planes, date(2027, 1, 8), True, "a", "b")[0] == "SALIR"


def test_caida_maxima():
    assert prl.caida_maxima(pd.Series([10.0, -30.0, 5.0])) == 30.0
    assert prl.caida_maxima(pd.Series([], dtype=float)) == 0.0


def test_veredicto_pide_todo_lo_pre_registrado():
    buenas = _d([("rebalanceo", "rebalanceo_fin_mes", f"k{i}", 40.0, False, f"2027-01-0{i}") for i in range(1, 6)]
                + [("rebalanceo", "rebalanceo_placebo", "p", -5.0, False, "2027-01-01")])
    assert prl.veredicto(buenas, date(2027, 2, 2), 100.0, 150.0)[0]
    assert not prl.veredicto(buenas, date(2027, 1, 20), 100.0, 150.0)[0]  # aún sin 6 semanas
    assert not prl.veredicto(buenas, date(2027, 2, 2), 100.0, 400.0)[0]   # peor que SPY mantenido
    assert not prl.veredicto(buenas, date(2027, 2, 2), 100.0, None)[0]


def test_informe_siempre_dice_que_tener_puesto():
    acc = [("fomc", "SOLO BASE", "próxima", "h"), ("subastas", "SOLO BASE", "x", "h"),
           ("rebalanceo", "ENTRAR", "hoy", "h")]
    t = prl.informe(date(2026, 12, 23), acc, _d([]), (600.0, 606.0), [])
    assert "Hoy: tener SPY por US$ 12,000" in t and "Rebalanceo de fin de mes → ENTRAR" in t
    assert "ESPERAR" not in t


def test_compara_con_spy_comprado_al_mismo_precio_que_la_base():
    base = [{"orden_id": "a", "precio": 730.97, "cantidad": 16.416, "exposicion": 1.0}]
    t = prl.informe(date(2026, 12, 28), [], _d([]), (727.39, 740.23), base, (2, 12.5), ["SPY−TLT"])
    assert "US$ +211.83" in t and "mismo momento que la base: US$ +152.02" in t and "US$ +59.81" in t
    assert "Fuera del marcador (2 pares" in t and "Se cierran en la próxima corrida por haber entrado mal, y no cuentan: SPY−TLT" in t


def test_los_pares_mal_entrados_se_ven_aparte(monkeypatch):
    pata = {"fecha": "2026-12-23", "estrategia": "rebalanceo_fin_mes", "par": "SPY−TLT", "simbolo": "SPY", "lado": 1,
            "cantidad": 4, "entrada_id": "x", "precio_entrada": 733.2}
    monkeypatch.setattr(prl.paper_rebalanceo, "leer", lambda: [pata])
    assert prl.por_cerrar() == ["SPY−TLT"] and prl.fuera_del_marcador() == (0, 0.0)
    monkeypatch.setattr(prl.paper_rebalanceo, "leer", lambda: [{**pata, "salida_id": "y", "precio_salida": 735.2}])
    assert prl.por_cerrar() == [] and prl.fuera_del_marcador() == (1, 8.0) and prl.operaciones().empty


def test_la_cesta_de_la_fed_incompleta_no_entra_en_el_marcador(monkeypatch):
    ops = [{"estrategia": "fomc_previa", "reunion": "2027-01-27", "fecha": "2027-01-26", "simbolo": s, "cantidad": 3.0,
            "entrada_id": "a", "salida_id": "b", "precio_entrada": 100.0, "precio_salida": 101.0,
            "salida_prevista": "2027-01-27"} for s in prl.paper_fomc.SIMBOLOS]
    for libro in (prl.paper_subastas, prl.paper_rebalanceo):
        monkeypatch.setattr(libro, "leer", list)
    monkeypatch.setattr(prl.paper_fomc, "leer", lambda: ops)
    assert list(prl.operaciones().usd) == [12.0]
    monkeypatch.setattr(prl.paper_fomc, "leer", lambda: ops[:3])
    assert prl.operaciones().empty
