import json
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest

from herramientas import observador as hv
from probable import observador as ob
from probable import ojos

ACTIVOS = ["SPY", "QQQ", "TLT", "NVDA"]


def velas(activos=ACTIVOS, desde="2026-12-09", hasta="2026-12-23"):
    dias = hv.sesiones(date.fromisoformat(desde), date.fromisoformat(hasta)).market_open
    partes = []
    for i, a in enumerate(activos):
        rng, p = np.random.default_rng(i), 100.0 * (i + 1)
        for d in dias:
            x = (p * np.exp(np.cumsum(rng.normal(0, 0.0005, 390)))).reshape(26, 15)
            p = x[-1, -1]
            partes.append(pd.DataFrame({
                "symbol": a, "timestamp": [(d + pd.Timedelta(minutes=15 * k)).tz_convert("UTC") for k in range(26)],
                "open": x[:, 0], "high": x.max(1), "low": x.min(1), "close": x[:, -1],
                "volume": rng.lognormal(10, 0.3, 26), "vwap": x.mean(1)}))
    return pd.concat(partes, ignore_index=True)


@pytest.fixture(scope="module")
def cal():
    b = velas(desde="2026-06-01", hasta="2026-12-08")
    ps = [ojos.panel(g, a) for a, g in b.groupby("symbol")]
    prf = ojos.perfil(ps, "2030-01-01")
    return {"version": "prueba", "perfil": prf.tolist(),
            "lados": {n: ojos.entrenar(ojos.tabla(ps, prf, s)) for n, s in ojos.LADOS.items()},
            "veredicto": {"H1": {"pasa": True}, "H2": {"pasa": True}, "H3": {"pasa": True}}}


@pytest.fixture
def mundo(tmp_path, monkeypatch, cal):
    """El observador entero sin red: datos sintéticos y carpeta temporal."""
    todas = velas()
    monkeypatch.setattr(hv.dias, "UNIVERSO", ACTIVOS)
    (tmp_path / "ojos.json").write_text(json.dumps(cal), encoding="utf-8")
    for n, r in {"CALIBRACION": "ojos.json", "INFORME": "Ojos.md", "RESUMEN": "s/ojos_resumen.json", "DIARIO": "s/ojos",
                 "NOTAS": "s/ojos_notas.json"}.items():
        monkeypatch.setattr(hv, n, tmp_path / r)

    def descargar(corte):
        d = velas(desde="2026-08-03", hasta="2026-12-22")
        d = d.assign(fecha=d.timestamp.dt.tz_convert("America/New_York").dt.date)
        d = d.groupby(["symbol", "fecha"], as_index=False).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
        return todas.loc[todas.timestamp + pd.Timedelta(minutes=15) <= corte], d

    monkeypatch.setattr(hv, "descargar", descargar)
    return tmp_path, todas


