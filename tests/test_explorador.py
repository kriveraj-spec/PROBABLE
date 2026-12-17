"""explorador-v1 (LAB-57): explora con Thompson, aprende de todas las ideas, renueva mezclas y no mira adelante."""

import numpy as np
import pandas as pd

from probable import explorador as ex


def tabla(n: int = 3000, semilla: int = 0, clave: str = "r1") -> pd.DataFrame:
    """Decisiones sintéticas cada 30 min; el rendimiento sigue al signo de `clave` el 75 % de las veces."""
    rng = np.random.default_rng(semilla)
    dec = pd.Timestamp("2023-01-02 15:00", tz="UTC") + pd.to_timedelta(np.arange(n) * 30, unit="min")
    x = pd.DataFrame(rng.normal(size=(n, len(ex.BASE))), columns=ex.BASE)
    s = np.sign(x[clave]).to_numpy()
    r = np.where(rng.random(n) < 0.75, s, -s) * 0.001
    return x.assign(activo="SPY", decision=dec, fin=dec + pd.Timedelta(hours=2), r=r,
                    fecha=[str(d.date()) for d in dec.tz_convert("America/New_York")])


def test_encuentra_la_idea_buena_y_la_usa():
    x = tabla()
    e = ex.Explorador()
    d = ex.recorrer(x, e)
    assert e.ranking(1).idea.iloc[0].startswith("sigue r1")
    final = d.iloc[-500:]
    assert final.idea.str.contains("sigue r1").mean() > 0.5  # explota la buena
    assert final.idea.nunique() > 1  # pero sigue probando otras
    assert ((final.dir * x.r.iloc[-500:]) > 0).mean() > 0.65


def test_reproducible_y_sin_mirar_adelante():
    x = tabla(600)
    a = ex.recorrer(x, ex.Explorador())
    b = ex.recorrer(x, ex.Explorador())
    pd.testing.assert_frame_equal(a, b)
    # Cambiar resultados que todavía no vencieron no cambia la decisión.
    k = 400
    y = x.copy()
    y.loc[y.fin > y.decision.iloc[k], "r"] *= -1
    c = ex.recorrer(y, ex.Explorador())
    assert (c.iloc[: k + 1].dir == a.iloc[: k + 1].dir).all()


def test_renueva_mezclas_y_guarda_estado():
    e = ex.Explorador()
    malas = [k for k, i in enumerate(e.ideas) if i[0] == "mezcla"][:5]
    e.L[malas, 0] += 500
    creadas = e.creadas
    e.renovar("2023-02-01")
    assert sum(i[0] == "mezcla" for i in e.ideas) == ex.MEZCLAS and e.creadas == creadas + 5
    f = ex.Explorador.de_dict(e.a_dict())
    assert f.ideas == e.ideas and np.allclose(f.a, e.a)


def test_vivo_vota_con_idea(monkeypatch):
    from herramientas import autoaprendiz_vivo as av
    from tests.test_autoaprendiz import barras
    monkeypatch.setattr(av, "ENTRADA", "2023-01-01")
    b = pd.concat([barras(10, 0, "SPY"), barras(10, 1, "QQQ")], ignore_index=True)
    x = av.rasgos(b, [], fed=set())
    ahora = x.decision.iloc[-5] + pd.Timedelta(minutes=21)
    _, votos = av.correr_explorador(x, ex.Explorador(), [], ahora)
    assert votos and all(v["idea"] and 0 <= v["p"] <= 1 for v in votos)
    _, otra = av.correr_explorador(x, ex.Explorador(), votos, ahora)
    assert otra == []
    assert "## explorador-v1" in av.informe_explorador(pd.DataFrame(), ex.Explorador(), "prueba", ahora)


def test_v2_aprende_neto_de_costos_y_por_condicion():
    # La idea «sigue r1» acierta la dirección solo cuando SPY sube en el día; con SPY a la baja falla.
    x = tabla(4000, clave="r1")
    x["franja"] = 4
    x["spy_ap"] = np.where(np.arange(len(x)) % 2 == 0, 1.0, -1.0)
    s = np.sign(x.r1)
    x["r"] = np.where(x.spy_ap > 0, s, -s) * 0.002
    e = ex.Explorador(version="explorador-v2")
    ex.recorrer(x, e)
    sube_dia = e.ranking(3, ctx=0).idea.tolist()
    baja_dia = e.ranking(3, ctx=1).idea.tolist()
    assert any(i.startswith("sigue r1") for i in sube_dia) and any(i.startswith("contra r1") for i in baja_dia)
    # Rendimientos menores que el costo no cuentan como acierto en v2.
    y = x.assign(r=np.sign(x.r) * 1e-5)
    e2 = ex.Explorador(version="explorador-v2")
    ex.recorrer(y, e2)
    assert e2.promedio() < 0.05
    f = ex.Explorador.de_dict(e.a_dict())
    assert f.version == "explorador-v2" and np.allclose(f.W, e.W)


def test_cicatrices_hacen_desconfiar_de_lo_que_ya_fallo():
    from probable import errores
    cic = errores.cicatrices()
    assert ("rsi", -1) in cic and ("ruptura", 1) in cic and ("ruptura", -1) in cic
    e = ex.Explorador(version="explorador-v2", cicatriz=cic)
    a, b = e.creencia()
    k = e.ideas.index(("rasgo", e.nombres.index("rsi"), -1))
    j = e.ideas.index(("rasgo", e.nombres.index("rsi"), 1))
    assert a[k] / (a[k] + b[k]) < a[j] / (a[j] + b[j])
    assert ex.Explorador.de_dict(e.a_dict()).cicatriz == e.cicatriz
    # Diagnóstico: apuesta siempre sube en días de baja → sesgo alcista y falla en la condición.
    n = 300
    v = pd.DataFrame({"dir": 1, "r": np.where(np.arange(n) % 3 == 0, 0.001, -0.001), "costo": 0.0002,
                      "fecha": np.repeat(np.arange(30), 10), "contexto": "SPY baja en el día"})
    causas = {c for c, _ in errores.diagnosticar(v)["causas"]}
    assert {"sesgo_alcista", "falla_en_condicion", "no_adapta_en_el_dia"} <= causas
    assert errores.reglas_para_claude(errores.diagnosticar(v))
