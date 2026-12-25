from datetime import UTC, date, datetime

import numpy as np
import pandas as pd

from probable import experimentador as ex


def _mercado(efecto: float = 0.01, semilla: int = 0) -> ex.Mercado:
    """Mercado sintético 2015–2024: ruido, salvo que AAA sube `efecto` el último día hábil de cada mes."""
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2015-01-02", "2024-12-31")]
    ses = [d for d in ses if d not in (date(2019, 7, 4), date(2020, 12, 25))]  # dos feriados
    r = pd.DataFrame(rng.normal(0.0003, 0.01, (len(ses), 4)), index=ses, columns=["SPY", "TLT", "AAA", "BBB"])
    fin = pd.Series(ses, index=ses).groupby([d.year * 100 + d.month for d in ses]).max()
    r.loc[list(fin), "AAA"] += efecto
    c = (1 + r).cumprod() * 100
    return ex.Mercado(c, {a: 2e-4 for a in c.columns})


def test_calendarios_basicos():
    m = _mercado()
    ev = m.eventos
    assert date(2016, 1, 29) in ev["fin_mes"] and date(2016, 2, 1) in ev["inicio_mes"]
    assert all(d.month in (3, 6, 9, 12) for d in ev["fin_trimestre"])
    assert date(2016, 1, 15) in ev["opex"]  # tercer viernes
    assert date(2019, 7, 3) in ev["vispera_feriado"] and date(2019, 7, 5) in ev["post_feriado"]
    assert len(ev["fomc"]) >= 60  # 8 reuniones por año 2016–2024
    assert len(ev["ipc"]) >= 100 and len(ev["empleo"]) >= 100  # mensuales 2016–2024


def test_ganancias_no_mira_despues_de_la_salida():
    m = _mercado()
    e = ex.Espec("fin_mes", "AAA", 0, 1, "largo")
    g = ex.ganancias(m, e)
    d = g.index[10]
    i = m.ses.index(d)
    p = m.cierres["AAA"]
    assert abs(g.iloc[10] - (p.iloc[i] / p.iloc[i - 1] - 1 - 2e-4)) < 1e-12


def test_encuentra_un_efecto_plantado_y_lo_verifica():
    m = _mercado()
    est = ex.estado_vacio()
    reg = [{"id": ex.Espec("fin_mes", "AAA", 0, 1, "largo").id, "preregistrado": "x", "version": 1,
            "espec": {"evento": "fin_mes", "activo": "AAA", "desfase": 0, "dias": 1, "modo": "largo"},
            "descripcion": "plantado"}]
    out, est = ex.probar(m, est, reg, semilla=1)
    assert out[0]["veredicto"].startswith("PASA")
    assert out[0]["diseno"]["acierto"] > out[0]["diseno"]["acierto_base"] + 0.1
    assert est["lord"]["rechazos"] == [1]


def test_ruido_no_pasa_y_no_se_repite():
    m = _mercado(efecto=0.0)
    est = ex.estado_vacio()
    regs = ex.preregistrar(list(m.cierres.columns), est, 40, datetime(2026, 12, 22, tzinfo=UTC), 7)
    assert len(regs) == 40 and len({r["id"] for r in regs}) == 40
    out, est = ex.probar(m, est, regs, 7)
    pasan = [r for r in out if r["veredicto"].startswith("PASA")]
    assert len(pasan) <= 1  # LORD++ mantiene acotados los falsos hallazgos
    again, est = ex.probar(m, est, regs, 7)
    assert again == []  # nunca prueba dos veces lo mismo
    nuevos = ex.preregistrar(list(m.cierres.columns), est, 40, datetime(2026, 12, 23, tzinfo=UTC), 8)
    assert not ({r["id"] for r in nuevos} & set(est["probados"]))


def test_lord_niveles():
    assert 0.3 < sum(ex.gamma(j) for j in range(1, 200000)) < 1  # converge a ≤ 1 muy lento
    a1 = ex.nivel_lord(1, [])
    assert 0 < a1 < ex.ALFA
    assert ex.nivel_lord(3, [1]) > ex.nivel_lord(3, [])  # un hallazgo devuelve riqueza


def test_curiosidad_aprende_de_las_familias():
    est = ex.estado_vacio()
    est["familias"] = {"evento:fomc": {"pasa": 30, "falla": 0}, "evento:opex": {"pasa": 0, "falla": 30}}
    cands = [ex.Espec(ev, "SPY", o, 1, "largo") for ev in ("fomc", "opex") for o in ex.DESFASES]
    elegidos = ex.elegir(cands, est, 6, np.random.default_rng(0))
    assert sum(e.evento == "fomc" for e, _, _ in elegidos) >= 1
    assert elegidos[0][0].evento == "fomc"


