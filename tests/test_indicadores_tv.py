"""Fórmulas de Pine, indicadores de TradingView y reglas de la guía (LAB-85)."""

import numpy as np
import pandas as pd
import pytest

from herramientas import comparar_tv, lab85
from probable import indicadores_tv as tv
from probable import pine
from probable import reglas_tv as rg


def velas(n: int = 1500, semilla: int = 1, sigma: float = 0.01) -> pd.DataFrame:
    rng = np.random.default_rng(semilla)
    c = 100 * np.exp(np.cumsum(rng.normal(0, sigma, n)))
    o = np.r_[100, c[:-1]] * (1 + rng.normal(0, sigma / 5, n))
    h = np.maximum(o, c) * (1 + rng.random(n) * sigma / 2)
    lo = np.minimum(o, c) * (1 - rng.random(n) * sigma / 2)
    t = pd.date_range("2020-01-02 09:30", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c, "volume": 1.0}, index=t)


def plano(precios: list[tuple[float, float, float, float]]) -> pd.DataFrame:
    return pd.DataFrame(precios, columns=["open", "high", "low", "close"], dtype=float)


def avisos(n: int, marcas: dict[int, int], linea: float = np.nan) -> pd.DataFrame:
    s = pd.Series(0, index=range(n))
    for i, d in marcas.items():
        s[i] = d
    return pd.DataFrame({"aviso": s, "linea": float(linea)})


# ---------------- fórmulas, a mano ----------------

def test_ema_y_rma_arrancan_con_la_media_simple():
    x = pd.Series([1.0, 2, 3, 7])
    assert pine.ema(x, 3).tolist()[2:] == [2.0, 4.5]  # 2 + (7 − 2)·2/4
    assert pine.rma(x, 3).tolist()[2:] == pytest.approx([2.0, 2 + 5 / 3])
    assert pine.ema(x, 3).iloc[:2].isna().all()


def test_media_recursiva_salta_los_vacios_del_inicio():
    x = pd.Series([np.nan, np.nan, 1.0, 2, 3, 7])
    assert pine.ema(x, 3).tolist()[4:] == [2.0, 4.5]


def test_wma_stdev_y_linreg():
    x = pd.Series([1.0, 2, 4])
    assert pine.wma(x, 3).iloc[-1] == pytest.approx((1 + 4 + 12) / 6)
    assert pine.stdev(x, 3).iloc[-1] == pytest.approx(np.std([1, 2, 4]))  # divide entre n
    y = velas(80).close
    b, a = np.polyfit(range(20), y.iloc[-20:], 1)
    assert pine.linreg(y, 20).iloc[-1] == pytest.approx(a + b * 19)


def test_rsi_extremos_y_valor():
    assert pine.rsi(pd.Series(np.arange(1.0, 40)), 14).iloc[-1] == 100
    x = pd.Series([10.0, 11, 10, 12])  # subidas 1, 0, 2; bajadas 0, 1, 0
    assert pine.rsi(x, 3).iloc[-1] == pytest.approx(75)


def test_cruce_cuenta_la_igualdad_de_la_vela_anterior():
    a, b = pd.Series([1.0, 2, 3]), pd.Series([2.0, 2, 2])
    assert pine.crossover(a, b).tolist() == [False, False, True]
    assert pine.crossunder(-a, -b).tolist() == [False, False, True]


def test_supertrend_igual_a_la_receta_vela_por_vela():
    """Segunda versión, escrita paso a paso con ATR de Wilder, contra la del módulo."""
    b = velas(400)
    h, lo, c = b.high.tolist(), b.low.tolist(), b.close.tolist()
    rangos = [h[0] - lo[0]] + [max(h[i] - lo[i], abs(h[i] - c[i - 1]), abs(lo[i] - c[i - 1])) for i in range(1, 400)]
    atr, sup, inf, st, d = None, None, None, None, []
    for i in range(400):
        if i < 9:
            d.append(0)
            continue
        atr = sum(rangos[:10]) / 10 if i == 9 else (atr * 9 + rangos[i]) / 10
        m = (h[i] + lo[i]) / 2
        s, f = m + 3 * atr, m - 3 * atr
        if i > 9:
            f = f if f > inf or c[i - 1] < inf else inf
            s = s if s < sup or c[i - 1] > sup else sup
            alcista = c[i] > s if st == sup else c[i] >= f
        else:
            alcista = False
        sup, inf = s, f
        st = f if alcista else s
        d.append(-1 if alcista else 1)
    linea, direccion = pine.supertrend(b.high, b.low, b.close)
    assert direccion.tolist() == d
    assert linea.iloc[-1] == pytest.approx(st)
    assert {-1, 1} <= set(d)


# ---------------- indicadores ----------------

