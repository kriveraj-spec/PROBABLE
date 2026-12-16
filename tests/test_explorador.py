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
    e.b[malas] += 500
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
