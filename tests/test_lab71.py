from datetime import date, timedelta

from herramientas import lab71


def _ses(n=80):
    d, out = date(2022, 1, 3), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_filtrar_cortas():
    filas = [{"auction_date": "2022-01-25", "original_security_term": "2-Year", "security_type": "Note"},
             {"auction_date": "2022-01-26", "original_security_term": "10-Year", "security_type": "Note"},
             {"auction_date": "2022-01-27", "original_security_term": "7-Year", "security_type": "Note"},
             {"auction_date": "2022-01-28", "original_security_term": "2-Year", "security_type": "FRN"}]
    assert lab71.filtrar_cortas(filas) == [date(2022, 1, 25), date(2022, 1, 27)]


def test_marca_subastas_cinco_dias_hasta_la_subasta():
    ses = _ses()
    m = lab71.marca_subastas(ses, [ses[10]])
    assert m.sum() == 5 and m[ses[10]] and m[ses[6]] and not m[ses[5]] and not m[ses[11]]


def test_fin_de_mes_tres_ultimos():
    ses = _ses()
    m = lab71.marca_fin_mes(ses)
    enero = [d for d in ses if d.month == 1]
    assert [m[d] for d in enero[-4:]] == [False, True, True, True]


def test_ciclo_fed():
    ses = _ses()
    t = lab71.dia_ciclo(ses, [ses[20]])
    assert t[ses[19]] == -1 and t[ses[20]] == 0 and t[ses[30]] == 10
    p = lab71.marca_pares(t)
    assert p[ses[19]] and p[ses[23]] and not p[ses[24]] and p[ses[29]] and not p[ses[5]]
