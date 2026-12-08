"""LAB-11: sin mirar el futuro en muestras, embargo, y alineación de la operación."""

import numpy as np
import pandas as pd

from probable import lab11


def _datos(n=200, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2000-01-03", periods=n)
    r = pd.DataFrame({"A": rng.normal(0, 0.01, n), "B": rng.normal(0, 0.02, n)}, index=idx)
    return r, {"A": "industria", "B": "divisa"}


def test_muestras_no_miran_el_futuro():
    r, cl = _datos()
    m = lab11.muestras(r, cl)
    i = np.where((m.activo == "A") & (m.fecha == r.index[100]))[0][0]
    x = r["A"].to_numpy()
    w = x[100 - lab11.VENTANA + 1:101]
    assert np.allclose(m.secuencia[i], w / w.std(), atol=1e-5)
    assert m.etiqueta[1][i] == float(x[101] > 0)
    assert np.isclose(m.futuro[5][i], np.prod(1 + x[101:106]) - 1)
    assert m.fin_etiqueta[5][i] == np.datetime64(r.index[105])
    # cambiar el futuro no cambia la entrada
    r2 = r.copy()
    r2.iloc[101:, 0] = 0.5
    m2 = lab11.muestras(r2, cl)
    j = np.where((m2.activo == "A") & (m2.fecha == r.index[100]))[0][0]
    assert np.allclose(m.secuencia[i], m2.secuencia[j]) and np.allclose(m.rasgos[i], m2.rasgos[j])


def test_embargo():
    r, cl = _datos()
    m = lab11.muestras(r, cl)
    ini = r.index[150]
    tr = lab11.indices_entrenamiento(m, 5, ini)
    assert (m.fin_etiqueta[5][tr] < np.datetime64(ini - pd.tseries.offsets.BDay(lab11.EMBARGO_DIAS))).all()


def test_rendimiento_usa_el_dia_siguiente():
    idx = pd.bdate_range("2001-01-01", periods=12)
    r = pd.DataFrame({"A": np.arange(12) / 100.0}, index=idx)
    w = pd.DataFrame({"A": [1.0]}, index=[idx[2]])
    out = lab11.rendimiento(w, r, {"A": 0.0}, h=5)
    # decidido al cierre de idx[2]: gana los días idx[3]..idx[7]
    assert np.allclose(out.loc[idx[3]:idx[7], "bruto"], r.loc[idx[3]:idx[7], "A"])
    assert (out.loc[idx[8]:, "bruto"] == 0).all()


def test_red_aprende_un_patron_trivial():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1, (4000, lab11.VENTANA)).astype(np.float32)
    y = (x[:, -1] > 0).astype(float)
    red, disp = lab11.entrenar_red("CNN", x, y, epocas=5, lote=256, dispositivo="cpu")
    p = lab11.predecir_red(red, disp, x)
    assert ((p > 0.5) == (y == 1)).mean() > 0.8
