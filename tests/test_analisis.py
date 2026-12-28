import json

import numpy as np
import pandas as pd

from herramientas import laban1, laban2
from probable import analisis as an
from probable import plan as pn


def precios(n: int = 700, semilla: int = 0, deriva: float = 0.0) -> pd.DataFrame:
    g = np.random.default_rng(semilla)
    c = 100 * np.exp(np.cumsum(g.normal(deriva, 0.01, n)))
    o = np.r_[100, c[:-1]] * np.exp(g.normal(0, 0.002, n))
    h, lo = np.maximum(o, c) * np.exp(np.abs(g.normal(0, 0.004, n))), np.minimum(o, c) * np.exp(-np.abs(g.normal(0, 0.004, n)))
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c}, index=pd.bdate_range("2018-01-01", periods=n))


def corto(d: pd.DataFrame, semilla: int = 1) -> pd.DataFrame:
    r = np.log(d.close).diff().fillna(0)
    return pd.DataFrame({"sesion": r, "dos_horas": r * np.random.default_rng(semilla).uniform(-0.5, 1, len(d))})


MEMORIA = {"sube": 0.55, "casos": {}}


def test_concluir_sigue_el_orden_de_rivera():
    assert an.concluir(1, 1, 1) == (1, "sube") and an.concluir(-1, 0, 0) == (-1, "baja")
    assert an.concluir(1, 0, -1) == (1, "esperar")  # lo corto va en contra
    assert an.concluir(1, -1, 1) == (0, "esperar") and an.concluir(0, 0, 1) == (0, "esperar")
    assert an.clave(-1, -1, 0, 1) == "baja+0-"


def test_leer_dice_lo_mismo_que_la_historia_y_no_publica_precios():
    d = precios()
    k = corto(d)
    t = 600
    h = an.historia(d, k, caminos=50).set_index("fecha").loc[d.index[t]]
    r = an.leer(d.iloc[:t + 1], *k.iloc[t], MEMORIA)
    assert [r[p]["lado"] for p in ("tendencia", "parecido", "corto")] == [h.tendencia, h.parecido, h.corto]
    assert r["conclusion"]["accion"] == h.accion and r["conclusion"]["inclina"] == h.lado
    assert len(r["parecido"]["tramos"]) == 5 and all(x["hasta"] < r["sesion"] for x in r["parecido"]["tramos"])
    assert [len(x["camino_pct"]) for x in r["recorridos"]] == [an.PLAZO] * 2
    # Escala por diez todos los precios: el archivo tiene que quedar igual, porque no lleva ninguno.
    assert json.dumps(an.leer(10 * d.iloc[:t + 1], *k.iloc[t], MEMORIA)) == json.dumps(r)


def test_los_tramos_no_cruzan_el_hueco_entre_historias():
    d, antes = precios(400, 2), precios(900, 3)
    antes.index = pd.bdate_range("2012-01-02", periods=len(antes))
    r = an.leer(d, 0.01, 0.01, MEMORIA, antes)
    for x in r["parecido"]["tramos"]:
        assert (x["hasta"] <= str(antes.index[-1 - an.PLAZO].date())) or x["desde"] >= str(d.index[0].date())


def test_historia_no_mira_el_futuro():
    d = precios(500, 4)
    k = corto(d)
    a = an.historia(d, k, caminos=20)
    otro = d.copy()
    otro.iloc[451:] *= 3
    b = an.historia(otro, k, caminos=20)
    ver = ["tendencia", "parecido", "corto", "lado", "accion", "p_toca"]
    corte = d.index[450]
    pd.testing.assert_frame_equal(a.loc[a.fecha <= corte, ver], b.loc[b.fecha <= corte, ver])


