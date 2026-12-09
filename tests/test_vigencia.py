from datetime import date

import pytest

from herramientas import revision_mensual
from probable import decisor, panel
from probable.vigencia import ASUNTO_RIESGO, aviso_temporal


@pytest.mark.parametrize(
    "fecha,vigente",
    [
        (date(2024, 12, 31), False),
        (date(2025, 1, 1), True),
        (date(2025, 1, 31), True),
        (date(2025, 2, 1), False),
        (date(2026, 12, 9), False),
    ],
)
def test_limites_mes_objetivo(fecha, vigente):
    assert (aviso_temporal(ASUNTO_RIESGO, "2024-12", fecha) is None) == vigente


def test_corte_desconocido_y_veredicto_permanente():
    assert "Pendiente" in aviso_temporal(ASUNTO_RIESGO, "", date(2026, 12, 9))
    assert (
        aviso_temporal("¿Operar alguna señal propia (en simulación)?", "2024-12", date(2026, 12, 9))
        is None
    )


def test_tres_vistas_aplican_la_misma_vigencia(monkeypatch):
    from dataclasses import asdict

    d = decisor.Decision(
        "2024-12",
        ASUNTO_RIESGO,
        "tamaño habitual",
        {},
        {},
        None,
        {},
        decision_simulada="tamaño habitual",
    )
    ds = [asdict(d)]
    monkeypatch.setattr(panel, "ultimas_decisiones", lambda: ds)
    for fecha, actual in [(date(2025, 1, 15), True), (date(2026, 12, 9), False)]:
        for vista in [
            revision_mensual.generar(fecha),
            panel.bloque_decisiones(ds, fecha),
            decisor.explicar([d], fecha),
        ]:
            assert ("tamaño habitual" in vista) == actual
            if not actual:
                assert "2025-01" in vista and "2026-12" in vista
    assert ds[0]["decision"] == "tamaño habitual"
