from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from herramientas import labtm1, labtm2
from herramientas import mercados as hm
from probable import mercados as mk

AHORA = datetime(2026, 12, 29, 16, 2, tzinfo=UTC)


def _velas(n=500, semilla=1, vol=0.01, deriva=0.0, fin=AHORA, precio=100.0):
    r = np.random.default_rng(semilla).normal(deriva, vol, n)
    c = precio * np.exp(np.cumsum(r))
    t = pd.date_range(end=pd.Timestamp(fin).floor("30min") - pd.Timedelta(minutes=30), periods=n, freq="30min")
    return pd.DataFrame({"timestamp": t, "open": np.append(precio, c[:-1]), "high": c * 1.002, "low": c * 0.998, "close": c})


class Alpaca:
    """Cuenta falsa: llena todo al precio que se le diga y rechaza lo que Alpaca rechaza."""

    def __init__(self, precios, posiciones=None, llena=1.0, solo_limite=False):
        self.p, self.pos, self.llena, self.ordenes, self.solo_limite = precios, dict(posiciones or {}), llena, {}, solo_limite

    def submit_order(self, r):
        q = float(r.qty) * (1 if r.side.value == "buy" else -1)
        if self.pos.get(r.symbol, 0.0) + q < -1e-9:
            raise RuntimeError("insufficient qty")
        llena = 0.0 if self.solo_limite and r.type.value == "market" else self.llena
        q *= llena
        self.pos[r.symbol] = self.pos.get(r.symbol, 0.0) + q
        i = f"o{len(self.ordenes)}"
        self.ordenes[i] = SimpleNamespace(id=i, filled_at=True if q else None, canceled_at=None, qty=r.qty, filled_qty=abs(q), filled_avg_price=self.p[r.symbol], symbol=r.symbol)
        return self.ordenes[i]

    def get_order_by_id(self, i):
        return self.ordenes[i]

    def cancel_order_by_id(self, i):
        self.ordenes[i].canceled_at = True


@pytest.fixture(autouse=True)
def rapido(monkeypatch):
    monkeypatch.setattr(hm.time, "sleep", lambda s: None)


def test_universo_deja_fuera_las_atadas_al_dolar_y_separa_memecoins():
    u = mk.universo(["BTC/USD", "PEPE/USD", "USDC/USD", "ETH/BTC", "SOL/USDT", "PAXG/USD"])
    assert u["BTC/USD"] == "coins" and u["PEPE/USD"] == "memecoins" and u["TLT"] == "bonos"
    assert not {"USDC/USD", "ETH/BTC", "SOL/USDT", "PAXG/USD"} & set(u)
    assert sum(mk.PARTES.values()) == pytest.approx(1) and set(u.values()) == set(mk.PARTES)


def test_las_lecturas_no_miran_el_futuro():
    a = _velas(600)
    b = a.copy()
    b.loc[500:, ["high", "close"]] *= 1.3
    for n in mk.PLAZOS.values():
        x, y = (mk.leer(v.high.to_numpy(), v.close.to_numpy(), n) for v in (a, b))
        for k in mk.LECTURAS:
            assert (x["entra"][k][:500] == y["entra"][k][:500]).all() and (x["sale"][k][:500] == y["sale"][k][:500]).all()
            assert x["entra"][k].any()


def test_lo_que_se_lee_en_vivo_es_lo_mismo_que_en_la_historia():
    v = _velas(900)
    for n in mk.PLAZOS.values():
        todo = mk.leer(v.high.to_numpy(), v.close.to_numpy(), n)
        cola = mk.leer(v.high.to_numpy()[-mk.HISTORIA:], v.close.to_numpy()[-mk.HISTORIA:], n)
        for k in mk.LECTURAS:
            assert todo["entra"][k][-1] == cola["entra"][k][-1] and todo["sale"][k][-1] == cola["sale"][k][-1]
        assert todo["normal"][-1] == pytest.approx(cola["normal"][-1])


def test_no_entra_si_el_objetivo_no_paga_el_costo():
    assert not mk.paga(0.005, 0.0035) and mk.paga(0.03, 0.0035)
    assert not mk.paga(float("nan"), 0.0002)


def test_simular_respeta_objetivo_freno_tope_y_costo():
    n, c = 4, np.array([100.0, 100, 100, 104, 104, 104])
    entra = np.array([True] + [False] * 5)
    sin = np.zeros(6, bool)
    ejecuta = np.append(c[1:], np.nan)
    (t0, t1, neto), = mk.simular(entra, sin, np.full(6, 0.02), c, ejecuta, n, 0.001)
    assert (t0, t1) == (0, 3) and neto == pytest.approx(1.04 * 0.999 / 1.001 - 1)
    muchas = mk.simular(np.ones(60, bool), np.zeros(60, bool), np.full(60, 0.5), np.full(60, 100.0), np.append(np.full(59, 100.0), np.nan), 13, 0.0)
    vivas = [sum(a <= t < b for a, b, _ in muchas) for t in range(60)]
    assert max(vivas) == mk.POR_LECTURA


def _uno(s="BTC/USD"):
    return {s: "coins" if mk.es_cripto(s) else "EE. UU."}


