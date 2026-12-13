import pandas as pd

from herramientas import subastas


def test_filtra_subastas_largas_y_reaperturas():
    filas = [{"auction_date": "2027-01-12", "security_term": "10-Year", "security_type": "Note"},
             {"auction_date": "2027-01-13", "security_term": "29-Year 11-Month", "security_type": "Bond"},
             {"auction_date": "2027-01-14", "security_term": "4-Week", "security_type": "Bill"},
             {"auction_date": "2027-01-15", "security_term": "3-Year", "security_type": "Note"},
             {"auction_date": "2027-01-21", "security_term": "10-Year", "security_type": "TIPS"}]
    assert subastas.largas(filas) == ["2027-01-12", "2027-01-13"]


def test_tlt_baja_solo_en_las_5_sesiones_previas_y_si_ya_estaba_anunciada():
    dias = ["2027-01-05", "2027-01-06", "2027-01-11", "2027-01-12", "2027-01-13"]
    t = pd.DataFrame({"inicio": [pd.Timestamp(f"{d} 10:45", tz="America/New_York") for d in dias],
                      "activo": "TLT", "fecha": dias})
    v = subastas.subastas_v1(t, [{"fecha": "2027-01-12", "visto_en": "2027-01-06T12:00:00+00:00"}])
    # 5 sesiones que terminan el 12-ene: 6, 7, 8, 11 y 12. El 6 a las 11:00 NY (16:00 UTC) ya estaba anunciada.
    assert list(v) == [0, -1, -1, -1, 0]
    tarde = subastas.subastas_v1(t, [{"fecha": "2027-01-12", "visto_en": "2027-01-11T17:00:00+00:00"}])
    assert list(tarde) == [0, 0, 0, -1, 0]
    t2 = t.assign(activo="SPY")
    assert subastas.subastas_v1(t2, [{"fecha": "2027-01-12", "visto_en": "2027-01-01T00:00:00+00:00"}]).sum() == 0


def test_lee_treasurydirect():
    filas = [{"auctionDate": "2026-12-16T00:00:00", "securityTerm": "20-Year", "securityType": "Bond"},
             {"auctionDate": "2026-12-17T00:00:00", "securityTerm": "13-Week", "securityType": "Bill"}]
    assert subastas.de_treasurydirect(filas) == ["2026-12-16"]
