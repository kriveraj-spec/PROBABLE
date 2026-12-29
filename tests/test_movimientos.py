import re
from datetime import date

import numpy as np
import pandas as pd
import pytest

from herramientas import fuentes_publicas as fp
from herramientas import labt4
from probable import movimientos as mv


def _13f(filas, periodo="09-30-2023"):
    tabla = "".join(
        f"<ns1:infoTable><ns1:nameOfIssuer>{n}</ns1:nameOfIssuer><ns1:cusip>{c}</ns1:cusip><ns1:value>{v}</ns1:value>"
        f"<ns1:shrsOrPrnAmt><ns1:sshPrnamt>{t}</ns1:sshPrnamt><ns1:sshPrnamtType>SH</ns1:sshPrnamtType></ns1:shrsOrPrnAmt>"
        f"{'<ns1:putCall>Put</ns1:putCall>' if put else ''}</ns1:infoTable>" for n, c, v, t, put in filas)
    return (f"<SEC-DOCUMENT><periodOfReport>{periodo}</periodOfReport><XML>\n"
            f'<ns1:informationTable xmlns:ns1="http://www.sec.gov/edgar/document/thirteenf/informationtable">{tabla}'
            "</ns1:informationTable></XML>")


def test_indice_de_edgar_trimestral_y_diario():
    t = ("Form Type   Company Name                  CIK         Date Filed  File Name\n-----\n"
         "13F-HR      BERKSHIRE HATHAWAY INC        1067983     2023-11-14  edgar/data/1067983/0000950123-23-011029.txt\n"
         "SC 13D      ICAHN CARL C                  921669      20240102  edgar/data/921669/0000921669-24-000001.txt\n")
    x = mv.indice(t)
    assert x[0] == ("13F-HR", "BERKSHIRE HATHAWAY INC", "1067983", date(2023, 11, 14),
                    "edgar/data/1067983/0000950123-23-011029.txt")
    assert x[1][0] == "SC 13D" and x[1][3] == date(2024, 1, 2)


def test_persona_reconoce_variantes_y_no_a_otros():
    assert mv.persona("Appaloosa LP", mv.FONDOS) == mv.persona("APPALOOSA MANAGEMENT L.P.", mv.FONDOS) == "David Tepper"
    assert mv.persona("Pershing Square Capital Management, L.P.", mv.FONDOS) == "Bill Ackman"
    assert mv.persona("TRIANGLE CAPITAL", mv.FONDOS) is None


def test_13f_suma_filas_y_deja_fuera_opciones():
    p, c = mv.cartera_13f(_13f([("APPLE INC", "037833100", 60, 6, False), ("APPLE INC", "037833100", 20, 2, False),
                                ("COCA COLA CO", "191216100", 20, 5, False), ("SPY", "78462F103", 900, 9, True)]))
    assert p == date(2023, 9, 30) and set(c) == {"037833100", "191216100"}
    assert c["037833100"]["peso"] == pytest.approx(0.8) and c["037833100"]["titulos"] == 8


def test_cambios_entre_dos_fotos():
    _, a = mv.cartera_13f(_13f([("A", "037833100", 50, 50, False), ("B", "191216100", 50, 50, False)]))
    _, b = mv.cartera_13f(_13f([("A", "037833100", 80, 80, False), ("C", "594918104", 20, 10, False)]))
    assert {x["cusip"]: x["que"] for x in mv.cambios_13f(a, b)} == {
        "037833100": "aumenta", "191216100": "vende todo", "594918104": "compra nueva"}


def test_cusip_de_un_13d_en_sus_tres_formas():
    assert mv.cusip_valido("037833100") and not mv.cusip_valido("037833101")
    assert mv.cusip_13d("Common Stock<br>\n037833100<br>(CUSIP Number)") == "037833100"
    assert mv.cusip_13d("SCHEDULE 13D  CUSIP No. 594918 10 4  Page 2") == "594918104"
    assert mv.cusip_13d("<issuerCusip>191216100</issuerCusip>") == "191216100"
    assert mv.cusip_13d("CUSIP No. (212) 555-1234 pendiente") is None