@pytest.mark.parametrize("nombre", list(tv.INDICADORES))
def test_indicador_avisa_a_los_dos_lados_y_no_mira_adelante(nombre):
    b = velas(1500)
    todo = tv.calcular(nombre, b)
    assert {1, -1} <= set(todo.aviso)
    corto = tv.calcular(nombre, b.iloc[:900])
    pd.testing.assert_frame_equal(todo.iloc[:900], corto)


def test_giros_ignora_los_neutros_y_el_primer_estado():
    assert tv.giros(pd.Series([0, 1, 0, 1, -1, 0, 1])).tolist() == [0, 0, 0, 0, -1, 0, 1]


@pytest.mark.parametrize("nombre", ["supertrend", "ut_bot"])
def test_la_linea_queda_del_lado_del_stop(nombre):
    b = velas(1500)
    s = tv.calcular(nombre, b)
    a = s.loc[s.aviso != 0]
    assert (((b.close.loc[a.index] - a.linea) * a.aviso) > 0).all()


def test_si_la_linea_queda_del_lado_malo_el_stop_es_el_extremo_de_diez_velas():
    """Pasa de verdad en Chandelier Exit cuando el giro es brusco."""
    b = plano([(100, 101 + i, 90 - i, 100) for i in range(12)])
    linea = pd.Series(105.0, index=b.index)
    assert rg.nivel_stop(b, 1, linea).iloc[-1] == b.low.iloc[-10:].min()
    assert rg.nivel_stop(b, -1, linea).iloc[-1] == 105


# ---------------- reglas de la guía ----------------

def test_entra_en_la_apertura_siguiente_y_el_aviso_contrario_da_vuelta():
    b = plano([(10, 10, 10, 10), (10, 11, 10, 11), (12, 12, 12, 12), (13, 13, 13, 13), (14, 14, 14, 14)])
    r, ops = rg.operar(b, avisos(5, {0: 1, 2: -1}), 0.0, rg.SIN_REGLAS, calentamiento=0)
    assert ops[["entra", "sale", "lado", "motivo"]].to_numpy().tolist() == [[1, 3, 1, "giro"], [3, 4, -1, "fin"]]
    assert ops.neto.tolist() == pytest.approx([0.3, -1 / 13])
    assert r.sum() == pytest.approx(0.3 - 1 / 13)


def test_stop_y_tamano_arriesgan_medio_por_ciento():
    b = plano([(100, 100, 100, 100), (100, 101, 97, 98), (98, 98, 98, 98)])
    r, ops = rg.operar(b, avisos(3, {0: 1}, linea=98), 0.0, rg.GUIA, calentamiento=0)
    assert ops.motivo.tolist() == ["stop"]
    assert ops.peso.iloc[0] == pytest.approx(0.25)
    assert r.sum() == pytest.approx(-0.005)


@pytest.mark.parametrize(("lado", "entra", "stop"), [(1, 110, 98), (-1, 90, 102)])
def test_el_tamano_sale_del_precio_de_entrada_aunque_abra_con_salto(lado, entra, stop):
    b = plano([(100, 100, 100, 100), (entra, max(entra, stop), min(entra, stop), stop), (stop, stop, stop, stop)])
    r, _ = rg.operar(b, avisos(3, {0: lado}, linea=stop), 0.0, rg.GUIA, calentamiento=0)
    assert r.sum() == pytest.approx(-rg.RIESGO)


def test_si_abre_pasado_el_stop_sale_en_la_apertura_y_pierde_mas():
    b = plano([(100, 100, 100, 100), (100, 100, 99, 99), (90, 91, 89, 90)])
    _, ops = rg.operar(b, avisos(3, {0: 1}, linea=98), 0.0, rg.SOLO_STOP, calentamiento=0)
    assert ops.neto.iloc[0] == pytest.approx(-0.10)


def test_no_abre_si_la_apertura_ya_paso_el_stop():
    b = plano([(100, 100, 100, 100), (97, 98, 96, 97), (97, 97, 97, 97)])
    r, ops = rg.operar(b, avisos(3, {0: 1}, linea=98), 0.0, rg.GUIA, calentamiento=0)
    assert ops.empty and (r == 0).all()


def test_no_suma_a_una_posicion_abierta_y_nunca_apalanca():
    b = plano([(100, 100, 100, 100)] * 5)
    _, ops = rg.operar(b, avisos(5, {0: 1, 1: 1, 2: 1}, linea=99.9), 0.0, rg.GUIA, calentamiento=0)
    assert len(ops) == 1 and ops.peso.iloc[0] == rg.TOPE


def test_costo_se_paga_por_mitades_segun_el_tamano():
    b = plano([(100, 100, 100, 100)] * 4)
    r, _ = rg.operar(b, avisos(4, {0: 1}, linea=98), 0.002, rg.GUIA, calentamiento=0)
    assert r.tolist() == pytest.approx([0, -0.00025, 0, -0.00025])


