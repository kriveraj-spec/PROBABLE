from datetime import UTC, date, datetime

import pandas as pd

from herramientas import labsub1 as ls


def test_extrae_fechas_con_plazo_en_varios_formatos():
    texto = ("Security Announcement Auction Settlement\n"
             "10-Year Note 01/06/2022 01/12/2022 01/18/2022\n"
             "30-Year Bond Thursday, January 13, 2022\n"
             "3-Year Note 01/05/2022 01/11/2022 01/18/2022\n"
             "20-YEAR BOND Jan 19 Jan 25\n")
    con, todas = ls.extraer(texto, date(2021, 11, 3))
    assert {date(2022, 1, 12), date(2022, 1, 13), date(2022, 1, 25)} <= con
    assert date(2022, 1, 11) not in con and date(2022, 1, 11) in todas  # la de 3 años no cuenta como larga


def test_fecha_sin_anio_cruza_de_anio():
    assert ls.fechas_linea("10-Year Jan 12", date(2021, 11, 3)) == [date(2022, 1, 12)]


def test_conocida_solo_si_la_captura_es_anterior_al_cierre_de_t5():
    doc = {"capturado": datetime(2022, 1, 4, 15, 0, tzinfo=UTC), "con_plazo": {date(2022, 1, 12)}, "todas": {date(2022, 1, 12)}}
    t5 = datetime(2022, 1, 5, 21, 0, tzinfo=UTC)
    assert ls.conocida(date(2022, 1, 12), t5, [doc]) == (True, True)
    assert ls.conocida(date(2022, 1, 12), datetime(2022, 1, 3, 21, 0, tzinfo=UTC), [doc]) == (False, False)


def test_marcas_y_tramos_excluyen_las_no_conocidas():
    ses = [d.date() for d in pd.bdate_range("2022-01-03", "2022-02-28")]
    a, b = ses[10], ses[25]
    m = ls.marcas_conocidas(ses, [a, b], {a: True, b: False})
    assert m.evento.sum() == 5 and m.fuera.sum() == 5 and not (m.evento & m.fuera).any()
    c = pd.Series(100.0, index=ses)
    c[a] = 99.0  # TLT bajó 1 % entre T−5 y T: el corto gana ~100 pb menos el costo
    t = ls.tramos_corto(c, ses, [a, b], {a: True, b: False})
    assert list(t.index) == [a] and 0.0095 < t.iloc[0] < 0.01
