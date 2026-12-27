"""LAB-PV1: ¿puede PROBABLE prever qué precios tocará el gráfico, comparándolo con gráficos parecidos, y sirve eso para
decidir si entrar ya o esperar un mejor precio? (protocolo en investigacion/LAB_PV1.md). Aprende en 2016–2020, elige la
forma en 2021, vuelve a aprender hasta 2021 y se juzga una vez en 2022–2024.
Uso: uv run python -m herramientas.labpv1 CARPETA"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import laboj1
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import dias, ojos
from probable import previsor as pv

RESULTADOS = RAIZ / "investigacion" / "LAB_PV1_resultados.md"
ELIGE, CORTE = "2021-01-01", "2022-01-01"
SEMILLA = 81227
NOTA = np.array([pv.donde(x) for x in pv.NOTA])
HORA = {k: f"{(570 + 15 * (k + 1)) // 60}:{(570 + 15 * (k + 1)) % 60:02d}" for k in pv.HORAS}


def brier(p: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Error por momento, media de las cinco distancias que se califican."""
    return np.mean([(p[:, j] - (u >= pv.REJILLA[j])) ** 2 for j in NOTA], axis=0)


def por_dia(fecha: pd.Series, x: np.ndarray) -> np.ndarray:
    return pd.Series(x).groupby(fecha.to_numpy()).mean().sort_index().to_numpy()


def prueba(x: np.ndarray) -> dict:
    return bootstrap(x, bloque=10, semilla=SEMILLA)


def conocido(t: pd.DataFrame, plazo: str) -> pd.DataFrame:
    """Quita la última sesión cuando la respuesta se sabe al cierre de la siguiente: esa ya es del tramo que se juzga."""
    return t if plazo == "hoy" else t.loc[t.fecha < t.fecha.max()]


def estudiar(t: pd.DataFrame, previa: pd.DataFrame | None = None, **ajuste) -> dict:
    """Toda la prueba sobre una tabla con los dos lados. `previa` es la misma tabla con el perfil horario medido solo hasta
    2020, para elegir en 2021. Devuelve lo que hace falta para el informe."""
    previa = t if previa is None else previa
    r = {"h": {}, "eleccion": {}, "ver": {}}
    antes, eleg, dis, ver = (previa.loc[previa.fecha < ELIGE], previa.loc[(previa.fecha >= ELIGE) & (previa.fecha < CORTE)],
                             t.loc[t.fecha < CORTE], t.loc[t.fecha >= CORTE])
    for n, plazo in enumerate(pv.PLAZOS):
        u = f"u_{plazo}"
        e = eleg.loc[eleg[u].notna()]
        p = pv.prever(pv.aprender(conocido(antes, plazo), plazo, SEMILLA, **ajuste), e, NOTA)
        notas = {f: float(por_dia(e.fecha, brier(q, e[u].to_numpy())).mean()) for f, q in p.items()}
        forma = min(pv.FORMAS, key=notas.get)
        base = min(pv.BASES, key=notas.get)
        r["eleccion"][plazo] = {"forma": forma, "base": base, "notas": notas}
        print(plazo, forma, base, notas, flush=True)
        sabe = pv.aprender(conocido(dis, plazo), plazo, SEMILLA, **ajuste)
        v = ver.loc[ver[u].notna()]
        p = pv.prever(sabe, v, NOTA)
        b = {f: brier(q, v[u].to_numpy()) for f, q in p.items()}
        dif = por_dia(v.fecha, b[base] - b[forma])
        r["h"][f"H{n + 1}"] = {**prueba(dif), "a": float(por_dia(v.fecha, b[forma]).mean()),
                               "b": float(por_dia(v.fecha, b[base]).mean())}
        r["ver"][plazo] = {"t": v[["activo", "fecha", "k", "lado", u]], "p": {f: q[:, NOTA] for f, q in p.items()}, "b": b}
        if plazo == "hoy":
            w = ver.loc[(ver.k == pv.HORAS[0]) & ver.u_hoy.notna()]
            cerca = np.nonzero(pv.REJILLA <= 1.0)[0]
            q = pv.prever(sabe, w, cerca)
            r["espera"] = {f: pv.esperar(w, np.nan_to_num(q[f], nan=0.0)) for f in ("curva", forma)}
            r["h"]["H4"] = prueba(por_dia(r["espera"][forma].fecha, r["espera"][forma].gana.to_numpy()))
            r["forma_espera"] = forma
        del sabe
    m, tasa = pv.ajustar_primero(conocido(dis, "manana"), **({"hoja": ajuste["hoja"]} if "hoja" in ajuste else {}))
    v = ver.loc[(ver.lado == 1) & ver.primero.notna()]
    q, y = m.predict_proba(v[["k", *pv.RASGOS]].to_numpy(np.float32))[:, 1], v.primero.to_numpy(float)
    a, b = (q - y) ** 2, (tasa - y) ** 2
    r["h"]["H3"] = {**prueba(por_dia(v.fecha, b - a)), "a": float(por_dia(v.fecha, a).mean()), "b": float(por_dia(v.fecha, b).mean())}
    r["primero"] = pd.DataFrame({"fecha": v.fecha.to_numpy(), "p": q, "y": y})
    r["pasa"] = laboj1.holm({k: x["p"] for k, x in r["h"].items()})
    return r


