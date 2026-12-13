"""Revisión F1 con diarios ficticios de sesiones vencidas."""

import json
from copy import deepcopy
from datetime import date, timedelta
from math import fsum

import pytest

from probable.revision_rango import revisar


def historia(n, reciente=0.1):
    return [
        {
            "dia": (date(2018, 1, 2) + timedelta(days=i)).isoformat(),
            "reciente": reciente,
            "acumulada": 0.1,
            "fallos": 0,
            "ventanas": 18,
        }
        for i in range(n)
    ]


def test_vacio_y_corto_no_inventan_evidencia():
    vacio = revisar([])
    assert vacio["sesiones"] == vacio["ventanas"] == 0
    assert vacio["mejora_ambos"] is vacio["sesgo"] is vacio["tasa_fallos"] is None
    assert all(v is None for v in vacio["brier"].values())
    assert vacio["sin_bloque"]["bloques"] == 0
    corto = revisar(historia(39, 0.0))
    assert corto["mejora_ambos"]
    assert corto["sin_bloque"]["depende_de_un_tramo"] is None
    assert corto["sin_bloque"]["bloques"] == 0
    for salida in (vacio, corto):
        assert json.loads(json.dumps(salida, allow_nan=False)) == salida


def test_cada_dia_un_voto_y_brier_por_ventana():
    h = historia(2, 0.25)
    h[0].update(ventanas=6, fallos=3)
    h[1].update(reciente=0.5, acumulada=0.25)
    r = revisar(h)
    assert r["sesiones"] == 2 and r["ventanas"] == 24
    assert r["tasa_fallos"] == 0.25
    assert r["probabilidad_media"] == 0.375
    assert r["sesgo"] == 0.125
    assert r["brier"] == pytest.approx(
        {
            "reciente": (0.3125 + 0.25) / 2,
            "nominal": (0.41 + 0.01) / 2,
            "acumulada": (0.41 + 0.0625) / 2,
        }
    )
    assert r["delta_brier"]["nominal"] == pytest.approx(0.28125 - 0.21)
    assert r["mejora_ambos"] is False


def test_cautela_se_fija_antes_del_resultado_y_respeta_calentamiento():
    h = historia(22, 0.15)
    h[21]["reciente"] = 0.14
    antes = deepcopy(h)
    previo = revisar(h[:21])
    assert revisar(h)["por_estado"]["cautela"] == previo["por_estado"]["cautela"]
    assert h == antes
    h[21]["fallos"] = 18
    grupos = revisar(h)["por_estado"]
    assert grupos["calentamiento"]["sesiones"] == 20
    assert grupos["cautela"]["sesiones"] == grupos["seguimiento"]["sesiones"] == 1
    assert grupos["cautela"]["tasa_fallos"] == 0
    assert grupos["seguimiento"]["tasa_fallos"] == 1
    assert revisar(h[:21]) == previo


def test_mejora_depende_del_ultimo_bloque_y_el_empate_cuenta_como_reves():
    h = historia(40)
    h[-1]["reciente"] = 0.0
    r = revisar(h)
    assert r["mejora_ambos"]
    omisiones = r["sin_bloque"]
    assert omisiones["bloques"] == 21 and omisiones["mejora_ambos"] == 20
    assert omisiones["depende_de_un_tramo"]
    assert omisiones["primer_reves"] == {"desde": h[20]["dia"], "hasta": h[39]["dia"]}
    assert omisiones["peor_delta"] == {"nominal": 0, "acumulada": 0}


def test_comparacion_exige_ambos_controles_y_conserva_resultados_adversos():
    h = historia(42, 0.05)
    estable = revisar(h)["sin_bloque"]
    assert estable["mejora_ambos"] == estable["bloques"] == 23
    assert estable["depende_de_un_tramo"] is False
    assert estable["primer_reves"] is None
    for fila in h:
        fila["acumulada"] = 0.0
    adverso = revisar(h)
    assert adverso["delta_brier"]["nominal"] < 0 < adverso["delta_brier"]["acumulada"]
    assert adverso["mejora_ambos"] is False
    assert adverso["sin_bloque"]["mejora_ambos"] == 0
    assert adverso["sin_bloque"]["depende_de_un_tramo"] is None


def test_todas_las_omisiones_coinciden_con_recuento_directo():
    def puntuacion(filas, modelo):
        errores = []
        for fila in filas:
            p = fila.get(modelo, 0.1)
            errores.extend([(1 - p) ** 2] * fila["fallos"])
            errores.extend([p**2] * (18 - fila["fallos"]))
        return fsum(errores) / len(errores)

    h = historia(85)
    for i, fila in enumerate(h):
        fila.update(reciente=(i % 9) / 10, acumulada=(i % 5) / 10, fallos=i % 19)
    salida = revisar(h)["sin_bloque"]
    esperados = []
    for i in range(len(h) - 19):
        resto = h[:i] + h[i + 20 :]
        reciente = puntuacion(resto, "reciente")
        esperados.append({c: reciente - puntuacion(resto, c) for c in ("nominal", "acumulada")})
    assert salida["bloques"] == len(esperados)
    assert salida["mejora_ambos"] == sum(max(d.values()) < 0 for d in esperados)
    for control, peor in salida["peor_delta"].items():
        assert peor == pytest.approx(max(d[control] for d in esperados))


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("dia", "2018-01-02"),
        ("dia", "2018-01-01"),
        ("dia", "20180103"),
        ("dia", "2018-02-30"),
        ("reciente", float("nan")),
        ("acumulada", float("inf")),
        ("acumulada", True),
        ("reciente", -0.01),
        ("acumulada", 1.01),
        ("fallos", 0.5),
        ("fallos", None),
        ("fallos", True),
        ("fallos", 19),
        ("ventanas", 17),
    ],
)
def test_rechaza_entradas_invalidas(campo, valor):
    h = historia(2)
    h[1][campo] = valor
    with pytest.raises(ValueError):
        revisar(h)


def test_no_califica_sesion_pendiente():
    h = historia(21)
    del h[-1]["fallos"]
    with pytest.raises(ValueError, match="cerrada"):
        revisar(h)
