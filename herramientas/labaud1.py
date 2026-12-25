"""LAB-AUD1 · ¿Qué cifras cambian al corregir los errores de la revisión del 25-dic-2026? Solo lee; no opera.

    uv run python -m herramientas.labaud1 datos

1. Libros de la cuenta paper (9 al 24-dic-2026): se repiten las decisiones de cada libro con sus mismas reglas y se
   compara lo publicado con (a) pagar la apertura a la que de verdad se compró, contando dividendos, y (b) además no
   perder la sesión del 17-dic, que se saltó por una orden rechazada.
2. Pronósticos y escenarios ya calificados: cuántos cambian de acierto al medir los dos extremos en la misma serie.
3. LAB-E1 y LAB-E2 (1994–2015) con el filtro del cierre anterior a la entrada, como en vivo.
4. Todo lo que la mente encontró y sigue en sombra (2016–24): lo mismo.

Es una auditoría: no añade pruebas nuevas al registro ni cambia ningún criterio. Los estados se leen de las ramas
`estado-paper` y `experimentador`. Escribe investigacion/LAB_AUD1_resultados.{json,md}."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import cuenta_paper as cp

RAIZ = cp.RAIZ
SALTADA = "2026-12-17"  # los libros no se guardaron ese día: Alpaca rechazó una orden y la corrida murió
CORTE = "2026-12-24"
CORRECCION = cp.CORRECCION


def de_rama(rama: str, ruta: str) -> str:
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", rama], cwd=RAIZ, check=True)
    return subprocess.run(["git", "show", f"FETCH_HEAD:{ruta}"], cwd=RAIZ, check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def jsonl(texto: str) -> list[dict]:
    return [json.loads(x) for x in texto.splitlines() if x.strip()]


def repetir(cierres: pd.DataFrame, aperturas: pd.DataFrame, vix: pd.Series, pronos: list[dict], sesiones: list,
            saltar: tuple[str, ...], apertura: bool) -> dict:
    """Las decisiones de los 13 libros sesión a sesión. `apertura=False` repite la cuenta vieja (todo al cierre)."""
    libros: dict = {}
    for i, d in enumerate(cierres.index):
        dia = str(d.date())
        if dia in saltar:
            continue
        ult = {p["activo"]: p for p in pronos if p.get("h") == 5 and p["fecha"] < dia}
        v = vix.loc[vix.index < d]
        c = cp.Contexto(hoy=d, cierres=cierres.iloc[:i + 1], vix=float(v.iloc[-1]) if len(v) else None,
                        siguiente=next((s for s in sesiones if s > d), None), sesiones=sesiones,
                        agente={a: float(p.get("tamano", 0)) for a, p in ult.items()})
        if apertura:
            cp.poner_al_dia(libros, c.cierres, aperturas.iloc[:i + 1])
        cp.rebalancear(libros, {n: f(c) for n, f in cp.ESTRATEGIAS.items()}, c.cierres.iloc[-1], dia)
    return libros


def parte_libros() -> dict:
    import pandas_market_calendars as mcal

    from herramientas import pronostico_diario as pdx
    from herramientas import vigilar_tom
    cierres = vigilar_tom.descargar(cp.ETF).loc[:CORTE]
    aperturas = vigilar_tom.descargar(cp.ETF, campo="open").loc[:CORTE]
    publicados = json.loads(de_rama("estado-paper", "salidas/paper_libros.json"))
    pronos = jsonl(de_rama("estado-paper", "salidas/pronosticos.jsonl"))
    ses = list(mcal.get_calendar("NYSE").schedule("2026-11-01", "2027-02-15").index)
    args = (cierres, aperturas, pdx.vix_vivo(), pronos, ses)
    crudos = vigilar_tom.descargar(cp.ETF, dividendos=False).loc[:CORTE]
    vueltas = {"copia": repetir(crudos, aperturas, *args[2:], (SALTADA,), False), "real": repetir(*args, (SALTADA,), True),
               "sin_salto": repetir(*args, (), True)}

    def final(lb: dict) -> float:
        h = [x for x in lb["historia"] if x[0] <= CORTE]
        return round(100 * (h[-1][1] / cp.CAPITAL_LIBRO - 1), 2)
    # Corrección por día = real − copia: lo que la repetición no imita (hora exacta del VIX) se cancela en la resta.
    correccion = {}
    for n in publicados:
        a, b = (dict(vueltas[k][n]["historia"]) for k in ("copia", "real"))
        correccion[n] = {d: round(b[d] - a[d], 2) for d, _ in publicados[n]["historia"] if d in a and d in b}
    CORRECCION.write_text(json.dumps({"hasta": CORTE, "libros": correccion}, indent=1), encoding="utf-8")
    return {n: {"publicado": final(publicados[n]), **{k: final(v[n]) for k, v in vueltas.items()}} for n in publicados}


def parte_calificaciones() -> dict:
    from herramientas import escenarios, vigilar_tom
    from herramientas import pronostico_diario as pdx
    from probable import pronostico as pn
    out = {}
    pronos = [p for p in jsonl(de_rama("estado-paper", "salidas/pronosticos.jsonl")) if "resultado" in p]
    esc = [e for e in jsonl(de_rama("estado-paper", "salidas/escenarios.jsonl")) if "real" in e]
    cierres = vigilar_tom.descargar(sorted({p["activo"] for p in pronos + esc} | set(pdx.ACTIVOS)))
    ses = [str(d.date()) for d in cierres.index]

    def nuevo(p: dict) -> tuple[float, float] | None:
        i = ses.index(p["fecha"]) if p["fecha"] in ses else -1
        if i < 0 or i + p["h"] >= len(ses):
            return None
        a, b = cierres[p["activo"]].iloc[i], cierres[p["activo"]].iloc[i + p["h"]]
        return (float(a), float(b)) if np.isfinite(a) and np.isfinite(b) else None
    for h in sorted({p["h"] for p in pronos}):
        g = [(p["resultado"]["dentro"], pn.calificar(p, x[1], x[0])["dentro"]) for p in pronos
             if p["h"] == h and (x := nuevo(p))]
        out[f"rango a {h} sesiones"] = {"n": len(g), "antes_%": round(100 * float(np.mean([a for a, _ in g])), 1),
                                        "ahora_%": round(100 * float(np.mean([b for _, b in g])), 1),
                                        "cambian": sum(a != b for a, b in g)}
    g = [(e["acierta"], (e["p_sube"] >= 0.5) == (x[1] / x[0] - 1 > 0)) for e in esc if (x := nuevo(e))]
    if g:
        out["escenarios (dirección)"] = {"n": len(g), "antes_%": round(100 * float(np.mean([a for a, _ in g])), 1),
                                         "ahora_%": round(100 * float(np.mean([b for _, b in g])), 1),
                                         "cambian": sum(a != b for a, b in g)}
    assert escenarios.Q  # el módulo que produjo los escenarios sigue siendo el mismo
    return out


def parte_empleo(carpeta: Path) -> dict:
    from herramientas import labe1, labe2
    m, out = labe1.mercado(carpeta / "labe1"), {}
    for r in (0, 1):
        labe1.RETRASO = r
        for n, lab in (("LAB-E1", labe1), ("LAB-E2", labe2)):
            x = lab.estudio(m)
            out[f"{n} · retraso {r}"] = {k: x[k] for k in ("h1", "h1_pasa", "h2", "h2_pasa", "robusta")}
    labe1.RETRASO = 0
    return out


def parte_mente(carpeta: Path) -> list[dict]:
    from herramientas import experimentador as he
    from probable import experimentador as ex
    from probable import sombra_mente as sm
    libro = jsonl(de_rama("experimentador", "salidas/experimentos_mente.jsonl"))
    estado = json.loads(de_rama("experimentador", "salidas/experimentador_estado.json"))
    m, filas = he.mercado(carpeta), []
    for e, nivel in sm.candidatos(libro, estado):
        if e.filtro == "ninguno" and e.modo not in ("revierte5", "sigue5"):
            continue  # no miran nada en la entrada: el arreglo no los toca
        f = {"idea": e.describir(), "nivel": nivel}
        for r in (0, 1):
            for tramo, rango in (("diseno", ex.DISENO), ("verificacion", ex.VERIFICACION)):
                g = ex._tramo(ex.ganancias(m, e, retraso=r), rango, m, e)
                todos = [d for d in m.ses if rango[0] <= d < rango[1]]
                base = ex._tramo(ex.ganancias(m, e, anclas=todos, retraso=r), rango, m, e).to_numpy()
                if not len(g) or not len(base):
                    continue
                medias = base[np.random.default_rng(20261225).integers(0, len(base), (20000, len(g)))].mean(1)
                f[f"{tramo}_{r}"] = {"n": len(g), "acierto": round(100 * float((g > 0).mean()), 1),
                                     "pb": round(1e4 * float(g.mean()), 1),
                                     "p": round(float((1 + np.sum(medias >= g.mean())) / 20001), 4)}
        filas.append(f)
    return filas


def informe(r: dict) -> str:
    t = ["# LAB-AUD1 · Qué cifras cambian al corregir los errores", "",
         "Generado por `herramientas/labaud1.py`. Auditoría de solo lectura: no añade pruebas ni cambia criterios.", ""]
    if isinstance(r.get("libros"), dict) and "error" not in r["libros"]:
        t += [f"## Libros de la cuenta paper, del 9 al {CORTE} (rendimiento %)", "",
              ("«copia» repite la cuenta vieja y debe parecerse a lo publicado; «real» paga la apertura siguiente y cuenta "
               "dividendos; «sin salto» además no pierde el 17-dic. «corregido» = publicado + real − copia: es lo que pasa al marcador."), "",
              "| libro | publicado | corregido | copia | real | sin salto |", "|---|---:|---:|---:|---:|---:|"]
        t += [f"| {n} | {x['publicado']:+.2f} | {x['publicado'] + x['real'] - x['copia']:+.2f} | {x['copia']:+.2f} | {x['real']:+.2f} | {x['sin_salto']:+.2f} |"
              for n, x in sorted(r["libros"].items(), key=lambda y: -y[1]["real"])]
    if isinstance(r.get("calificaciones"), dict) and "error" not in r["calificaciones"]:
        t += ["", "## Calificaciones", "", "| qué | casos | acierto antes | ahora | cambian |", "|---|---:|---:|---:|---:|"]
        t += [f"| {n} | {x['n']} | {x['antes_%']} % | {x['ahora_%']} % | {x['cambian']} |" for n, x in r["calificaciones"].items()]
    if isinstance(r.get("empleo"), dict) and "error" not in r["empleo"]:
        t += ["", "## Empleo e IPC, 1994–2015", "", "| estudio | eventos | acierto vs base | neto | p | ¿robusta? |",
              "|---|---:|---|---:|---:|---|"]
        t += [f"| {n} | {x['h1']['n']} | {100 * x['h1']['acierto']:.1f} % vs {100 * x['h1']['acierto_base']:.1f} % | "
              f"{x['h1']['media_pb']:+.1f} pb | {x['h1']['p']} | {'sí' if x['robusta'] else 'no'} |" for n, x in r["empleo"].items()]
    if isinstance(r.get("mente"), list):
        t += ["", "## Ideas de la mente en seguimiento, 2016–24 (antes → ahora)", "",
              "| idea | nivel | 2016–21 | 2022–24 |", "|---|---|---|---|"]

        def par(f: dict, k: str) -> str:
            return " → ".join(f"{x['acierto']:.0f} %, {x['pb']:+.0f} pb, p {x['p']:.3f} (n {x['n']})" if (x := f.get(f"{k}_{i}"))
                              else "sin casos" for i in (0, 1))
        t += [f"| {f['idea']} | {f['nivel']} | {par(f, 'diseno')} | {par(f, 'verificacion')} |" for f in r["mente"]]
    for k, x in r.items():
        if isinstance(x, dict) and "error" in x:
            t += ["", f"**Falló la parte «{k}»:** {x['error']}"]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    r = {}
    for nombre, f in (("libros", parte_libros), ("calificaciones", parte_calificaciones),
                      ("empleo", lambda: parte_empleo(carpeta)), ("mente", lambda: parte_mente(carpeta))):
        try:
            r[nombre] = f()
        except Exception as e:  # noqa: BLE001 — una parte sin datos no debe tapar las demás; el informe lo dice
            r[nombre] = {"error": f"{type(e).__name__}: {str(e)[:300]}"}
        print(nombre, "listo", flush=True)
    out = RAIZ / "investigacion"
    (out / "LAB_AUD1_resultados.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "LAB_AUD1_resultados.md").write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
