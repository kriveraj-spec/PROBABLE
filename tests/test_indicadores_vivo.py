"""Indicadores de TradingView en sombra: lectura, registro que no se reescribe y calificación."""

import json
from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import indicadores_vivo as iv
from probable import indicadores_tv as tv


def barras(activos=("SPY", "NVDA"), n: int = 640) -> pd.DataFrame:
    f = pd.bdate_range(end="2027-01-29", periods=n, tz="America/New_York").tz_convert("UTC")
    partes = []
    for k, a in enumerate(activos):
        rng = np.random.default_rng(k)
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
        o = np.r_[100, c[:-1]]
        partes.append(pd.DataFrame({"symbol": a, "timestamp": f, "open": o, "close": c, "volume": 1.0,
                                    "high": np.maximum(o, c) * 1.005, "low": np.minimum(o, c) * 0.995}))
    return pd.concat(partes, ignore_index=True)


TARDE = datetime(2027, 1, 29, 22, 20, tzinfo=UTC)


def test_antes_del_cierre_no_usa_la_vela_de_hoy():
    assert iv.por_activo(barras(), datetime(2027, 1, 29, 20, 0, tzinfo=UTC))["SPY"].index[-1] == "2027-01-28"
    assert iv.por_activo(barras(), TARDE)["SPY"].index[-1] == "2027-01-29"


def dia_a_dia() -> tuple[list[dict], dict[str, pd.DataFrame]]:
    """Vive cada cierre desde el inicio como lo haría la nube."""
    velas = iv.por_activo(barras(), TARDE)
    reg: list[dict] = []
    fechas = [f for f in velas["SPY"].index if f >= iv.INICIO]
    for f in fechas:
        reg += iv.anotar(reg, {a: iv.lectura(b.loc[:f]) for a, b in velas.items()}, f)
    return reg, velas


def test_registra_solo_avisos_del_dia_sin_repetir_y_los_califica():
    reg, velas = dia_a_dia()
    assert reg and all(r["fecha"] == r["visto"] >= iv.INICIO for r in reg)
    assert iv.anotar(reg, {a: iv.lectura(b) for a, b in velas.items()}, "x") == []
    for r in reg:  # lo anotado es lo que el indicador decía ese día
        assert tv.calcular(r["indicador"], velas[r["activo"]]).aviso[r["fecha"]] == r["lado"]
    m = iv.calificar(reg, velas)
    assert sum(v["cerradas"] + v["abiertas"] for v in m.values()) > 0


def test_un_ajuste_de_precios_posterior_no_cambia_la_nota():
    reg, velas = dia_a_dia()
    ajustadas = {a: b.assign(**{c: b[c] * 0.5 for c in ("open", "high", "low", "close")}) for a, b in velas.items()}
    assert iv.calificar(reg, ajustadas) == iv.calificar(reg, velas)


def test_la_descarga_siempre_cubre_lo_anotado_y_su_arranque(monkeypatch):
    from alpaca.data.historical import StockHistoricalDataClient
    pedidos = []

    class Vacio:
        df = barras().set_index(["symbol", "timestamp"])

    monkeypatch.setenv("ALPACA_API_KEY", "x")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "x")
    monkeypatch.setattr(StockHistoricalDataClient, "get_stock_bars", lambda self, r: pedidos.append(r.start) or Vacio)
    for ahora in (TARDE, datetime(2032, 1, 5, 22, 20, tzinfo=UTC)):
        iv.descargar(ahora)
    # 252 sesiones al año: el arranque de 500 velas cabe antes del primer cierre que cuenta, hoy y dentro de años
    assert {p.strftime("%Y-%m-%d") for p in pedidos} == {iv.DESDE.strftime("%Y-%m-%d")}
    assert np.busday_count(iv.DESDE.date(), iv.INICIO) * 252 / 261 > iv.rg.CALENTAMIENTO + 100


def test_un_activo_atrasado_no_da_lectura_pero_conserva_sus_notas(tmp_path, monkeypatch):
    reg, _velas = dia_a_dia()
    b = barras()
    atrasado = b.loc[~((b.symbol == "NVDA") & (b.timestamp == b.timestamp.max()))]

    class Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return TARDE
    for k in ("REGISTRO", "RESUMEN", "INFORME"):
        monkeypatch.setattr(iv, k, tmp_path / getattr(iv, k).name)
    monkeypatch.setattr(iv, "datetime", Reloj)
    monkeypatch.setattr(iv, "descargar", lambda ahora: atrasado)
    iv.REGISTRO.write_text("".join(json.dumps(r) + "\n" for r in reg if r["activo"] == "NVDA"), encoding="utf-8")
    assert iv.main(["anotar"]) == 0
    d = json.loads(iv.RESUMEN.read_text(encoding="utf-8"))
    assert set(d["lectura"]) == {"SPY"}
    assert sum(v["cerradas"] + v["abiertas"] for v in d["en_vivo"].values()) > 0


def test_anotar_y_leer_de_punta_a_punta(tmp_path, monkeypatch, capsys):
    class Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return TARDE
    for k in ("REGISTRO", "RESUMEN", "INFORME"):
        monkeypatch.setattr(iv, k, tmp_path / getattr(iv, k).name)
    monkeypatch.setattr(iv, "datetime", Reloj)
    monkeypatch.setattr(iv, "descargar", lambda ahora: barras())
    assert iv.main(["leer", "SPY"]) == 1
    assert iv.main(["anotar"]) == 0
    antes = iv.REGISTRO.read_text(encoding="utf-8")
    assert iv.main(["anotar"]) == 0  # repetir el mismo día no duplica
    assert iv.REGISTRO.read_text(encoding="utf-8") == antes
    d = json.loads(iv.RESUMEN.read_text(encoding="utf-8"))
    assert set(d["lectura"]) == {"SPY", "NVDA"} and d["historia"]["pasa"] is False
    assert "no manda órdenes" in d["uso"] and "No manda órdenes" in iv.INFORME.read_text(encoding="utf-8")
    capsys.readouterr()
    assert iv.main(["leer", "spy"]) == 0
    s = capsys.readouterr().out
    assert "supertrend" in s and "No es motivo para entrar" in s
    iv.main(["leer", "ZZZ"])
    assert "No sigo ZZZ" in capsys.readouterr().out


@pytest.mark.parametrize("args", [[], ["comprar", "SPY"]])
def test_no_hay_otros_comandos(args):
    assert iv.main(args) == 2
