"""Adaptador laboratorio → comparador de Codex, con datos sintéticos."""

from datetime import date
from decimal import Decimal as D

import pandas as pd
import pytest

from probable import adaptador_comparador as ad
from probable import laboratorio as lab
from probable.comparador import Jornada, comparar

CAL = ad.calendario_nyse(date(2024, 3, 4), date(2024, 3, 8))  # lunes a viernes


def ts(d: date, hora: str) -> pd.Timestamp:
    return pd.Timestamp(f"{d} {hora}", tz="America/New_York").tz_convert("UTC")


def precios(cierres=(100.0, 102.0, 101.0, 105.0, 104.0), activo="SPY"):
    return ad.Precios({activo: pd.Series(dict(zip(CAL, cierres, strict=True)))}, CAL)


def operacion(d0, d1, ent, sal, h0="09:30", h1="09:30", activo="SPY"):
    return pd.DataFrame([{"activo": activo, "entrada_t": ts(d0, h0), "salida_t": ts(d1, h1),
                          "entrada": ent, "salida": sal}])


def test_operacion_de_varios_dias_se_valora_al_cierre_y_cuadra():
    p = precios()
    ops = operacion(CAL[1], CAL[3], 101.0, 104.0)  # entra en la apertura del martes
    j = ad.jornadas(ops, p, D(1000))
    q = D(1000) / D("101.0")
    bruto = {x.fecha: x.bruto for x in j}
    assert bruto[CAL[0]] == 0 and bruto[CAL[4]] == 0
    assert bruto[CAL[1]] == q * (D("102.0") - D("101.0"))
    assert bruto[CAL[2]] == q * (D("101.0") - D("102.0"))
    assert bruto[CAL[3]] == q * (D("104.0") - D("101.0"))
    c = D(repr(lab.costo_lado("SPY")))
    costos = {x.fecha: x.costos for x in j}
    assert costos[CAL[1]] == q * D("101.0") * c and costos[CAL[3]] == q * D("104.0") * c
    neto = sum((x.bruto - x.costos for x in j), D(0))
    assert neto == ad.neto_por_operaciones(ops, D(1000))
    r = comparar(CAL, j, [Jornada(d, D(0), D(0)) for d in CAL])
    assert r.neto_a == neto


def test_operacion_intradia_queda_en_una_sesion():
    ops = operacion(CAL[2], CAL[2], 100.0, 101.0, "10:15", "16:00")
    j = ad.jornadas(ops, precios(), D(1000))
    assert [x.fecha for x in j if x.bruto or x.costos] == [CAL[2]]
    assert j[2].bruto == D(1000) / D("100.0") * D("1.0")


def test_falta_un_cierre_con_posicion_abierta_queda_pendiente():
    p = ad.Precios({"SPY": pd.Series({d: 100.0 for d in CAL if d != CAL[2]})}, CAL)
    with pytest.raises(ValueError, match="pendiente"):
        ad.jornadas(operacion(CAL[1], CAL[3], 100.0, 100.0), p, D(1000))
    # sin posición ese día, la falta no importa
    assert len(ad.jornadas(operacion(CAL[3], CAL[4], 100.0, 100.0), p, D(1000))) == 5


def test_referencia_compra_y_mantiene():
    p = precios()
    ap = {"SPY": pd.Series({CAL[0]: 99.0})}
    j = ad.jornadas_referencia(["SPY"], ap, p, D(1000))
    q = D(1000) / D("99.0")
    assert sum((x.bruto for x in j), D(0)) == q * (D("104.0") - D("99.0"))
    assert j[0].costos > 0 and all(x.costos == 0 for x in j[1:])
