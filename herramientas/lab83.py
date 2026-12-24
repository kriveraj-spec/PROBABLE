"""LAB-83 · picos de visitas a Wikipedia por empresa del S&P 500 (atención) como dato fuera del precio. Protocolo en
investigacion/LAB83.md.

Un pico de atención trae compras de minoristas que empujan el precio unos días y luego se revierten (Da, Engelberg y Gao
2011; Barber y Odean 2008). Evento = el día en que las visitas a la página de la empresa triplican su mediana de las 20
anteriores. Para no suponer que el dato está a tiempo, se entra en la apertura de la segunda sesión después del día del
pico. Se compara con 20 otras acciones del S&P 500 en la misma ventana. Plazo (5 o 20 sesiones) y dirección se eligen
con 2016–2021; 2022–2024 verifica una vez; 2025+ sellado.

Uso: uv run python -m herramientas.lab83 datos
"""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import date
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd

from herramientas import lab39, lab76, lab81

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB83_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab83_resumen.json"
AGENTE = "PROBABLE-investigacion/0.1 (research bot; sin datos personales)"
LISTA = "https://en.wikipedia.org/w/api.php"
VISITAS = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t}/daily/"
           "2015110100/2024123100")
PICO, MIN_MEDIANA = np.log(3), 200  # 3 veces lo normal, páginas con al menos 200 visitas diarias
PLAZOS = (5, 20)
CONTROLES, SEMILLA = 20, 20261222
ELEGIR = (date(2016, 1, 1), date(2021, 12, 31))
VERIFICAR = (date(2022, 1, 1), date(2024, 12, 31))


def empresas(wikitexto: str) -> pd.DataFrame:
    """Símbolo y título del artículo de cada fila de la tabla de componentes (formato {{NyseSymbol|MMM}} || [[3M]])."""
    filas = []
    for m in re.finditer(r"\{\{\s*(?:NYSE|Nyse|NASDAQ|Nasdaq|nyse|nasdaq)[A-Za-z ]*\|\s*([A-Z.]+)\s*\}\}", wikitexto):
        resto = wikitexto[m.end():m.end() + 300]
        t = re.search(r"\[\[([^\]|#]+)", resto)
        if t:
            filas.append({"simbolo": m.group(1).strip(), "titulo": t.group(1).strip()})
    return pd.DataFrame(filas).drop_duplicates("simbolo").reset_index(drop=True)


def lista(carpeta: Path) -> pd.DataFrame:
    import requests

    r = requests.get(LISTA, params={"action": "parse", "page": "List of S&P 500 companies", "prop": "wikitext",
                                    "format": "json", "formatversion": 2}, headers={"User-Agent": AGENTE}, timeout=60)
    r.raise_for_status()
    e = empresas(r.json()["parse"]["wikitext"])
    print(f"{len(e)} empresas en la lista actual del S&P 500", flush=True)
    return e


def visitas(carpeta: Path, e: pd.DataFrame) -> pd.DataFrame:
    destino = carpeta / "wikipedia_visitas_sp500.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    import requests

    filas = []
    for f in e.itertuples():
        url = VISITAS.format(t=quote(f.titulo.replace(" ", "_"), safe=""))
        for intento in range(6):  # Wikimedia limita la frecuencia (429): esperar y reintentar
            r = requests.get(url, headers={"User-Agent": AGENTE}, timeout=60)
            if r.status_code != 429:
                break
            time.sleep(float(r.headers.get("Retry-After") or 0) or 5 * (intento + 1))
        if r.status_code != 200:
            print(f"sin visitas para {f.simbolo} ({f.titulo}): {r.status_code}", flush=True)
            continue
        for it in r.json().get("items", []):
            filas.append({"simbolo": f.simbolo, "fecha": pd.Timestamp(it["timestamp"][:8]).date(), "visitas": it["views"]})
        time.sleep(1.0)
    v = pd.DataFrame(filas)
    faltan = len(e) - (v.simbolo.nunique() if len(v) else 0)
    if faltan > 0.1 * len(e):  # sin datos suficientes no hay veredicto (la primera corrida perdió 98 % por 429)
        raise RuntimeError(f"faltan visitas de {faltan} de {len(e)} empresas")
    carpeta.mkdir(parents=True, exist_ok=True)
    v.to_parquet(destino, index=False)
    return v


def picos(v: pd.DataFrame) -> pd.DataFrame:
    """Días con log(visitas) − log(mediana de las 20 anteriores) ≥ log 3 y mediana ≥ MIN_MEDIANA. Solo pasado."""
    x = v.pivot_table(index="fecha", columns="simbolo", values="visitas").sort_index()
    med = x.rolling(20, min_periods=15).median().shift(1)
    a = np.log(x) - np.log(med)
    ev = a.where((a >= PICO) & (med >= MIN_MEDIANA)).stack().dropna().rename("anomalia").reset_index()
    ev.columns = ["fecha", "simbolo", "anomalia"]
    return ev.loc[ev.fecha <= date(2024, 12, 31)]


