import itertools
from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import labmm8 as mm

SES = list(mm.calendario_nyse(mm.INICIO, date(2024, 12, 31)))
PLAN = mm.informes(SES)


def test_se_entra_despues_de_que_finra_publica():
    f, entrada, salida = PLAN[0]
    assert f == date(2021, 6, 15) and SES.index(entrada) - SES.index(f) == 8
    assert PLAN[1][:2] == (date(2021, 6, 30), salida)
    assert all(a[2] == b[1] for a, b in itertools.pairwise(PLAN)) and PLAN[-1][2] <= date(2024, 12, 31)


def archivo(filas):
    cab = "symbolCode|issueName|marketClassCode|currentShortPositionQuantity|averageDailyVolumeQuantity|daysToCoverQuantity"
    return "\n".join([cab, *["|".join(map(str, x)) for x in filas]])


def test_lee_solo_empresas_en_bolsa():
    t = mm.leer(archivo([("AAA", "Empresa Uno", "NYSE", 900000, 300000, 3), ("SPYX", "Algo ETF Trust", "NNM", 9, 300000, 1),
                         ("NTRS", "Northern Trust Corp", "NNM", 10, 300000, 1), ("OTCX", "Otra", "OTC", 5, 300000, 1),
                         ("POCO", "Poca", "NYSE", 5, 100, 1), ("NADA", "Sin dato", "NYSE", "", 300000, 1)]))
    assert list(t.index) == ["AAA", "NTRS"] and t.corto["AAA"] == 900000
    with pytest.raises(ValueError, match="columnas"):
        mm.leer("a|b\n1|2")


def test_ordena_por_dias_para_cubrir_y_quita_las_baratas():
    t = pd.DataFrame({"corto": [10.0, 2.0, 1.0], "volumen": [2.0, 2.0, 2.0]}, index=["A", "B", "C"])
    assert list(mm.elegir(t, pd.Series({"A": 10.0, "B": 10.0, "C": 4.9})).index) == ["B", "A"]


def test_la_que_deja_de_cotizar_vale_su_ultimo_precio():
    dias = SES[:4]
    p = pd.DataFrame({"A": [10, 11, 12, 13.0], "B": [10, 5, np.nan, np.nan], "C": [np.nan, 1, 1, 1]}, index=dias)
    r, n = mm.rendimientos(p, dias[0], dias[3])
    assert r.to_dict() == pytest.approx({"A": 0.3, "B": -0.5}) and n == 1
    with pytest.raises(ValueError):
        mm.rendimientos(p.iloc[:3], dias[0], dias[3])


def test_giro():
    a, b = pd.Index(["A", "B"]), pd.Index(["B", "C"])
    assert mm.giro(pd.Index([]), a) == 1 and mm.giro(a, a) == 0 and mm.giro(a, b) == pytest.approx(1)


def tabla(extra):
    rng = np.random.default_rng(3)
    nombres = [f"S{i:03d}" for i in range(1000)]
    orden = pd.Series(np.arange(1000) / 100, nombres)
    filas, antes = [], (pd.Index([]), pd.Index([]))
    for _, e, s in PLAN:
        r = pd.Series(rng.normal(0, 0.08, 1000), nombres)
        r.iloc[:100] += extra
        r.iloc[-100:] -= extra
        fila, antes = mm.periodo(orden, r, antes, e, s)
        filas.append(fila)
    return pd.DataFrame(filas)


def test_encuentra_el_efecto_y_no_lo_inventa():
    k = tabla(0.01)
    res, pasa = mm.juzgar(mm.pruebas(k, True), True)
    bruto, _ = mm.juzgar(mm.pruebas(k, False), True)
    assert all(pasa.values()) and bruto[mm.P1]["total"]["neto"] == pytest.approx(200, abs=40)
    assert mm.lectura(res, pasa, bruto).startswith("sirve")
    assert mm.lectura(*mm.juzgar(mm.pruebas(k, True), False), bruto) == "faltan datos"
    k = tabla(0.0)
    res, pasa = mm.juzgar(mm.pruebas(k, True), True)
    assert not any(pasa.values())
    nada = {mm.P1: {**res[mm.P1], "total": {**res[mm.P1]["total"], "neto": 5.0, "error": 10.0, "p": 0.3}}, mm.P2: res[mm.P2]}
    assert mm.lectura(res, pasa, nada) == "no"
    nada[mm.P1]["total"]["error"] = 30.0
    assert mm.lectura(res, pasa, nada).startswith("no concluyente")


def test_fondos_fuera_aunque_el_nombre_llegue_cortado():
    fondos = ["Investment Managers Series Tru", "Collaborative Investment Serie", "Tidal Trust II Defiance Daily", "J.P. Morgan Exchange-Traded Fu",
              "Invesco Actively Managed Exch-", "First Trust Exchange-Traded Fu", "Invesco QQQ Trust, Series 1"]
    empresas = ["Northern Trust Corporation Com", "Invesco Ltd. Common Stock", "Ashford Hospitality Trust, Inc", "Digital Realty Trust, Inc."]
    assert all(mm.FONDO.search(n) for n in fondos)
    assert not any(mm.FONDO.search(n) for n in empresas)
