import json

import numpy as np
import pandas as pd
import pytest

from herramientas.memoria_probabilistica import puntajes, reproducir
from probable.aprendizaje_tres_resultados import CLASES, aprender, iniciar, pronosticar


def test_normaliza_y_reanuda_desde_estado_guardado():
    s = iniciar()
    contexto = {"tarde": 1, "impulso": 0.01, "riesgo": 0.006}
    p = pronosticar(s, **contexto)
    assert p["prob"] == pytest.approx([1 / 3] * 3)
    for _ in range(12):
        aprender(s, pronosticar(s, **contexto), "corto")
    assert p["prob"] == pytest.approx([1 / 3] * 3)
    q = pronosticar(json.loads(json.dumps(s)), **contexto)
    assert q == pronosticar(s, **contexto)
    assert q["prob"][1] > 0.8
    assert sum(q["prob"]) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        pronosticar(s, tarde=1, impulso=0, riesgo=np.nan)


def test_solapamientos_y_eventos_con_el_mismo_vencimiento():
    t = pd.date_range("2020-06-01 13:00", periods=4, freq="1h", tz="UTC")
    p = pd.DataFrame(
        {
            "activo": "SPY",
            "bruto": [0.04, -0.03, 0.0, 0.00001],
            "riesgo": 0.01,
            "tarde": 1.0,
            "impulso": 0.01,
            "salida": [t[2], t[2], t[3], t[3] + pd.Timedelta("1h")],
        },
        index=t,
    )
    d, s = reproducir(p)
    assert d.vencidos.tolist() == [0, 0, 2, 3]
    assert d.resultado.tolist() == ["largo", "corto", "sin_margen", "sin_margen"]
    assert s["vencidos"] == 4
    assert (d[list(CLASES)].sum(axis=1) - 1).abs().max() < 1e-12
    p.loc[t[1], "bruto"] = 0.02
    otro, _ = reproducir(p)
    pd.testing.assert_frame_equal(d.loc[: t[1], list(CLASES)], otro.loc[: t[1], list(CLASES)])
    assert otro.loc[t[2], "largo"] > d.loc[t[2], "largo"]
    a = puntajes(d)
    assert (a.con_margen == 2).all() and (a.turnos == 4).all()
