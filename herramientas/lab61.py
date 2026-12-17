"""LAB-61: cerebro-v3, jurado de rasgos: cada rasgo del gráfico y del contexto se califica solo y solo votan los que
ya demostraron acertar; encima, la autocalibración de v2 (protocolo en investigacion/LAB61.md).
Uso: uv run python -m herramientas.lab61 CARPETA"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from herramientas import lab54
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.lab59 import SEMILLA, apuestas, cargar, resumen
from probable import cerebro_integrado as cb
from probable import errores, graficos

ESTADO = RAIZ / "calibraciones" / "lab61_cerebro.json"
RESULTADOS = RAIZ / "investigacion" / "LAB61_resultados.md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = cargar(Path(sys.argv[1]))
    c = cb.Cerebro(version=cb.VERSION3)
    v = apuestas(x, cb.recorrer(x, c))
    p = v.loc[v.fecha >= lab54.PRUEBA]
    r = resumen(p)
    ESTADO.write_text(json.dumps(c.a_dict() | {"protocolo": "investigacion/LAB61.md", "hasta": "2024-12-31"}), encoding="utf-8")
    pasa1 = bool(r.get("H_neto", {}).get("p", 1) < 0.05 and r.get("H_deriva", {}).get("p", 1) < 0.05
                 and r["neto_pb"] > 0 and r["extra_pb"] > 0)
    h2 = bootstrap(p.groupby("fecha").neto.mean().to_numpy(), semilla=SEMILLA)
    pasa2 = h2["p"] < 0.05 and h2["media"] > 0
    a = p.loc[p.dir != 0]
    dg = errores.diagnosticar(a.assign(r=a.R), minimo=300) if len(a) >= 30 else None

    def f(val, fmt="{:+.2f}"):
        return "—" if val is None or (isinstance(val, float) and not np.isfinite(val)) else fmt.format(val)

    def p_(h):
        return f(h.get("p") if h else None, "{:.3f}")

    lin = ["# LAB-61 · resultados (cerebro-v3: jurado de rasgos)", "",
           "Generado por `herramientas/lab61.py` con el protocolo `investigacion/LAB61.md`.", "",
           f"{len(x)} momentos de decisión de 16 activos (2016–2024), {len(cb.RASGOS)} rasgos candidatos. Se juzga 2022–2024.", "",
           "## Hipótesis", "",
           (f"- **H1 (cuando entra, gana tras costos y a «siempre sube»):** {r['apuestas']} apuestas; neto {f(r['neto_pb'])} pb "
            f"(p {p_(r.get('H_neto'))}); sobre la deriva {f(r['extra_pb'])} pb (p {p_(r.get('H_deriva'))}). "
            f"**{'PASA' if pasa1 else 'No pasa'}.**"),
           (f"- **H2 (gana por oportunidad, esperar = 0):** {1e4 * h2['media']:+.3f} pb por oportunidad y sesión "
            f"(p {h2['p']:.3f}). **{'PASA' if pasa2 else 'No pasa'}.**"), "",
           "| Oportunidades | Espera | Apuestas | Acierto | Dice sube | Neto (pb) | Sobre deriva (pb) |", "|---|---|---|---|---|---|---|",
           (f"| {r['oportunidades']} | {r['espera_%']:.0f} % | {r['apuestas']} | {f(r['acierto_%'], '{:.1f}')} % | "
            f"{f(r['sube_%'], '{:.0f}')} % | {f(r['neto_pb'])} | {f(r['extra_pb'])} |"), "",
           "## El jurado al cierre de 2024 (rasgos que demostraron acertar, por plazo)", ""]
    for k in cb.PLAZOS:
        beta, bajo = c.veredicto(k)
        sel = np.flatnonzero(bajo > 0)
        graf = sum(c.nombres[j] in graficos.RASGOS for j in sel)
        _, b2, bajo2 = c.calibracion(k)
        lin.append(f"- **{k}:** {len(sel)} de {len(c.nombres)} ({graf} del análisis de gráficos); voto común β {b2:+.3f}, "
                   f"límite bajo {bajo2:+.3f}. " + ("; ".join(f"{cb.nombre(c.nombres[j])} {beta[j]:+.3f}"
                                                              for j in sel[np.argsort(-np.abs(beta[sel]))][:8]) or "nadie"))
    lin += ["", "## A qué plazo entró (2022–2024)", "", "| Plazo | Apuestas | Acierto | Neto (pb) |", "|---|---|---|---|",
            *[f"| {k} | {g['n']} | {g['acierto_%']:.1f} % | {g['neto_pb']:+.2f} |" for k, g in r["por_plazo"].items()]]
    tri = v.assign(q=v.fecha.dt.to_period("Q").astype(str), ap=v.dir != 0).groupby("q").ap.mean()
    lin += ["", "## Cuándo se animó a entrar (parte de oportunidades por trimestre)", "",
            " · ".join(f"{k} {100 * val:.0f} %" for k, val in tri.items() if val > 0) or "Nunca.",
            "", "## Diagnóstico automático (2022–2024)", "",
            errores.texto(dg, "cerebro-v3") if dg else "Menos de 30 apuestas: no hay nada que diagnosticar."]
    RESULTADOS.write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
