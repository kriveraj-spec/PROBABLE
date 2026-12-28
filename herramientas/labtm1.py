"""LAB-TM1: muchas operaciones a la vez en todos los mercados, contra copias iguales entradas en otra fecha
(protocolo en investigacion/LAB_TM1.md). 2025+ sellado. Uso: uv run python -m herramientas.labtm1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
import time
import zlib
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import mercados as hm
from herramientas.lab76 import permutacion
from probable import mercados as mk

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_TM1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labtm1_resumen.json"
DESDE, SELLO = datetime(2021, 8, 1, tzinfo=UTC), datetime(2025, 1, 1, tzinfo=UTC)
JUICIO = date(2022, 1, 1)
VUELTAS = 20  # copias de cada operación, con la misma duración, entradas en otra fecha al azar
MESES_MIN = 30


def bajar(simbolos: list[str], carpeta: Path) -> dict[str, pd.DataFrame]:
    """De a un activo y con pausa: el cupo de Alpaca lo comparten la cuenta paper y los demás estudios."""
    out = {}
    carpeta.mkdir(parents=True, exist_ok=True)
    for s in simbolos:
        ruta = carpeta / f"tm1_{s.replace('/', '_').lower()}.parquet"
        if not ruta.exists():
            v = hm.velas([s], DESDE, SELLO).get(s)
            time.sleep(2)
            if v is None:
                print(f"{s}: sin velas hasta 2024", flush=True)
                continue
            v.to_parquet(ruta, index=False)
        v = pd.read_parquet(ruta)
        assert v.timestamp.max() < pd.Timestamp(SELLO)
        out[s] = v
        print(f"{s}: {len(v):,} velas desde {v.timestamp.iloc[0].date()}", flush=True)
    return out


def operaciones(s: str, grupo: str, v: pd.DataFrame, lado: float, vueltas: int = VUELTAS) -> pd.DataFrame:
    """Una fila por operación real y por cada copia (`vuelta` 0 = real)."""
    c, h, o = (v[k].to_numpy(float) for k in ("close", "high", "open"))
    # Se decide con la vela cerrada t. Cripto compra a la apertura siguiente; en bolsa el dato llega 15 min tarde: al cierre siguiente.
    ejecuta = np.append((o if mk.es_cripto(s) else c)[1:], np.nan)
    fechas = v.timestamp.dt.date.to_numpy()
    ini = int(np.searchsorted(fechas, JUICIO))
    filas = []
    for plazo, n in mk.PLAZOS.items():
        x = mk.leer(h, c, n)
        for lectura in mk.LECTURAS:
            e = x["entra"][lectura].copy()
            e[:ini] = False
            tramo = e[ini:]
            if len(tramo) < 4 * mk.HISTORIA:
                continue
            rng = np.random.default_rng(zlib.crc32(f"{s}|{lectura}|{plazo}".encode()))
            for t0, t1, neto in mk.simular(e, x["sale"][lectura], x["normal"], c, ejecuta, n, lado):
                filas.append((s, grupo, lectura, plazo, 0, fechas[t0], t1 - t0, neto))
                # La copia: mismo activo, misma duración y mismo costo, en otra fecha al azar del mismo tramo.
                for k, z in enumerate(rng.integers(ini, len(c) - 1 - (t1 - t0), vueltas), 1):
                    r = ejecuta[z + t1 - t0] / ejecuta[z] * (1 - lado) / (1 + lado) - 1
                    filas.append((s, grupo, lectura, plazo, k, fechas[t0], t1 - t0, r))
    return pd.DataFrame(filas, columns=["simbolo", "grupo", "lectura", "plazo", "vuelta", "fecha", "velas", "neto"])


def por_mes(ops: pd.DataFrame) -> pd.DataFrame:
    """Ganancia media por operación de cada mes, real y copia. Primero por mercado y luego con su parte del dinero."""
    m = ops.assign(mes=[date(d.year, d.month, 1) for d in ops.fecha], real=ops.vuelta == 0)
    g = m.groupby(["mes", "grupo", "real"]).neto.mean().unstack("real").dropna()
    g = g.rename(columns={True: "real", False: "copia"}).reset_index()
    w = g.grupo.map(mk.PARTES)
    suma = w.groupby(g.mes).sum()
    return pd.DataFrame({k: (g[k] * w).groupby(g.mes).sum() / suma for k in ("real", "copia")})


def resumir(ops: pd.DataFrame) -> dict:
    r, z = ops.loc[ops.vuelta == 0], ops.loc[ops.vuelta > 0]
    return {"n": len(r), "neto": 1e4 * float(r.neto.mean()), "copia": 1e4 * float(z.neto.mean()), "gana": 100 * float((r.neto > 0).mean())}


def juzgar(ops: pd.DataFrame) -> dict:
    m = por_mes(ops)
    x = m.real - m.copia
    p = permutacion(list(x.index), x.to_numpy())
    mitad = [d.year * 12 + d.month < 2023 * 12 + 7 for d in x.index]
    partes = [1e4 * float(x[mitad].mean()), 1e4 * float(x[~np.array(mitad)].mean())]
    out = {"meses": len(x), "neto": 1e4 * float(m.real.mean()), "exceso": 1e4 * float(x.mean()), "p": float(p), "mitades": partes}
    completos = len(x) >= MESES_MIN and set(ops.grupo) == set(mk.PARTES)
    out["veredicto"] = "sin datos completos" if not completos else (
        "pasa" if p < 0.05 and out["neto"] > 0 and min(partes) > 0 else "no pasa")
    return out


def main(carpeta: Path) -> None:
    if not hm.MEDIDO.exists():  # qué cripto se puede operar y cuánto cuesta cada activo, antes de mirar una sola ganancia
        hm.sondeo()
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([s for s in medido if mk.es_cripto(s)])
    vs = bajar(list(uni), carpeta)
    ops = pd.concat([operaciones(s, uni[s], v, mk.costo(s, uni[s], medido)) for s, v in vs.items()], ignore_index=True)
    j = juzgar(ops)
    tablas = {k: {str(a): resumir(g) for a, g in ops.groupby(k)} for k in ("grupo", "lectura", "plazo")}
    quieto = {s: 100 * float(v.close.iloc[-1] / v.loc[v.timestamp.dt.date >= JUICIO, "close"].iloc[0] - 1) for s, v in vs.items()}
    fila = "| {} | {:,} | {:+.1f} | {:+.1f} | {:.0f} % |"
    txt = ["# LAB-TM1 · resultados", "", f"Protocolo: [LAB_TM1.md](LAB_TM1.md). {len(vs)} activos, entradas de 2022 a 2024.", "",
           (f"**Veredicto: {j['veredicto']}.** Cada operación deja {j['neto']:+.1f} pb tras costos; frente a copias iguales entradas al azar en "
           f"otra fecha, {j['exceso']:+.1f} pb (p {j['p']:.4f}, {j['meses']} meses; mitades {j['mitades'][0]:+.1f} y {j['mitades'][1]:+.1f})."), ""]
    for k, nombre in (("grupo", "mercado"), ("lectura", "lectura"), ("plazo", "plazo")):
        txt += [f"| {nombre} | operaciones | pb tras costos | copias | ganadoras |", "|---|---:|---:|---:|---:|",
                *[fila.format(a, r["n"], r["neto"], r["copia"], r["gana"]) for a, r in tablas[k].items()], ""]
    txt += ["Las tablas describen; solo decide el veredicto. Las memecoins y coins de hoy son las que sobrevivieron.", ""]
    RESULTADOS.write_text("\n".join(txt), encoding="utf-8")
    RESUMEN.write_text(json.dumps({**j, **tablas, "comprar_y_esperar_pct": quieto}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
