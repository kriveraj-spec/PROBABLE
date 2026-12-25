"""LAB-CAL2 · qué cambiaría si se corrige la certeza. Pre-registro: investigacion/LAB_CAL2.md. Corre en la nube (opción `labcal2`).

    uv run python -m herramientas.labcal2 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from herramientas.labrt2 import FED
from probable import certeza as ce
from probable import consejo as co
from probable import memoria_larga as ml
from probable import retador as rt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labcal2.json"
CUENTAS = {"hoy": "hoy", "solo_previa": "solo previa", "corregida": "corregida"}


def estudio(m) -> dict:
    piezas = co.leer_piezas()
    senales = {p["id"]: s for p in piezas if (s := FED if p["id"] == "fed" else rt.de_pieza(p))}
    d = ce.casos(m, inicios=ce.PRUEBA)
    return {"piezas": ce.comparar(m, piezas, senales),
            "comprobacion": {k: ce.medir(d, "una", t, 0.0) for k, t in (("hoy", co.TAU_INICIAL), ("corregida", ce.PREVIA_CORREGIDA))}}


def _celda(x: dict) -> str:
    return f"{100 * x['certeza']:.0f} %, {x['espero_pb']:+.1f} pb, {'apuesta ' + format(100 * x['tamano'], '.0f') + ' %' if x['vota'] else 'no vota'}"


def informe(s: dict) -> str:
    t = ["# LAB-CAL2 · Qué cambiaría si se corrige la certeza", "",
         "Pre-registro: `investigacion/LAB_CAL2.md`. Generado por `herramientas/labcal2.py`. No aplica ningún cambio.", "",
         "| señal | años viejos | " + " | ".join(CUENTAS.values()) + " |", "|---|---|---|---|---|"]
    for p in s["piezas"]:
        v = p["vieja"]
        t.append(f"| {p['nombre']} | {f'{v["media_pb"]:+.1f} ± {v["error_pb"]:.1f} pb en {v["n"]}' if v else 'ya incluidos' if p['id'] in ce.YA_ES_VIEJA else 'faltan datos de la canasta'} | "
                 + " | ".join(_celda(p[k]) for k in CUENTAS) + " |")
    t += ["", "La apuesta es la parte del libro ficticio. De una misma causa solo cuenta la que más pesa.", "",
          "## ¿Deja de exagerar?", ""]
    for k, x in s["comprobacion"].items():
        a = x["dif_acierto"]
        t.append(f"- Cuenta {'de hoy' if k == 'hoy' else 'corregida'}: prometido {100 * x['promete']:.0f} %, real {100 * x['cumple']:.0f} % "
                 f"(diferencia {100 * a[1]:+.0f} a {100 * a[2]:+.0f}), en {x['casos']} casos de {x['causas']} causas.")
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    s = estudio(ml.mercado(datos / "memoria_larga"))
    SALIDA.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "investigacion" / "LAB_CAL2_resultados.md").write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main()