def test_abre_varias_a_la_vez_y_cada_una_con_su_porque(monkeypatch):
    v = _velas(500, deriva=0.003)  # sube sin parar: varias lecturas a la vez
    v.loc[v.index[-1], ["high", "close"]] *= 1.05  # y en la última vela rompe su máximo
    ops: list[dict] = []
    monkeypatch.setattr(mk, "PARTES", {"coins": 0.15})
    _, nuevas = hm.decidir(ops, _uno(), {"BTC/USD": v}, {}, {}, 100_000, AHORA, False, True)
    reales = [o for o in nuevas if not o.get("control")]
    assert len(reales) >= 3 and {"presencia"} < {o["lectura"] for o in reales}
    assert all(o["porque"] for o in reales)
    assert all(o["freno"] < o["precio"] < o["objetivo"] and o["vence"] for o in reales if o["lectura"] != "presencia")
    # Con la tabla de tiempos entra en lo mismo y, además, anota cuánto suele tardar y qué tan probable es llegar.
    clases = {f"{x}|{p}": {"p": {"objetivo": 0.3, "freno": 0.4}, "velas_objetivo": [3, 7, 9]} for x in mk.LECTURAS for p in mk.PLAZOS}
    _, con = hm.decidir(ops, _uno(), {"BTC/USD": v}, {}, {}, 100_000, AHORA, False, True, clases=clases)
    assert [(o["lectura"], o.get("vence"), o["cantidad"]) for o in con] == [(o["lectura"], o.get("vence"), o["cantidad"]) for o in nuevas]
    assert all((o["tarda"], o["p_objetivo"], o["p_freno"]) == (7, 0.3, 0.4) for o in con if o["lectura"] in mk.LECTURAS)
    assert not any("tarda" in o for o in nuevas)
    _, otra = hm.decidir([*ops, *nuevas], _uno(), {"BTC/USD": v}, {}, {}, 100_000, AHORA, False, True)
    assert not [o for o in otra if not o.get("control")]  # la misma vela no repite


def test_bolsa_cerrada_o_datos_viejos_no_operan():
    v = _velas(500, deriva=0.003)
    assert hm.decidir([], _uno("SPY"), {"SPY": v}, {}, {}, 1e5, AHORA, False, True) == ([], [])
    vieja = _velas(500, deriva=0.003, fin=AHORA - timedelta(hours=5))
    assert hm.decidir([], _uno(), {"BTC/USD": vieja}, {}, {}, 1e5, AHORA, True, True) == ([], [])


def test_frenado_no_abre_pero_si_cierra():
    v = _velas(500)
    o = {"id": "a", "simbolo": "BTC/USD", "grupo": "coins", "lectura": "ruptura", "plazo": "corta", "vela": v.timestamp.iloc[-40].isoformat(),
         "precio": 100.0, "objetivo": 1e9, "freno": 0.0, "vence": 26, "cantidad": 1.0, "usd_entrada": 100.0, "abierta": "x", "cerrada": None}
    cierran, nuevas = hm.decidir([o], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, False)
    assert cierran[0][0] is o and "plazo" in cierran[0][1]
    assert not [x for x in nuevas if not x.get("control")]


def test_nunca_pasa_del_tope(monkeypatch):
    v = _velas(500, deriva=0.003)
    monkeypatch.setattr(mk, "TOPE", 0.03)
    _, nuevas = hm.decidir([], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, True)
    assert sum(o["usd_entrada"] for o in nuevas if not o.get("control")) <= 3000


def test_el_cerebro_pesa_y_abre_lo_que_voto():
    assert mk.confianza({}, "ruptura", "corta", "coins", 1) > mk.confianza({}, "ruptura", "corta", "coins", 0) > mk.confianza({}, "ruptura", "corta", "coins", -1)
    v = _velas(500)
    _, nuevas = hm.decidir([], _uno("SPY"), {"SPY": v}, {"SPY": (1, "COMPRAR", "2026-12-30")}, {}, 1e5, AHORA, True, True)
    assert [o["sale_el"] for o in nuevas if o["lectura"] == "cerebro"] == ["2026-12-30"]


def test_aprende_de_lo_que_gana_y_pierde():
    def ops(pb):
        return [{"lectura": "ruptura", "plazo": "corta", "grupo": "coins", "cerrada": f"2027-{m:02}-{d:02}T10:00:00", "neto_pb": pb}
                for m in range(1, 4) for d in range(1, 28)]
    gana, pierde = (mk.confianza(mk.memoria(ops(x)), "ruptura", "corta", "coins", 0) for x in (30.0, -80.0))
    assert pierde < 0.5 and 1 < gana <= 1.75


def _op(q, **k):
    return {"id": "n", "simbolo": "BTC/USD", "grupo": "coins", "lectura": "ruptura", "plazo": "corta", "precio": 100.0, "objetivo": 110.0, "freno": 95.0,
            "cantidad": q, "usd_entrada": 100 * q, "abierta": "a", "cerrada": None, **k}


def _ejecutar(cli, ops, cierran, nuevas, sobra=None):
    return hm.ejecutar(cli, ops, cierran, nuevas, sobra or {}, _uno(), {"BTC/USD": {"minimo": 0, "paso": 1e-6}}, {}, {"BTC/USD": 100.0}, AHORA)


def test_una_sola_orden_por_activo_y_el_libro_iguala_a_la_cuenta():
    vieja, cli = _op(2.0), Alpaca({"BTC/USD": 102.0}, {"BTC/USD": 2.0})
    ops = [vieja]
    _ejecutar(cli, ops, [(vieja, "tocó su freno")], [_op(5.0)])
    assert len(cli.ordenes) == 1 and cli.pos["BTC/USD"] == pytest.approx(5.0)
    assert mk.en_libro(ops) == {"BTC/USD": pytest.approx(5.0)}
    assert vieja["neto_pb"] == pytest.approx(1e4 * (1.02 * 0.9975 / 1.0025 - 1), abs=0.1)
    assert ops[1]["precio"] == 102.0 and ops[1]["objetivo"] == pytest.approx(112.2)


