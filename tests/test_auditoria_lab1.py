"""Pruebas de integración sin red, órdenes ni datos de licencia."""

import json
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
import pytest

from herramientas import auditar_lab1 as cli
from herramientas import integridad_sip as sip
from herramientas.evaluar_memoria_2h import evaluar
from herramientas.reparar_barras import calendario, reparar
from probable import auditoria_lab1 as a
from probable import g01, intradia
from probable import laboratorio as lab
from probable.diario_experimentos import registrar


def barras(t):
    return pd.DataFrame(
        {
            "timestamp": t,
            "symbol": "SPY",
            "open": 100.0,
            "high": 101.0,
            "low": 99.0,
            "close": 100.0,
            "volume": 10.0,
            "trade_count": 3.0,
        }
    )


@pytest.fixture
def corta():
    return barras(pd.date_range("2019-12-24 14:30", periods=14, freq="15min", tz="UTC"))


def control(b):
    return sip.auditar(b, "SPY", "2019-12-24", "2019-12-25")


def test_cierre_anticipado_no_crea_objetivos_de_postmercado(corta):
    tarde = barras(pd.date_range("2019-12-24 18:00", periods=12, freq="15min", tz="UTC"))
    b = pd.concat([corta, tarde], ignore_index=True)
    r, meta = control(b.sample(frac=1, random_state=7))
    assert len(r) == 14 and meta["fuera_sesion"] == 12
    assert meta["sha256"] == control(corta)[1]["sha256"]
    s = sip.sesion_historica(b, "2020-01-01")
    assert len(s) == 14
    assert (s.franja.shift(-8) - s.franja == 8).sum() == 6
    assert s.inicio.max().hour == 12


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("close", float("nan")),
        ("open", float("inf")),
        ("low", 101.0),
        ("high", 90.0),
        ("trade_count", 0.2),
        ("volume", 0.0),
        ("symbol", "X"),
        ("close", 0.0),
    ],
)
def test_precio_volumen_simbolo(corta, campo, valor):
    corta.loc[4, campo] = valor
    with pytest.raises(ValueError):
        control(corta)


def test_duplicados_fuera_de_rejilla_y_sesion_entera(corta):
    with pytest.raises(ValueError, match="duplicadas"):
        control(pd.concat([corta, corta.iloc[:1]]))
    with pytest.raises(ValueError, match="rejilla"):
        control(
            pd.concat(
                [
                    corta,
                    corta.iloc[-1:].assign(
                        timestamp=corta.timestamp.max() + pd.Timedelta(minutes=1)
                    ),
                ]
            )
        )
    with pytest.raises(ValueError, match="26 ausentes"):
        sip.auditar(corta, "SPY", "2019-12-23", "2019-12-25")
    with pytest.raises(ValueError, match="zona"):
        control(corta.assign(timestamp=corta.timestamp.dt.tz_localize(None)))


def test_agujero_y_reparacion_no_se_transforman_en_precio_operable(corta):
    b = corta.drop(index=6)
    with pytest.raises(ValueError, match="1 ausentes"):
        control(b)
    reparada, huecos = reparar(b)
    assert len(huecos) == reparada.sintetica.sum() == 1
    assert "sintetica" not in b
    assert not len(reparar(reparada)[1])
    with pytest.raises(ValueError, match="sintética"):
        control(reparada)
    with pytest.raises(ValueError, match="volume"):
        control(reparada.drop(columns="sintetica"))
    for datos in [reparada, reparada.drop(columns="sintetica")]:
        s = sip.sesion_historica(datos, "2020-01-01")
        assert len(s) == 13
        assert not (s.franja.shift(-8) - s.franja == 8).any()


def test_no_hereda_premarket_ni_ayer(corta):
    pre = corta.iloc[:1].assign(timestamp=corta.timestamp.min() - pd.Timedelta(minutes=15))
    ayer = barras(pd.date_range("2019-12-23 14:30", periods=26, freq="15min", tz="UTC"))
    with pytest.raises(ValueError, match="misma sesión"):
        reparar(pd.concat([ayer, pre, corta.iloc[1:]], ignore_index=True))


def test_cambio_horario_y_filtro_fisico(tmp_path, corta):
    _, rejilla = calendario("2019-03-08", "2019-03-11")
    assert (rejilla[0].hour, rejilla[26].hour) == (14, 13)
    futuro = corta.assign(timestamp=pd.Timestamp("2022-01-01", tz="UTC"), close=-1.0)
    archivo = tmp_path / "x.parquet"
    pd.concat([corta, futuro]).to_parquet(archivo, index=False)
    assert len(sip.leer(archivo)) == len(corta)
    with pytest.raises(ValueError, match="sellada"):
        evaluar(corta, hasta="2025-01-02")
    with pytest.raises(ValueError, match="fuera"):
        sip.leer_rango(archivo, "2025-01-02")