def test_toco_y_calificar():
    pl = {"lado": 1, "objetivo1": 105.0, "stop": 95.0}
    fila = lambda h, lo, c=100.0: [100.0, h, lo, c]
    assert an.toco(pl, np.array([fila(104, 96), fila(106, 99)])) == 1
    assert an.toco(pl, np.array([fila(106, 94)])) == -1 and an.toco(pl, np.array([fila(101, 99)])) == 0
    r = {"tendencia": {"lado": 1}, "parecido": {"lado": -1}, "corto": {"lado": 0}, "conclusion": {"lado": 0},
         "objetivo": {"lado": 1, "toca_pct": 5.0, "desmiente_pct": -5.0}}
    n = an.calificar(r, np.array([fila(104, 96), fila(103, 94, 98)]), 100.0)
    assert n["pasos"] == {"tendencia": False, "parecido": True, "objetivo": False, "corto": None, "conclusion": None}
    assert n["fallo"] == "tendencia" and n["fin_pct"] == -2.0


def test_credibilidad_se_acerca_a_la_base_con_pocos_casos():
    m = {"sube": 0.55, "casos": {"sube+00": [80, 100, 10], "baja+00": [8000, 10000, 2500]}}
    assert an.credibilidad(m, 1, "sube+00")["p"] < 0.57
    x = an.credibilidad(m, -1, "baja+00")
    assert x["base"] == 0.45 and 0.7 < x["p"] < 0.8
    assert an.credibilidad(m, 1, "sube-++") == {"p": 0.55, "n": 0, "sesiones": 0, "acierto": 0.55, "base": 0.55}
    assert an.credibilidad(m, 0, "") is None