def medir(ev: pd.DataFrame, o: pd.DataFrame, c: pd.DataFrame, plazo: int) -> pd.DataFrame:
    fechas = np.array(c.index)
    acciones = [s for s in c.columns if s != "SPY"]
    rng = np.random.default_rng(SEMILLA + plazo)
    filas = []
    for f in ev.itertuples():
        if f.simbolo not in c.columns:
            continue
        i = int(np.searchsorted(fechas, f.fecha, side="right")) + 1  # segunda sesión después del día del pico
        j = i + plazo - 1
        if j >= len(fechas):
            continue
        d0, d1 = fechas[i], fechas[j]
        p0, p1 = o.at[d0, f.simbolo], c.at[d1, f.simbolo]
        if not (np.isfinite(p0) and np.isfinite(p1)):
            continue
        otros = [s for s in rng.choice(acciones, size=min(len(acciones), 2 * CONTROLES), replace=False)
                 if s != f.simbolo and np.isfinite(o.at[d0, s]) and np.isfinite(c.at[d1, s])][:CONTROLES]
        if not otros:
            continue
        control = float(np.mean([c.at[d1, s] / o.at[d0, s] - 1 for s in otros]))
        filas.append({"simbolo": f.simbolo, "entrada": d0, "exceso": p1 / p0 - 1 - control,
                      "costo": lab39.costo(f.simbolo)})
    return pd.DataFrame(filas)


def resumen(t: pd.DataFrame, tramo: tuple[date, date], signo: float) -> dict:
    x = t.loc[(t.entrada >= tramo[0]) & (t.entrada <= tramo[1])]
    if x.empty:
        return {"eventos": 0}
    neto = signo * x.exceso - x.costo
    return {"eventos": len(x), "empresas": int(x.simbolo.nunique()), "bruto_%": 100 * float(signo * x.exceso.mean()),
            "neto_%": 100 * float(neto.mean()), "acierto_%": 100 * float((signo * x.exceso > 0).mean()),
            "p": lab76.permutacion(list(x.entrada), neto.to_numpy())}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(carpeta)
    e = lista(d)
    ev = picos(visitas(d, e))
    print(f"{len(ev)} picos de atención", flush=True)
    o, c, _ = lab81.matrices(lab81.precios(d, sorted(e.simbolo)))
    tablas = {p: medir(ev, o, c, p) for p in PLAZOS}
    opciones = {(p, s): resumen(t, ELEGIR, s) for p, t in tablas.items() for s in (1.0, -1.0)}
    (plazo, signo) = max(opciones, key=lambda k: opciones[k].get("neto_%", -1e9))
    ver = resumen(tablas[plazo], VERIFICAR, signo)
    pasa = ver["eventos"] > 0 and ver["neto_%"] > 0 and ver["p"] < 0.05
    anual = {y: resumen(tablas[plazo], (date(y, 1, 1), date(y, 12, 31)), signo) for y in range(2016, 2025)}
    nombre = {1.0: "comprar tras el pico", -1.0: "vender tras el pico"}
    out = {"empresas": len(e), "picos": len(ev), "plazo": plazo, "direccion": nombre[signo],
           "elegir": {f"{p} {nombre[s]}": r for (p, s), r in opciones.items()}, "verificar": ver, "por_anio": anual,
           "pasa": bool(pasa)}
    RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    RESUMEN.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    L = ["# LAB-83 · resultados (picos de visitas a Wikipedia, S&P 500)", "",
         (f"{len(e)} empresas de la lista actual del S&P 500 (sesgo de supervivencia: las que salieron no están); {len(ev)} "
          "días con el triple de visitas que su mediana de 20 días. Entrada en la apertura de la segunda sesión después del "
          "pico; frente a 20 otras acciones del S&P 500 en la misma ventana."), "",
         "| plazo | dirección | eventos 2016–21 | neto % | acierto % |", "|---|---|---|---|---|"]
    for (p, s), r in opciones.items():
        L.append(f"| {p} | {nombre[s]} | {r['eventos']} | {r['neto_%']:+.2f} | {r['acierto_%']:.1f} |")
    L += ["", (f"Elegido con 2016–21: {plazo} sesiones, {nombre[signo]}. **Verificación 2022–24 (una vez):** {ver['eventos']} "
               f"eventos, neto {ver['neto_%']:+.2f} % (p {ver['p']:.3f}), acierto {ver['acierto_%']:.1f} %. "
               f"**{'PASA' if pasa else 'NO PASA'}**."), "",
          "| año | eventos | neto % | acierto % |", "|---|---|---|---|"]
    for y, r in anual.items():
        if r["eventos"]:
            L.append(f"| {y} | {r['eventos']} | {r['neto_%']:+.2f} | {r['acierto_%']:.1f} |")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
