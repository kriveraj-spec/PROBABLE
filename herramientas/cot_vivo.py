"""El informe COT («smart money», LAB-COT1) dentro de PROBABLE: guarda cada semana dónde están los comerciales en los
futuros de 21 ETF. Solo lee la CFTC: no manda órdenes ni vota en el consejo.

Deja `salidas/cot.json` para que la mente lo lea, con el historial de LAB-COT1 al lado, y `salidas/cot.jsonl` con cada
informe y la hora en que se vio, que no se reescribe. Corre en indicadores.yml y queda en la rama `indicadores`.
Uso: uv run python -m herramientas.cot_vivo anotar
     uv run python -m herramientas.cot_vivo leer GLD"""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

from herramientas.labcot1 import NUEVOS, RESUMEN
from probable import cot, mente

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "cot.json"
REGISTRO = RAIZ / "salidas" / "cot.jsonl"
CODIGOS = {a: c[:1] for a, c in NUEVOS.items()}  # el futuro que sigue activo: el Russell de ICE terminó en 2018
ANOS = 3  # de sobra para la ventana más larga que se puede elegir en vivo (52 semanas)


def historia(ruta: Path = RESUMEN) -> dict:
    h = json.loads(ruta.read_text(encoding="utf-8"))
    w = h["elegida"]
    return {"pasa": h["pasa_h1"], "semanas": w, "diseño": h["variantes"][f"diseño {w}"]["sharpe"],
            "juicio": h["variantes"][f"juicio {w}"]["sharpe"], "protocolo": "investigacion/LAB_COT1.md", "leccion": "L-COT1"}


def lectura(tabla: pd.DataFrame, semanas: int, hoy: pd.Timestamp) -> dict[str, dict]:
    """Último índice de cada ETF. Si el informe ya se bajó, ya es público: la fecha de publicación nunca queda en el futuro."""
    out = {}
    for a, codigos in CODIGOS.items():
        i = cot.indice(cot.netos(tabla, codigos).comerciales, semanas).dropna()
        if len(i):
            t = i.index[-1]
            out[a] = {"posicion": f"{t:%Y-%m-%d}", "publicado": f"{min(cot.publicado(t), hoy):%Y-%m-%d}",
                      "indice": round(float(i.iloc[-1]), 1), "lado": int(cot.lado(i).iloc[-1])}
    return out


def nuevos(reg: list[dict], lecturas: dict[str, dict], visto: str) -> list[dict]:
    hechos = {(r["activo"], r["posicion"]) for r in reg}
    return [{"activo": a, **x, "visto": visto} for a, x in lecturas.items() if (a, x["posicion"]) not in hechos]


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = argv if argv is not None else sys.argv[1:]
    ahora = datetime.now(UTC)
    hoy = ahora.astimezone(mente.NY).date()
    if len(args) == 2 and args[0] == "leer":
        d = mente._leer_json(SALIDA, {})
        print(cot.contar(d, args[1].upper(), hoy) or "No tengo el informe COT de ese activo.")
        return 0
    if args != ["anotar"]:
        print(__doc__)
        return 2
    h = historia()
    codigos = sorted({c for x in CODIGOS.values() for c in x})
    with tempfile.TemporaryDirectory() as t:
        tabla = cot.guardados(codigos, f"{hoy - timedelta(days=365 * ANOS)}", f"{hoy + timedelta(days=1)}", Path(t) / "cot.csv")
    lecturas = lectura(tabla, h["semanas"], pd.Timestamp(hoy))
    filas = nuevos(mente._leer_jsonl(REGISTRO), lecturas, ahora.isoformat(timespec="seconds"))
    if filas or not SALIDA.exists():
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        with REGISTRO.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in filas)
        SALIDA.write_text(json.dumps({"actualizado": ahora.isoformat(timespec="seconds"), "semanas": h["semanas"], "historia": h,
                                      "uso": "solo lectura: no manda órdenes ni vota", "lectura": lecturas}, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    print(f"{len(lecturas)} activos, {len(filas)} informes nuevos.")
    print("\n".join(cot.extremos({"semanas": h["semanas"], "historia": h, "lectura": lecturas}, hoy)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
