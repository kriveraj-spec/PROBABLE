"""Prueba de punta a punta sin red ni datos reales: datos → fábrica → evidencia → cerebro →
decisor → agente de riesgo → motor de simulación → panel. Comprueba que cada eslabón recibe lo
que el anterior produce y que, sin hipótesis validada, nada llega a operar."""

from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import numpy as np
import pandas as pd

from probable import cerebro, contexto, decisor, fabrica, panel
from probable import laboratorio as lab
from probable.escenario import eventos
from probable.motor import Motor
from probable.riesgo import Contexto, Propuesta, revisar
from tests.test_contexto import _datos


def test_de_punta_a_punta(tmp_path):
    # 1. Datos sintéticos diarios: 4 activos sin tendencia y un mercado.
    rng = np.random.default_rng(7)
    dias = pd.bdate_range("2000-01-03", periods=1500)
    r = pd.DataFrame(rng.normal(0, 0.01, (len(dias), 4)), index=dias, columns=list("ABCD"))
    clase = dict.fromkeys(r.columns, "acciones")
    costo = dict.fromkeys(r.columns, 0.0003)
    mercado = pd.Series(rng.normal(0.0003, 0.01, len(dias)), index=dias)

    # 2. Fábrica: una regla de tendencia y su contraste a igual riesgo frente al mercado.
    regla = fabrica.Regla("mom", (60,), 5, "vol", "todos")
    c = fabrica.cartera(r, fabrica.precios(r), clase, costo, regla).dropna()
    eq = mercado.reindex(c.index)
    x = c["neto"] * eq.std() / c["neto"].std() - eq
    b = lab.bootstrap_max_t(pd.DataFrame({"estrategia": regla.nombre, "sesion": range(len(x)), "x": x.to_numpy()}),
                            n_rep=200, bloque=10.0)

    # 3. Cerebro: pre-registro y evidencia de diseño.
    h = cerebro.Hipotesis("E2E-1", "tendencia sintética", "tendencia", "precio propio", "semanal", etiqueta="E2E-1")
    reg = cerebro.Registro([h])
    reg.registrar("E2E-1", "diseno", cerebro.Evidencia(p=float(b["p_ajustado"].iloc[0]), exceso=float(x.mean()),
                                                       variantes=1, potencia=0.5, t=[float(b["t"].iloc[0])]))
    assert h.estado.startswith(("descartada", "pendiente"))

    # 4. Decisor con contexto y escenarios.
    d, m = _datos(400)
    ds = decisor.decidir(reg, contexto.indicadores(d, m))
    assert ds[0].decision == "no operar"
    assert ds[1].incertidumbre["p5 %"] < ds[1].incertidumbre["p95 %"]

    # 5. Agente de riesgo: veta la propuesta de la hipótesis no validada.
    t = datetime(2026, 12, 9, 15, 0, tzinfo=UTC)
    dictamen = revisar(Propuesta("E2E-1", "SPY", t - timedelta(minutes=1), t - timedelta(seconds=1),
                                 Decimal(100), Decimal(1)), Contexto(t, True, 0, Decimal(1000)), reg)
    assert not dictamen.aprobada and any("sin ventaja demostrada" in mot for mot in dictamen.motivos)

    # 6. Motor de simulación con el mismo registro: ninguna entrada.
    motor = Motor(tmp_path / "bitacora.jsonl", "ACTIVO-FICTICIO", registro=reg, hipotesis="E2E-1")
    for e in eventos():
        motor.procesar(e)
    assert not any(a.estado == "ENTRADA SIMULADA" for a in motor.avisos)
    assert motor.operaciones == []

    # 7. Panel: muestra la decisión y su porqué.
    texto = panel.generar(reg, vigilancia=False, decisiones=[asdict(x) for x in ds])
    assert "no operar" in texto and "Qué la cambiaría" in texto and "E2E-1" in texto
