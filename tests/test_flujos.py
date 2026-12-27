"""Un flujo de GitHub mal escrito no corre nunca y nadie avisa: pasó con novedades.yml el 27-dic-2026."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

FLUJOS = sorted((Path(__file__).resolve().parents[1] / ".github" / "workflows").glob("*.yml"))


@pytest.mark.parametrize("ruta", FLUJOS, ids=lambda r: r.name)
def test_ordenes_de_una_linea_sin_dos_puntos_sueltos(ruta):
    """En YAML, «: » dentro de un valor de una línea sin comillas rompe el archivo entero."""
    malas = [x.strip() for x in ruta.read_text(encoding="utf-8").splitlines()
             if (m := re.match(r"\s*(?:- )?(?:run|name|if): (?![|>'\"])(.*)$", x)) and re.search(r":\s", re.sub(r"\s#.*$", "", m[1]))]
    assert not malas
