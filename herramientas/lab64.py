"""LAB-64: gimnasio a ciegas. El cerebro revive 2016–2021 miles de veces en mundos remuestreados, sin saber qué viene,
y aprende entre corridas qué forma de aprender rinde; luego se verifica una vez en 2022–2024 en orden de reloj
(protocolo en investigacion/LAB64.md). Cada corrida del laboratorio continúa el estado anterior.

Uso: uv run python -m herramientas.lab64 CARPETA   (GIMNASIO_MINUTOS limita el tiempo; por defecto 30)
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.lab59 import cargar
from probable import gimnasio as gm

ESTADO = RAIZ / "calibraciones" / "lab64_gimnasio.json"
RESULTADOS = RAIZ / "investigacion" / "LAB64_resultados.md"
SEMILLA = 64
MAX_CORRIDAS = 5000
CONTROLES = (10, 30, 100, 300, 1000, 3000, 10000, 30000)


def resumen(v: pd.DataFrame) -> dict:
    a = v.loc[v.dir != 0]
    out = {"oportunidades": len(v), "apuestas": len(a), "entra_%": 100 * len(a) / max(len(v), 1),
           "por_oportunidad_pb": 1e4 * float(v.neto.mean()),
           "acierto_%": 100 * float((a.dir * a.R > 0).mean()) if len(a) else float("nan"),
           "sube_%": 100 * float((a.dir > 0).mean()) if len(a) else float("nan"),
           "sobre_deriva_oportunidad_pb": 1e4 * float(v.extra.mean()),
           "neto_pb": 1e4 * float(a.neto.mean()) if len(a) else float("nan"),
           "extra_pb": 1e4 * float(a.extra.mean()) if len(a) else float("nan"),
           "dias": int(a.fecha.nunique())}
    out["H_oportunidad"] = bootstrap(v.groupby("fecha").neto.mean().to_numpy(), semilla=SEMILLA)
    if out["dias"] >= 40:
        dia = a.groupby("fecha")
        out["H_neto"] = bootstrap(dia.neto.mean().to_numpy(), semilla=SEMILLA)
        out["H_deriva"] = bootstrap(dia.extra.mean().to_numpy(), semilla=SEMILLA)
    return out


def main(lab: str = "LAB-64", objetivo: str = "neto", estado: Path = ESTADO, resultados: Path = RESULTADOS,
         protocolo: str = "investigacion/LAB64.md", preparar=None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    minutos = float(os.environ.get("GIMNASIO_MINUTOS", "30"))
    d = preparar(Path(sys.argv[1])) if preparar else gm.matrices(cargar(Path(sys.argv[1])))
    previo = json.loads(estado.read_text(encoding="utf-8")) if estado.exists() else None
    g = gm.Gimnasio.de_dict(previo["gimnasio"]) if previo else gm.Gimnasio(d.nombres, SEMILLA, objetivo, list(d.conjuntos), len(d.plazos))
    primera = previo is None
    corridas_antes = g.corridas
    rng = np.random.default_rng([SEMILLA, corridas_antes])
    controles, t0 = {}, time.time()
    while g.corridas - corridas_antes < MAX_CORRIDAS and time.time() - t0 < 60 * minutos:
        gm.corrida(g, d, rng)
        if g.corridas in CONTROLES:
            controles[g.corridas] = g.mejor(minimo=3 if g.corridas < 300 else 10)
    hechas = g.corridas - corridas_antes
    elegida = g.mejor()
    controles[g.corridas] = elegida

    cache: dict[tuple, pd.DataFrame] = {}

    def ver(c):
        if c not in cache:
            cache[c] = gm.verificar(d, c, g.robustos)
        return cache[c]

    ve, vd = ver(elegida), ver(gm.DEFECTO)
    re, rd = resumen(ve), resumen(vd)
    par = (ve.neto - vd.neto).groupby(ve.fecha).mean()
    h2 = bootstrap(par.to_numpy(), semilla=SEMILLA)
    pasa1 = bool(re.get("H_neto", {}).get("p", 1) < 0.05 and re.get("H_deriva", {}).get("p", 1) < 0.05
                 and re["neto_pb"] > 0 and re["extra_pb"] > 0)
    pasa2 = h2["p"] < 0.05 and h2["media"] > 0
    pasa3 = re["H_oportunidad"]["p"] < 0.05 and re["H_oportunidad"]["media"] > 0

    def nota(c):
        s = g.stats.get(g.clave(c))
        return (s[1] / s[0], int(s[0])) if s else (float("nan"), 0)

    def f(val, fmt="{:+.2f}"):
        return "—" if val is None or (isinstance(val, float) and not np.isfinite(val)) else fmt.format(val)

    def p_(h):
        return f(h.get("p") if h else None, "{:.3f}")

    def nombre(c):
        return f"{c[0]}, olvido {c[1]}, previa {c[2]:g}, umbral {c[3]:g}"

    validez = ("Esta es la **primera corrida**: su veredicto es el pre-registrado." if primera else
               f"Corrida de continuación (ya llevaba {corridas_antes} vidas). El veredicto pre-registrado es el de la "
               "primera corrida; esta verificación es descriptiva porque 2022–2024 ya se miró.")
    meta = "pb netos por oportunidad" if g.objetivo == "neto" else "pb por oportunidad sobre «siempre sube»"
    lin = [f"# {lab} · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)", "",
           (f"Generado por `herramientas/{lab.lower().replace('-', '')}.py` con el protocolo `{protocolo}`. "
           f"Nota de cada vida: {meta}."), "",
           f"En esta corrida el cerebro vivió **{hechas} vidas a ciegas** (total acumulado: {g.corridas}), cada una de "
           f"~{gm.BLOQUES * gm.BLOQUE} sesiones remuestreadas de 2016–2021 con {gm.ACTIVOS_POR_MUNDO} activos al azar. "
           f"Entre vidas aprendió cuál de {len(g.configuraciones())} formas de aprender rinde. 2022–2024 no entró al "
           "gimnasio; se usa solo para verificar. " + validez, "",
           (f"**Elegida:** {nombre(elegida)} (nota en el gimnasio {f(nota(elegida)[0])} pb por oportunidad en "
           f"{nota(elegida)[1]} vidas)."), "",
           f"## Hipótesis (2022–2024, orden de reloj, {len(d.activos)} activos)", "",
           (f"- **H1 (cuando entra, gana tras costos y a «siempre sube»):** {re['apuestas']} apuestas; neto {f(re['neto_pb'])} pb "
            f"(p {p_(re.get('H_neto'))}); sobre la deriva {f(re['extra_pb'])} pb (p {p_(re.get('H_deriva'))}). "
            f"**{'PASA' if pasa1 else 'No pasa'}.**"),
           (f"- **H2 (lo aprendido en el gimnasio mejora al cerebro por defecto):** {1e4 * h2['media']:+.3f} pb por "
            f"oportunidad y sesión (p {h2['p']:.3f}). **{'PASA' if pasa2 else 'No pasa'}.**"),
           (f"- **H3 (gana a esperar siempre):** {f(re['por_oportunidad_pb'], '{:+.3f}')} pb por oportunidad "
            f"(p {p_(re['H_oportunidad'])}). **{'PASA' if pasa3 else 'No pasa'}.**"), "",
           "| Cerebro | Oportunidades | Entra | Dice sube | Acierto | Neto por apuesta (pb) | Sobre deriva (pb) | Por oportunidad (pb) |",
           "|---|---|---|---|---|---|---|---|"]
    for n, r in (("elegido por el gimnasio", re), ("por defecto (cerebro-v1 sin explorar)", rd)):
        lin.append(f"| {n} | {r['oportunidades']} | {r['entra_%']:.0f} % | {f(r['sube_%'], '{:.0f}')} % | "
                   f"{f(r['acierto_%'], '{:.1f}')} % | "
                   f"{f(r['neto_pb'])} | {f(r['extra_pb'])} | {f(r['por_oportunidad_pb'], '{:+.3f}')} |")
    lin += ["", "## Curva de aprendizaje: ¿lo que aprende en el gimnasio sirve fuera?", "",
            "Si la nota del gimnasio sube pero la verificación no, aprendió el pasado de memoria (sobreajuste).", "",
            "| Vidas | Configuración elegida | Nota en el gimnasio (pb) | Verificación 2022–2024 (pb netos por oportunidad) | Sobre deriva por oportunidad (pb) | Entra |",
            "|---|---|---|---|---|---|"]
    for k in sorted(controles):
        c = controles[k]
        r = resumen(ver(c))
        lin.append(f"| {k} | {nombre(c)} | {f(nota(c)[0])} | {f(r['por_oportunidad_pb'], '{:+.3f}')} | "
                   f"{f(r['sobre_deriva_oportunidad_pb'], '{:+.3f}')} | {r['entra_%']:.0f} % |")
    top = sorted(((s[1] / (s[0] + 2), k, s[0]) for k, s in g.stats.items() if s[0] >= 10), reverse=True)
    lin += ["", "## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)", "",
            "| Configuración | Vidas | Nota media (pb por oportunidad) |", "|---|---|---|"]
    for m, k, n in [*top[:6], *top[-4:]] if len(top) > 10 else top:
        lin.append(f"| {nombre(g.de_clave(k))} | {n} | {m:+.3f} |")
    por = {}
    for k, s in g.stats.items():
        conj = k.split("|")[0]
        a = por.setdefault(conj, [0, 0.0])
        a[0] += s[0]
        a[1] += s[1]
    lin += ["", "Por qué mira: " + " · ".join(f"{c} {v[1] / v[0]:+.2f} pb ({v[0]} vidas)" for c, v in por.items() if v[0]), "",
            "## Rasgos con signo estable entre mundos", "",
            f"Un rasgo es robusto si apunta al mismo lado en ≥ {100 * gm.CONSISTENCIA:.0f} % de los mundos en al menos 2 "
            f"plazos ({g.mundos} mundos). Robustos: "
            + (", ".join(g.robustos) if g.robustos else "todavía no se fijan (hacen falta "
               f"{gm.MIN_ROBUSTOS} mundos)") + "."]
    cons = pd.DataFrame(g.consistencia(), index=g.nombres, columns=d.plazos)
    lin += ["", "| Rasgo | " + " | ".join(d.plazos) + " |", "|---|" + "---|" * len(d.plazos)]
    for n, fila in cons.loc[cons.mean(1).sort_values(ascending=False).index[:12]].iterrows():
        lin.append(f"| {n} | " + " | ".join(f"{100 * v:.0f} %" for v in fila) + " |")
    resultados.write_text("\n".join(lin) + "\n", encoding="utf-8")
    estado.write_text(json.dumps({"protocolo": protocolo, "elegida": list(elegida),
                                  "gimnasio": g.a_dict()}, ensure_ascii=False), encoding="utf-8")
    print(resultados.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