def test_informe_y_resumen():
    m = _mercado()
    est = ex.estado_vacio()
    out, est = ex.noche(m, est, 10, datetime(2026, 12, 22, tzinfo=UTC), 3)
    txt = ex.informe(out, est, out, datetime(2026, 12, 22, tzinfo=UTC))
    assert "Objetivo: subir el acierto" in txt
    assert ex.resumen(out)["probados"] == len(out)


def test_id_sin_filtro_no_cambia_y_descripcion_clara():
    e = ex.Espec("fin_mes", "HYG", -1, 5, "vs_TLT")
    assert e.id == ex.Espec("fin_mes", "HYG", -1, 5, "vs_TLT", "ninguno").id
    assert e.id != ex.Espec("fin_mes", "HYG", -1, 5, "vs_TLT", "vol_alta").id
    assert e.describir().startswith("Comprar HYG contra TLT")
    assert "solo si su volatilidad" in ex.Espec("fomc", "SPY", 0, 1, "largo", "vol_alta").describir()


def test_filtro_no_mira_el_futuro():
    m = _mercado()
    c1 = m.condicion("AAA", "tend_arriba").copy()
    m2 = _mercado()
    m2.cierres.iloc[-100:, :] *= 5  # cambiar el final no puede cambiar el pasado
    m2._cond.clear()
    c2 = m2.condicion("AAA", "tend_arriba")
    assert (c1[:-100] == c2[:-100]).all()
    e = ex.Espec("fin_mes", "AAA", 0, 1, "largo", "tend_arriba")
    assert 0 < len(ex.ganancias(m, e)) < len(ex.ganancias(m, ex.Espec("fin_mes", "AAA", 0, 1, "largo")))


def test_sigue_pistas_antes_que_terreno_nuevo():
    est = ex.estado_vacio()
    base = ex.Espec("fomc", "SPY", -1, 1, "largo")
    est["pistas"] = [{"id": base.id, "espec": {"evento": "fomc", "activo": "SPY", "desfase": -1, "dias": 1,
                                                "modo": "largo", "filtro": "ninguno"}, "p": 0.01}]
    cands = ex.gramatica(["SPY", "TLT"])
    elegidos = ex.elegir(cands, est, 20, np.random.default_rng(0))
    seg = [e for e, _, por in elegidos if por.startswith("sigo la pista")]
    assert len(seg) == int(ex.SEGUIMIENTO * 20) and all(e in ex.vecinos_de(base) for e in seg)
    assert len(elegidos) == 20 and len({e.id for e, _, _ in elegidos}) == 20


def test_metaanalisis_ve_un_efecto_amplio_y_no_repite():
    rng = np.random.default_rng(1)
    ses = [d.date() for d in pd.bdate_range("2015-01-02", "2024-12-31")]
    cols = [f"A{i}" for i in range(12)] + ["SPY", "TLT"]
    comun = rng.normal(0, 0.008, (len(ses), 1))
    r = pd.DataFrame(comun + rng.normal(0.0003, 0.006, (len(ses), len(cols))), index=ses, columns=cols)
    ini = pd.Series(ses, index=ses).groupby([d.year * 100 + d.month for d in ses]).min()
    r.loc[list(ini)] += 0.004  # todos suben un poco el primer día hábil del mes
    m = ex.Mercado((1 + r).cumprod() * 100, {a: 2e-4 for a in cols})
    est = ex.estado_vacio()
    out = ex.metaanalisis(m, est, datetime(2026, 12, 22, tzinfo=UTC), 3)
    hit = next(x for x in out if x["espec"] == {"evento": "inicio_mes", "desfase": 0, "dias": 1})
    assert hit["diseno"]["sentido"] == "sube" and hit["diseno"]["p"] < 0.01
    assert hit["veredicto"].startswith(("PASA", "prometedora"))
    assert "inicio_mes" in est["eventos_amplios"]
    assert ex.metaanalisis(m, est, datetime(2026, 12, 23, tzinfo=UTC), 4) == []
    txt = ex.informe(out, est, out, datetime(2026, 12, 22, tzinfo=UTC))
    assert "Metaanálisis por evento" in txt


