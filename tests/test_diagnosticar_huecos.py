"""Controles de huecos con Parquet temporales y datos completamente ficticios."""

import json

import numpy as np
import pandas as pd
import pytest

from herramientas import diagnosticar_huecos as dh
from herramientas import integridad_sip as sip
from herramientas.reparar_barras import calendario
from probable.diario_experimentos import huella


def barras(t, activo="SPY"):
    return pd.DataFrame(
        {
            "timestamp": t,
            "symbol": activo,
            "open": 1234.56,
            "high": 1235.0,
            "low": 1233.0,
            "close": 1234.0,
            "volume": 40.0,
            "trade_count": 3.0,
        }
    )


@pytest.fixture
def mercado(monkeypatch):
    # Dos sesiones y el feriado del 25. Una jornada normal y otra de 14 velas.
    inicio, fin = "2019-12-23", "2019-12-26"
    cal, t = calendario(inicio, "2019-12-25")
    auditar = sip.auditar
    monkeypatch.setattr(sip, "INICIO", inicio)
    monkeypatch.setattr(sip, "FIN", fin)
    monkeypatch.setattr(sip, "auditar", lambda b, a: auditar(b, a, inicio, fin))
    return cal, t


def test_ausencias_entre_sesiones_no_forman_racha_y_no_se_cuenta_postmercado(mercado):
    cal, t = mercado
    extra = t[-1] + pd.Timedelta("15min")
    b = barras(t[:23].append(pd.DatetimeIndex([extra])))
    r, faltan = dh.describir(b, "SPY", cal, t)
    assert r["estado_a1"] == "rechazado"
    assert r["faltantes"] == 17 == faltan.sum()
    assert r["sesiones_con_huecos"] == 2 and r["sesiones_ausentes"] == 1
    assert r["rachas"] == 2 and r["racha_maxima_barras"] == 14
    assert r["por_anio"] == {"2019": 17}
    assert r["franjas_presentes"] == 23


def test_sinteticas_duplicados_y_desalineadas_no_se_confunden_con_ausencias(mercado):
    cal, t = mercado
    b = barras(t).assign(sintetica=pd.array([False] * len(t), dtype="boolean"))
    b.loc[[1, 2], ["volume", "trade_count"]] = 0
    b.loc[1, "sintetica"] = True
    b.loc[3, "sintetica"] = pd.NA
    b.loc[4, "close"] = np.inf
    b.loc[5, "trade_count"] = 0.2
    b.loc[6, "high"] = 10
    b.loc[7, "timestamp"] += pd.Timedelta(minutes=1)
    b = pd.concat([b, b.iloc[[8, 8]]])
    r, faltan = dh.describir(b, "SPY", cal, t)
    assert r["estado_a1"] == "rechazado"
    assert faltan.sum() == 1 and faltan[7] and r["filas_desalineadas"] == 1
    assert r["defectos_franjas_presentes"] == {
        "duplicadas": 1,
        "sinteticas_marcadas": 1,
        "marca_desconocida": 1,
        "posible_relleno_sin_marca": 1,
        "otros_valores_invalidos": 3,
    }


def test_coincidencias_preservan_hora_fecha_y_limite(mercado):
    _, t = mercado
    panel = pd.DataFrame({"CPER": True, "SPY": True, "QQQ": False}, index=t)
    panel.iloc[-1, 2] = True
    c = dh.coincidencias(panel)
    assert c["franjas_compartidas"] == 40 and c["sesiones_compartidas"] == 2
    assert c["por_numero_de_activos"] == {"2": 39, "3": 1}
    ejemplos = c["primeras_12_por_numero_de_activos_y_fecha"]
    assert len(ejemplos) == 12
    assert ejemplos[0] == {
        "inicio_et": "2019-12-24T12:45:00-05:00",
        "activos": ["CPER", "SPY", "QQQ"],
    }
    assert ejemplos[1]["inicio_et"] == "2019-12-23T09:30:00-05:00"
    panel[:] = False
    panel.iloc[0, 0] = panel.iloc[26, 1] = True
    assert dh.coincidencias(panel)["franjas_compartidas"] == 0


def test_archivos_inciertos_no_crean_coincidencias_ni_filtran_rutas(tmp_path, mercado):
    _, t = mercado
    barras(t).to_parquet(tmp_path / "dia_15m_sip_1.parquet", index=False)
    for n in ("qqq_15m_sip_1", "qqq_15m_sip_2", "xlf_15m_sip_secreto"):
        (tmp_path / f"{n}.parquet").write_bytes(b"no es parquet")
    informe = dh.diagnosticar(tmp_path)
    series = informe["activos"]
    assert len(series) == 16
    assert series["QQQ"]["estado_a1"] == "ambiguo" and series["SPY"]["estado_a1"] == "ausente"
    assert series["DIA"]["estado_a1"] == series["XLF"]["estado_a1"] == "rechazado"
    assert informe["coincidencias"]["activos_comparables"] == []
    assert "secreto" not in json.dumps(informe)


def test_cli_repite_sin_sobrescribir_y_detecta_cambios(tmp_path, mercado):
    _, t = mercado
    spy = tmp_path / "spy_15m_sip_1.parquet"
    primera, segunda, tercera = [tmp_path / f"{i}.json" for i in range(3)]
    barras(t).to_parquet(spy, index=False)
    for a in ("QQQ", "TLT"):
        barras(t.delete(0), a).to_parquet(tmp_path / f"{a.lower()}_15m_sip_1.parquet", index=False)

    def correr(destino, *opciones):
        dh.main([str(tmp_path), "--salida", str(destino), *opciones])

    correr(primera)
    texto = primera.read_text(encoding="utf-8")
    assert "1234.56" not in texto and tmp_path.name not in texto
    informe = json.loads(texto)
    assert informe.pop("sha256_informe") == huella(informe)
    assert informe["activos"]["SPY"]["estado_a1"] == "íntegro"
    assert informe["activos"]["SPY"]["rachas"] == 0
    assert (
        informe["activos"]["SPY"]["sha256_regulares"] == sip.auditar(barras(t), "SPY")[1]["sha256"]
    )
    assert informe["coincidencias"]["por_activo"] == {"QQQ": 1, "TLT": 1, "SPY": 0}
    futuro = barras(pd.DatetimeIndex([pd.Timestamp("2022-01-01", tz="UTC")]))
    pd.concat([barras(t), futuro]).to_parquet(spy, index=False)
    correr(segunda, "--verificar", str(primera))
    assert primera.read_bytes() == segunda.read_bytes()
    with pytest.raises(FileExistsError):
        correr(primera)
    barras(t).assign(volume=41.0).to_parquet(spy, index=False)
    with pytest.raises(SystemExit, match="difiere"):
        correr(tercera, "--verificar", str(primera))
    assert primera.read_bytes() != tercera.read_bytes()
