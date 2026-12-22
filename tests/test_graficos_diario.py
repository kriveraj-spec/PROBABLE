from datetime import UTC, datetime

import numpy as np
import pandas as pd

from herramientas import graficos_diario as gd


def _velas(n=260, fin="2026-12-30", semilla=1):
    rng = np.random.default_rng(semilla)
    idx = [d.date() for d in pd.bdate_range(end=fin, periods=n)]
    c = 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, n)))
    return pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6}, index=idx)


def test_anota_una_vez_y_califica_despues(tmp_path, monkeypatch):
    monkeypatch.setattr(gd, "REGISTRO", tmp_path / "r.jsonl")
    monkeypatch.setattr(gd, "HISTORIA", tmp_path / "no.json")
    v = _velas()
    hasta_ayer = {"SPY": v.iloc[:-5]}
    reg = gd.anotar([], hasta_ayer, "x")
    assert len(reg) == 1 and reg[0]["fecha"] == str(v.index[-6])
    assert gd.anotar(reg, hasta_ayer, "x") == []  # no repite
    assert set(reg[0]["senales"]) == set(gd.ed.ESTRATEGIAS)
    assert gd.calificar(reg, {"SPY": v}) == 2
    esperado = v.close.iloc[-5] / v.close.iloc[-6] - 1
    assert abs(reg[0]["r1"] - esperado) < 1e-6
    md = gd.informe(reg, datetime(2026, 12, 31, 22, tzinfo=UTC))
    assert "Marcador en vivo a 1 sesión" in md and "SPY" in md


def test_jurado_pesa_solo_lo_calificado_antes():
    reg = [{"fecha": f"2026-12-{d:02d}", "activo": f"A{i}", "senales": {"macd": 1, "rsi_reversion": -1}, "r1": 0.01}
           for d in range(1, 20) for i in range(3)]
    w = gd.pesos(reg, "2026-12-30")
    assert w.get("macd", 0) > 0.4 and "rsi_reversion" not in w
    assert gd.pesos(reg, "2026-12-01") == {}


def test_hoy_no_entra_antes_del_cierre():
    b = pd.DataFrame({"symbol": ["SPY", "SPY"], "timestamp": pd.to_datetime(["2026-12-21 05:00", "2026-12-22 05:00"], utc=True),
                      "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0})
    x = gd.por_activo(b, datetime(2026, 12, 22, 18, tzinfo=UTC))  # 13:00 NY
    assert [str(d) for d in x["SPY"].index] == ["2026-12-21"]
