from datetime import date

from herramientas import lab50


def test_filtra_plazos_largos_y_reaperturas():
    filas = [{"auction_date": "2024-01-10", "original_security_term": "10-Year", "security_type": "Note"},
             {"auction_date": "2024-02-08", "original_security_term": "30-Year", "security_type": "Bond"},
             {"auction_date": "2024-03-12", "original_security_term": "10-Year", "security_type": "Note"},
             {"auction_date": "2024-01-09", "original_security_term": "3-Year", "security_type": "Note"},
             {"auction_date": "2024-01-11", "original_security_term": "4-Week", "security_type": "Bill"},
             {"auction_date": "2024-01-18", "original_security_term": "10-Year", "security_type": "TIPS"}]
    assert lab50.filtrar(filas) == [date(2024, 1, 10), date(2024, 2, 8), date(2024, 3, 12)]


def test_marca_cinco_dias_antes_y_tres_despues():
    ses = [date(2024, 1, d) for d in (2, 3, 4, 5, 8, 9, 10, 11, 12, 16, 17)]
    m = lab50.marcas(ses, [date(2024, 1, 10)])
    assert list(m.index[m.antes]) == [date(2024, 1, d) for d in (4, 5, 8, 9, 10)]
    assert list(m.index[m.despues]) == [date(2024, 1, d) for d in (11, 12, 16)]
