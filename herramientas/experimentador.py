"""Experimentador autónomo de la mente (neurona 11). Dos pasos, para que el pre-registro quede probado en Git:

    uv run python -m herramientas.experimentador preregistrar [--presupuesto 60]
    uv run python -m herramientas.experimentador probar CARPETA_DATOS

`preregistrar` elige la tanda con la curiosidad de la mente y la escribe en salidas/experimentos_preregistro.json
(sin tocar precios). `probar` carga las barras diarias SIP 2016–2024 (2025+ sellado), corre el protocolo fijo de
probable/experimentador.py, agrega los resultados a salidas/experimentos_mente.jsonl, actualiza
salidas/experimentador_estado.json y escribe coordinacion/Experimentos.md. No opera ni cambia el libro paper.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from probable import experimentador as ex

RAIZ = Path(__file__).resolve().parents[1]
ESTADO = RAIZ / "salidas" / "experimentador_estado.json"
PREREG = RAIZ / "salidas" / "experimentos_preregistro.json"
LIBRO = RAIZ / "salidas" / "experimentos_mente.jsonl"
INFORME = RAIZ / "coordinacion" / "Experimentos.md"


def _estado() -> dict:
    try:
        e = json.loads(ESTADO.read_text(encoding="utf-8"))
        return e if e.get("version") == ex.VERSION else ex.estado_vacio()
    except (OSError, ValueError):
        return ex.estado_vacio()


def _libro() -> list[dict]:
    if not LIBRO.exists():
        return []
    return [json.loads(x) for x in LIBRO.read_text(encoding="utf-8").splitlines() if x.strip()]


def _objetar():
    """La memoria de la mente objeta ideas que ya fallaron (no las prohíbe: el protocolo nuevo decide)."""
    try:
        from probable import mente
        s = mente.conocer(RAIZ, RAIZ)
        return lambda texto: mente.ya_probado(s, texto)
    except Exception:  # noqa: BLE001 - sin memoria, elige solo por curiosidad
        return None


def preregistrar(presupuesto: int, ahora: datetime) -> list[dict]:
    from probable import dias
    semilla = int(ahora.strftime("%Y%m%d"))
    regs = ex.preregistrar(list(dias.UNIVERSO), _estado(), presupuesto, ahora, semilla, _objetar())
    PREREG.parent.mkdir(parents=True, exist_ok=True)
    PREREG.write_text(json.dumps({"preregistrado": ahora.isoformat(timespec="seconds"), "semilla": semilla,
                                  "tanda": regs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Pre-registrados {len(regs)} experimentos en {PREREG.relative_to(RAIZ)}")
    return regs


def mercado(carpeta: Path) -> ex.Mercado:
    import pandas as pd

    from herramientas import lab65
    from herramientas.lab39 import costo
    b = lab65.barras(carpeta)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]  # 2025+ sellado
    b = b.assign(fecha=pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date)
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    return ex.Mercado(c, {a: costo(a) for a in c.columns})


def probar(carpeta: Path, ahora: datetime) -> None:
    p = json.loads(PREREG.read_text(encoding="utf-8"))
    estado = _estado()
    m = mercado(carpeta)
    nuevos, estado = ex.probar(m, estado, p["tanda"], p["semilla"])
    nuevos += ex.metaanalisis(m, estado, ahora, p["semilla"])
    libro = _libro() + nuevos
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    with LIBRO.open("a", encoding="utf-8") as f:
        for r in nuevos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    INFORME.write_text(ex.informe(libro, estado, nuevos, ahora), encoding="utf-8")
    r = ex.resumen(libro)
    print(f"Probados {len(nuevos)}; en total {r['probados']}, pasan diseño {r['pasan_diseno']}, "
          f"pasan verificación {r['pasan_verificacion']}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("preregistrar")
    a.add_argument("--presupuesto", type=int, default=200)
    b = sub.add_parser("probar")
    b.add_argument("carpeta", type=Path)
    args = ap.parse_args()
    ahora = datetime.now(UTC)
    if args.cmd == "preregistrar":
        preregistrar(args.presupuesto, ahora)
    else:
        probar(args.carpeta, ahora)


if __name__ == "__main__":
    main()