def escribir(r: dict, n_dis: int) -> list[str]:
    h, pasa = r["h"], r["pasa"]
    v = r["ver"]["hoy"]["t"]
    L = ["# LAB-PV1 · ¿se puede prever qué precios tocará el gráfico? (resultados)", "",
         (f"{v.activo.nunique()} activos, velas SIP de 15 min. Aprende en 2016–2021 ({n_dis:,} miradas) y se juzga una vez en 2022–2024 "
          f"({len(v):,} miradas en {v.fecha.nunique()} sesiones). La forma se eligió en 2021. 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | error | error de la base | mejora | p | Holm |", "|---|---|---|---|---|---|---|"]
    f1, f2 = (r["eleccion"][p]["forma"] for p in pv.PLAZOS)
    b1, b2 = (r["eleccion"][p]["base"] for p in pv.PLAZOS)
    for k, que in (("H1", f"qué tocará hoy: {f1} frente a {b1}"), ("H2", f"qué tocará hasta mañana: {f2} frente a {b2}"),
                   ("H3", "qué toca primero, arriba o abajo, frente a la frecuencia de siempre")):
        x = h[k]
        L.append(f"| {k} | {que} | {x['a']:.5f} | {x['b']:.5f} | {100 * x['media'] / x['b']:+.2f} % | {x['p']:.4f} | {'pasa' if pasa[k] else 'no pasa'} |")
    x, w = h["H4"], r["espera"][r["forma_espera"]]
    L.append(f"| H4 | esperar un mejor precio frente a entrar ya, a las 10:30 | {x['media']:+.2f} pb | 0 | IC 90 % {x['ic90'][0]:+.2f} a "
             f"{x['ic90'][1]:+.2f} | {x['p']:.4f} | {'pasa' if pasa['H4'] else 'no pasa'} |")
    L += ["", "## Elección en 2021 (error medio)", "", "| plazo | " + " | ".join((*pv.BASES, *pv.FORMAS)) + " | base | elegida |", "|---|---|---|---|---|---|---|---|---|"]
    for p in pv.PLAZOS:
        e = r["eleccion"][p]
        L.append(f"| {'hoy' if p == 'hoy' else 'mañana'} | " + " | ".join(f"{e['notas'][f]:.5f}" for f in (*pv.BASES, *pv.FORMAS)) + f" | {e['base']} | {e['forma']} |")
    for p, forma in zip(pv.PLAZOS, (f1, f2)):
        d = r["ver"][p]
        u = d["t"][f"u_{p}"].to_numpy()
        L += ["", f"## Hasta {'el cierre de hoy' if p == 'hoy' else 'el cierre de mañana'}: lo que dijo y lo que pasó (2022–2024, {forma})", "",
              "| dijo | veces | tocó |", "|---|---|---|"]
        q = d["p"][forma].ravel()
        y = np.column_stack([u >= x for x in pv.NOTA]).ravel()
        caja = np.minimum((10 * q).astype(int), 9)
        L += [f"| {10 * i}–{10 * i + 10} % | {(caja == i).sum():,} | {100 * y[caja == i].mean():.1f} % |" for i in range(10) if (caja == i).any()]
        seg = (q >= 0.8) | (q <= 0.2)
        L += ["", f"Seguro (80 % o más) en {100 * seg.mean():.0f} % de las preguntas; ahí acierta {100 * ((q >= 0.5) == y)[seg].mean():.1f} %. " +
              f"En todas: {100 * ((q >= 0.5) == y).mean():.1f} %, contra {100 * ((d['p']['curva'].ravel() >= 0.5) == y).mean():.1f} % de la curva.", "",
              "| distancia | tocó | acierto curva | acierto elegida |", "|---|---|---|---|"]
        L += [f"| {x:g} | {100 * (u >= x).mean():.0f} % | " + " | ".join(
            f"{100 * ((d['p'][f][:, j] >= 0.5) == (u >= x)).mean():.1f} %" for f in ("curva", forma)) + " |" for j, x in enumerate(pv.NOTA)]
        L += ["", "Mejora frente a la base, por cortes (lo de riesgo, frente a la curva):", "",
              "| corte | riesgo | parecidos | modelo | mezcla |", "|---|---|---|---|---|"]
        base = r["eleccion"][p]["base"]
        cortes = [(str(a), d["t"].fecha.dt.year.to_numpy() == a) for a in (2022, 2023, 2024)]
        cortes += [(HORA[k], d["t"].k.to_numpy() == k) for k in pv.HORAS]
        cortes += [(n, d["t"].lado.to_numpy() == s) for n, s in (("hacia arriba", 1), ("hacia abajo", -1))]
        for nombre, m in cortes:
            if m.any():
                L.append(f"| {nombre} | " + " | ".join(f"{100 * (1 - d['b'][f][m].mean() / d['b'][b][m].mean()):+.2f} %"
                                                       for f, b in (("riesgo", "curva"), *((f, base) for f in pv.FORMAS))) + " |")
        por = pd.DataFrame({"a": d["t"].activo.to_numpy(), "x": d["b"][forma], "c": d["b"][base]}).groupby("a").mean()
        L += ["", f"Mejora en {(por.x < por.c).sum()} de {len(por)} activos."]
    L += ["", "## Entrar ya o esperar (2022–2024, 10:30 de Nueva York)", "",
          "| con qué | espera | promete | se cumplió | mejora media | compras | ventas |", "|---|---|---|---|---|---|---|"]
    for f, w in r["espera"].items():
        z = w.loc[w.espera]
        L.append(f"| {f} | {100 * w.espera.mean():.0f} % | {100 * z.promete.mean():.0f} % | {100 * z.llego.mean():.0f} % | {por_dia(w.fecha, w.gana.to_numpy()).mean():+.2f} pb | "
                 f"{w.gana[w.lado == -1].mean():+.2f} pb | {w.gana[w.lado == 1].mean():+.2f} pb |")
    x = r["primero"]
    fuerte = np.abs(x.p - 0.5) >= 0.05
    L += ["", (f"¿Qué toca primero? Acierto {100 * ((x.p >= 0.5) == (x.y == 1)).mean():.1f} % (arriba primero: {100 * x.y.mean():.1f} %). Con 55 % o más de "
               f"certeza, {int(fuerte.sum()):,} veces y {100 * ((x.p >= 0.5) == (x.y == 1))[fuerte].mean() if fuerte.any() else 0:.1f} % de acierto."), "",
          "Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: saber qué precio se toca no dice si conviene comprar."]
    return L


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cts = laboj1.cortas(laboj1.INICIO, "2024-12-31")
    with ThreadPoolExecutor(4) as ej:
        barras = dict(zip(dias.UNIVERSO, ej.map(lambda a: laboj1.velas(a, carpeta), dias.UNIVERSO)))
    paneles = [ojos.panel(b, a, cts) for a, b in barras.items()]
    del barras
    t, previa = (pd.concat([pv.tabla(paneles, prf, lado) for lado in ojos.LADOS.values()], ignore_index=True)
                 for prf in (ojos.perfil(paneles, "2021-12-31"), ojos.perfil(paneles, "2020-12-31")))
    print(f"{len(paneles)} activos, {len(t):,} miradas", flush=True)
    L = escribir(estudiar(t, previa), int((t.fecha < CORTE).sum()))
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
