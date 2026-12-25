import json
from pathlib import Path

import pytest

from probable import practica_archivos as arch


@pytest.mark.parametrize("corte", ["practica.jsonl", "estado.json"])
def test_reinicio_tras_interrupcion(tmp_path, monkeypatch, corte):
    e = tmp_path / "estado.json"
    d = tmp_path / "practica.jsonl"
    arch.guardar(e, d, {"version": 1}, [{"voto": 1}])
    original = Path.replace

    def interrumpir(self, ruta):
        if ruta.name == corte:
            raise OSError("corte simulado")
        return original(self, ruta)

    with monkeypatch.context() as m:
        m.setattr(Path, "replace", interrumpir)
        with pytest.raises(OSError):
            arch.guardar(e, d, {"version": 2}, [{"voto": 2}])
    version = 1 if corte == d.name else 2
    for _ in range(2):
        estado, filas = arch.cargar(e, d)
        assert estado["version"] == version and filas == [{"voto": version}]
    arch.guardar(e, d, {"version": 3}, [{"voto": 3}])
    assert arch.cargar(e, d)[0]["version"] == 3


def test_migracion_y_corrupcion(tmp_path):
    e = tmp_path / "estado.json"
    d = tmp_path / "diario.jsonl"
    assert arch.cargar(e, d) == ({"calificado": None}, [])
    e.write_text(json.dumps({"version": 1}))
    with pytest.raises(ValueError, match="Falta"):
        arch.cargar(e, d)
    d.write_text('{"voto":1}\n')
    estado, filas = arch.cargar(e, d)
    arch.guardar(e, d, estado, filas)
    assert arch.cargar(e, d)[1] == filas
    d.write_text('{"voto":2}\n')
    with pytest.raises(ValueError, match="no coincide"):
        arch.cargar(e, d)


def test_primer_guardado_vacio_interrumpido(tmp_path, monkeypatch):
    e = tmp_path / "estado.json"
    d = tmp_path / "diario.jsonl"
    original = Path.replace

    def interrumpir(self, ruta):
        if ruta == d:
            raise OSError("corte simulado")
        return original(self, ruta)

    with monkeypatch.context() as m:
        m.setattr(Path, "replace", interrumpir)
        with pytest.raises(OSError):
            arch.guardar(e, d, {"version": 1}, [])
    assert arch.cargar(e, d) == ({"calificado": None}, [])