def test_operaciones_de_la_camara_como_salen_de_los_pdf():
    t = ("SP\nadvanced Micro devices, Inc. (aMd)\n [ST] P\n11/05/2018 12/11/2018 $1,001 - $15,000 g\nfedcF\nILING S TaTUS : New\n"
         "Duke ( DuK)[sT]\ns (partial)\n04/12/2018 04/12/2018 $1,001 - $15,000 g\nCVSL Inc. (CVSL)\nS 11/10/2015 04/30/2016 $1,001 - $15,000 F\nCsl Ltd (CSLLY)\n [ST] S (partial)\n11/30/2018 12/11/2018 $15,001 -\n$50,000\n"
         "US Treasury Note [GS] P 02/01/2022 02/03/2022 $1,001 - $15,000\nApple (AAPL) [OP] P 02/01/2022 02/03/2022 $1,001 - $15,000\n"
         "Quality Care Properties , Inc. (QCP)[ST]\nE\n07/27/2018 08/03/2018 $1,001 - $15,000\nBonos raros [ST] P 02/01/2022 02/03/2022 $1,001")
    x = mv.operaciones_camara(t)
    assert [(o["simbolo"], o["que"], o["operado"], o["monto_min"]) for o in x] == [
        ("AMD", "compra", date(2018, 11, 5), 1001), ("DUK", "vende", date(2018, 4, 12), 1001), ("CVSL", "vende", date(2015, 11, 10), 1001),
        ("CSLLY", "vende", date(2018, 11, 30), 15001)]
    assert mv.sin_leer_camara(t) == 1


def test_formulario_4_solo_compras_en_bolsa_de_directivos():
    def f4(codigo, rol):
        return (f"<ownershipDocument><documentType>4</documentType><issuer><issuerName>ABC</issuerName>"
                f"<issuerTradingSymbol>abc</issuerTradingSymbol></issuer><reportingOwner><reportingOwnerId><rptOwnerName>DOE JANE"
                f"</rptOwnerName></reportingOwnerId><reportingOwnerRelationship><{rol}>1</{rol}></reportingOwnerRelationship>"
                f"</reportingOwner><nonDerivativeTable><nonDerivativeTransaction><transactionDate><value>2026-12-01</value>"
                f"</transactionDate><transactionCoding><transactionCode>{codigo}</transactionCode></transactionCoding>"
                f"<transactionAmounts><transactionShares><value>1000</value></transactionShares><transactionPricePerShare>"
                f"<value>30.5</value></transactionPricePerShare></transactionAmounts></nonDerivativeTransaction>"
                f"</nonDerivativeTable></ownershipDocument>")
    x = mv.compra_directivo(f4("P", "isDirector"))
    assert x["simbolo"] == "ABC" and x["monto"] == 30_500 and x["quien"] == "Doe Jane" and x["operado"] == "2026-12-01"
    assert mv.compra_directivo(f4("A", "isDirector")) is None and mv.compra_directivo(f4("P", "isTenPercentOwner")) is None


def test_codigos_sigue_cambios_de_simbolo_y_descarta_los_reciclados():
    c = fp.Codigos([("20210101", "30303M102", "FB"), ("20230101", "30303M102", "META"),
                    ("20170101", "111111111", "XYZ"), ("20230101", "222222222", "XYZ")])
    assert c.cusip("FB", date(2020, 5, 1)) == "30303M102" and c.simbolo("30303M102") == "META"
    assert c.simbolo("111111111") is None and c.simbolo("222222222") == "XYZ"


# ---------------- laboratorio ----------------

def _mercado(n=2300, m=60, efecto=0.0):
    fechas = [d.date() for d in pd.bdate_range("2016-01-04", periods=n)]
    rng = np.random.default_rng(3)
    r = rng.normal(0.0004, 0.01, (n, 1)) + rng.normal(0, 0.01, (n, m + 1))
    r[:, 0] = r[:, 1:].mean(axis=1)
    eventos = [(int(i), int(a)) for i, a in zip(rng.integers(60, n - 80, 400), rng.integers(1, m + 1, 400), strict=True)]
    for i, a in eventos:
        r[i + 1:i + 64, a] += efecto
    cols = ["SPY", *(f"A{k}" for k in range(m))]
    c = pd.DataFrame(50 * np.cumprod(1 + r, axis=0), index=fechas, columns=cols).clip(lower=6)
    o = c.shift(1).fillna(c)
    ev = pd.DataFrame([{"fuente": f, "quien": "X", "publicado": fechas[i], "simbolo": cols[a]}
                       for i, a in eventos for f in labt4.NOMBRES])
    vistos = pd.DataFrame([{"simbolo": s, "publicado": fechas[0]} for s in cols[1:]])
    return ev, vistos, o, c, pd.DataFrame(1e6, index=fechas, columns=cols)


