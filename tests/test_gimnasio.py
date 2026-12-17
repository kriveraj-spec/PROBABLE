import numpy as np
import pandas as pd

from probable import cerebro_integrado as cb
from probable import gimnasio as gm


def sintetico(sesiones=300, activos=("SPY", "QQQ", "TLT", "GLD"), por_sesion=4, senal=0.0, semilla=1):
    rng = np.random.default_rng(semilla)
    fechas = pd.bdate_range("2019-01-02", periods=sesiones)
    filas = []
    for f in fechas:
        for h in range(por_sesion):
            for a in activos:
                filas.append({"fecha": f, "activo": a, "decision": f + pd.Timedelta(hours=14 + h)})
    x = pd.DataFrame(filas)
    for n in cb.RASGOS:
        x[n] = rng.standard_normal(len(x))
    x["sigma"] = 0.01
    for k in cb.PLAZOS:
        x[f"R_{k}"] = cb.escala(k, x.sigma.to_numpy()) * (senal * x[cb.RASGOS[0]] + rng.standard_normal(len(x)))
    return x


def test_no_ve_el_futuro_ni_el_tramo_de_verificacion():
    x = sintetico()
    d = gm.matrices(x)
    pool = gm.sesiones_aprendizaje(d)
    assert (d.fechas[pool] < np.datetime64(gm.CORTE)).all()
    # La predicción de la primera sesión es 0: todavía no aprendió nada.
    filas, pred = gm.vivir(d, np.arange(len(d.fechas)), gm.columnas(d, "todo"), 0.99995, 2000.0)
    primera = d.sesion[filas] == 0
    assert np.allclose(pred[primera], 0)
    # Cambiar el resultado de la última sesión no cambia ninguna predicción.
    x2 = x.copy()
    ult = x2.fecha == x2.fecha.max()
    for k in cb.PLAZOS:
        x2.loc[ult, f"R_{k}"] *= -50
    _filas2, pred2 = gm.vivir(gm.matrices(x2), np.arange(len(d.fechas)), gm.columnas(d, "todo"), 0.99995, 2000.0)
    assert np.allclose(pred, pred2)


def test_aprende_una_senal_real_y_la_verificacion_gana():
    x = sintetico(sesiones=900, senal=0.6)
    d = gm.matrices(x)
    v = gm.verificar(d, ("todo", 0.99995, 200.0, 0.0), None)
    assert len(v) and v.neto.mean() > 0


def test_el_gimnasio_continua_desde_su_estado():
    x = sintetico(sesiones=700)
    d = gm.matrices(x)
    g = gm.Gimnasio(d.nombres)
    rng = np.random.default_rng(0)
    for _ in range(5):
        gm.corrida(g, d, rng)
    g2 = gm.Gimnasio.de_dict(g.a_dict())
    assert g2.corridas == 5 and g2.stats == g.stats and g2.mundos == 5
    gm.corrida(g2, d, rng)
    assert g2.corridas == 6 and len(g2.historia) == 6


def test_rasgo_constante_no_es_robusto_y_la_nota_sobre_deriva_no_premia_comprar_siempre():
    x = sintetico(sesiones=700)
    x["noticias"] = 0.0
    d = gm.matrices(x)
    s = gm.signos(d, np.arange(len(d.F)))
    assert (s[d.nombres.index("noticias")] == 0.5).all()
    g = gm.Gimnasio(d.nombres, objetivo="sobre_deriva")
    assert gm.Gimnasio.de_dict(g.a_dict()).objetivo == "sobre_deriva"
    # Comprar siempre: neto puede ser > 0 con deriva, pero sobre la deriva vale exactamente 0.
    filas = np.arange(len(d.F))
    v = gm.decidir(d, filas, np.full((len(filas), 4), 10.0), 0.0)
    assert (v.dir == 1).all() and np.allclose(v.extra, 0)
