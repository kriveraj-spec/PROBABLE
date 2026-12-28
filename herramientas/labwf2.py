"""LAB-WF2: lo mismo que LAB-WF1, con ideas que se mantienen uno, dos o tres meses (investigacion/LAB_WF2.md)

Uso: uv run python -m herramientas.labwf2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from contextlib import contextmanager
from pathlib import Path

from herramientas import labwf1
from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labwf2.json"
INFORME = RAIZ / "investigacion" / "LAB_WF2_resultados.md"
LARGOS = (20, 40, 60)
ATRAS_MESES = 6  # las operaciones de tres meses se enciman: el error mira el doble


def elegida(i: labwf1.Idea, a: int, medio: int, b: int) -> bool | None:
    """Como en LAB-WF1, pero la p de un activo también descuenta que las operaciones se enciman."""
    ok = (i.ent >= a) & (i.sal < b)
    g, ent = i.g[ok], i.ent[ok]
    if len(g) < ex.N_MIN:
        return None
    primera = ent < medio
    if primera.all() or not primera.any() or min(g.mean(), g[primera].mean(), g[~primera].mean()) <= 0:
        return False
    normal = -i.costo
    if not i.canasta:
        dia, x = i.base
        x = x[(dia >= a) & (dia + i.e.dias < b)]
        if len(x) <= 50:
            return False
        normal = x.mean()
    return canastas.p_media(g - normal, ent, i.e.dias)[0] < ex.P_DISENO


@contextmanager
def plazos_largos():
    """Solo dentro de este laboratorio: la gramática del experimentador no cambia."""
    antes = ex.DIAS, labwf1.elegida, labwf1.p_meses.__defaults__
    ex.DIAS, labwf1.elegida, labwf1.p_meses.__defaults__ = LARGOS, elegida, (ATRAS_MESES,)
    try:
        yield
    finally:
        ex.DIAS, labwf1.elegida, labwf1.p_meses.__defaults__ = antes


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    m = ml.mercado(Path(carpeta) / "memoria_larga")
    with plazos_largos():
        r = labwf1.estudio(m)
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    t = labwf1.texto(r).replace("LAB-WF1", "LAB-WF2").replace("labwf1.py`.", "labwf2.py`. Plazos de 20, 40 y 60 sesiones.")
    INFORME.write_text(t, encoding="utf-8")
    print(t)


if __name__ == "__main__":
    main(sys.argv[1])
