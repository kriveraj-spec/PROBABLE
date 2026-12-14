from datetime import date

import pandas as pd

from herramientas import labt2, mano_caliente
from herramientas import liga_direccion as L


def _p(inicio: str, r: float, activo="SPY") -> dict:
    return {"inicio": inicio, "activo": activo, "p05": -0.01, "p95": 0.01, "costo": 0.0001, "resultado": {"r": r}}


def _tabla(n_dias: int) -> pd.DataFrame:
    fechas = pd.bdate_range("2027-01-04", periods=n_dias)
    d = [_p(f"{f.date()} {h}:45:00-05:00", 0.002 if (k + j) % 2 else -0.002)
         for k, f in enumerate(fechas) for j, h in enumerate(("09", "10", "11", "12", "13"))]
    return L.tabla(d)


def test_mano_caliente_copia_solo_con_registro_previo_y_claro():
    t = _tabla(30)
    perfecto = pd.Series(t.r.apply(lambda r: 1.0 if r > 0 else -1.0).to_numpy(), index=t.index)  # acierta todo
    otros = {"siempre sube (deriva)": pd.Series(1.0, index=t.index), "moneda (control)": perfecto,
             "clarividente": perfecto}
    v, copio = mano_caliente.votos(t, otros)
    fechas = sorted(t.fecha.unique())
    # Las primeras 10 sesiones no tiene historia: pasa. Después copia al clarividente, nunca a la moneda.
    assert (v[t.fecha.isin(fechas[:10])] == 0).all()
    assert set(copio.values()) == {"clarividente"}
    assert fechas[10] in copio


def test_mano_caliente_pasa_si_nadie_gana():
    t = _tabla(30)
    otros = {"siempre sube (deriva)": pd.Series(1.0, index=t.index)}  # neto negativo (r medio 0 − costo)
    v, copio = mano_caliente.votos(t, otros)
    assert (v == 0).all() and not copio


def test_liga_incluye_mano_caliente():
    fechas = pd.bdate_range("2026-12-14", periods=3)
    d = [_p(f"{f.date()} 09:45:00-05:00", 0.001) for f in fechas]
    assert "mano-caliente-v1 (LAB-T1)" in L.liga(d, [])


def test_labt2_semanas_usa_solo_liquidez_publicada():
    liq = pd.DataFrame({"walcl": [100.0, 110.0, 105.0], "neta": [50.0, 40.0, 45.0]},
                       index=[date(2020, 1, 1), date(2020, 1, 8), date(2020, 1, 15)])
    dias = pd.bdate_range("2020-01-02", "2020-01-31")
    cierre = pd.Series(range(100, 100 + len(dias)), index=[d.date() for d in dias], dtype=float)
    s = labt2.semanas(cierre, liq)
    # Miércoles 8-ene, H.4.1 el jueves 9 tras el cierre → entra el viernes 10 (106) y sale 5 sesiones después (111).
    assert s.index[0] == date(2020, 1, 10)
    assert abs(s.r.iloc[0] - (111 / 106 - 1)) < 1e-12
    assert bool(s.walcl_sube.iloc[0]) and not bool(s.neta_sube.iloc[0])


def test_labt2_feriados_no_adelantan_la_entrada():
    # Acción de Gracias 2023: el H.4.1 del miércoles 22 salió el viernes 24 → no se puede entrar ese viernes.
    assert labt2.publicacion(date(2023, 11, 22)) == date(2023, 11, 24)
    liq = pd.DataFrame({"walcl": [1.0, 2.0], "neta": [1.0, 2.0]}, index=[date(2023, 11, 15), date(2023, 11, 22)])
    dias = [d.date() for d in pd.bdate_range("2023-11-20", "2023-12-08") if d.date() != date(2023, 11, 23)]
    s = labt2.semanas(pd.Series(1.0, index=dias), liq)
    assert s.index[0] == date(2023, 11, 27)
    # Viernes Santo 2020: el jueves 9 sale tras el cierre y el viernes no hay bolsa → entra el lunes 13.
    liq = pd.DataFrame({"walcl": [1.0, 2.0], "neta": [1.0, 2.0]}, index=[date(2020, 4, 1), date(2020, 4, 8)])
    dias = [d.date() for d in pd.bdate_range("2020-04-06", "2020-04-24") if d.date() != date(2020, 4, 10)]
    assert labt2.semanas(pd.Series(1.0, index=dias), liq).index[0] == date(2020, 4, 13)


def test_labt2_unidades():
    assert labt2.a_millones(pd.Series([2500.0])).iloc[0] == 2_500_000
    assert labt2.a_millones(pd.Series([7_000_000.0])).iloc[0] == 7_000_000


CAL = {"encogimiento": 0.5, "fraccion_kelly": 0.25, "veto_noticias": 2,
       "freno": {"sesiones": 10, "min_sesiones": 5, "t": -2.0},
       "senales": [{"id": "deriva", "activos": ["SPY", "QQQ", "IWM", "DIA"], "signo": 1, "pb_2h": 1.7},
                   {"id": "fomc_previa", "activos": ["SPY", "QQQ", "IWM", "DIA"], "signo": 1, "pb_2h": 7.8},
                   {"id": "subastas_previa", "activos": ["TLT"], "signo": -1, "pb_2h": 1.4}]}


def _fila(inicio: str, activo="SPY", r=0.001, ancho=0.004) -> dict:
    return {"inicio": inicio, "activo": activo, "p05": -ancho, "p95": ancho, "costo": 0.00025, "resultado": {"r": r}}


