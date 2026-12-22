"""La nube publica también la vela de :00 y :30, sin pisar la corrida siguiente."""
from datetime import timedelta
from pathlib import Path

import pandas as pd
import pytest

from herramientas import refrescar_velas as rv


def _ny(texto):
    return pd.Timestamp(texto, tz="America/New_York")


@pytest.mark.parametrize("ahora, cuando", [
    ("2026-12-22 10:06:20", "2026-12-22 10:16:30"),  # vela que cierra 10:00
    ("2026-12-22 10:36:20", "2026-12-22 10:46:30"),  # vela que cierra 10:30: la que faltaba a las 10:52
    ("2026-12-22 14:40:00", "2026-12-22 14:46:30"),  # corrida suelta de GitHub
    ("2026-12-22 15:36:20", "2026-12-22 15:46:30"),
])
def test_espera_a_la_vela_siguiente(ahora, cuando):
    assert rv.momento(_ny(ahora)) == _ny(cuando)


@pytest.mark.parametrize("ahora", [
    "2026-12-22 09:36:20",  # aún no cierra ninguna vela que falte (la de 9:30 es previa a la apertura)
    "2026-12-22 14:55:50",  # corrida suelta: tampoco alcanza antes de las 15:05
    "2026-12-22 15:18:00",  # estorbaría al despertador de las 15:35, que manda órdenes
    "2026-12-22 18:21:00",  # corrida diaria
    "2026-12-24 13:36:20",  # cierre anticipado del 24-dic
    "2026-12-25 10:06:20",  # feriado
])
def test_no_toca(ahora):
    assert rv.momento(_ny(ahora)) is None


def test_nunca_pisa_el_despertador_ni_pide_datos_prohibidos():
    for ahora in pd.date_range(_ny("2026-12-23 09:30"), _ny("2026-12-23 16:30"), freq="37s"):
        cuando = rv.momento(ahora)
        if cuando is None:
            continue
        assert cuando > ahora
        corte = pd.Timestamp(cuando) - rv.RETRASO
        assert corte - corte.floor("15min") == rv.COLCHON
        siguiente = min(t for h in range(9, 18) for m in rv.DESPERTADOR
                        if (t := _ny(f"2026-12-23 {h:02d}:{m:02d}")) > ahora)
        assert siguiente - pd.Timestamp(cuando) >= rv.DESPEJE
    assert rv.RETRASO > timedelta(minutes=15)


def test_no_manda_ordenes(monkeypatch):
    texto = Path(rv.__file__).read_text(encoding="utf-8")
    assert "--enviar" not in texto and "submit_order" not in texto
    monkeypatch.setattr(rv, "momento", lambda _: None)
    with pytest.raises(SystemExit) as e:
        rv.main()
    assert e.value.code == 1
