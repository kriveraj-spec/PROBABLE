"""Controles de la réplica de #233 sin datos de mercado ni red."""

from datetime import date
from types import SimpleNamespace

import pytest

from herramientas.replica_233 import contrastar, diagnostico, serie


@pytest.mark.parametrize(
    "filas", ["2024-02-05,1\n2024-02-05,2", "2025-01-02,2", "2024-02-05,inf", "2024-02-05,0"]
)
def test_rechaza_csv_invalido(tmp_path, filas):
    ruta = tmp_path / "s.csv"
    ruta.write_text("fecha,close\n" + filas + "\n", encoding="utf8")
    with pytest.raises(ValueError):
        serie(ruta, {"2024-02-05"})


def test_no_imputa_hueco(tmp_path):
    ruta = tmp_path / "s.csv"
    ruta.write_text("fecha,close\n2022-03-07,1\n2022-03-09,1.5\n", encoding="utf8")
    fechas = ["2022-03-07", "2022-03-08", "2022-03-09"]
    x = serie(ruta, set(fechas)).reindex(fechas)
    assert x.isna().tolist() == [False, True, False]


def test_exige_mismo_orden_y_separa_verificacion():
    with pytest.raises(ValueError):
        contrastar([{"id": "a"}, {"id": "b"}], [{"id": "b"}, {"id": "a"}])
    d = {"id": "a", "diseno": {"n": 21}, "verificacion": None, "veredicto": "falla"}
    fila = contrastar([d], [{**d, "verificacion": {"p": 0.7}}]).iloc[0]
    assert fila.sip_verificacion_p == 0.7 and fila.externo_verificacion_p is None


def test_cruce_y_solapamiento_por_sesion():
    ses = [date(2021, 12, i) for i in range(20, 32)] + [date(2022, 1, i) for i in range(3, 10)]
    anclas = [ses[11], ses[12], ses[13]]
    m = SimpleNamespace(ses=ses, eventos={"subasta_larga": anclas})
    reg = {
        "id": "X-76307e4cd3",
        "espec": {"evento": "subasta_larga", "modo": "sigue5", "desfase": -3, "dias": 5},
    }
    avisos = dict(zip(anclas, ses[7:10], strict=True))
    d = diagnostico([reg], m, avisos)
    assert d["cruce_diseno"] == d["cruce_juicio"] == 1
    assert d["juicio"]["aviso_mismo_dia"] == 2
    assert d["juicio"]["dias_distintos"] == 6 and d["juicio"]["dias_brutos"] == 10
