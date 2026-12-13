import numpy as np
import pandas as pd
import pytest

from herramientas.detectar_errores_velas import (
    BASE,
    FORMA,
    ajustar,
    aplicar,
    controles,
    diagnosticar,
    escenarios,
    estado_final,
    rasgos,
)
from probable.g01 import DURACION, sesion_regular


def velas(fecha):
    t = pd.date_range(fecha + " 09:30", periods=26, freq="15min", tz="America/New_York")
    precio = 100 + np.sin(np.arange(26))
    return sesion_regular(
        pd.DataFrame(
            {
                "symbol": "SPY",
                "timestamp": t,
                "open": precio,
                "close": precio + 0.1,
                "low": precio - 0.5,
                "high": precio + 0.5,
                "volume": 100,
            }
        )
    )


def test_diagnostico_ex_ante_y_equivalencia_con_el_ajuste():
    b = velas("2021-12-30")
    f = escenarios(rasgos(b), b.set_index("timestamp").open, 120)
    estado = estado_final(f, "SPY", 120)
    directo = ajustar(f, BASE + FORMA)
    nuevas = velas("2022-01-03")
    t = nuevas.disponible_desde.iloc[2]
    for lado in (-1, 1):
        q = diagnosticar(estado, nuevas, t, lado)
        truncadas = nuevas[nuevas.disponible_desde <= t]
        assert q == diagnosticar(estado, truncadas, t, lado)
        x = rasgos(truncadas).loc[[t]].assign(lado=lado)
        x[FORMA] *= lado
        assert q["p_perdida"] == pytest.approx(directo.predict_proba(x[BASE + FORMA])[0, 1])
    assert "p_perdida" not in diagnosticar(estado, nuevas.iloc[:0], t, 1)
    assert "p_perdida" not in diagnosticar(estado, nuevas.drop(index=1), t, 1)
    assert "p_perdida" not in diagnosticar(estado, nuevas, nuevas.disponible_desde.iloc[-1], 1)
    with pytest.raises(ValueError, match="incompatible"):
        diagnosticar(estado, b, b.disponible_desde.iloc[2], 1)


def test_dos_velas_cambio_de_pendiente_y_precio_exacto():
    b = velas("2021-12-30")
    x = rasgos(b)
    t = x.index[0]
    a, z = b.iloc[0], b.iloc[1]
    rango = max(a.high, z.high) - min(a.low, z.low)
    assert x.at[t, "curvatura"] == pytest.approx((z.close - 2 * a.close + a.open) / rango)
    with pytest.raises(ValueError, match="apertura exacta"):
        escenarios(x, b.set_index("timestamp").open.drop(t + DURACION), 15)


def test_filtro_ausente_y_control_de_frecuencia():
    t = pd.date_range("2020-01-02", periods=3, tz="UTC", name="decision")
    d = pd.DataFrame({"lado": [1, 1, -1], "neto": [0.03, -0.02, -0.01]}, index=t)
    q = d.iloc[:2].assign(simple=[0.5, 0.3], forma=[0.2, 0.8])
    s = aplicar(d, q)
    assert s.acepta_forma.tolist() == [True, False, False]
    valores = controles(s, len(d), replicas=200)
    assert set(np.round(valores, 2)) == {100.0, -66.67}