def test_llenado_a_medias_y_rechazo_no_descuadran():
    ops, cli = [], Alpaca({"BTC/USD": 100.0}, llena=0.4)
    _ejecutar(cli, ops, [], [_op(5.0)])
    assert mk.en_libro(ops)["BTC/USD"] == pytest.approx(cli.pos["BTC/USD"]) == 2.0
    vieja = _op(3.0)
    assert "rechazó" in _ejecutar(Alpaca({"BTC/USD": 100.0}), [vieja], [(vieja, "x")], [])[0]
    assert vieja["cerrada"] is None


def test_venta_a_medias_cierra_solo_lo_vendido():
    vieja, cli = _op(4.0), Alpaca({"BTC/USD": 100.0}, {"BTC/USD": 5.0}, llena=0.5)
    ops = [vieja]
    _ejecutar(cli, ops, [(vieja, "x")], [], {"BTC/USD": 1.0})  # vende 4 suyas y 1 que sobraba: se llena la mitad
    assert vieja["cerrada"] is None and vieja["cantidad"] == pytest.approx(2.0)
    assert ops[1]["cerrada"] and ops[1]["cantidad"] == pytest.approx(2.0)
    _, sobra = mk.conciliar(ops, cli.pos)
    assert sobra == {"BTC/USD": pytest.approx(0.5)}
    cli.llena, cli.p["BTC/USD"] = 1.0, 90.0
    _ejecutar(cli, ops, [(vieja, "x")], [], sobra)
    assert cli.pos["BTC/USD"] == pytest.approx(0) and not mk.abiertas(ops)
    assert (ops[1]["precio_salida"], vieja["precio_salida"]) == (100.0, 90.0)  # cada parte, con su venta de verdad


def test_venta_a_medias_con_una_entrada_deja_el_libro_igual_a_la_cuenta():
    vieja, cli = _op(4.0), Alpaca({"BTC/USD": 100.0}, {"BTC/USD": 4.0}, llena=0.5)
    ops = [vieja]
    _ejecutar(cli, ops, [(vieja, "x")], [_op(1.0)])
    assert mk.en_libro(ops) == pytest.approx(cli.pos)


def test_la_senal_del_cerebro_sale_antes_del_cierre_aunque_cierre_temprano():
    def toca(*a):
        return hm._ya_toca_salir("2026-11-27", datetime(*a, tzinfo=hm.NY))  # viernes tras Acción de Gracias: cierra a las 13:00
    assert not toca(2026, 11, 27, 11, 32) and toca(2026, 11, 27, 12, 2) and toca(2026, 11, 30, 9, 32)
    assert not hm._ya_toca_salir("2026-12-30", datetime(2026, 12, 30, 14, 32, tzinfo=hm.NY))
    assert hm._ya_toca_salir("2026-12-30", datetime(2026, 12, 30, 15, 2, tzinfo=hm.NY))


def test_conciliar_achica_por_la_comision_y_anula_lo_que_no_llego():
    ops = [_op(1.0), _op(1.0)]
    assert mk.conciliar(ops, {"BTC/USD": 1.995}) == ([], {})
    assert mk.en_libro(ops)["BTC/USD"] == pytest.approx(1.995)
    avisos, _ = mk.conciliar(ops, {})
    assert avisos and not mk.abiertas(ops)


def test_el_control_no_manda_ordenes():
    cli, ops = Alpaca({"BTC/USD": 100.0}), []
    _ejecutar(cli, ops, [], [_op(1.0, control=True)])
    assert not cli.ordenes and len(ops) == 1 and not mk.en_libro(ops)
    _ejecutar(cli, ops, [(ops[0], "x")], [])
    assert not cli.ordenes and ops[0]["neto_pb"] < 0


