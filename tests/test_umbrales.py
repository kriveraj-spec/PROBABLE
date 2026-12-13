import json
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from probable.umbrales import disparar, sensibilidad


def test_empate_f1_invariante_al_orden_y_sin_redondeo_hacia_arriba():
    # La suma de estas fracciones binarias puede quedar justo por debajo del umbral.
    empate = [4, 4, 3, 4, 4, 3, 4, 1, 4, 3, 2, 4, 5, 2, 3, 2, 5, 3, 7, 5]
    debajo = [3, *empate[1:]]
    c = np.array([fila + [0] for fila in [empate, sorted(empate), debajo]])
    salida = disparar(c, np.full_like(c, 18))
    assert salida["F1"][:, 20].tolist() == [True, True, False]
    assert all(not m[:, :20].any() for m in salida.values())


def test_retirada_f2_y_f3_compara_con_el_umbral_exacto():
    empate = [4, 3, 4, 3, 2, 1, 0, 3, 2, 4, 1, 0]
    c = np.array(
        [
            [5] * 13 + [3] * 6 + [0, 0],  # 18 de 126
            [5] * 13 + [3] * 6 + [1, 0],  # 19 de 126
            [6] * 8 + empate + [0],  # 27 de 216
            [6] * 8 + [3] + empate[1:] + [0],  # 26 de 216
        ],
        dtype=np.uint8,
    )
    salida = disparar(c, np.full_like(c, 18))
    assert salida["F1"][:, 20].all()
    assert salida["F2"][:2, 20].tolist() == [False, True]
    assert salida["F3"][2:, 20].tolist() == [True, False]


def test_sesiones_cortas_un_voto_y_resultados_futuros_aislados():
    c = np.array([[6] * 4 + [0] * 20, [18] * 4 + [0] * 20])
    v = np.full_like(c, 18)
    v[0, :4] = 6
    previo = disparar(c, v)
    assert previo["F1"][:, 20].all()
    c[0, 20:] = 18
    actual = disparar(c, v)
    for k in previo:
        np.testing.assert_array_equal(previo[k][0], previo[k][1])
        np.testing.assert_array_equal(previo[k][:, :21], actual[k][:, :21])
        np.testing.assert_array_equal(previo[k][1], actual[k][1])
        assert (actual[k] <= actual["F1"]).all()
    assert actual["F1"][0, 21] and not previo["F1"][0, 21]


def test_equivalencia_con_fracciones_exactas_en_trayectorias_mixtas():
    rng = np.random.default_rng(37)
    v = rng.choice([6, 18], size=(4, 75))
    c = rng.binomial(v, 0.2).astype(np.uint64)
    avisos = disparar(c, v)
    for j in range(len(v)):
        historia = []
        for i in range(v.shape[1]):
            base = i >= 20 and (2 + sum(historia[-20:])) / 40 >= Fraction(15, 100)
            assert avisos["F1"][j, i] == base
            assert avisos["F2"][j, i] == (base and sum(historia[-7:]) / 7 >= Fraction(15, 100))
            assert avisos["F3"][j, i] == (base and sum(historia[-12:]) / 12 >= Fraction(1, 8))
            historia.append(Fraction(int(c[j, i]), int(v[j, i])))


@pytest.mark.parametrize(
    ("conteos", "ventanas"),
    [
        ([], []),
        ([1], [18]),
        ([[1]], [[18, 18]]),
        ([[1.0]], [[18]]),
        ([[True]], [[18]]),
        ([[-1]], [[6]]),
        ([[7]], [[6]]),
        ([[19]], [[18]]),
        ([[0]], [[17]]),
        ([[0]], [[0]]),
    ],
)
def test_matrices_invalidas(conteos, ventanas):
    with pytest.raises(ValueError):
        disparar(conteos, ventanas)


def test_sensibilidad_reproduce_el_control_y_conserva_los_descartes():
    resultado = json.loads(json.dumps(sensibilidad(), allow_nan=False))
    for modelo, detalle in resultado.items():
        ruta = Path(__file__).resolve().parents[1] / "coordinacion" / f"{modelo}.json"
        referencia = json.loads(ruta.read_text(encoding="utf-8"))["resultado"]
        original = referencia["estres" if modelo == "F1" else "escenarios"]
        assert detalle["escenarios"].keys() == original.keys()
        omitidas = sum(r["cambios"][modelo]["omitidas"] for r in detalle["escenarios"].values())
        assert omitidas == {"F1": 9, "F2": 86, "F3": 285}[modelo]
        for nombre, r in detalle["escenarios"].items():
            for campo, valor in original[nombre].items():
                assert r["historico"][campo] == pytest.approx(valor, abs=1e-14)
            assert all(d["sobrantes"] == 0 for d in r["cambios"].values())
        if modelo != "F1":
            assert detalle["conclusion"] == f"descartar {modelo}"
            assert detalle["escenarios"]["estable"]["exacto"]["pasa"]
            assert detalle["escenarios"]["fuerte"]["exacto"]["pasa"]
    f2 = resultado["F2"]["escenarios"]["recaida"]["exacto"]
    f3 = resultado["F3"]["escenarios"]["moderado"]["exacto"]
    assert not f2["pasa"] and f2["deteccion"]["superior"] > 0.03
    assert not f3["pasa"] and f3["recuperacion"]["inferior"] < 0.05
