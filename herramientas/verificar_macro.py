"""Comprueba las fechas de `probable.calendario.EMPLEO` e `IPC` contra el archivo de publicaciones de la BLS y escribe
salidas/macro_verificadas.json. Uso: uv run python -m herramientas.verificar_macro"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

from probable.calendario import EMPLEO, IPC

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "macro_verificadas.json"
PAGINAS = {"empleo": ("https://www.bls.gov/bls/news-release/empsit.htm", "empsit", EMPLEO),
           "ipc": ("https://www.bls.gov/bls/news-release/cpi.htm", "cpi", IPC)}


def fechas_en(crudo: str, prefijo: str) -> set[date]:
    """Enlaces del archivo, p. ej. «/news.release/archives/empsit_02052016.htm» → 2016-02-05."""
    return {date(int(m[4:]), int(m[:2]), int(m[2:4])) for m in re.findall(rf"{prefijo}_(\d{{8}})\.htm", crudo)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    out = {}
    for nombre, (url, prefijo, lista) in PAGINAS.items():
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
            with urllib.request.urlopen(pedido, timeout=30) as r:
                vistas = fechas_en(r.read().decode("utf-8", "replace"), prefijo)
        except OSError as e:
            print(f"{nombre}: no se pudo leer la BLS ({e}); quedan sin verificar")
            out[nombre] = {"leida": False, "confirmadas": [], "faltan": [str(d) for d in lista]}
            continue
        ok = [d for d in lista if d in vistas]
        out[nombre] = {"leida": True, "confirmadas": [str(d) for d in ok],
                       "faltan": [str(d) for d in lista if d not in vistas]}
        print(f"{nombre}: {len(ok)}/{len(lista)} confirmadas; faltan {out[nombre]['faltan']}")
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
