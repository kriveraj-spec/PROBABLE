"""LAB-RT1 · el retador. Pre-registro: investigacion/LAB_RT1.md. Corre en la nube (laboratorio.yml, opción `labrt1`).

    uv run python -m herramientas.labrt1 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from herramientas import experimentador as he
from probable import consejo as co
from probable import experimentador as ex
from probable import memoria_larga as ml
from probable import retador as rt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labrt1.json"


def senales() -> list[rt.Senal]:
    w = co.pesos(co.leer_piezas(), [], **co.PRIMERA)
    out = [rt.de_pieza(p) for p in co.leer_piezas() if w[p["id"]]["vota"]]
    # Lo confirmado por la memoria larga: su regla sale del registro de LAB-ML1.
    ml1 = json.loads(he.LAB_ML1.read_text(encoding="utf-8"))
    lab = ml1["larga"]["ideas"]
    especs = {e.id: e for ev in ("empleo", "subasta_larga") for a in ("SPY", "DIA", "SBUX", "CVX")
              for e in (ex.Espec(ev, a, o, h, "vs_TLT", "tend_arriba") for o in ex.DESFASES for h in ex.DIAS)}
    out += [rt.de_espec(especs[i]) for i, x in lab.items() if x["veredicto"] == "confirmada"]
    out += [rt.de_espec(ex.Espec(**x["espec"])) for x in halladas()]  # adenda 1
    return [s for s in out if s]


def halladas() -> list[dict]:
    """Lo que pasó en la parte B de LAB-ML1, conocido o no."""
    return [x for x in json.loads(he.LAB_ML1.read_text(encoding="utf-8"))["descubrir"] if x["pasa"]]


def informe(rs: list[dict]) -> str:
    t = ["# LAB-RT1 · La mente intentó romper sus señales", "",
         "Pre-registro: `investigacion/LAB_RT1.md`. Generado por `herramientas/labrt1.py`. Netos de costos.", "",
         "| señal | casos | 1994–2015 | 2016–24 | resistencia |", "|---|---:|---:|---:|---:|"]
    t += [f"| {r['nombre']} | {r['casos']} | {r['neto_viejo_pb']:+.1f} pb | {r['neto_nuevo_pb']:+.1f} pb | "
          f"{r['resistencia']} de {len(rt.ATAQUES)} |" for r in rs]
    for r in rs:
        if r.get("eco"):
            v, n = r["eco"]["viejo"], r["eco"]["reciente"]
            t += ["", (f"**{r['nombre']}**, sin días de la Fed ni del empleo: {v.get('media_pb', 0):+.1f} pb en {v.get('n', 0)} casos "
                       f"viejos y {n.get('media_pb', 0):+.1f} pb en {n.get('n', 0)} de 2022–24, p conjunta "
                       f"{r['eco']['p_conjunta']:.4f}: {'es señal propia' if r['eco']['propia'] else 'no se sostiene sola'}.")]
    for r in rs:
        t += ["", f"## {r['nombre']}", ""]
        if r.get("faltan_viejos"):
            t += [(f"Ojo: en 1994–2015 no hay datos de {', '.join(r['faltan_viejos'])}. Esos años miden una canasta más chica, "
                   "no la señal original."), ""]
        t += [f"- {'Aguanta' if x['aguanta'] else '**Se rompe**'} · {rt.ATAQUES[k]}: {x['que']}." for k, x in r["ataques"].items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    viejo, real = ml.mercado(datos / "memoria_larga"), he.mercado(datos)
    rs = [rt.atacar(s, viejo, real) for s in senales()]
    por = {r["id"]: r for r in rs}
    for x in halladas():
        e = ex.Espec(**x["espec"])
        eco = ml.prueba_eco(e, viejo, real, ml.anuncios_subasta(), np.random.default_rng(20261225))
        por[x["id"]]["eco"] = eco
    SALIDA.write_text(json.dumps(rs, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "investigacion" / "LAB_RT1_resultados.md").write_text(informe(rs), encoding="utf-8")
    print(informe(rs))


if __name__ == "__main__":
    main()
