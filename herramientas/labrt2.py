"""LAB-RT2 · retar la víspera de la Fed. Pre-registro: investigacion/LAB_RT2.md. Corre en la nube (opción `labrt2`).

    uv run python -m herramientas.labrt2 datos

La regla usa horas, y el retador trabaja con cierres. Se le da un «mercado» cuyo cierre de cada sesión avanza lo que se movió
el índice de las 14:00 de la víspera a las 13:45 de ese día: así corre el mismo código de LAB-RT1 sin cambiarlo.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from herramientas.integridad_sip import leer_rango
from herramientas.lab39 import costo
from herramientas.lab44 import FIN, INDICES, previa
from probable import experimentador as ex
from probable import memoria_larga as ml
from probable import retador as rt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labrt2.json"
FED = rt.Senal("fed", "víspera de la Fed", "fomc", -1, 0, tuple((a, "") for a in INDICES))
DESPUES_DE_PUBLICADA = (2012, 2015)


def mercado_de_visperas(tabla: pd.DataFrame) -> ex.Mercado:
    """`tabla`: fecha, activo, r (de las 14:00 de la sesión anterior a las 13:45 de `fecha`)."""
    r = tabla.pivot(index="fecha", columns="activo", values="r").dropna()
    r.index = [pd.Timestamp(d).date() for d in r.index]
    return ex.Mercado((1 + r).cumprod(), {a: costo(a) for a in r.columns})


def retar(viejo: ex.Mercado, real: ex.Mercado) -> dict:
    x = rt.atacar(FED, viejo, real)
    solo = {}
    for a, _ in FED.pares:
        d = rt.casos(real, rt.Senal(a, a, "fomc", -1, 0, ((a, ""),)), real.eventos["fomc"])
        solo[a] = rt._neto(d.loc[[ml.RECIENTE[0] <= f < ml.RECIENTE[1] for f in d.fecha]])
    x["ataques"]["muletas"] = {"aguanta": all(v > 0 for v in solo.values()),
                               "que": "cada índice por separado en 2016–24: " + ", ".join(f"{k} {v:+.1f} pb" for k, v in solo.items())}
    x["resistencia"] = sum(v["aguanta"] for v in x["ataques"].values())
    d = rt.casos(viejo, FED, viejo.eventos["fomc"])
    d = d.loc[[DESPUES_DE_PUBLICADA[0] <= f.year <= DESPUES_DE_PUBLICADA[1] for f in d.fecha]]
    x["tras_publicarse"] = {"casos": len(d), "neto_pb": round(rt._neto(d), 1)}
    return x


def informe(x: dict) -> str:
    t = ["# LAB-RT2 · La mente intentó romper la víspera de la Fed", "",
         "Pre-registro: `investigacion/LAB_RT2.md`. Generado por `herramientas/labrt2.py`. Netos de costos.", "",
         (f"**Aguanta {x['resistencia']} de {len(rt.ATAQUES)}** en {x['casos']} reuniones: {x['neto_viejo_pb']:+.1f} pb en 1994–2015 "
         f"(de cierre a cierre) y {x['neto_nuevo_pb']:+.1f} pb en 2016–24 (ventana real)."), "",
         (f"En 2012–2015, después de los años del estudio que la publicó: {x['tras_publicarse']['neto_pb']:+.1f} pb en "
         f"{x['tras_publicarse']['casos']} reuniones."), ""]
    t += [f"- {'Aguanta' if v['aguanta'] else '**Se rompe**'} · {rt.ATAQUES[k]}: {v['que']}." for k, v in x["ataques"].items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    partes = []
    for f in sorted(datos.glob("*_15m_sip_*.parquet")):
        if f.name.split("_")[0].upper() in INDICES:
            partes.append(previa(leer_rango(f, FIN)))
    x = retar(ml.mercado(datos / "memoria_larga"), mercado_de_visperas(pd.concat(partes, ignore_index=True)))
    SALIDA.write_text(json.dumps([x], ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "investigacion" / "LAB_RT2_resultados.md").write_text(informe(x), encoding="utf-8")
    print(informe(x))


if __name__ == "__main__":
    main()
