import json
from datetime import UTC, datetime

import pandas as pd

from herramientas import forzado, liga_direccion, noticias


def _t(inicios, activo="SPY", r=0.001):
    return pd.DataFrame({"inicio": [pd.Timestamp(i, tz="America/New_York") for i in inicios], "activo": activo,
                         "r": r, "costo": 0.0002, "fecha": [i[:10] for i in inicios], "franja": 5})


def test_de_alpaca_y_fed():
    a = noticias.de_alpaca({"news": [{"id": 7, "headline": "NVDA sube", "summary": "x", "symbols": ["NVDA", "ZZZ"],
                                      "created_at": "2026-12-14T13:00:00Z", "source": "benzinga"}]}, "v")
    assert a[0]["id"] == "alpaca-7" and a[0]["simbolos"] == ["NVDA"]
    rss = ("<rss><item><title><![CDATA[Fed sube tasas]]></title><link>https://www.federalreserve.gov/x/monetary20261209a.htm</link>"
           "<pubDate>Wed, 09 Dec 2026 19:00:00 GMT</pubDate><description>d</description></item></rss>")
    f = noticias.de_fed(rss, "v")
    assert f[0]["id"] == "fed-monetary20261209a.htm" and f[0]["publicado"].startswith("2026-12-09T19:00")


def test_registrar_valida_y_no_repite(tmp_path):
    tit = [{"id": "alpaca-1", "publicado": "2026-12-14T13:00:00+00:00"}]
    sal = tmp_path / "r.jsonl"
    ahora = pd.Timestamp("2026-12-14T14:00:00Z")
    lect = [{"id": "alpaca-1", "activo": "NVDA", "signo": -1, "intensidad": 2, "tipo": "guia"},
            {"id": "alpaca-1", "activo": "NVDA", "signo": 1, "intensidad": 1, "tipo": "guia"},
            {"id": "alpaca-9", "activo": "NVDA", "signo": 1, "intensidad": 1, "tipo": "guia"},
            {"id": "alpaca-1", "activo": "XYZ", "signo": 1, "intensidad": 1, "tipo": "guia"}]
    n, rech = noticias.registrar(lect, tit, sal, ahora)
    assert n == 1 and len(rech) == 3
    assert json.loads(sal.read_text().splitlines()[0])["leido_en"] == ahora.isoformat()


def test_noticias_v1_solo_usa_lo_leido_antes_de_decidir():
    t = _t(["2026-12-14 10:45"])  # decide al cierre: 11:00 NY = 16:00 UTC
    base = {"id": "a", "activo": "mercado", "signo": -1, "intensidad": 2, "publicado": "2026-12-14T13:00:00Z"}
    assert noticias.noticias_v1(t, [base | {"leido_en": "2026-12-14T15:50:00Z"}]).iloc[0] == -1
    assert noticias.noticias_v1(t, [base | {"leido_en": "2026-12-14T16:05:00Z"}]).iloc[0] == 0  # leído tarde
    assert noticias.noticias_v1(t, [base | {"intensidad": 1, "leido_en": "2026-12-14T15:50:00Z"}]).iloc[0] == 0  # bajo umbral
    assert noticias.noticias_v1(_t(["2026-12-14 10:45"], "NVDA"), [base | {"leido_en": "2026-12-14T15:50:00Z"}]).iloc[0] == 0


def test_forzado_siempre_vota_y_suma_fed_y_noticias():
    t = _t(["2026-12-09 10:45", "2026-12-09 14:45", "2026-12-10 10:45"], r=[0.001, -0.002, 0.0])
    p = forzado.probabilidad(t, [], fomc={datetime(2026, 12, 9, tzinfo=UTC).date()})
    assert list(p.round(2)) == [0.57, 0.52, 0.52]
    assert set(forzado.votos(p)) == {1.0}
    rasgo = {"id": "a", "activo": "SPY", "signo": -1, "intensidad": 3, "publicado": "2026-12-10T13:00:00Z",
             "leido_en": "2026-12-10T14:00:00Z"}
    p2 = forzado.probabilidad(t, [rasgo], fomc=set())
    assert round(p2.iloc[2], 2) == 0.43 and forzado.votos(p2).iloc[2] == -1
    b = forzado.brier(t, p)
    assert 0 < b["brier"] < 1


def test_liga_incluye_los_nuevos_competidores():
    assert liga_direccion.liga([], []) == {}
