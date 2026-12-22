import json

import numpy as np
import pandas as pd

from herramientas import labe1


def _csvs(tmp_path, efecto):
    ses = pd.bdate_range("2002-06-03", "2016-06-30")
    rng = np.random.default_rng(5)
    fechas = set(pd.to_datetime(json.loads((labe1.RAIZ / "calibraciones" / "empleo_2003_2015.json")
                                           .read_text(encoding="utf-8"))["empleo"]))
    for a in labe1.ACTIVOS:
        r = rng.normal(0.0004, 0.01, len(ses))
        if a in labe1.INDICES:
            r += np.array([efecto if d in fechas else 0.0 for d in ses])
        p = 100 * np.cumprod(1 + r)
        pd.DataFrame({"Date": ses.strftime("%Y-%m-%d"), "Open": p, "High": p, "Low": p, "Close": p,
                      "Volume": 1}).to_csv(tmp_path / f"{a.lower()}_us_d.csv", index=False)
    return tmp_path


def test_pista_plantada_pasa_y_el_ruido_no(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    r = labe1.estudio(labe1.mercado(_csvs(tmp_path / "a", 0.01)))
    assert r["h1_pasa"] and r["robusta"] and r["eventos"] == 144
    assert max(r["anios"]) == "2015"  # nada después de 2015
    r = labe1.estudio(labe1.mercado(_csvs(tmp_path / "b", 0.0)))
    assert not r["robusta"]
    assert "LAB-E1" in labe1.informe(r)