def test_la_entrada_es_la_sesion_siguiente_a_publicarse():
    ev, _, o, c, v = _mercado()
    e = labt4.entradas(ev, o, (c * v).rolling(20).median().shift(1))
    assert all(c.index[i] > p and c.index[i - 1] <= p for i, p in zip(e.i, e.publicado, strict=True))


def test_cartera_reparte_paga_costo_y_suelta_lo_que_deja_de_cotizar():
    total = np.full((6, 2), 0.01)
    total[4:, 1] = np.nan
    r, k = labt4.cartera(np.array([1, 2]), np.array([0, 1]), np.full((6, 2), 0.02), total, plazo=4)
    assert list(k) == [0, 1, 2, 2, 1, 0]
    assert r[0] == 0 and r[1] == pytest.approx(0.02 - labt4.COSTO / 2)
    assert r[2] == pytest.approx(0.015 - labt4.COSTO / 2)  # uno nuevo (2 %) y uno que sigue (1 %), medio peso se mueve


def test_estudio_encuentra_un_efecto_plantado_y_no_inventa_uno():
    con = labt4.estudiar(*_mercado(efecto=0.0015))
    sin = labt4.estudiar(*_mercado())
    assert all(x["pasa"] for x in con["carteras"].values())
    assert not any(x["pasa"] for x in sin["carteras"].values())
    assert "¿pasa?" in labt4.redactar(con) and not re.search(r"\bnan\b", labt4.redactar(con))  # los precios empiezan el mismo día que el estudio


def test_lee_el_escaneo_de_la_oge_sin_adivinar():
    """Renglones reales (nov-2026), con las letras que cambia el escáner."""
    t = """Donald J Trump Page 04 of25 Amount 67 NETFLIXINC sale 9/24/2026 No $1 001-$15000
120 CONSTEUATlON BRANDS INC lourchaso 9124/2026 No S1 001 • $15 000
9 AT&T INC exchange 9/24/2026 No $1 001 - $15 000
1010 WORKDAY INCCL A IPUrchaSO 9/1/2026 Yos $D00 001 • $1 000,000
AUTOZONE INC
9110/2026 No $1 001 -$15,000"""
    ops, sin_leer = mv.operaciones_oge(t, date(2026, 11, 19))
    assert [(o["empresa"], o["que"], o["monto_min"]) for o in ops] == [
        ("NETFLIXINC", "vende", 1001), ("CONSTEUATlON BRANDS INC", "compra", 1001), ("WORKDAY INCCL A", "compra", 500001)]
    assert ops[0]["operado"] == ops[1]["operado"] == date(2026, 9, 24) and sin_leer == 2


def test_reconoce_empresas_mal_escaneadas_pero_no_inventa():
    n = mv.Nombres([("NFLX", "NETFLIX INC"), ("STZ", "CONSTELLATION BRANDS, INC."), ("SCHW", "SCHWAB CHARLES CORP"), ("AMZN", "AMAZON COM INC"),
                    ("INO", "INOVIO PHARMACEUTICALS, INC."), ("ORCRY", "Organo Corporation/ADR"), ("PEG", "PUBLIC SERVICE ENTERPRISE GROUP INC")])
    assert [n.simbolo(x) for x in ("NETFLIXINC", "CONSTEUATlON BRANDS INC", "CHARLES SCHWAB CORP", "AMAZON.COM INC", "PUBLIC SVC ENTERPRISE GR")] == [
        "NFLX", "STZ", "SCHW", "AMZN", "PEG"]
    assert [n.simbolo(x) for x in ("INDIVIOR PHARMACEUTICALS", "ORGANON&CO", "VANGUARD RUSSELL 2000 ETF", "Rlxf\"'-")] == [None] * 4


def test_del_buscador_de_la_oge_solo_los_informes_de_operaciones():
    a = "<a href='https://extapps2.oge.gov/201/Presiden.nsf/PAS+Index/20A6220DE9740AF085258EB400334364/$FILE/x.pdf'>%s</a>"
    f = lambda tipo, quien="Trump, Donald J": {"type": a % tipo, "name": quien, "docDate": "2026-11-19T04:19:55"}
    x = mv.indice_oge({"data": [f("278 Transaction"), f("Annual (2026)"), f("278 Transaction", "Trumpy, Ann")]}, "Trump, Donald J")
    assert [(y["doc"], y["publicado"]) for y in x] == [("20A6220DE9740AF085258EB400334364", date(2026, 11, 19))]