def test_integral_apuesta_solo_con_ventaja_validada_y_se_queda_quieto_lo_demas():
    from herramientas import integral
    # 2024-01-31 fue día de la Fed: a las 10:00 apuesta sube; el día anterior a las 10:00 se queda quieto.
    d = [_fila("2024-01-31 09:45:00-05:00"), _fila("2024-01-30 09:45:00-05:00"), _fila("2024-01-30 13:45:00-05:00"),
         _fila("2024-01-31 12:45:00-05:00")]
    t = L.tabla(d)
    x = integral.decidir(t, integral.activas(t, {date(2024, 1, 31)}), pd.Series(0.0, index=t.index), CAL)
    por = dict(zip(t.inicio.astype(str), x.dir))
    assert por["2024-01-31 09:45:00-05:00"] == 1.0          # día de la Fed, antes del anuncio
    assert por["2024-01-30 09:45:00-05:00"] == 0.0          # día normal: la deriva no cubre el costo
    assert por["2024-01-30 13:45:00-05:00"] == 1.0          # víspera desde las 14:00
    assert por["2024-01-31 12:45:00-05:00"] == 0.0          # la ventana cruzaría el anuncio de las 14:00
    assert (x.tamano[x.dir != 0] > 0).all() and (x.tamano <= 1).all()


def test_integral_noticias_vetan_y_subastas_no_cubren_costo_a_2h():
    from herramientas import integral
    d = [_fila("2024-01-31 09:45:00-05:00"), _fila("2024-01-31 09:45:00-05:00", activo="TLT")]
    t = L.tabla(d)
    sub = pd.Series([0.0, -1.0], index=t.index) if t.activo.iloc[1] == "TLT" else pd.Series([-1.0, 0.0], index=t.index)
    act = integral.activas(t, {date(2024, 1, 31)}, sub)
    x = integral.decidir(t, act, pd.Series(-3.0, index=t.index), CAL)
    assert (x.dir == 0).all()
    assert set(x.razon) == {"noticias fuertes en contra: paso", "ventaja no cubre el costo: paso"}


def test_integral_freno_tras_racha_de_perdidas():
    from herramientas import integral
    fechas = [str(f.date()) for f in pd.bdate_range("2024-03-04", periods=8)]
    d = [_fila(f"{f} 09:45:00-05:00", r=-0.003 - 0.0001 * k) for k, f in enumerate(fechas)]
    t = L.tabla(d)
    x = integral.decidir(t, integral.activas(t, {pd.Timestamp(f).date() for f in fechas}), pd.Series(0.0, index=t.index), CAL)
    assert (x.dir.iloc[:5] == 1).all()
    # Para UNA sesión y después vuelve a apostar (la historia se reinicia).
    assert x.razon.iloc[5].startswith("freno")
    assert (x.dir.iloc[6:] == 1).all()


def test_calibracion_real_se_queda_quieta_a_2h():
    # Con las ventajas medidas dentro de ventanas de 2 h (LAB-T8), ninguna señal cubre el costo: paso.
    from herramientas import integral
    t = L.tabla([_fila("2024-01-31 09:45:00-05:00")])
    x = integral.decidir(t, integral.activas(t, {date(2024, 1, 31)}), pd.Series(0.0, index=t.index))
    assert (x.dir == 0).all()


def test_labt2_lee_el_paquete_h41_de_la_fed():
    import io
    import zipfile
    xml = """<?xml version="1.0"?><m:DataSet xmlns:m="x" xmlns:c="y">
    <m:Series SERIES_NAME="TA.WW"><c:Annotations><c:Annotation><c:AnnotationText>Total assets: Wednesday level</c:AnnotationText></c:Annotation></c:Annotations>
      <m:Obs TIME_PERIOD="2020-01-01" OBS_VALUE="4000000"/><m:Obs TIME_PERIOD="2020-01-08" OBS_VALUE="4100000"/></m:Series>
    <m:Series SERIES_NAME="TA.CH"><c:Annotations><c:Annotation><c:AnnotationText>Total assets: Wednesday level: change</c:AnnotationText></c:Annotation></c:Annotations>
      <m:Obs TIME_PERIOD="2020-01-08" OBS_VALUE="100000"/></m:Series></m:DataSet>"""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("H41_data.xml", xml)
    series = labt2.series_ddp(b.getvalue())
    nombre, _, s = labt2.elegir(series, "WALCL")
    assert nombre == "TA.WW" and s.iloc[-1] == 4_100_000


def test_labt3_indice_cot_y_entrada_tras_la_publicacion():
    from herramientas import labt3
    n = pd.Series([0.0, 10.0, 5.0, 10.0], index=[date(2020, 1, d) for d in (7, 14, 21, 28)])
    idx = labt3.indice_cot(n, semanas=3)
    assert pd.isna(idx.iloc[1]) and idx.iloc[2] == 50.0 and idx.iloc[3] == 100.0
    dias = [d.date() for d in pd.bdate_range("2020-01-02", "2020-02-14")]
    cierre = pd.Series(range(100, 100 + len(dias)), index=dias, dtype=float)
    s = labt3.semanas(cierre, idx)
    # Martes 21-ene → publicado el viernes 24 a las 15:30 → entra el lunes 27, sale 5 sesiones después.
    assert s.index[0] == date(2020, 1, 27)


def test_labt3_neto_por_codigo():
    from herramientas import labt3
    t = pd.DataFrame({"Report_Date_as_YYYY-MM-DD": ["2020-01-07", "2020-01-07"],
                      "CFTC_Contract_Market_Code": ["13874A", "999999"],
                      "Lev_Money_Positions_Long_All": [100, 5], "Lev_Money_Positions_Short_All": [40, 1]})
    s = labt3.neto(t, "13874A", "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All")
    assert s.to_dict() == {date(2020, 1, 7): 60.0}