def test_respeta_las_velas_de_arranque():
    b = plano([(100, 100, 100, 100)] * 6)
    _, ops = rg.operar(b, avisos(6, {1: 1, 4: -1}), 0.0, rg.SIN_REGLAS, calentamiento=3)
    assert ops.vela.tolist() == [4]


@pytest.mark.parametrize("modo", [rg.GUIA, rg.SOLO_STOP, rg.SIN_REGLAS])
@pytest.mark.parametrize("nombre", list(tv.INDICADORES))
def test_la_suma_por_vela_cuadra_con_las_operaciones(modo, nombre):
    b = velas(3000, semilla=3)
    r, ops = rg.operar(b, tv.calcular(nombre, b), 0.0003, modo)
    assert len(ops) > 3
    assert r.sum() == pytest.approx((ops.peso * ops.neto).sum())
    assert (ops.entra.to_numpy()[1:] >= ops.sale.to_numpy()[:-1]).all()


def test_con_precios_al_azar_nadie_gana():
    """Camino fino dentro de cada vela: ni el stop ni el tamaño pueden fabricar ganancias (control de LAB-85)."""
    rng = np.random.default_rng(3)
    p = np.cumsum(rng.normal(-0.01**2 / 2 / 400, 0.01 / 20, 6000 * 400)).reshape(6000, 400)
    c = 100 * np.exp(p[:, -1])
    o = np.r_[100, c[:-1]]
    b = pd.DataFrame({"open": o, "high": np.maximum(100 * np.exp(p.max(1)), o), "low": np.minimum(100 * np.exp(p.min(1)), o), "close": c})
    for modo in (rg.GUIA, rg.SOLO_STOP, rg.SIN_REGLAS):
        r = sum(rg.operar(b, tv.calcular(n, b), 0.0, modo)[0] for n in tv.INDICADORES)
        assert abs(r.mean() / r.std() * np.sqrt(len(r))) < 3


# ---------------- comparador ----------------

def test_comparador_encuentra_la_diferencia_y_la_que_falta(tmp_path, capsys):
    b = velas(1500)
    v = b.reset_index(names="time")
    v["time"] = v.time.astype("datetime64[s, UTC]").astype("int64")  # segundos Unix, como exporta TradingView
    v.to_csv(tmp_path / "velas.csv", index=False)
    nuestros = tmp_path / "n.csv"
    assert comparar_tv.main(["supertrend", str(tmp_path / "velas.csv"), "--guardar", str(nuestros)]) == 0
    assert comparar_tv.main(["supertrend", str(tmp_path / "velas.csv"), "--avisos", str(nuestros)]) == 0
    assert "100.0 %" in capsys.readouterr().out
    d = pd.read_csv(nuestros)
    d.loc[0, "dir"] *= -1
    d.drop(index=len(d) - 1).to_csv(nuestros, index=False)
    assert comparar_tv.main(["supertrend", str(tmp_path / "velas.csv"), "--avisos", str(nuestros)]) == 1
    n = len(d)
    assert f"Coinciden {n - 2} " in capsys.readouterr().out


# ---------------- estudio ----------------

def test_quince_deja_solo_la_sesion_regular_y_respeta_el_sello():
    t = pd.to_datetime(["2024-12-31 13:00", "2024-12-31 14:30", "2024-12-31 20:45", "2024-12-31 21:00", "2025-01-02 14:30"], utc=True)
    b = pd.DataFrame({"timestamp": t, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0})
    assert [x.strftime("%H:%M") for x in lab85.quince(b).index] == ["09:30", "15:45"]


def test_mejora_detecta_un_modo_mejor():
    f = pd.date_range("2016-01-01", "2024-12-31", freq="B")
    ruido = pd.Series(np.random.default_rng(0).normal(0, 0.01, len(f)), index=f)
    c = {"x": {"a": ruido + 0.002, "b": ruido}}
    assert lab85.mejora(c, "a", "b")["p"] < 0.01
    assert lab85.mejora(c, "b", "a")["p"] > 0.9


def test_tramo_con_stop():
    b = plano([(100, 100, 100, 100), (100, 101, 97, 98), (98, 103, 98, 103)])
    assert lab85.tramo_con_stop(b, 0, 2, 1, 97.5) == (pytest.approx(-0.025), True)
    assert lab85.tramo_con_stop(b, 0, 2, 1, 90) == (pytest.approx(0.03), False)


def test_serie_del_examen_va_en_pb_y_respeta_el_sello():
    x = pd.Series([1.0, 0.0001, -0.0002, 1.0], index=pd.to_datetime(["2015-12-31", "2016-01-04", "2024-12-31", "2025-01-02"]))
    assert lab85.para_examen("a", "b", x)["diario"] == {"2016-01-04": 1.0, "2024-12-31": -2.0}