def test_se_niega_a_usar_la_cuenta_de_siempre(monkeypatch):
    for k in ("ALPACA_MERCADOS_API_KEY", "ALPACA_MERCADOS_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert hm.cuenta_aparte() is None
    for k, v in {"ALPACA_MERCADOS_API_KEY": "PKB", "ALPACA_MERCADOS_SECRET_KEY": "x", "ALPACA_API_KEY": "PKA", "ALPACA_SECRET_KEY": "x"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(hm, "_cliente", lambda k, s: SimpleNamespace(get_account=lambda: SimpleNamespace(account_number="1")))
    with pytest.raises(RuntimeError, match="misma cuenta"):
        hm.cuenta_aparte()
    monkeypatch.undo()
    with pytest.raises(RuntimeError, match="paper"):
        hm._cliente("AKREAL", "x")


def test_informe_cuenta_por_mercado_y_razon():
    a, b = _op(1.0), _op(1.0, control=True)
    mk.cerrar(a, 110.0, AHORA.isoformat(), "llegó a su objetivo", 0.0035)
    d = {"inicio": {"fecha": AHORA.isoformat(), "valor": 1000.0, "spy": 700.0}, "ops": [a, b], "valor": []}
    t = hm.informe(d, _uno(), 1010.0, 707.0, [], AHORA)
    assert "Va perdiendo US$ 10.00" in hm.informe(d, _uno(), 990.0, 707.0, [], AHORA)
    assert "Va ganando US$ 10.00" in t and "ruptura corta" in t and "moneda al aire" in t and "simulado" in t


def test_con_precios_al_azar_que_suben_la_prueba_no_ve_ventaja():
    xs = []
    for k in range(6):
        v = _velas(9000, semilla=k, vol=0.006, deriva=0.0002, fin=datetime(2022, 7, 10, tzinfo=UTC))
        xs.append(labtm1.operaciones("BTC/USD", "coins", v, 0.0, vueltas=5))
    o = pd.concat(xs)
    r = labtm1.resumir(o)
    error = 1e4 * o.loc[o.vuelta == 0].neto.std() / np.sqrt(r["n"] / 8)  # las lecturas se pisan: menos casos de los que parece
    assert r["n"] > 300 and abs(r["neto"] - r["copia"]) < 3 * error


def test_una_pasada_entera_guarda_informa_y_no_repite(tmp_path, monkeypatch):
    for k in ("LIBRO", "INFORME", "MEDIDO"):
        monkeypatch.setattr(hm, k, tmp_path / k.lower())
    ahora = datetime.now(UTC)
    vs = {s: _velas(500, semilla=i, deriva=0.003, fin=ahora) for i, s in enumerate(("BTC/USD", "PEPE/USD", "SPY"))}
    cli = Alpaca({s: float(v.close.iloc[-1]) for s, v in vs.items()})
    cli.get_clock = lambda: SimpleNamespace(is_open=False)
    cli.get_account = lambda: SimpleNamespace(equity="100000", cash="100000")
    cli.get_all_positions = lambda: [SimpleNamespace(symbol=s.replace("/", ""), qty=str(q)) for s, q in cli.pos.items() if q]
    cli.get_orders = list
    monkeypatch.setattr(hm, "lista_cripto", lambda c: {s: {"minimo": 0.0, "paso": 1e-6} for s in ("BTC/USD", "PEPE/USD")})
    monkeypatch.setattr(hm, "velas", lambda ss, a, b: {s: v for s, v in vs.items() if s in ss})
    monkeypatch.setattr(hm, "pensar_cerebro", lambda ss, a: {})
    monkeypatch.setattr(hm, "cotizar", lambda ss: {})
    hm.pasada(cli, True)
    ops = hm.leer_libro()["ops"]
    assert {o["simbolo"] for o in mk.abiertas(ops)} == {"BTC/USD", "PEPE/USD"}  # con la bolsa cerrada, solo cripto
    assert mk.en_libro(ops) == pytest.approx(cli.pos)
    assert "dinero simulado" in hm.INFORME.read_text(encoding="utf-8")
    n = len(cli.ordenes)
    hm.pasada(cli, True)
    assert len(cli.ordenes) == n
    hm.LIBRO.unlink()
    with pytest.raises(RuntimeError, match="no son mías"):  # sin libro no toca lo que encuentre
        hm.pasada(cli, True)


def test_la_de_verdad_paga_solo_comision_y_el_control_tambien_la_diferencia(tmp_path, monkeypatch):
    real, control = _op(1.0), _op(1.0, control=True)
    for o in (real, control):
        mk.cerrar(o, 100.0, AHORA.isoformat(), "x", 0.0045)
    assert real["neto_pb"] == pytest.approx(-49.9, abs=0.1) and control["neto_pb"] == pytest.approx(-89.6, abs=0.1)
    real["neto_pb"] = -89.6  # como quedó anotada antes del arreglo
    monkeypatch.setattr(hm, "LIBRO", tmp_path / "libro.json")
    hm.guardar({"inicio": None, "ops": [real, control], "valor": []})
    assert [o["neto_pb"] for o in hm.leer_libro()["ops"]] == [pytest.approx(-49.9, abs=0.1), pytest.approx(-89.6, abs=0.1)]


def test_vela_que_no_cuadra_no_entra_pero_cuida_lo_abierto():
    v = _velas(500, deriva=0.003)
    c = float(v.close.iloc[-1])
    o = _op(1.0, precio=c * 0.6, objetivo=c * 0.7, freno=c * 0.5, vela=v.timestamp.iloc[-2].isoformat(), vence=26)
    cerca, lejos = {"BTC/USD": (c * 0.999, c * 1.001)}, {"BTC/USD": (c * 0.58, c * 0.58)}
    assert [m for _, m in hm.decidir([o], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, True, cerca)[0]] == ["llegó a su objetivo"]
    cierran, nuevas = hm.decidir([o], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, True, lejos)
    assert not cierran and not nuevas  # la vela diría «objetivo»; la cotización dice que no


def test_un_salto_absurdo_en_las_velas_apaga_las_lecturas():
    v = _velas(500, deriva=0.003)
    v.loc[v.index[:-20], ["open", "high", "low", "close"]] *= 1.7
    assert mk.velas_rotas(v.close.to_numpy()) and not mk.velas_rotas(_velas(500).close.to_numpy())
    _, nuevas = hm.decidir([], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, True)
    assert {o["lectura"] for o in nuevas} == {"presencia"}


def test_lo_que_no_se_llena_prueba_con_limite_y_luego_descansa():
    reglas, cotiza = {"BTC/USD": {"minimo": 0, "paso": 1e-6, "tic": 0.01}}, {"BTC/USD": (99.9, 100.1)}

    def corre(cli, fallas):
        return hm.ejecutar(cli, [], [], [_op(1.0)], {}, _uno(), reglas, {}, {"BTC/USD": 100.0}, AHORA, cotiza, fallas)
    cli, fallas = Alpaca({"BTC/USD": 100.0}, solo_limite=True), {}
    corre(cli, fallas)
    assert cli.pos["BTC/USD"] == pytest.approx(1.0) and len(cli.ordenes) == 2 and not fallas
    for _ in range(3):
        corre(Alpaca({"BTC/USD": 100.0}, llena=0.0), fallas)
    assert hm.en_pausa(fallas, AHORA) == {"BTC/USD"} and not hm.en_pausa(fallas, AHORA + timedelta(hours=7))
    v = _velas(500, deriva=0.003)
    assert not [o for o in hm.decidir([], _uno(), {"BTC/USD": v}, {}, {}, 1e5, AHORA, False, True, None, frozenset(fallas))[1] if not o.get("control")]
    assert hm._limite("BTC/USD", 1, cotiza, 0.01) == 101.1 and hm._limite("BTC/USD", -1, cotiza, 0.01) == 98.9


def test_la_revision_aguanta_ordenes_sin_llenar_y_operaciones_viejas(capsys):
    from herramientas import revisar_mercados as rm
    orden = SimpleNamespace(status=SimpleNamespace(value="canceled"), symbol="BTC/USD", filled_at=None, model_dump=dict)
    rm.ordenes(SimpleNamespace(get_orders=lambda f: [orden]))
    v = _velas(900)
    vieja, nueva = (_op(1.0, vela=v.timestamp.iloc[-9].isoformat(), abierta=(AHORA - timedelta(hours=h)).isoformat()) for h in (24 * 60, 4))
    for o in (vieja, nueva):
        mk.cerrar(o, 101.0, (pd.Timestamp(o["abierta"]) + pd.Timedelta(hours=2)).isoformat(), "x", 0.0035)
    d = {"inicio": {"fecha": (AHORA - timedelta(days=61)).isoformat()}, "ops": [vieja, nueva]}
    rm.regla(d, {"BTC/USD": v}, {})
    rm.regla(d | {"ops": [vieja]}, {"BTC/USD": v}, {})
    t = capsys.readouterr().out
    assert "ninguna se llenó" in t and "1 cerradas" in t and "ninguna cerrada" in t


# ---------------------------------------------------------------- LAB-TM2: el dinero que nadie usa
def test_el_dinero_libre_va_a_los_que_suben_y_el_resto_a_spy():
    assert mk.destinos({"NVDA": 2.0}, "SPY") == {"SPY": 1.0}
    w = mk.destinos({"NVDA": 2.0, "SPY": 1.0, "TLT": None}, "mejores")
    assert w["NVDA"] == pytest.approx(0.1) and w["SPY"] == pytest.approx(0.9) and sum(w.values()) == pytest.approx(1)
    w = mk.destinos({f"A{i}": float(i) for i in range(15)}, "mejores")
    assert set(w) == {f"A{i}" for i in range(5, 15)} and sum(w.values()) == pytest.approx(1)
    c = _velas(600, deriva=0.002, vol=0.001).close.to_numpy()
    assert mk.fuerza(c * 1.001, c) > 0 and mk.fuerza(c[::-1] * 1.001, c[::-1]) is None


def test_la_cartera_de_la_historia_cuadra_a_mano():
    t = pd.date_range("2022-01-03 15:00", periods=5, freq="30min", tz="UTC")
    precios = pd.DataFrame({"SPY": [100.0, 110, 120, 120, 90]}, index=t)
    ops = pd.DataFrame([(t[1], t[3], "SPY", 0.11)], columns=["entra", "sale", "s", "usd"])
    gana, vale = labtm2.cartera(ops, precios, {"SPY": 0.01})
    assert gana.iloc[-1] == pytest.approx(0.01 - 0.0011 - 0.0012) and vale.tolist() == pytest.approx([0, 0.11, 0.12, 0, 0])
    r = labtm2.rellenar(precios, vale, {t[0].date(): {"SPY": 1.0}}, t[:3], {"SPY": 0.0})
    assert r.iloc[-1] == pytest.approx(0.95 / 100 * 10 + 0.84 / 110 * 10)
    o = pd.DataFrame([(t[0], t[2], "a", 0.6), (t[1], t[2], "b", 0.6), (t[2], t[3], "c", 0.6)], columns=["entra", "sale", "s", "usd"])
    assert labtm2.caben(o, 0.0).tolist() == [True, False, True]


def test_el_relleno_de_la_historia_decide_con_el_dia_anterior():
    v = _velas(3000, deriva=0.001, vol=0.004, fin=datetime(2022, 3, 5, tzinfo=UTC))
    dias = labtm2.pesos_diarios({"SPY": v, "NVDA": v}, "mejores")
    corte = pd.Timestamp("2022-02-10", tz="UTC")
    otra = v.copy()
    otra.loc[otra.timestamp >= corte, ["close", "high"]] *= 0.5
    cambio = labtm2.pesos_diarios({"SPY": v, "NVDA": otra}, "mejores")
    assert all(dias[d] == cambio[d] for d in dias if d <= corte.date()) and any(dias[d] != cambio[d] for d in dias)


def test_el_estudio_del_dinero_libre_corre_entero():
    fin = datetime(2024, 12, 31, tzinfo=UTC)
    base = _velas(54000, vol=0.004, deriva=0.00001, fin=fin)
    ny = base.timestamp.dt.tz_convert("America/New_York")
    bolsa = base.loc[(ny.dt.hour * 60 + ny.dt.minute).between(570, 959) & (ny.dt.dayofweek < 5)].reset_index(drop=True)
    uni = {"SPY": "EE. UU.", "NVDA": "empresas", "BTC/USD": "coins"}
    r = labtm2.correr({"SPY": bolsa, "NVDA": bolsa.assign(close=bolsa.close * 2, high=bolsa.high * 2), "BTC/USD": base}, uni, {})
    assert r["operaciones"] > 100 and 0 < r["puesto_medio_pct"] <= 100 and set(r["casos"]["solo SPY"]["por_ano"]) == {2022, 2023, 2024}
    # Lo libre en SPY rinde lo que SPY por la parte libre: con más dinero trabajando, más se parece a tener solo SPY.
    assert r["casos"]["+ lo libre en SPY"]["total"] != r["casos"]["regla actual"]["total"]


def _spy_y_btc():
    return {"SPY": _velas(500, semilla=3, vol=0.001), "BTC/USD": _velas(500, semilla=4)}, {"SPY": "EE. UU.", "BTC/USD": "coins"}


def test_lo_que_sale_vuelve_a_entrar_y_se_vende_solo_lo_que_otro_pide():
    vs, uni = _spy_y_btc()
    p = float(vs["SPY"].close.iloc[-1])
    fuera, dentro = hm.rellenar([], uni, vs, [], [], 1e5, AHORA, True)
    assert not fuera and [(o["simbolo"], o["usd_entrada"]) for o in dentro] == [("SPY", 95000.0)]
    assert not hm.rellenar([], uni, vs, [], [], 1e5, AHORA, False)[1]  # frenado por la pérdida del día
    ops = dentro
    assert hm.rellenar(ops, uni, vs, [], [], 1e5, AHORA, True) == ([], [])  # ya está todo trabajando
    pide = _op(1.0, usd_entrada=10000.0)
    (sale, _), = hm.rellenar(ops, uni, vs, [], [pide], 1e5, AHORA, True)[0]
    assert sale["cantidad"] * p == pytest.approx(10000) and sum(o["cantidad"] for o in ops) * p == pytest.approx(95000)
    c = float(vs["BTC/USD"].close.iloc[-1])
    vencida = _op(20000 / c, abierta="b")
    ops = [ops[0], vencida]
    assert hm.rellenar(ops, uni, vs, [(vencida, "venció")], [], 1e5, AHORA, True)[1][0]["usd_entrada"] == pytest.approx(10000, rel=1e-3)
    vieja = {s: v.assign(timestamp=v.timestamp - pd.Timedelta(hours=5)) for s, v in vs.items()}
    assert hm.rellenar([], uni, vieja, [], [], 1e5, AHORA, True) == ([], [])


def test_primero_vende_y_no_compra_lo_que_no_cabe_en_efectivo():
    cli = Alpaca({"SPY": 100.0, "BTC/USD": 100.0}, {"SPY": 50.0})
    relleno = _op(50.0, simbolo="SPY", grupo="EE. UU.", lectura="relleno")
    reglas, uni, precios = {"BTC/USD": {"minimo": 0, "paso": 1e-6}}, {"SPY": "EE. UU.", "BTC/USD": "coins"}, {"SPY": 100.0, "BTC/USD": 100.0}
    ops = [relleno]
    hm.ejecutar(cli, ops, [(relleno, "x")], [_op(40.0)], {}, uni, reglas, {}, precios, AHORA, caja=0.0)
    assert [o.symbol for o in cli.ordenes.values()] == ["SPY", "BTC/USD"] and cli.pos["BTC/USD"] == 40
    hecho = hm.ejecutar(cli, ops, [], [_op(40.0)], {}, uni, reglas, {}, precios, AHORA, caja=100.0)
    assert len(cli.ordenes) == 2 and "efectivo" in hecho[0]


def test_de_noche_las_coins_usan_solo_el_efectivo_que_queda():
    vs = {"BTC/USD": _velas(500, deriva=0.003)}
    lleno = _op(989.95, simbolo="SPY", grupo="EE. UU.", lectura="relleno", usd_entrada=98995.0)
    assert not [o for o in hm.decidir([lleno], _uno(), vs, {}, {}, 1e5, AHORA, False, True)[1] if not o.get("control")]
    lleno["usd_entrada"] = 80000.0
    assert [o for o in hm.decidir([lleno], _uno(), vs, {}, {}, 1e5, AHORA, False, True)[1] if not o.get("control")]


def test_la_razon_que_pierde_sigue_practicando_con_lo_minimo(monkeypatch):
    monkeypatch.setattr(mk, "confianza", lambda *a: 0.0001)
    nuevas = hm.decidir([], _uno(), {"BTC/USD": _velas(500, deriva=0.003)}, {}, {}, 1e5, AHORA, False, True)[1]
    chicas = [o["usd_entrada"] for o in nuevas if o["lectura"] in mk.LECTURAS]
    assert chicas and chicas == pytest.approx([mk.ENTRADA_CRIPTO] * len(chicas))


def test_las_entradas_del_grafico_en_coins_son_chicas_y_pueden_salir():
    nuevas = hm.decidir([], _uno(), {"BTC/USD": _velas(500, deriva=0.003)}, {}, {}, 1e6, AHORA, False, True)[1]
    usd = {o["lectura"]: o["usd_entrada"] for o in nuevas if not o.get("control")}
    assert usd.pop("presencia") > 1000 and usd and set(usd.values()) == {mk.ENTRADA_CRIPTO}
    assert mk.ENTRADA_CRIPTO >= hm.MINIMO[True]
    cli, o = Alpaca({"BTC/USD": 100.0}, {"BTC/USD": 0.105}), _op(0.105)  # vale US$ 10,50: cabe vender, no comprar
    regla = {"BTC/USD": {"minimo": 0, "paso": 1e-6}}
    hm.ejecutar(cli, [o], [(o, "tocó su freno")], [], {}, _uno(), regla, {}, {"BTC/USD": 100.0}, AHORA)
    assert o["cerrada"] and len(cli.ordenes) == 1
    hm.ejecutar(cli, [], [], [_op(0.105)], {}, _uno(), regla, {}, {"BTC/USD": 100.0}, AHORA)
    assert len(cli.ordenes) == 1


def test_las_dos_cuentas_se_comparan_desde_la_misma_hora():
    def cuenta(valor, *pos):
        return SimpleNamespace(get_account=lambda: SimpleNamespace(equity=str(valor)),
                               get_all_positions=lambda: [SimpleNamespace(symbol=s, market_value=str(m), unrealized_pl=str(g)) for s, m, g in pos])
    d, uni = {}, {"SPY": "EE. UU.", "TLT": "bonos", "BTC/USD": "coins"}
    t = hm.comparar(d, cuenta(99_000, ("BTCUSD", 9_900, -50)), cuenta(80_000, ("VOO", 40_000, 10), ("TLT", -4_000, 5)), uni, 700.0, AHORA)
    assert "Van iguales" in t[2]
    t = "\n".join(hm.comparar(d, cuenta(100_980), cuenta(80_800), uni, 707.0, AHORA + timedelta(hours=1)))
    assert "la nueva** por 1.00 puntos" in t and "nueva +2.00 %, de siempre +1.00 %, SPY +1.00 %" in t and d["duelo"]["nueva"] == 99_000
    t = "\n".join(hm.comparar({}, cuenta(99_000, ("BTCUSD", 9_900, -50)), cuenta(80_000, ("VOO", 40_000, 10), ("TLT", -4_000, 5)), uni, None, AHORA))
    assert "| coins | 10 % | -50 | 0 % | +0 |" in t and "| EE. UU. | 0 % | +0 | 50 % | +10 |" in t and "| bonos | 0 % | +0 | -5 % | +5 |" in t


def test_una_orden_a_medias_no_cuenta_como_llena():
    """29-dic-2026: Alpaca puso `filled_at` con 12 de 86 acciones de SPY y el libro se quedó con 12."""
    cli, vueltas = Alpaca({"SPY": 100.0}), []

    def ver(i):
        vueltas.append(i)
        cli.ordenes[i].filled_qty = min(12.0 * len(vueltas), 86.0)
        return cli.ordenes[i]
    cli.get_order_by_id = ver
    assert hm.mandar(cli, "SPY", 86.0, 1e-6) == (86.0, 100.0) and len(vueltas) == 8


def test_probable_saca_una_operacion_cuando_es_la_mejor_opcion():
    from probable import opciones as op
    vs, _ = _spy_y_btc()
    v = vs["SPY"] = vs["SPY"].assign(volume=1.0, low=vs["SPY"].close)
    p = float(v.close.iloc[-1])
    o = _op(1.0) | {"simbolo": "SPY", "grupo": "EE. UU.", "lectura": "tendencia", "plazo": "larga", "precio": p, "objetivo": p * 1.5, "freno": p * 0.5, "vence": 130,
                    "vela": v.timestamp.iloc[-3].isoformat(), "maneja": "opciones"}
    todas = {"larga": {str(c): {"sacar": {"pb": 9.0, "t": 5.0, "n": 500}} for c in range(op.CELDAS)}}
    plan = dict(o) | {"maneja": None}
    cierran, _ = hm.decidir([o, plan], {"SPY": "EE. UU."}, vs, {}, {}, 1e5, AHORA, True, True, tabla=todas)
    assert [z is o for z, _ in cierran] == [True] and "sacarla" in cierran[0][1] and o["spy_sale"] == p


def test_solo_se_reparten_nuevas_si_hay_tabla(monkeypatch):
    from probable import opciones as op
    monkeypatch.setattr(op, "le_toca", lambda *a: True)
    vs = {"SPY": _velas(deriva=0.001)}
    for tabla, hay in ((None, False), ({"corta": {}}, True)):
        _, n = hm.decidir([], _uno("SPY"), vs, {}, {}, 1e5, AHORA, True, True, tabla=tabla)
        n = [o for o in n if o["lectura"] in mk.LECTURAS]
        assert n and all((o.get("maneja") == "opciones") is hay for o in n)


def test_si_escoger_falla_el_freno_del_plan_igual_vende(monkeypatch, capsys):
    from probable import opciones as op
    vs, _ = _spy_y_btc()
    v = vs["SPY"] = vs["SPY"].assign(volume=1.0, low=vs["SPY"].close)
    p = float(v.close.iloc[-1])
    base = _op(1.0) | {"simbolo": "SPY", "grupo": "EE. UU.", "lectura": "tendencia", "plazo": "larga", "precio": p * 1.1, "objetivo": p * 1.5, "freno": p * 0.5,
                       "vence": 130, "vela": v.timestamp.iloc[-3].isoformat(), "maneja": "opciones", "plan": {"objetivo": p * 1.5, "freno": p * 1.01}}
    def falla(*a):
        raise ValueError("roto")
    for f in ("decidir", "segun_plan", "contar"):
        monkeypatch.setattr(op, f, falla)
    vendida = base | {"id": "v", "cerrada": "x"}
    cierran, _ = hm.decidir([base, vendida], {"SPY": "EE. UU."}, vs, {}, {}, 1e5, AHORA, True, True, tabla={})
    assert [m for _, m in cierran] == ["tocó su freno"] and "::warning::" in capsys.readouterr().out
    d = {"ops": [base], "inicio": {"valor": 1e5, "fecha": "2026-12-28T00:00:00+00:00", "spy": p}}
    assert "PROBABLE en todos los mercados" in hm.informe(d, {"SPY": "EE. UU."}, 1e5, p, [], AHORA)


def test_la_memoria_solo_deja_fuera_las_que_se_apartaron_del_plan(monkeypatch):
    vistas = []
    monkeypatch.setattr(mk, "memoria", lambda ops: vistas.extend(o["id"] for o in ops) or {})
    ops = [_op(1.0) | {"id": "igual", "maneja": "opciones"}, _op(1.0) | {"id": "aparte", "maneja": "opciones", "opciones": [{"que": "sacar"}]}, _op(1.0) | {"id": "normal"}]
    hm.decidir(ops, {}, {}, {}, {}, 1e5, AHORA, True, True)
    assert vistas == ["igual", "normal"]


def _para_volver():
    vs, _ = _spy_y_btc()
    v = vs["SPY"] = vs["SPY"].assign(volume=1.0, low=vs["SPY"].close)
    p = float(v.close.iloc[-1])
    o = _op(1.0) | {"id": "raiz", "simbolo": "SPY", "grupo": "EE. UU.", "lectura": "ruptura", "plazo": "larga", "precio": p * 1.01, "objetivo": p * 1.5, "freno": p * 0.5,
                    "vence": 130, "vela": v.timestamp.iloc[-6].isoformat(), "maneja": "volver", "usd_entrada": 500.0}
    return vs, p, o


def test_probable_se_sale_sin_miedo_y_vuelve_a_entrar(monkeypatch):
    from probable import volver as vo
    vs, p, o = _para_volver()
    monkeypatch.setattr(mk, "leer", lambda h, c, n: {"normal": np.full(len(c), 0.02), "entra": {k: [False] for k in mk.LECTURAS},
                                                     "sale": {k: [False] for k in (*mk.LECTURAS, "moneda")}})
    monkeypatch.setattr(mk, "moneda", lambda *a: False)
    r, uni = vo.Regla(2, 4, True, False), {"SPY": "EE. UU."}
    monkeypatch.setattr(hm, "_fuerza", lambda *a: 1)
    cierran, _ = hm.decidir([o], uni, vs, {}, {}, 1e5, AHORA, True, True, regla=r)
    assert [z["id"] for z, _ in cierran] == ["raiz"] and cierran[0][1].startswith(vo.DUDA)
    o |= {"cerrada": "x", "por_que_cerro": cierran[0][1], "salio_en": 3}
    assert not [x for x in hm.decidir([o], uni, vs, {}, {}, 1e5, AHORA, True, True, regla=r)[1] if x.get("idea")]  # el gráfico sigue en contra
    monkeypatch.setattr(hm, "_fuerza", lambda *a: 5)
    (x,) = [x for x in hm.decidir([o], uni, vs, {}, {}, 1e5, AHORA, True, True, regla=r)[1] if x.get("idea")]
    assert x["idea"] == "raiz" and x["usd_entrada"] == 500.0 and x["objetivo"] == o["objetivo"] and x["vence"] == 125 and x["entra_vela"] == p and "volví" in x["porque"]
    assert not [x for x in hm.decidir([o], uni, vs, {}, {}, 1e5, AHORA, True, True)[1] if x.get("idea")]  # sin regla, apagado


def test_volver_respeta_el_tope_de_operaciones_por_lectura(monkeypatch):
    from probable import volver as vo
    vs, p, o = _para_volver()
    monkeypatch.setattr(hm, "_fuerza", lambda *a: 5)
    monkeypatch.setattr(mk, "leer", lambda h, c, n: {"normal": np.full(len(c), 0.02), "entra": {key: [True] for key in mk.LECTURAS},
                                                     "sale": {key: [False] for key in (*mk.LECTURAS, "moneda")}})
    fuera = [o | {"id": i, "cerrada": "x", "por_que_cerro": vo.DUDA, "salio_en": 3, "vela": vs["SPY"].timestamp.iloc[-60].isoformat()} for i in "ab"]
    dentro = [o | {"id": i, "maneja": None, "objetivo": p * 2} for i in "cd"]
    n = hm.decidir([*fuera, *dentro], {"SPY": "EE. UU."}, vs, {}, {}, 1e6, AHORA, True, True, regla=vo.Regla(1, 4, True, False))[1]
    assert sum(x["lectura"] == "ruptura" and x.get("plazo") == "larga" for x in n) == mk.POR_LECTURA - 2


def test_la_vuelta_conserva_el_objetivo_aunque_se_llene_a_otro_precio():
    cli = Alpaca({"SPY": 101.0}, {})
    o = _op(1.0) | {"simbolo": "SPY", "precio": 100.0, "objetivo": 110.0, "freno": 98.0, "idea": "raiz", "vuelta": 1}
    ops = []
    hm.ejecutar(cli, ops, [], [o], {}, {"SPY": "EE. UU."}, {}, {}, {"SPY": 100.0}, AHORA)
    assert ops[0]["precio"] == 101.0 and ops[0]["objetivo"] == 110.0 and ops[0]["freno"] == pytest.approx(98.98)


def test_si_volver_falla_manda_el_plan(monkeypatch, capsys):
    from probable import volver as vo
    vs, p, o = _para_volver()
    def falla(*a):
        raise ValueError("roto")
    for f in ("decidir", "volver", "contar"):
        monkeypatch.setattr(vo, f, falla)
    vendida = o | {"id": "v", "cerrada": "x", "por_que_cerro": "x"}
    cierran, _ = hm.decidir([o | {"freno": p * 1.005}, vendida], {"SPY": "EE. UU."}, vs, {}, {}, 1e5, AHORA, True, True, regla=vo.Regla(2, 4, True, False))
    assert [m for _, m in cierran] == ["tocó su freno"] and "::warning::" in capsys.readouterr().out


def test_el_sorteo_de_volver_solo_con_regla(monkeypatch):
    from probable import volver as vo
    monkeypatch.setattr(vo, "le_toca", lambda *a: True)
    vs = {"SPY": _velas(deriva=0.001)}
    for r, hay in ((None, False), (vo.REGLAS[0], True)):
        n = [o for o in hm.decidir([], _uno("SPY"), vs, {}, {}, 1e5, AHORA, True, True, regla=r)[1] if o["lectura"] in mk.LECTURAS]
        assert n and all((o.get("maneja") == "volver" and o["entra_vela"] == o["precio"] and o["costo_vuelta"] > 0) is hay for o in n)
