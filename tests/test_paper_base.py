from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pytest

from herramientas import paper_base as pb

NY = pb.NY


class Falso:
    def __init__(self):
        self.ordenes = {}

    def submit_order(self, req):
        i = f"o{len(self.ordenes)}"
        self.ordenes[i] = req
        return SimpleNamespace(id=i)

    def get_order_by_id(self, i):
        return SimpleNamespace(filled_avg_price=600.0)


@pytest.fixture(autouse=True)
def diario(tmp_path, monkeypatch):
    monkeypatch.setattr(pb, "DIARIO", tmp_path / "b.jsonl")


def test_exposicion_completa_con_tendencia_y_mitad_si_se_rompe():
    assert pb.exposicion(np.linspace(400, 600, 250))[0] == 1.0
    assert pb.exposicion(np.linspace(600, 400, 250))[0] == pb.DEFENSA
    assert pb.exposicion(np.ones(50))[0] == 1.0


def test_compra_la_base_una_vez_al_dia_y_no_repite():
    cli, sube = Falso(), np.linspace(400, 600, 250)
    assert pb.paso(cli, datetime(2026, 12, 21, 11, 0, tzinfo=NY), True, 600.0, sube) == []
    h = pb.paso(cli, datetime(2026, 12, 21, 15, 35, tzinfo=NY), True, 600.0, sube)
    assert h[0].startswith("compra 20.0 SPY")
    assert pb.abiertas() == {"SPY": 20.0}
    assert pb.paso(cli, datetime(2026, 12, 21, 15, 50, tzinfo=NY), True, 600.0, sube) == []
    h = pb.paso(cli, datetime(2026, 12, 22, 15, 35, tzinfo=NY), True, 603.0, sube)
    assert "nada que ajustar" in h[0]
    assert pb.resultado(pb.leer(), 630.0) == pytest.approx(20 * 30)


def test_tendencia_rota_vende_la_mitad():
    cli = Falso()
    pb.paso(cli, datetime(2026, 12, 21, 15, 35, tzinfo=NY), True, 600.0, np.linspace(400, 600, 250))
    h = pb.paso(cli, datetime(2026, 12, 22, 15, 35, tzinfo=NY), True, 600.0, np.linspace(600, 400, 250))
    assert h[0].startswith("vende 10.0 SPY")
    assert pb.abiertas() == {"SPY": 10.0}


def test_la_barra_a_medias_de_hoy_no_entra_en_las_medias():
    import pandas as pd
    dias = pd.to_datetime(["2026-12-22 05:00", "2026-12-23 05:00", "2026-12-24 05:00"], utc=True)  # 00:00 NY
    b = pd.DataFrame({"close": [1.0, 2.0, 99.0]}, index=pd.MultiIndex.from_product([["SPY"], dias], names=["symbol", "timestamp"]))
    assert list(pb.cerradas(b, datetime(2026, 12, 24, tzinfo=NY).date())) == [1.0, 2.0]
