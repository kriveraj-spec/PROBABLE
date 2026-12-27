import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from herramientas import labti1 as lab


def inventado(semilla=0, fuerza=0.0):
    rng = np.random.default_rng(semilla)
    ses = pd.bdate_range("1993-01-04", "2024-12-31")
    dia = pd.date_range("1985-01-01", "2024-12-31")
    n = len(ses)
    animo = pd.Series(np.zeros(len(dia)), dia)
    for i in range(1, len(dia)):
        animo.iloc[i] = 0.98 * animo.iloc[i - 1] + rng.normal(0, 0.2)
    r = pd.DataFrame(rng.normal(0.0003, 0.01, (n, 4)), ses, ["SPY", "TLT", "IWM", "XLK"])
    r["SPY"] += fuerza * lab.conocido(animo, ses, 7).to_numpy() * 0.01

    def paseo(fechas, nivel):
        return pd.Series(nivel * np.exp(np.cumsum(rng.normal(0, 0.01, len(fechas))) * 0.2), fechas)
    sem = pd.date_range("1985-01-05", "2024-12-28", freq="7D")
    ev = {k: [x.date() for x in ses[a::21]] for k, a in (("fomc", 5), ("empleo", 9), ("subasta_larga", 13))}
    ev["fin_mes"] = [x.date() for x in ses.to_series().groupby(ses.to_period("M")).last()]
    return {"cierres": 100 * (1 + r).cumprod(), "rf": pd.Series(0.0001, ses), "eventos": ev, "animo": animo,
            "tasas": pd.DataFrame({k: paseo(ses, 3) for k in ("3 Mo", "2 Yr", "10 Yr")}), "epu": paseo(dia, 100), "vix": paseo(ses, 18),
            "baa": paseo(ses, 2), "solicitudes": paseo(sem, 3e5), "cot_sp": pd.Series(rng.uniform(size=len(sem)), sem), "cot_bono": pd.Series(rng.uniform(size=len(sem)), sem)}


@pytest.fixture(scope="module")
def azar():
    return inventado()


def test_cambiar_el_futuro_no_cambia_lo_que_lee_ni_lo_que_decide(azar):
    corte = pd.Timestamp("2010-06-11")
    otro = {}
    for k, v in azar.items():
        otro[k] = v if k == "eventos" else v.copy()
        if k != "eventos":
            otro[k].loc[v.index > corte] = v.loc[v.index > corte] * 1.7 + 0.1
    (fa, ba, sa), (fb, bb, sb) = (lab.semanas(d, lab.rasgos(d)) for d in (azar, otro))
    antes = fa.index <= corte
    assert np.allclose(fa[antes], fb[antes], equal_nan=True) and antes.sum() > 800
    lados = []
    for f, b, s in ((fa, ba, sa), (fb, bb, sb)):
        m, sd = lab.predecir(lab.contra_su_pasado(f), np.clip(b[:, 0] / s[:, 0], -4, 4))
        lados.append(lab.actuar(m, sd)[antes])
    assert np.array_equal(*lados) and (lados[0] != 0).any()


def test_cada_dato_espera_a_publicarse():
    ses = pd.bdate_range("2024-01-01", "2024-01-31")
    s = lab.conocido(pd.Series([1.0], [pd.Timestamp("2024-01-06")]), ses, 6)
    assert s.loc[:"2024-01-11"].isna().all() and s["2024-01-12"] == 1


def test_la_tenencia_cubre_las_fechas_marcadas(azar):
    f, ses = lab.rasgos(azar), azar["cierres"].index
    i = ses.get_indexer([pd.Timestamp(azar["eventos"]["fomc"][100])])[0]
    # entra al cierre de t+1 y sale al de t+6: el evento cae en t+2 … t+6
    assert f.fed.iloc[i - 6:i - 1].eq(1).all() and f.fed.iloc[i - 7] == 0 and f.fed.iloc[i - 1] == 0


def test_resultado_a_mano(azar):
    f, b, _ = lab.semanas(azar, lab.rasgos(azar))
    c, i = azar["cierres"], azar["cierres"].index.get_loc(f.index[300])
    assert np.isclose(b[300, 1], c.SPY.iloc[i + 6] / c.SPY.iloc[i + 1] - c.TLT.iloc[i + 6] / c.TLT.iloc[i + 1])


def test_por_azar_no_pasa_y_con_efecto_en_noticias_si(azar):
    r = lab.estudio(azar)
    assert not r["veredicto"]["pasa"] and "NO PASA" in lab.informe(r)
    bueno = lab.estudio(inventado(1, 0.15))
    assert bueno["veredicto"]["pasa"] and bueno["grupos"]["noticias"]["solo"]["acierto_%"] > 55


def test_lee_el_excel():
    filas = "".join(f'<row><c><v>{29221 + i}</v></c><c><v>{i / 1000}</v></c></row>' for i in range(6000))
    hoja = f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{filas}</sheetData></worksheet>'
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", hoja)
    s = lab.leer_xlsx(b.getvalue())
    assert s.index[0] == pd.Timestamp("1980-01-01") and s.iloc[5] == 0.005
