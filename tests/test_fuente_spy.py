import sqlite3

import pandas as pd
import pytest

from herramientas.fuente_spy import INICIO, sincronizar


def test_ingesta_reintento_correccion_y_barra_abierta(tmp_path):
    ruta = tmp_path / "diario.sqlite"
    corte = INICIO + pd.Timedelta(days=5, hours=11)
    ultima = corte - pd.Timedelta(minutes=15)
    peticiones = []

    def proveedor(inicio, fin):
        peticiones.append((inicio, fin))
        return [(fin, 100, 100 + len(peticiones)), (corte, 101, 999)]

    sincronizar(ruta, corte, proveedor)
    sincronizar(ruta, corte + pd.Timedelta(seconds=2), proveedor)
    assert peticiones == [(INICIO, ultima), (ultima - pd.Timedelta(days=1), ultima)]
    with sqlite3.connect(ruta) as db:
        assert db.execute("select cierre from spy_sip_raw_15m").fetchall() == [(102,)]
    with pytest.raises(ValueError, match="inválida"):
        sincronizar(ruta, corte, lambda i, f: [(f, 100, 50), (f, 0, 1)])
    with sqlite3.connect(ruta) as db:
        assert db.execute("select cierre from spy_sip_raw_15m").fetchall() == [(102,)]


def test_sip_entra_al_informe_y_califica_solo_su_fuente(tmp_path, monkeypatch):
    import numpy as np

    from herramientas import rango_spy
    from herramientas.informe_spy import seccion_spy

    corte = pd.Timestamp("2026-12-17 10:45:10", tz="America/New_York")
    inicio_ventana = corte.floor("min")
    ruta = tmp_path / "spy.sqlite"

    class Reloj:
        @staticmethod
        def now(zona):
            return corte.tz_convert(zona).to_pydatetime()

    monkeypatch.setattr(rango_spy, "datetime", Reloj)
    idx = pd.date_range(INICIO, corte.tz_convert("UTC") + pd.Timedelta(hours=1), freq="15min")
    precios = 100 + np.sin(np.arange(len(idx)) * 0.2)

    def proveedor(inicio, fin):
        return [
            (t, v, v) for t, v in zip(idx, precios, strict=True) if inicio <= t <= fin
        ]

    sincronizar(ruta, corte, proveedor)
    assert "SIP de Alpaca" in seccion_spy(ruta, corte)
    assert "Vigente" in seccion_spy(ruta, corte)
    corte += pd.Timedelta(hours=1)
    d = sincronizar(ruta, corte, proveedor)
    assert len(d) == 1 and pd.Timestamp(d.iloc[0].desde) == inicio_ventana
    assert "después de costos" in seccion_spy(ruta, corte)