def test_la_credibilidad_del_examen_solo_usa_casos_vencidos():
    t = pd.concat([an.historia(precios(450, s), corto(precios(450, s)), caminos=10).assign(activo=str(s)) for s in (5, 6)])
    a = laban1.con_credibilidad(t)
    f = a.fecha.iloc[len(a) // 2]
    otro = t.copy()
    otro.loc[otro.vence > f, "real"] *= -1
    b = laban1.con_credibilidad(otro)
    m = a.fecha <= f
    pd.testing.assert_series_equal(a.cree[m], b.cree[m])
    ultimo = a.loc[a.lado != 0].iloc[-1]
    antes = t.loc[t.vence <= ultimo.fecha]
    assert abs(an.credibilidad(an.recordar(antes), int(ultimo.lado), ultimo.k)["p"] - ultimo.cree) < 2e-3
    assert pn.PLAZO == an.PLAZO


def test_analizar_anota_antes_y_califica_despues(tmp_path, monkeypatch):
    from datetime import UTC, datetime

    from herramientas import lecturas as az
    from herramientas.observador import sesiones
    ses = sesiones(datetime(2015, 12, 1).date(), datetime(2026, 12, 31).date())
    g = np.random.default_rng(9)
    v = pd.DataFrame({"c": 100 * np.exp(np.cumsum(g.normal(0, 0.002, 26 * len(ses)))).reshape(-1, 26)[:, -1]}, index=ses.index)

    def bajar(marco, desde, hasta):
        s = ses.loc[(ses.market_open >= desde) & (ses.market_open <= hasta)]
        filas = []
        for dia, x in s.iterrows():
            c = v.c[dia]
            if marco == "1Day":
                filas.append((pd.Timestamp(dia).tz_localize("America/New_York"), c * 0.999, c * 1.012, c * 0.988, c))
            else:
                filas += [(t, c, c * 1.001, c * 0.999, c * (1 + 1e-4 * j)) for j, t in enumerate(pd.date_range(x.market_open, x.market_close, freq="15min", inclusive="left"))]
        b = pd.DataFrame(filas, columns=["timestamp", "open", "high", "low", "close"])
        return b.assign(symbol="SPY", volume=1.0, vwap=b.close, timestamp=pd.to_datetime(b.timestamp, utc=True))
    for n, r in {"ARCHIVO": "analisis.json", "LECTURAS": "lecturas", "NOTAS": "lecturas_notas", "CALIBRACION": "cal.json"}.items():
        monkeypatch.setattr(az, n, tmp_path / r)
    az.CALIBRACION.write_text(json.dumps({"version": "x", "memoria": MEMORIA, "marcador": {}}))
    tarde = az.correr(datetime(2026, 12, 1, 16, 0, tzinfo=UTC), bajar)  # a mitad de sesión: se ve, pero no cuenta
    assert tarde["sesion"] == "2026-11-30" and not tarde["a_tiempo"] and not az.LECTURAS.exists()
    a = az.correr(datetime(2026, 12, 1, 21, 30, tzinfo=UTC), bajar)
    assert a["sesion"] == "2026-12-01" and a["a_tiempo"] and len(a["activos"]["SPY"]["horas"]) == an.PLAZO
    assert az.correr(datetime(2026, 12, 1, 22, 30, tzinfo=UTC), bajar) is None
    b = az.correr(datetime(2026, 12, 15, 21, 30, tzinfo=UTC), bajar)  # décima sesión después
    assert [(n["sesion"], n["vencio"]) for n in b["notas"]] == [("2026-12-01", "2026-12-15")]
    real = 100 * (v.c.loc["2026-12-15"] / v.c.loc["2026-12-01"] - 1)
    assert abs(b["notas"][0]["fin_pct"] - real) < 0.06
    k = json.loads((az.LECTURAS / "2026-12-01.jsonl").read_text())["clave"]
    assert not k or az.con_lo_vivo(MEMORIA, [json.loads((az.NOTAS / "2026-12-15.jsonl").read_text())])["casos"][k][1:] == [1, 1]


def test_forma_y_barridas():
    assert "ensanchando" in an.forma(1.0, -2.0) and "cerrando" in an.forma(-1.0, 0.5) and an.forma(np.nan, 1) == ""
    c = np.array([10, 11, 12, 13, 12, 11, 10, 11, 12, 12.5, 14, 13], float)
    h, lo = c + 0.2, c - 0.2
    h[9] = 13.5  # pasa el alto de 13,2 y cierra en 12,5
    p = {"h": h, "l": lo, "c": c, "giros": pn.giros(h, lo)}
    assert an.barridas(p).tolist() == [0] * 9 + [-1, 0, 0]
    assert an.barridas({"h": -lo, "l": -h, "c": -c, "giros": pn.giros(-lo, -h)}).tolist() == [0] * 9 + [1, 0, 0]


def test_laban2_nota_un_ensanche_que_cae_y_no_mira_el_futuro():
    dias = pd.bdate_range("1965-01-01", periods=3000)  # a caballo entre las dos mitades del examen
    t = pd.concat([laban2.leer(precios(3000, s).close.set_axis(dias)) for s in range(4)])
    c = precios(3000, 0).close
    antes, todo = laban2.leer(c.iloc[:2000]), laban2.leer(c)
    assert antes.forma.tolist() == todo.forma.iloc[:len(antes)].tolist()
    ancho = t.forma == an.FORMAS[1, -1]
    peor = t.assign(real=t.real - 0.03 * ancho)
    assert laban2.juzgar(peor)["pasa"]["H1"] and laban2.brechas(peor)["H1"] > laban2.brechas(t)["H1"] + 290
    assert any("| H2 " in x for x in laban2.escribir(t))


def test_las_chances_al_cierre_cuentan_tambien_los_huecos():
    g = np.random.default_rng(5)
    d = precios(400, 5)
    d["open"] = d.close.shift(1).fillna(100) * np.exp(g.normal(0, 0.02, len(d)))  # abre con huecos grandes
    d["high"], d["low"] = d[["open", "high", "close"]].max(axis=1), d[["open", "low", "close"]].min(axis=1)
    p, c = pn.preparar(d), float(d.close.iloc[-1])
    pl = {"lado": 1, "entrada": c, "stop": c * 0.9, "objetivo1": c * 1.01}  # el objetivo queda dentro del hueco típico
    plan, cierre = pn.chances(p, len(d) - 1, pl), pn.chances(p, len(d) - 1, pl, al_cierre=True)
    assert cierre["objetivo"] > plan["objetivo"] and abs(sum(cierre.values()) - 1) < 1e-9


def test_un_movimiento_minimo_tambien_cuenta_como_acierto():
    r = {p: {"lado": 1} for p in an.PASOS} | {"objetivo": None}
    n = an.calificar(r, np.array([[100, 100.1, 99.9, 100.04]] * an.PLAZO), 100.0)
    assert n["fin_pct"] == 0 and n["signo"] == 1 and n["pasos"]["conclusion"]
