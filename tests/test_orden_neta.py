import pytest
from alpaca_falso import AlpacaFalso

from herramientas import orden_neta as on
from herramientas.paper_rebalanceo import _orden


def _enviar(cli, s, delta):
    return on.enviar(cli, lambda *a: _orden(cli, *a), s, delta)


@pytest.fixture(autouse=True)
def sin_esperas(monkeypatch):
    monkeypatch.setattr(on, "ESPERA", 0)


@pytest.mark.parametrize(("pos", "delta", "esperado"), [
    (0, 5, [5]), (0, -5, [-5]), (61.6, -37, [-37]), (6.5, -18, [-6.5, -11]), (1.837, -2, [-1.837]),
    (-3, 5, [-3 * -1, 2]), (-3, 3, [3]), (0, 0, []), (0, -0.4, [])])
def test_partes_no_cruza_cero_ni_abre_corto_fraccionado(pos, delta, esperado):
    assert on.partes(pos, delta) == pytest.approx(esperado)


def test_cruza_de_largo_a_corto_en_dos_ordenes_y_promedia_el_precio():
    cli = AlpacaFalso({"TLT": 6.5}, {"TLT": 80.0})
    ids, hechas = _enviar(cli, "TLT", -18)
    assert ids == "o0+o1" and hechas == -17.5 and cli.pos["TLT"] == -11
    cli.ordenes[1].filled_avg_price = "79.0"
    assert on.precio(cli, ids) == pytest.approx((6.5 * 80 + 11 * 79) / 17.5)


def test_si_no_hay_corto_deshace_la_primera_parte():
    cli = AlpacaFalso({"TLT": 6.5}, sin_corto={"TLT"})
    with pytest.raises(RuntimeError, match="deshecha"):
        _enviar(cli, "TLT", -18)
    assert cli.pos["TLT"] == 6.5


def test_si_la_primera_no_se_llena_la_cancela():
    cli = AlpacaFalso({"TLT": 6.5}, lento={"TLT"})
    with pytest.raises(RuntimeError, match="no se llenó"):
        _enviar(cli, "TLT", -18)
    assert cli.pos["TLT"] == 6.5 and len(cli.ordenes) == 1


def test_precio_none_mientras_no_se_llene():
    cli = AlpacaFalso(lento={"SPY"})
    ids, _ = _enviar(cli, "SPY", 2)
    assert on.precio(cli, ids) is None
