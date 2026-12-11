import pandas as pd
import pytest

from herramientas.reparar_barras import reparar


def _dia(fecha="2021-03-01", quitar=()):
    t = pd.date_range(f"{fecha} 14:30", periods=26, freq="15min", tz="UTC")
    b = pd.DataFrame({"symbol": "X", "timestamp": t, "open": 1.0, "high": 1.0, "low": 1.0,
                      "close": [float(k + 1) for k in range(26)], "volume": 10.0, "trade_count": 5.0, "vwap": 1.0})
    return b.drop(index=list(quitar)).reset_index(drop=True)


def test_inserta_barra_plana_sin_operaciones():
    b, faltan = reparar(pd.concat([_dia("2021-03-01"), _dia("2021-03-02", quitar=[5])]))
    assert len(faltan) == 1 and len(b) == 52
    nueva = b.loc[b.timestamp == faltan[0]].iloc[0]
    assert nueva.close == nueva.open == 5.0 and nueva.volume == 0


def test_no_rellena_un_activo_casi_sin_operaciones():
    with pytest.raises(ValueError):
        reparar(pd.concat([_dia("2021-03-01", quitar=[3]), _dia("2021-03-02", quitar=[4])]))
