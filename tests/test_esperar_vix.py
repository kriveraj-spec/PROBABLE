"""El pronóstico diario debe usar el VIX de la sesión que acaba de cerrar, sin esperar para siempre."""
from datetime import UTC, date, datetime, timedelta

import pandas as pd
import pytest

from herramientas import esperar_vix as ev


@pytest.mark.parametrize("ahora, sesion", [
    ("2026-12-22 18:20", date(2026, 12, 22)),
    ("2026-12-22 10:00", date(2026, 12, 21)),  # aún abierta: la última cerrada es la previa
    ("2026-12-24 13:30", date(2026, 12, 24)),  # cierre anticipado
    ("2026-12-27 12:00", date(2026, 12, 24)),  # feriado y fin de semana
])
def test_sesion_cerrada(ahora, sesion):
    assert ev.sesion_cerrada(pd.Timestamp(ahora, tz="America/New_York").tz_convert("UTC")) == sesion


def _correr(respuestas, horas):
    t = [datetime(2026, 12, 22, 23, 20, tzinfo=UTC)]
    limite = t[0] + timedelta(hours=horas)

    def bajar():
        r = respuestas.pop(0) if len(respuestas) > 1 else respuestas[0]
        if isinstance(r, Exception):
            raise r
        return pd.Series(1.0, index=pd.to_datetime(r))

    def dormir(s):
        t[0] += timedelta(seconds=s)
    ok = ev.esperar(date(2026, 12, 22), bajar, lambda: t[0], limite, dormir)
    assert t[0] <= limite
    return ok, t[0]


def test_espera_hasta_que_sale_y_tolera_fallos_de_red():
    ok, fin = _correr([["2026-12-21"], OSError("sin red"), ["2026-12-21", "2026-12-22"]], 3)
    assert ok and fin == datetime(2026, 12, 22, 23, 40, tzinfo=UTC)


def test_se_rinde_en_el_limite():
    assert _correr([["2026-12-21"]], 1)[0] is False


def test_no_espera_si_el_pronostico_esta_al_dia(monkeypatch):
    monkeypatch.setattr(ev.pdx, "leer_diario", lambda: [{"fecha": "2999-01-01"}])
    monkeypatch.setattr(ev, "esperar", lambda *a, **k: pytest.fail("no debía esperar"))
    with pytest.raises(SystemExit):
        ev.main()