def test_mira_escribe_y_no_ve_velas_abiertas(mundo):
    carpeta, todas = mundo
    ahora = datetime(2026, 12, 23, 17, 20, tzinfo=UTC)  # 12:20 de Nueva York: la última visible cierra a las 12:00
    r = hv.mirar(ahora)
    assert r["cierre_vela"].startswith("2026-12-23T17:00") and set(r["miradas"]) == set(ACTIVOS)
    hoy = todas.loc[(todas.symbol == "SPY") & (todas.timestamp >= pd.Timestamp("2026-12-23", tz="UTC"))].iloc[:10]
    m = r["miradas"]["SPY"]
    assert m["max"] == pytest.approx(hoy.high.max()) and m["min"] == pytest.approx(hoy.low.min())
    assert m["pred_max"]["final"][0] >= m["max"] - 1e-9 and m["pred_min"]["final"][0] <= m["min"] + 1e-9
    assert "SPY" in (carpeta / "Ojos.md").read_text(encoding="utf-8")
    filas = [json.loads(x) for x in (carpeta / "s/ojos/2026-12-23.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(filas) == 2 * len(ACTIVOS) and {f["f"] for f in filas} == {9}


def test_una_prediccion_no_se_reescribe(mundo):
    carpeta, _ = mundo
    ahora = datetime(2026, 12, 23, 17, 20, tzinfo=UTC)
    hv.mirar(ahora)
    antes = (carpeta / "s/ojos/2026-12-23.jsonl").read_text(encoding="utf-8")
    hv.mirar(ahora + timedelta(minutes=2))
    assert (carpeta / "s/ojos/2026-12-23.jsonl").read_text(encoding="utf-8") == antes


def test_califica_al_cierre_solo_lo_escrito_a_tiempo(mundo, monkeypatch):
    carpeta, todas = mundo
    hv.mirar(datetime(2026, 12, 23, 17, 20, tzinfo=UTC))
    ruta = carpeta / "s/ojos/2026-12-23.jsonl"
    filas = [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines()]
    for f in filas:  # `visto` usa el reloj real: se fija a la hora de la mirada, y una fila queda fuera de plazo
        f["visto"] = "2026-12-23T17:20:00+00:00"
    filas[0]["visto"] = "2026-12-23T21:30:00+00:00"
    ruta.write_text("\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
    r = hv.mirar(datetime(2026, 12, 23, 21, 17, tzinfo=UTC))
    n = r["notas"]["2026-12-23"]
    assert r["sesion_cerrada"] and n["miradas"] == 2 * len(ACTIVOS) - 1 and n["tarde"] == 1
    f = filas[1]
    dia = todas.loc[(todas.symbol == f["a"]) & (todas.timestamp >= pd.Timestamp("2026-12-23", tz="UTC"))]
    real = dia.high.max() if f["l"] == "max" else dia.low.min()
    sola = ob.calificar([f], {f["a"]: (dia.high.max(), dia.low.min())}, datetime(2026, 12, 23, 21, tzinfo=UTC))
    assert sola["hecho"] == float(real == pytest.approx(f["e"], rel=1e-9))


def test_activo_con_hueco_no_opina(mundo, monkeypatch):
    original = hv.descargar

    def con_hueco(corte):
        v, d = original(corte)
        return v.drop(v.index[(v.symbol == "TLT") & (v.timestamp == pd.Timestamp("2026-12-23 15:30", tz="UTC"))]), d

    monkeypatch.setattr(hv, "descargar", con_hueco)
    r = hv.mirar(datetime(2026, 12, 23, 17, 20, tzinfo=UTC))
    assert "TLT" not in r["miradas"] and any("TLT" in a for a in r["avisos"])


def test_horario_de_las_miradas():
    ny = "America/New_York"

    def t(x):
        return pd.Timestamp(x, tz=ny).to_pydatetime()
    assert hv.proxima(t("2026-12-23 08:00"), None) == t("2026-12-23 10:16:30")
    assert hv.proxima(t("2026-12-23 12:20"), t("2026-12-23 11:45")) == t("2026-12-23 12:20")
    assert hv.proxima(t("2026-12-23 12:20"), t("2026-12-23 12:00")) == t("2026-12-23 12:31:30")
    assert hv.proxima(t("2026-12-23 17:00"), t("2026-12-23 16:00")) is None
    assert hv.proxima(t("2026-12-24 13:05"), t("2026-12-24 12:45")) == t("2026-12-24 13:16:30")  # cierre anticipado
    assert hv.proxima(t("2026-12-24 14:00"), t("2026-12-24 13:00")) is None
    assert hv.proxima(t("2026-12-25 11:00"), None) is None  # feriado
    assert hv.proxima(t("2026-12-26 11:00"), None) is None  # sábado


def test_cambios_y_niveles():
    b = velas(["SPY"], hasta="2026-12-11")
    p = ojos.panel(b, "SPY")
    k = 25
    p.h[-1, k] = p.h.max() * 1.01
    vwap = np.full(26, p.c[-1].mean())
    ayer = pd.Series({"high": max(p.h[-1, :k].max(), p.h[-2].max()), "low": 1.0, "close": 100.0})
    c = ob.cambios(p, k, vwap, 3.0, 0.01, ayer)
    assert "hizo nuevo máximo del día" in c and "superó el máximo de ayer" in c and any("volumen" in x for x in c)
    ns = [(101.0, "VWAP del día"), (101.05, "techo reciente"), (99.0, "piso reciente")]
    r = ob.cercano(ns, 100.0, 0.1, True)
    assert r["precio"] == 101.0 and r["coinciden"] == 2
    assert ob.cercano(ns, 98.0, 0.1, False) is None


def test_vista_principal_sale_del_veredicto(cal):
    v = {k: {"pasa": False} for k in ("H1", "H2", "H3")}
    assert ob.eleccion({"veredicto": v}) == ("distancia", "base")
    assert ob.eleccion(cal) == ("ojos", "q")


def test_solo_pide_lo_nuevo(tmp_path, monkeypatch):
    """La segunda descarga del mismo turno pide desde una hora antes, corrige lo repetido y no guarda velas abiertas."""
    todas, pedidos = velas(["SPY"]), []

    def barras(marco, inicio, fin):
        pedidos.append((marco, inicio))
        x = todas.loc[(todas.timestamp >= pd.Timestamp(inicio)) & (todas.timestamp <= pd.Timestamp(fin))]
        return x.assign(close=x.close + len(pedidos))

    monkeypatch.setattr(hv, "_barras", barras)
    monkeypatch.setattr(hv, "RESERVA", tmp_path)
    hv.descargar(datetime(2026, 12, 23, 16, 1, tzinfo=UTC))
    v, d = hv.descargar(datetime(2026, 12, 23, 16, 16, tzinfo=UTC))
    assert [m for m, _ in pedidos] == ["15Min", "1Day", "15Min"] and pedidos[2][1] == "2026-12-23T14:45:00Z"
    assert v.timestamp.max() == pd.Timestamp("2026-12-23 16:00", tz="UTC") and not v.duplicated(["symbol", "timestamp"]).any()
    ultima = todas.loc[todas.timestamp == v.timestamp.max(), "close"].iloc[0]
    assert v.close.iloc[-1] == pytest.approx(ultima + 3)
    assert max(d.fecha) == date(2026, 12, 22)


def test_rehace_la_nota_cuando_llega_la_vela_que_faltaba(mundo, monkeypatch):
    carpeta, _todas = mundo
    hv.mirar(datetime(2026, 12, 23, 17, 20, tzinfo=UTC))
    ruta = carpeta / "s/ojos/2026-12-23.jsonl"
    filas = [{**json.loads(x), "visto": "2026-12-23T17:20:00+00:00"} for x in ruta.read_text(encoding="utf-8").splitlines()]
    ruta.write_text("\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
    completa = hv.descargar

    def con_hueco(corte):
        v, d = completa(corte)
        return v.drop(v.index[(v.symbol == "TLT") & (v.timestamp == pd.Timestamp("2026-12-23 19:30", tz="UTC"))]), d

    monkeypatch.setattr(hv, "descargar", con_hueco)
    n = hv.mirar(datetime(2026, 12, 23, 21, 17, tzinfo=UTC))["notas"]["2026-12-23"]
    assert n["faltan"] == ["TLT"] and n["activos"] == len(ACTIVOS) - 1
    monkeypatch.setattr(hv, "descargar", completa)
    n = hv.mirar(datetime(2026, 12, 23, 21, 19, tzinfo=UTC))["notas"]["2026-12-23"]
    assert not n["faltan"] and n["activos"] == len(ACTIVOS)