def test_primera_entrada_costos_latencia_y_referencia():
    _, t = calendario("2019-01-02", "2019-03-01")
    b = g01.sesion_regular(barras(t))
    i = int(b.index[b.sesion == b.sesion.unique()[-2]][1])
    b.loc[i, ["close", "low"]] = 95.0
    b.loc[i + 1, ["open", "low"]] = 96.0
    b.loc[i + 2, ["open", "low"]] = 98.0
    d = lab.diario(b)
    est = lab.Estrategia("x", "intradia", "caida", 0.5, 0)
    op = lab.operaciones(est, b, d, "SPY")
    assert len(op) == 1 and op.entrada_t.iloc[0] == b.disponible_desde.iloc[i]
    pnl, ref, doble, retraso, omitidas, minutos = a.contabilizar(b, d.iloc[-2:], est, op)
    assert pnl.iloc[0] == pytest.approx(a.neto(96.0, 100.0))
    assert pnl.iloc[1] == 0 and doble < pnl.sum()
    assert retraso == pytest.approx(a.neto(98.0, 100.0))
    assert ref.sum() == pytest.approx((a.neto(96.0, 100.0) + a.neto(100.0, 100.0)) / 2)
    assert minutos == 360 and omitidas == 0
    with pytest.raises(ValueError, match="incoherente"):
        a.contabilizar(b, d.iloc[-2:], est, op.assign(salida=150.0))
    b.loc[i + 2 :, "close"] = 89.0
    nueva = lab.operaciones(est, b, lab.diario(b), "SPY")
    assert nueva.entrada_t.iloc[0] == op.entrada_t.iloc[0]


def test_control_diario_respeta_duracion_y_costos():
    _, t = calendario("2019-01-07", "2019-01-14")
    b = g01.sesion_regular(barras(t))
    d = lab.diario(b)
    d.loc[d.index[3], "z"] = -3.0
    est = lab.Estrategia("x", "diaria", "z", 1.5, 1)
    op = lab.operaciones(est, b, d, "SPY")
    pnl, ref, _, _, _, minutos = a.contabilizar(b, d, est, op)
    assert minutos == 72 * 60 and pnl.sum() < 0
    pd.testing.assert_series_equal(pnl, ref)


def test_futuro_no_cambia_un_pliegue_ni_crea_posiciones_entre_anios():
    _, t = calendario("2016-12-01", "2018-01-12")
    b = g01.sesion_regular(barras(t))
    ultimo = b.index[b.timestamp.dt.year == 2017][-1]
    b.loc[ultimo, ["low", "close"]] = 90.0
    previo, filas, panel = a.pliegue(b, 2018)
    assert previo["historia_hasta"] < previo["inicio"]
    assert panel.index.min().year == 2018
    assert any(f["operaciones"] > 0 for f in filas)
    extra = b.iloc[-26:].copy()
    extra.timestamp += pd.Timedelta(days=365)
    extra.close = 999.0
    nuevo, otros, despues = a.pliegue(pd.concat([b, extra]), 2018)
    assert (previo, filas) == (nuevo, otros)
    pd.testing.assert_frame_equal(panel, despues)


def test_familia_con_efectivo_y_bootstrap_repetible():
    datos = pd.DataFrame(np.random.default_rng(12).normal(size=(100, 3)), columns=list("abc"))
    datos["caja"] = 0.0
    p = a.inferencia(datos)
    assert p == a.inferencia(datos) and set(p) == set("abc")
    assert all(0 <= v["p_bruto"] <= v["p_max_t"] <= 1 for v in p.values())
    assert a.inferencia(datos[["caja"]]) == {}
    with pytest.raises(ValueError):
        a.inferencia(datos.assign(a=np.nan))


def test_memoria_no_ve_retorno_antes_de_vencer():
    hora = pd.Timestamp("2019-01-08 10:00", tz="America/New_York")
    memoria = intradia.MemoriaEscala(np.arange(10))
    memoria.registrar(hora, 0.07, 0.01)
    memoria.ajuste(hora + pd.Timedelta(minutes=105))
    assert not memoria.vencidos
    memoria.ajuste(hora + pd.Timedelta(minutes=120))
    assert memoria.vencidos == pytest.approx([7.0])


