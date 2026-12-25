"""LAB-EX4 · cuánto conviene apostar en cada señal del consejo. Pre-registro: investigacion/LAB_EX4.md.

Los tamaños del consejo por 1, 2, 3, 4 y 6 en los caminos del examen (LAB-EX1), también si la ventaja es cero o va al
revés. Ordena el riesgo de crecer; no prueba ventaja ni cambia el consejo.

Uso: uv run python -m herramientas.labex4 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from herramientas import labex1 as ex
from probable import consejo as co

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_EX4_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labex4_resumen.json"
MULTIPLOS = (1, 2, 3, 4, 6)
ESCENARIOS = ("general", "mercado flojo", "todo mal")
VENTAJAS = ("encogida", "cero", "al revés")
NADA, SPY = "sin señales (solo defensa)", "solo SPY"
TOPE_CERO, TOPE_REVES = -2.0, -5.0  # % de la mediana final sin señales
PATAS = {"rebalanceo_pares": 2, "fed": 1, "empleo": 2}


def reglas(r: dict, k: int) -> dict[str, bool]:
    def cambio(v: str) -> float:
        g = r["general"][v]
        return 100 * (g[f"×{k}"]["mediana_us"] / g[NADA]["mediana_us"] - 1)
    return {"si la ventaja es cero": cambio("cero") >= TOPE_CERO, "si va al revés": cambio("al revés") >= TOPE_REVES,
            "no cae más que SPY": all(x[f"×{k}"]["caida_p95_%"] <= x[SPY]["caida_p95_%"] for e in r.values() for x in e.values())}


def exposicion(k: int) -> float:
    """% del capital, sumando compras y ventas, si coincidieran la base y todas las señales al tamaño de hoy."""
    w = co.pesos(co.leer_piezas(), [], **co.PRIMERA)
    return 100 * (1 + k * sum(n * co.TAMANO_MAX * w[p]["peso"] / w[p]["espero_pb"] * (2 * w[p]["prob"] - 1) for p, n in PATAS.items()))


def estudio(h: ex.Historia, caminos: int = ex.CAMINOS) -> dict:
    quiero = (SPY, NADA, *(f"×{k}{s}" for k in MULTIPLOS for s in ("", " sin defensa")))
    r = {e: {v: ex.correr(h, ex.ESCENARIOS[e], v, caminos, ex.SEMILLA, quiero=quiero, multiplos=MULTIPLOS)[36] for v in VENTAJAS}
         for e in ESCENARIOS}
    pasa = {k: reglas(r, k) for k in MULTIPLOS}
    return {"caminos": caminos, "resultados": r, "reglas": pasa, "exposicion_%": {k: exposicion(k) for k in MULTIPLOS},
            "elegido": max((k for k, x in pasa.items() if all(x.values())), default=None)}


def informe(s: dict) -> str:
    e = s["elegido"]
    L = ["# LAB-EX4 · cuánto apostar en cada señal", "",
         f"Generado por `herramientas/labex4.py` con el plan `investigacion/LAB_EX4.md`. {s['caminos']:,} caminos por combinación, 36 meses, US$ 12,000 ficticios.", "",
         f"**Propuesta: {'los tamaños del consejo por ' + str(e) if e else 'ninguno cumple; no crecer'}.**", "",
         "| múltiplo | si la ventaja es cero | si va al revés | no cae más que SPY | exposición bruta si todo coincide % |", "|---|---|---|---|---:|"]
    L += [f"| ×{k} | " + " | ".join("sí" if v else "no" for v in x.values()) + f" | {s['exposicion_%'][k]:.0f} |" for k, x in s["reglas"].items()]
    for esc, x in s["resultados"].items():
        for v, y in x.items():
            L += ["", f"**{esc} · ventaja {v}**", "",
                  "| cuenta | final mediano US$ | 5 % malo | caída mediana % | caída del 5 % peor | termina perdiendo % | peor que SPY % |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
            L += [f"| {k} | {m['mediana_us']:,.0f} | {m['p5_us']:,.0f} | {m['caida_mediana_%']:.1f} | {m['caida_p95_%']:.1f} | "
                  f"{m['pierde_%']:.1f} | {m['peor_que_spy_%']:.0f} |" for k, m in y.items()]
    return "\n".join(L) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    s = estudio(ex.cargar(Path(carpeta))[0])
    RESUMEN.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
