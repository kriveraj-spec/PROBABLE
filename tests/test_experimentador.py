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