def test_diseno_no_lee_precios_de_la_verificacion():
    m1 = _mercado()
    m2 = _mercado()
    m2.cierres.loc[m2.cierres.index >= date(2022, 1, 1)] *= 3  # cambiar 2022+ no puede mover el diseño
    rng1, rng2 = np.random.default_rng(0), np.random.default_rng(0)
    e = ex.Espec("fin_mes", "AAA", -1, 5, "largo")
    d1, d2 = ex.medir(m1, e, ex.DISENO, rng1), ex.medir(m2, e, ex.DISENO, rng2)
    assert d1["n"] == d2["n"] and d1["media_pb"] == d2["media_pb"] and d1["p"] == d2["p"]
    a1 = ex.amplitud(m1, np.arange(100, 1500, 21), 5, ex.DISENO, np.random.default_rng(0))
    a2 = ex.amplitud(m2, np.arange(100, 1500, 21), 5, ex.DISENO, np.random.default_rng(0))
    assert a1 == a2


def test_amplitud_ignora_activos_sin_datos():
    m = _mercado()
    m.cierres["VACIO"] = np.nan
    a = ex.amplitud(m, np.arange(100, 1500, 21), 1, ex.DISENO, np.random.default_rng(0))
    assert a["activos"] == 4


def test_robustez_anio_por_anio_sin_2025():
    ses = [d.date() for d in pd.bdate_range("2015-01-02", "2025-06-30")]
    rng = np.random.default_rng(2)
    r = pd.DataFrame(rng.normal(0.0002, 0.01, (len(ses), 2)), index=ses, columns=["SPY", "TLT"])
    m = ex.Mercado((1 + r).cumprod() * 100, {"SPY": 1e-4, "TLT": 1e-4})
    e = ex.Espec("inicio_mes", "SPY", 0, 1, "largo")
    libro = [{"id": e.id, "espec": {"evento": "inicio_mes", "activo": "SPY", "desfase": 0, "dias": 1, "modo": "largo"},
              "descripcion": e.describir(), "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)",
              "diseno": {"n": 72, "p": 0.005, "media_pb": 10.0, "acierto": 0.6, "acierto_base": 0.5},
              "verificacion": {"n": 36, "p": 0.03, "media_pb": 9.0, "acierto": 0.6, "acierto_base": 0.5,
                               "nivel_lord": 0.001, "prueba": 1}}]
    est = ex.estado_vacio()
    rob = ex.robustez(m, est, libro)
    anios = rob[e.id]["anios"]
    assert sorted(anios) == [str(y) for y in range(2016, 2025)] and all(v["n"] == 12 for v in anios.values())
    assert "Año por año" in ex.informe(libro, est, [], datetime(2026, 12, 23, tzinfo=UTC))


def test_aprende_de_lo_que_se_cae_al_verificar_y_agrupa_temas():
    est = ex.estado_vacio()
    libro = []
    for a in ("SPY", "DIA", "IWM"):
        e = ex.Espec("empleo", a, 0, 1, "vs_TLT", "tend_arriba")
        libro.append({"id": e.id, "espec": {**e.__dict__}, "descripcion": e.describir(), "verificacion": {"p": 0.01},
                      "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"})
    e = ex.Espec("opex", "QQQ", 1, 2, "corto")
    libro.append({"id": e.id, "espec": {**e.__dict__}, "descripcion": e.describir(), "verificacion": {"p": 0.6},
                  "veredicto": "pasó el diseño, no la verificación"})
    ex.reconstruir_aprendizaje(est, libro)
    assert est["temas"]["empleo|0|1|vs_TLT|tend_arriba"] == ["SPY", "DIA", "IWM"]
    assert est["verif"]["evento:empleo"] == {"ok": 3, "no": 0} and est["verif"]["evento:opex"] == {"ok": 0, "no": 1}
    # con el tema completo, la mente deja de replicarlo: el mismo tema en QQQ no entra entre lo elegido
    cands = [ex.Espec("empleo", "QQQ", 0, 1, "vs_TLT", "tend_arriba"), ex.Espec("empleo", "QQQ", 0, 2, "vs_TLT", "tend_arriba")]
    elegidos = ex.elegir(cands, est, 1, np.random.default_rng(0))
    assert [c for c, _, _ in elegidos] == [cands[1]]
    assert "## Temas" in ex.informe([], est, [], datetime(2026, 12, 23, tzinfo=UTC))


