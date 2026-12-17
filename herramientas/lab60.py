"""LAB-60: cerebro-v2, el cerebro integrado que se autocalibra: aprende cuánto vale su propia predicción y solo entra
cuando ya demostró que se cumple (protocolo en investigacion/LAB60.md). Uso: uv run python -m herramientas.lab60 CARPETA"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from herramientas import lab54
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.lab59 import SEMILLA, apuestas, cargar, diferencia_pareada, resumen
from probable import cerebro_integrado as cb
from probable import errores

ESTADO = RAIZ / "calibraciones" / "lab60_cerebro.json"
RESULTADOS = RAIZ / "investigacion" / "LAB60_resultados.md"


def brier_por_sesion(x, d):
    """H3 usa todas las inclinaciones maduras, con independencia del plazo elegido."""
    q = x.loc[x.fecha >= lab54.PRUEBA, ["fecha", "R_2 h"]].join(d[["p_sube_2h"]])
    q = q.dropna(subset=["R_2 h", "p_sube_2h"])
    sube = (q["R_2 h"] > 0).astype(float)
    base = float(sube.mean())
    return base, ((base - sube) ** 2 - (q.p_sube_2h - sube) ** 2).groupby(q.fecha).mean()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = cargar(Path(sys.argv[1]))
    c1, c2 = cb.Cerebro(), cb.Cerebro(version=cb.VERSION2)
    d1, d2 = cb.recorrer(x, c1), cb.recorrer(x, c2)
    v1, v2 = apuestas(x, d1), apuestas(x, d2)
    p1, p2 = (v.loc[v.fecha >= lab54.PRUEBA] for v in (v1, v2))
    r1, r2 = resumen(p1), resumen(p2)
    ESTADO.write_text(json.dumps(c2.a_dict() | {"protocolo": "investigacion/LAB60.md", "hasta": "2024-12-31"}), encoding="utf-8")
    pasa1 = bool(r2.get("H_neto", {}).get("p", 1) < 0.05 and r2.get("H_deriva", {}).get("p", 1) < 0.05
                 and r2["neto_pb"] > 0 and r2["extra_pb"] > 0)
    # H2: aprendió de sus errores = gana (o pierde menos) por oportunidad que cerebro-v1 (esperar = 0).
    h2 = bootstrap(diferencia_pareada(p2, p1).to_numpy(), semilla=SEMILLA)
    # H3: su inclinación a 2 h calibrada tiene mejor Brier que la tasa de subida fija de 2022–2024.
    base, dif = brier_por_sesion(x, d2)
    h3 = bootstrap(dif.to_numpy(), semilla=SEMILLA)
    pasa2, pasa3 = h2["p"] < 0.05 and h2["media"] > 0, h3["p"] < 0.05 and h3["media"] > 0
    prueba = p2.loc[p2.dir != 0]
    dg = errores.diagnosticar(prueba.assign(r=prueba.R), minimo=300) if len(prueba) >= 30 else None

    def f(val, fmt="{:+.2f}"):
        return "—" if val is None or (isinstance(val, float) and not np.isfinite(val)) else fmt.format(val)

    def p_(h):
        return f(h.get("p") if h else None, "{:.3f}")

    lin = ["# LAB-60 · resultados (cerebro-v2: se autocalibra y solo entra cuando demostró que acierta)", "",
           "Generado por `herramientas/lab60.py` con el protocolo `investigacion/LAB60.md`.", "",
           f"{len(x)} momentos de decisión de 16 activos (2016–2024), {len(cb.RASGOS)} cosas observadas. Se juzga 2022–2024.", "",
           "## Hipótesis", "",
           (f"- **H1 (cuando entra, gana tras costos y a «siempre sube»):** {r2['apuestas']} apuestas; neto {f(r2['neto_pb'])} pb "
            f"(p {p_(r2.get('H_neto'))}); sobre la deriva {f(r2['extra_pb'])} pb (p {p_(r2.get('H_deriva'))}). "
            f"**{'PASA' if pasa1 else 'No pasa'}.**"),
           (f"- **H2 (aprendió de sus errores: rinde más por oportunidad que cerebro-v1):** {1e4 * h2['media']:+.3f} pb por "
            f"oportunidad y sesión (p {h2['p']:.3f}). **{'PASA' if pasa2 else 'No pasa'}.**"),
           (f"- **H3 (su inclinación a 2 h calibrada predice mejor que la tasa fija {100 * base:.1f} %):** Brier "
            f"base menos Brier v2 {1e4 * h3['media']:+.2f} ×10⁻⁴ por sesión (p {h3['p']:.3f}). "
            f"Positivo favorece a v2. **{'PASA' if pasa3 else 'No pasa'}.**"), "",
           "| Versión | Oportunidades | Espera | Apuestas | Acierto | Dice sube | Neto (pb) | Sobre deriva (pb) |",
           "|---|---|---|---|---|---|---|---|"]
    for nombre, r in (("cerebro-v1", r1), ("cerebro-v2 (autocalibrado)", r2)):
        lin.append(f"| {nombre} | {r['oportunidades']} | {r['espera_%']:.0f} % | {r['apuestas']} | {f(r['acierto_%'], '{:.1f}')} % | "
                   f"{f(r['sube_%'], '{:.0f}')} % | {f(r['neto_pb'])} | {f(r['extra_pb'])} |")
    lin += ["", "## Cuánto vale su propia predicción al cierre de 2024", "",
            "β = 1 sería una predicción que se cumple entera; 0, que no vale nada. Solo entra si el límite bajo es > 0.", "",
            "| Plazo | β | Límite bajo | Apuestas 2022–2024 |", "|---|---|---|---|"]
    for k in cb.PLAZOS:
        _, beta, bajo = c2.calibracion(k)
        lin.append(f"| {k} | {beta:+.3f} | {bajo:+.3f} | {r2['por_plazo'].get(k, {}).get('n', 0)} |")
    mes = v2.assign(mes=v2.fecha.dt.to_period("Q").astype(str), ap=v2.dir != 0).groupby("mes").ap.mean()
    lin += ["", "## Cuándo se animó a entrar (parte de oportunidades por trimestre)", "",
            " · ".join(f"{k} {100 * val:.0f} %" for k, val in mes.items() if val > 0) or "Nunca: en 2016–2024 nunca demostró que acierta.",
            "", "## Diagnóstico automático (2022–2024)", "",
            errores.texto(dg, "cerebro-v2") if dg else "Menos de 30 apuestas: no hay nada que diagnosticar."]
    RESULTADOS.write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
