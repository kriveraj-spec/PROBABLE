"""Autoaprendiz (LAB-54): rasgos de velas y volumen sin mirar adelante, y aprendizaje en orden de reloj."""

import numpy as np
import pandas as pd

from probable import autoaprendiz as aa
from probable import velas


def barras(dias: int = 30, semilla: int = 0, simbolo: str = "SPY", empuje: float = 0.0) -> pd.DataFrame:
    """Sesiones regulares sintéticas de 26 velas. `empuje` > 0: tras una vela verde con volumen alto, sigue subiendo."""
    rng = np.random.default_rng(semilla)
    filas, precio = [], 100.0
    for f in pd.bdate_range("2023-01-02", periods=dias):
        inicio = pd.Timestamp(f.date()).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        previo = 0.0
        for k in range(26):
            r = rng.normal(0, 0.001) + empuje * previo
            o = precio
            c = o * (1 + r)
            v = float(rng.integers(1000, 2000)) * (3 if r > 0.001 else 1)
            filas.append({"symbol": simbolo, "timestamp": (inicio + k * pd.Timedelta(minutes=15)).tz_convert("UTC"),
                          "open": o, "high": max(o, c) * 1.0005, "low": min(o, c) * 0.9995, "close": c,
                          "volume": v, "trade_count": v / 10, "vwap": (o + c) / 2})
            previo = (1 if r > 0.001 else -1 if r < -0.001 else 0) * 0.001
            precio = c
    return pd.DataFrame(filas)