def test_diario_apendice_y_discrepancia(tmp_path):
    db = tmp_path / "a.sqlite"

    def corrida(valor):
        with registrar(db, {"hipotesis": "X"}) as i:
            i.fijar({"semilla": 1})
            return i.terminar({"neto": valor})

    assert corrida(-1) == "primera" and corrida(-1) == "idéntica"
    with pytest.raises(ValueError, match="difiere"):
        corrida(2)
    with closing(sqlite3.connect(db)) as con:
        filas = con.execute("select fase,contenido from eventos order by n").fetchall()
        assert [json.loads(v)["neto"] for f, v in filas if f == "resultado"] == [-1, -1]
        assert [f for f, _ in filas][-2:] == ["divergencia", "fallo"]
        for sql in ("delete from eventos", "update eventos set contenido='otro'"):
            with pytest.raises(sqlite3.IntegrityError):
                con.execute(sql)


def test_fallo_integridad_se_conserva(tmp_path, corta):
    db = tmp_path / "local.sqlite"
    ruta = tmp_path / "datos.parquet"
    corta.to_parquet(ruta)
    with pytest.raises(ValueError, match="ausentes"):
        cli.ejecutar(ruta, db)
    with closing(sqlite3.connect(db)) as con:
        assert con.execute("select fase from eventos order by n").fetchall() == [
            ("inicio",),
            ("fallo",),
        ]


def test_carpeta_no_oculta_faltantes_ni_escoge_una_copia(tmp_path, corta):
    for nombre in ("spy_15m_sip_1", "spy_15m_sip_2", "qqq_15m_sip_3", "dia_15m_iex_4"):
        corta.to_parquet(tmp_path / (nombre + ".parquet"))
    informe = sip.revisar_carpeta(tmp_path)
    assert len(informe) == 16
    assert informe["SPY"]["estado"] == "ambiguo"
    assert informe["DIA"]["estado"] == "ausente"
    assert informe["QQQ"]["estado"] == "rechazado"


def test_referencia_externa_modificada_y_salida_preexistente(tmp_path, monkeypatch):
    monkeypatch.setattr(sip, "leer", lambda ruta: None)
    monkeypatch.setattr(sip, "auditar", lambda b, s: (None, {"sha256": "muestra"}))
    monkeypatch.setattr(cli, "calcular", lambda b: {"neto": -1})
    ruta = tmp_path / "x.parquet"
    db = tmp_path / "diario.sqlite"
    ref = tmp_path / "control.json"
    _, paquete = cli.ejecutar(ruta, db, salida=ref)
    assert cli.ejecutar(ruta, db, verificar=ref)[0] == "idéntica"
    with pytest.raises(FileExistsError):
        cli.ejecutar(ruta, db, salida=ref)
    paquete["resultado"]["neto"] = 1
    ref.write_text(json.dumps(paquete), encoding="utf-8")
    with pytest.raises(ValueError, match="referencia"):
        cli.ejecutar(ruta, db, verificar=ref)


def test_motor_lab1_bloquea_relleno_y_salto_a_otra_vela(corta):
    for indice in (0, 5, 13):
        with pytest.raises(ValueError, match="incompleta"):
            lab.diario(g01.sesion_regular(corta.drop(index=indice)))
    r, _ = reparar(corta.drop(index=5))
    with pytest.raises(ValueError, match="sintéticas"):
        lab.diario(g01.sesion_regular(r))
    with pytest.raises(ValueError, match="relleno"):
        lab.diario(g01.sesion_regular(r.drop(columns="sintetica")))


def test_referencia_publicada_coherente_sin_necesitar_parquet():
    from probable.diario_experimentos import huella

    ruta = cli.RAIZ / "coordinacion" / "A1_resultados.json"
    paquete = json.loads(ruta.read_text(encoding="utf-8"))
    protocolo = paquete["manifiesto"]
    assert huella(protocolo) == paquete["clave"]
    assert huella(paquete["resultado"]) == paquete["sha_resultado"]
    balance = paquete["resultado"]["lab1"]
    n = balance["sesiones"]
    assert sum(c["sesiones"] for c in balance["cortes"]) == n
    assert all(c["historia_hasta"] < c["inicio"] <= c["fin"] for c in balance["cortes"])
    anuales = pd.DataFrame(balance["anuales"])
    assert not anuales.duplicated(["estrategia", "anio"]).any()
    assert {r["nombre"] for r in protocolo["reglas"]} == {r["estrategia"] for r in balance["total"]}
    for r in balance["total"]:
        grupo = anuales.loc[anuales.estrategia == r["estrategia"]]
        assert sorted(grupo.anio) == protocolo["anios"]
        assert grupo.operaciones.sum() == r["operaciones"]
        assert r["doble_pb"] <= r["neto_pb"]
        assert r["exceso_pb"] == pytest.approx(r["neto_pb"] - r["equivalente_pb"])
        for columna in ("neto", "equivalente", "doble", "retraso"):
            assert grupo[columna].sum() * 1e4 / n == pytest.approx(r[columna + "_pb"])
        if r["p_max_t"] is not None:
            assert 0 <= r["p_bruto"] <= r["p_max_t"] <= 1
