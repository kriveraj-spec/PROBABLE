"""LAB-CAL1 · ¿se cumple lo que la mente dice creer? Pre-registro: investigacion/LAB_CAL1.md. Corre en la nube (opción `labcal1`).

    uv run python -m herramientas.labcal1 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from probable import certeza as ce
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labcal1.json"


def _fila(nombre: str, x: dict) -> str:
    if not x["casos"]:
        return f"| {nombre} | 0 | – | – | – | – | sin casos |"
    a, b = x["dif_acierto"], x["dif_pb"]
    return (f"| {nombre} | {x['casos']} ({x['reglas']}) | {100 * x['certeza']:.0f} % | {100 * x['promete']:.0f} % → "
            f"{100 * x['cumple']:.0f} % ({100 * a[1]:+.0f} a {100 * a[2]:+.0f}) | {x['espero']:+.1f} → {x['futuro']:+.1f} "
            f"({b[1]:+.1f} a {b[2]:+.1f}) | {x['causas']} | {x['veredicto']} |")


def informe(s: dict) -> str:
    t = ["# LAB-CAL1 · ¿La certeza de la mente es honesta?", "",
         "Pre-registro: `investigacion/LAB_CAL1.md`. Generado por `herramientas/labcal1.py`. Futuros entre 2003 y 2015.", "",
         "| cómo llegó | casos (reglas) | certeza dicha | futuro positivo: prometido → real (dif. 95 %) | pb: esperado → real (dif. 95 %) | causas | veredicto |",
         "|---|---:|---:|---|---|---:|---|"]
    t += [_fila(n, s[k]) for k, n in ce.POBLACIONES.items()]
    t += [_fila(f"{n}, sin Fed ni empleo", s["sin_conocidas"][k]) for k, n in ce.POBLACIONES.items()]
    for k, n in ce.POBLACIONES.items():
        if s[k]["casos"]:
            t += ["", f"## {n}, por causa", "", "| causa | casos | prometido → real | esperado → real (pb) |", "|---|---:|---|---|"]
            t += [f"| {c} | {x['casos']} | {100 * x['promete']:.0f} % → {100 * x['cumple']:.0f} % | {x['espero']:+.1f} → {x['futuro']:+.1f} |"
                  for c, x in s[k]["por_causa"].items()]
    p = s.get("previa")
    if p:
        t += ["", "## Previa", "", (f"La mejor en las primeras ventanas es {p['tau']:g} pb; en las últimas "
              f"{'también mejora a' if p['mejora'] else 'no mejora a'} la de hoy. Notas (más alto es mejor): ajuste "
              f"{p.get('ajuste')}, prueba {p.get('prueba')}.")]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    s = ce.estudio(ml.mercado(datos / "memoria_larga"))
    SALIDA.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "investigacion" / "LAB_CAL1_resultados.md").write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main()