def test_rasgos_sin_mirar_adelante():
    b = barras()
    x = velas.rasgos_activo(b, "SPY")
    assert set(x.franja) <= set(velas.FRANJAS)
    corte = x.iloc[len(x) // 2]
    # Cambiar velas posteriores a la decisión no cambia los rasgos de esa decisión.
    b2 = b.copy()
    tarde = pd.to_datetime(b2.timestamp, utc=True) >= corte.decision
    b2.loc[tarde, ["close", "high", "volume"]] *= 1.5
    y = velas.rasgos_activo(b2, "SPY").set_index("decision")
    for c in velas.PRECIO + velas.VELA_VOL:
        assert np.isclose(y.loc[corte.decision, c], corte[c]), c
    # El resultado es el cierre 8 velas después; las decisiones de las 14:15 en adelante no existen.
    assert x.franja.max() <= 16 and x.r.notna().all()


def test_aprende_un_patron_y_respeta_el_reloj():
    x = velas.con_mercado(pd.concat([velas.rasgos_activo(barras(120, s, n, empuje=0.8), n)
                                     for s, n in enumerate(["SPY", "QQQ"])], ignore_index=True))
    x = x.sort_values(["decision", "activo"]).reset_index(drop=True)
    m = aa.Autoaprendiz(velas.TODOS)
    p = aa.recorrer(x, m)
    assert np.isfinite(p).all() and m.n == int((x.r.notna() & (x.r != 0)).sum())
    # La primera decisión del día no puede haber aprendido de ventanas que aún no vencían.
    primera = aa.Autoaprendiz(velas.TODOS)
    assert np.isclose(aa.recorrer(x.iloc[:1], primera)[0], aa.BASE)
    # Estado serializable y reproducible.
    copia = aa.Autoaprendiz.de_dict(m.a_dict())
    assert np.isclose(copia.prob(x[velas.TODOS].to_numpy(float)[0]), m.prob(x[velas.TODOS].to_numpy(float)[0]))


def test_sin_rasgos_aprende_la_tasa_base():
    x = pd.DataFrame({"decision": pd.date_range("2023-01-02", periods=2000, freq="h", tz="UTC")})
    x["fin"] = x.decision + pd.Timedelta(minutes=30)
    x["r"] = np.where(np.arange(2000) % 10 < 8, 0.001, -0.001)  # sube 80 %
    m = aa.Autoaprendiz([])
    p = aa.recorrer(x, m)
    assert p[-1] > 0.7


def test_vivo_vota_solo_en_plazo_y_una_vez(monkeypatch):
    from herramientas import autoaprendiz_vivo as av
    monkeypatch.setattr(av, "ENTRADA", "2023-01-01")
    b = pd.concat([barras(10, 0, "SPY"), barras(10, 1, "QQQ")], ignore_index=True)
    x = av.rasgos(b, [], fed=set())
    dec = x.decision.iloc[-5]
    ahora = dec + pd.Timedelta(minutes=21)
    _, votos = av.correr(x, aa.Autoaprendiz(velas.TODOS), [], ahora)
    assert votos and all(v["dir"] in (1, -1) for v in votos)
    assert {pd.Timestamp(v["inicio"]) + pd.Timedelta(minutes=15) for v in votos} == {dec}
    _, otra = av.correr(x, aa.Autoaprendiz(velas.TODOS), votos, ahora)
    assert otra == []
    _, tarde = av.correr(x, aa.Autoaprendiz(velas.TODOS), [], dec + pd.Timedelta(minutes=31))
    assert all(pd.Timestamp(v["inicio"]) + pd.Timedelta(minutes=15) != dec for v in tarde)  # la de dec ya venció
    # La liga los califica en sus propias ventanas y el informe se escribe.
    xx, _ = av.correr(x, aa.Autoaprendiz(velas.TODOS), [], ahora)
    v = av.calificados(votos, xx)
    texto = av.informe(xx, v, aa.Autoaprendiz(velas.TODOS), aa.Autoaprendiz(velas.TODOS), "prueba", ahora)
    assert "## autoaprendiz-v1" in texto and "sube o baja" in "".join(av.CABECERA)


def test_v2_da_un_paso_por_hora_y_v1_no_cambia():
    x = velas.con_mercado(pd.concat([velas.rasgos_activo(barras(40, s, n), n) for s, n in enumerate(["SPY", "QQQ"])],
                                    ignore_index=True)).sort_values(["decision", "activo"]).reset_index(drop=True)
    v2 = aa.Autoaprendiz(velas.TODOS, "autoaprendiz-v2")
    aa.recorrer(x, v2)
    assert v2.n == int((x.r.notna() & (x.r != 0)).sum())
    assert aa.Autoaprendiz.de_dict(v2.a_dict()).version == "autoaprendiz-v2"
    # Con un solo activo, un lote de v1 equivale a pasos sueltos.
    uno = x.loc[x.activo == "SPY"].reset_index(drop=True)
    a, b = aa.Autoaprendiz(velas.TODOS), aa.Autoaprendiz(velas.TODOS)
    aa.recorrer(uno, a)
    m = uno[velas.TODOS].to_numpy(float)
    for i in np.argsort(uno.fin.to_numpy(), kind="stable"):
        if np.isfinite(uno.r[i]) and uno.r[i] != 0:
            b.aprender(m[i], uno.r[i] > 0)
    assert np.allclose(a.w, b.w)


def test_graficos_sin_mirar_adelante_y_chartista_en_vivo(monkeypatch):
    from herramientas import autoaprendiz_vivo as av
    from probable import graficos
    b = barras(15, 4)
    g = graficos.rasgos(b, "SPY").set_index("inicio")
    corte = g.index[len(g) // 2]
    b2 = b.copy()
    b2.loc[pd.to_datetime(b2.timestamp, utc=True) > corte, ["close", "high", "low", "open"]] *= 1.3
    g2 = graficos.rasgos(b2, "SPY").set_index("inicio")
    assert np.allclose(g.loc[corte, graficos.RASGOS].to_numpy(float), g2.loc[corte, graficos.RASGOS].to_numpy(float))
    monkeypatch.setattr(av, "ENTRADA", "2023-01-01")
    x = av.rasgos(pd.concat([b, barras(15, 5, "QQQ")], ignore_index=True), [], fed=set())
    assert set(graficos.RASGOS) <= set(x.columns)
    ahora = x.decision.iloc[-3] + pd.Timedelta(minutes=21)
    votos = av.correr_chartista(x, [], ahora)
    assert all(v["dir"] in (1, -1) and v["porque"] for v in votos)
    assert av.correr_chartista(x, votos, ahora) == []
    from herramientas import liga_direccion as liga
    assert "chartista-v1" in av.AUTORES and callable(liga.autoaprendiz)