def test_el_filtro_y_el_sentido_se_deciden_con_el_cierre_anterior_a_la_entrada():
    """En vivo se decide antes del cierre al que se entra: ese cierre no puede cambiar ni el filtro ni el sentido."""
    m = _mercado()
    ancla = ex.ganancias(m, ex.Espec("fin_mes", "AAA", 0, 1, "largo")).index[30]
    ent = m.ses.index(ancla) - 1
    for modo, filtro in (("largo", "tend_arriba"), ("largo", "tend_abajo"), ("sigue5", "ninguno"), ("revierte5", "ninguno")):
        e = ex.Espec("fin_mes", "AAA", 0, 1, modo, filtro)
        antes = ex.ganancias(m, e, anclas=[ancla])
        for k in (0.5, 2.0):
            m2 = _mercado()
            m2.cierres.iloc[ent, m2.cierres.columns.get_loc("AAA")] *= k
            m2._cond.clear()
            g = ex.ganancias(m2, e, anclas=[ancla])
            assert len(g) == len(antes)
            if modo != "largo":
                r = m2.cierres["AAA"].iloc[ent + 1] / m2.cierres["AAA"].iloc[ent] - 1
                r0 = m.cierres["AAA"].iloc[ent + 1] / m.cierres["AAA"].iloc[ent] - 1
                assert np.sign(antes.iloc[0] + 2e-4) * np.sign(r0) == np.sign(g.iloc[0] + 2e-4) * np.sign(r)


def test_corrige_lo_que_paso_con_la_regla_vieja_y_solo_baja(monkeypatch):
    m = _mercado(efecto=0.0)
    mala = ex.Espec("fin_mes", "BBB", 0, 1, "largo", "tend_arriba")
    sin_filtro = ex.Espec("fin_mes", "BBB", 0, 1, "largo")
    ver = {"n": 30, "p": 0.01, "media_pb": 50.0, "acierto": 0.7, "acierto_base": 0.5, "prueba": 1, "nivel_lord": 0.001}
    libro = [{"id": e.id, "espec": e.__dict__, "descripcion": e.describir(), "diseno": {"n": 70}, "verificacion": ver,
              "veredicto": "prometedora (x)"} for e in (mala, sin_filtro)]
    libro.append({**libro[0], "id": "X-nueva", "retraso": 1})
    est: dict = {"pistas": [{"id": mala.id, "espec": mala.__dict__, "p": 0.01}]}
    nuevas = ex.corregir(m, est, libro, 1)
    assert set(nuevas) == {mala.id} and nuevas[mala.id]["veredicto"] == ex.CAE and est["pistas"] == []
    v = ex.vigente(libro, est)
    assert v[0]["verificacion"]["prueba"] == 1 and v[0]["verificacion"]["p"] != 0.01  # conserva su lugar, cambia la medida
    assert v[1] is libro[1] and v[2] is libro[2] and libro[0]["veredicto"] == "prometedora (x)"
    assert ex.corregir(m, est, libro, 1) == {}  # una sola vez
    # Si con la regla corregida queda bien, conserva su nivel y no sube.
    monkeypatch.setattr(ex, "pasa_diseno", lambda d: (True, ""))
    monkeypatch.setattr(ex, "medir", lambda *a, **k: {**ver, "g": None})
    monkeypatch.setattr(ex, "_limpio", lambda d: {k: x for k, x in d.items() if k != "g"})
    libro[0]["veredicto"] = "pasó el diseño, no la verificación"
    assert ex.corregir(m, {}, libro, 1)[mala.id]["veredicto"].startswith("pasó el diseño")


def test_el_placebo_alcanza_la_resolucion_que_pide_el_nivel():
    """Hallazgo de Codex (PR 240): con sorteos fijos, desde la prueba 42 nada podía pasar salvo por redondeo."""
    nivel = ex.nivel_lord(65, [])
    assert nivel < 1 / (ex.SORTEOS_VERIFICACION + 1)
    pedidos = []

    def nunca(k):
        pedidos.append(k)
        return 0
    assert ex.p_azar(nunca, ex.SORTEOS_VERIFICACION) > nivel  # sin nivel no podía bajar de ahí
    assert ex.p_azar(nunca, ex.SORTEOS_VERIFICACION, nivel) < nivel / 19
    assert max(pedidos) <= ex.SORTEOS_VERIFICACION  # en tandas, para no llenar la memoria


def test_parar_antes_no_cambia_el_veredicto():
    nivel, base = 1e-4, 1000
    meta = 200_000
    for por_tanda in range(3):
        completa = (1 + por_tanda * meta // base) / (meta + 1)
        assert (ex.p_azar(lambda k, c=por_tanda: c, base, nivel) <= nivel) == (completa <= nivel)


def test_la_entrada_del_juicio_tambien_cae_en_su_tramo():
    idx = pd.bdate_range("2021-12-01", "2022-01-31").date
    m = ex.Mercado(pd.DataFrame({"X": np.where(idx < date(2022, 1, 1), 100.0, 110.0)}, index=idx), {})
    m.eventos["fin_mes"] = [date(2022, 1, 3)]
    e = ex.Espec("fin_mes", "X", 0, 1, "largo")
    assert ex.medir(m, e, ex.VERIFICACION, np.random.default_rng(1))["n"] == 0
