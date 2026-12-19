"""LAB-70: evolución de estrategias (protocolo en investigacion/LAB70.md). Población de 200 estrategias hechas de
piezas de gráficos, impulso, reversión, calendario y filtros; compiten en mundos barajados de 2016–2021 (79 activos
diarios), se cruzan y mutan; decide el grupo de las 20 mejores. Cada corrida continúa la anterior (estado en
calibraciones/lab70_gimnasio.json). La primera corrida da el veredicto pre-registrado sobre 2022–2024; las siguientes
lo repiten solo como descripción. Uso: uv run python -m herramientas.lab70 CARPETA"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab65
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import evolucion as ev
from probable import tendencia_movil as tm

ESTADO = RAIZ / "calibraciones" / "lab70_gimnasio.json"
RESULTADOS = RAIZ / "investigacion" / "LAB70_resultados.md"
MAX_GENERACIONES = 3000
SEMILLA = 70


def diario(x: np.ndarray, d: ev.Datos, filas: np.ndarray) -> pd.Series:
    """Media por día entre los activos con datos."""
    vivos = (d.peso[filas] > 0).sum(axis=1)
    return pd.Series(x[filas].sum(axis=1) / np.maximum(vivos, 1), index=d.fechas[filas])


def pb(x: float) -> str:
    return f"{x * 1e4:+.2f}"


def verificar(d: ev.Datos, salon: list[dict]) -> dict:
    deriva = ev.deriva(d)
    grupo = ev.neto(ev.conjunto(salon, d), d)
    mejor = ev.neto(ev.posicion(salon[0], d), d)
    f = d.filas_ver
    g, b, m = diario(grupo, d, f), diario(deriva, d, f), diario(mejor, d, f)
    return {"grupo": g, "deriva": b, "mejor": m, "h1": bootstrap((g - b).to_numpy(), semilla=SEMILLA),
            "h2": bootstrap(g.to_numpy(), semilla=SEMILLA), "m1": bootstrap((m - b).to_numpy(), semilla=SEMILLA)}


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    minutos = float(os.getenv("GIMNASIO_MINUTOS", "25"))
    b = lab65.barras(carpeta)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp(ev.FIN, tz="UTC")]
    d = ev.construir(tm.paneles(b))
    print(f"{len(d.activos)} activos, {len(d.nombres_genes)} genes, {len(d.nombres_compuertas)} compuertas", flush=True)
    previo = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    evo = ev.Evolucion.de_dict(previo["evolucion"]) if previo else ev.Evolucion(SEMILLA)
    inicio_gen = evo.generacion
    base = ev.deriva(d)
    while evo.generacion - inicio_gen < MAX_GENERACIONES and time.time() - t0 < 60 * minutos:
        fila = evo.paso(d, base)
        if fila["generacion"] % 50 == 0:
            print(f"generación {fila['generacion']}: mejor {pb(fila['mejor'])}, media {pb(fila['media'])} pb/día", flush=True)
    salon = evo.salon()
    v = verificar(d, salon)
    primera = "veredicto" not in previo
    pasa = v["h1"]["p"] < 0.05 and v["h1"]["media"] > 0 and v["h2"]["p"] < 0.05 and v["h2"]["media"] > 0
    veredicto = previo.get("veredicto") or {
        "texto": "PASA" if pasa else "NO PASA", "generacion": evo.generacion,
        "h1": [v["h1"]["media"], v["h1"]["p"]], "h2": [v["h2"]["media"], v["h2"]["p"]]}
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps({"evolucion": evo.a_dict(), "veredicto": veredicto}, ensure_ascii=False),
                      encoding="utf-8")

    h = pd.DataFrame(evo.historia)
    L = ["# LAB-70 · evolución de estrategias (resultados)", "",
         (f"{len(d.activos)} activos diarios, {len(d.nombres_genes)} piezas y {len(d.nombres_compuertas)} filtros. "
         f"Generaciones hasta hoy: {evo.generacion} (esta corrida: {evo.generacion - inicio_gen}); estrategias medidas: "
         f"{len(evo.registro)}; cada generación, {ev.MUNDOS} mundos nuevos de {ev.BLOQUES} bloques de {ev.BLOQUE} sesiones "
         f"de 2016–2021 y {ev.ACTIVOS_POR_MUNDO} activos al azar. Nota = percentil {ev.PCT} de los mundos del retorno "
         "neto sobre «siempre comprado» (igual riesgo por activo, con costos)."), "",
         f"## Veredicto pre-registrado (primera corrida, generación {veredicto['generacion']}): {veredicto['texto']}", "",
         (f"- H1 (grupo de las {ev.SALON} mejores, 2022–2024, sobre «siempre comprado»): {pb(veredicto['h1'][0])} pb/día, "
         f"p {veredicto['h1'][1]:.3f}."),
         f"- H2 (grupo, neto > 0): {pb(veredicto['h2'][0])} pb/día, p {veredicto['h2'][1]:.3f}.", ""]
    if not primera:
        L += ["## Hoy (descriptivo: ya no es prueba, 2022–2024 se volvió a mirar)", "",
              (f"- Grupo sobre «siempre comprado»: {pb(v['h1']['media'])} pb/día (p {v['h1']['p']:.3f}); neto "
              f"{pb(v['h2']['media'])} pb/día."), ""]
    L += [f"- La mejor sola, sobre «siempre comprado» en 2022–2024: {pb(v['m1']['media'])} pb/día (p {v['m1']['p']:.3f}).",
          f"- «Siempre comprado» en 2022–2024: {pb(v['deriva'].mean())} pb/día.", "",
          "## Cómo aprendió (nota de la generación, pb/día sobre «siempre comprado»)", "",
          "| generación | mejor | media de la población | mejor acumulada |", "|---|---|---|---|"]
    for gnr in sorted({0, 10, 30, 100, 300, 1000, 3000, 10000, int(h.generacion.max())} & set(h.generacion)):
        r = h.loc[h.generacion == gnr].iloc[0]
        L.append(f"| {gnr} | {pb(r.mejor)} | {pb(r.media)} | {pb(r.mejor_acumulada)} |")
    L += ["", f"## Las {ev.SALON} mejores (media acumulada en los mundos, veces medida)", "",
          "| # | estrategia | nota media | medidas | 2022–24 sobre «siempre comprado» |", "|---|---|---|---|---|"]
    deriva_ver = v["deriva"]
    for i, e in enumerate(salon, 1):
        k = ev.clave(e)
        sola = diario(ev.neto(ev.posicion(e, d), d), d, d.filas_ver) - deriva_ver
        L.append(f"| {i} | {ev.nombre(e, d)} | {pb(evo.media(k))} | {evo.registro[k][1]} | {pb(sola.mean())} |")
    cuenta = pd.Series([d.nombres_genes[i] for e in salon for i, _ in e["genes"]]).value_counts()
    L += ["", "## Piezas más usadas por las mejores", "", *[f"- {n}: {c}" for n, c in cuenta.head(10).items()], "",
          "## Por año (grupo y «siempre comprado», pb/día)", "", "| año | grupo neto | siempre comprado | grupo sobre |",
          "|---|---|---|---|"]
    todo = np.concatenate([d.filas_ent, d.filas_ver])
    g_all = diario(ev.neto(ev.conjunto(salon, d), d), d, todo)
    b_all = diario(ev.deriva(d), d, todo)
    for y in range(2016, 2025):
        s = (g_all.index.year == y)
        L.append(f"| {y} | {pb(g_all[s].mean())} | {pb(b_all[s].mean())} | {pb((g_all - b_all)[s].mean())} |")
    L += ["", "2016–2021 es donde aprendió (dentro de muestra); 2022–2024 nunca lo usó para elegir."]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
