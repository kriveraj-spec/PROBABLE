import numpy as np
import pandas as pd

from probable import cerebro, contexto, decisor
from tests.test_contexto import _datos


def _registro():
    h = cerebro.Hipotesis("X-1", "prueba", "familia", "precio", "mensual", etiqueta="X-1")
    h.fases["diseno"] = cerebro.Evidencia(p=0.5, exceso=0.0, variantes=1, potencia=0.5, umbral=cerebro.ALFA, t=[0.1])
    return cerebro.Registro([h])


def test_sin_validadas_no_opera_y_explica(tmp_path):
    d, m = _datos(400)
    ds = decisor.decidir(_registro(), contexto.indicadores(d, m))
    assert ds[0].decision == "no operar"
    assert ds[2].decision == "descartar" and ds[2].que_la_cambiaria
    assert all(x.razones for x in ds)
    # Guía de Codex: predicción, decisión simulada y resultado económico siempre separados.
    assert all(x.prediccion and x.decision_simulada and x.resultado_economico and x.proxima_revision for x in ds)
    assert ds[0].motivo_abstencion == "sin ventaja demostrada"
    assert "No predice dirección" in ds[1].prediccion
    texto = decisor.explicar(ds)
    assert "Qué la cambiaría" in texto
    ruta = tmp_path / "d.jsonl"
    assert decisor.guardar(ds, ruta) == len(ds)
    assert decisor.guardar(ds, ruta) == 0  # sin cambios no se duplica


def test_riesgo_no_usa_el_futuro():
    d, m = _datos(400)
    ind = contexto.indicadores(d, m)
    reg = contexto.regimenes(ind)
    t = ind.index[300]
    a = decisor.riesgo_de_mercado(ind, reg, t)
    ind2 = ind.copy()
    ind2.loc[ind2.index > t, ["sig_1m", "vol", "exceso"]] = np.nan
    ind2.loc[t, "sig_1m"] = 9.9  # el resultado del propio mes t aún no se conoce
    b = decisor.riesgo_de_mercado(ind2, reg, t)
    assert a.incertidumbre == b.incertidumbre
    assert isinstance(pd.Period(a.datos_hasta), pd.Period)
