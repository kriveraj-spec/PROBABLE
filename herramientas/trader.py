"""La decisión de trader de PROBABLE (probable/trader.py). Solo lee y anota: no manda órdenes ni cambia ningún libro.

    uv run python -m herramientas.trader ver            # qué haría ahora, con lo último de la nube
    uv run python -m herramientas.trader ver SPY
    uv run python -m herramientas.trader anotar         # de madrugada: califica lo anterior y anota la próxima sesión

`anotar` escribe salidas/trader.jsonl y coordinacion/Trader.md (rama experimentador).
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from herramientas import mente as hm
from probable import mente, trader

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "salidas" / "trader.jsonl"
INFORME = RAIZ / "coordinacion" / "Trader.md"


def informe(s: mente.Saber, ahora: datetime) -> str:
    t = ["# Qué haría PROBABLE como trader", "", f"Hora de Lima: {ahora.astimezone(mente.LIMA):%d-%m-%Y %H:%M}. Todo es simulación.", ""]
    t += [f"- {x}" for x in trader.oportunidades(s, ahora)]
    for a in ("SPY", "QQQ", "TLT"):
        if trader.voces(s, a, ahora):
            t += ["", f"## {a}", "", *trader.contar(s, a, ahora)]
    return "\n".join(t) + "\n"


def anotar(ahora: datetime, raiz: Path = RAIZ) -> tuple[int, int]:
    s = mente.conocer(raiz)
    hm.sentir(s)
    cierres = {(x["fecha"], x["activo"]): x["cierre"] for x in mente._leer_jsonl(raiz / "salidas" / "graficos_diario.jsonl")}
    n = trader.calificar(s.trader, cierres)
    nuevas = trader.anotar(s, ahora, s.trader)
    s.trader += nuevas
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in s.trader), encoding="utf-8")
    INFORME.write_text(informe(s, ahora), encoding="utf-8")
    return n, len(nuevas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    if sys.argv[1:2] == ["anotar"]:
        print("Calificadas {}, anotadas {}.".format(*anotar(ahora)))
        return
    s = mente.conocer(RAIZ, hm._estado_git())
    hm.sentir(s)
    activo = next((x.upper() for x in sys.argv[2:]), None)
    print("\n".join(trader.contar(s, activo, ahora) if activo else trader.oportunidades(s, ahora)))


if __name__ == "__main__":
    main()
