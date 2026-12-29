"""LAB-CR1: ¿manejar la operación con criterio gana más que dejarla con su plan? (protocolo en investigacion/LAB_CR1.md)

2022+ sin mirar y 2025+ sellado. No opera. Uso: uv run python -m herramientas.labcr1 CARPETA_DATOS"""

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
from herramientas.lab39 import bootstrap
from herramientas.laboj1 import holm
from probable import criterio as cr
from probable import mercados as mk

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_CR1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labcr1.json"
DESDE, HASTA = datetime(2016, 1, 1, tzinfo=UTC), datetime(2022, 1, 1, tzinfo=UTC)
EXAMEN, MEDIO = date(2018, 1, 1), date(2020, 1, 1)
CIEGOS, SEMILLA, BLOQUE, PENA = 3, 81240, 20, 100.0
REGLAS = {"escrito": "criterio escrito", "aprendido": "criterio aprendido"}


def bajar(simbolos: list[str], carpeta: Path) -> dict[str, pd.DataFrame]:
    """De a un activo y con pausa: el cupo de Alpaca lo comparten las cuentas paper."""
    out = {}
    carpeta.mkdir(parents=True, exist_ok=True)
    for s in simbolos:
        ruta = carpeta / f"cr1_{s.lower()}.parquet"
        if not ruta.exists():
            v = hm.velas([s], DESDE, HASTA).get(s)
            time.sleep(3)
            if v is None:
                continue
            v.to_parquet(ruta, index=False)
        out[s] = pd.read_parquet(ruta)
        assert out[s].timestamp.max() < pd.Timestamp(HASTA)
    return out


def con_criterio(op: dict, t0: int, c: np.ndarray, ej: np.ndarray, S: np.ndarray, rota: np.ndarray, lado: float) -> tuple[float, int, list[str]]:
    """Ganancia neta, última vela y lo que fue decidiendo. La salida porque el gráfico deja de dar la razón no cambia."""
    parte, vuelve, hizo, fin = 1.0, 0.0, [], len(c) - 2
    for t in range(t0 + 1, fin + 1):
        que, _ = cr.revisar(op, c[t], t - t0, S[t], lado)
        if que != "mantener":
            hizo.append(que)
        if que == "salir" or rota[t] or t == fin:
            return (vuelve + parte * ej[t]) / ej[t0] * (1 - lado) / (1 + lado) - 1, t, hizo
        if que == "asegurar":
            vuelve, parte = vuelve + 0.5 * ej[t], 0.5
    return 0.0, t0, hizo  # solo si entró en la última vela


def rasgos(op: pd.Series, c: np.ndarray, S: np.ndarray, tope: int) -> np.ndarray:
    """Lo que se ve en cada vela mientras sigue abierta: seis señales, avance, cuánto devolvió desde su mejor momento y tiempo gastado."""
    t = np.arange(op.t0 + 1, op.t1)
    a = np.log(c[t] / op.precio) / (mk.OBJETIVO * op.normal)
    v = (t - op.t0) / tope
    return np.column_stack([np.ones(len(t)), S[t], a, np.maximum.accumulate(np.maximum(a, 0)) - a, v, a * v, S[t].sum(1) * a])


def preparar(vs: dict[str, pd.DataFrame], uni: dict[str, str], medido: dict, guia: str = "SPY") -> tuple[pd.DataFrame, dict]:
    """Las operaciones de hoy y, por activo y plazo, lo que hace falta para rehacerlas."""
    g = vs[guia]
    filas, datos = [], {}
    for s, v in vs.items():
        c, h, lo = (v[k].to_numpy(float) for k in ("close", "high", "low"))
        ej, f, lado = np.append(c[1:], np.nan), v.timestamp.dt.date.to_numpy(), mk.costo(s, uni[s], medido)
        for plazo, n in mk.PLAZOS.items():
            gv = pd.Series(cr.va_arriba(g.close.to_numpy(float), n), index=g.timestamp).reindex(v.timestamp).fillna(False).to_numpy(bool)
            x = mk.leer(h, c, n)
            datos[s, plazo] = {"c": c, "ej": ej, "S": cr.senales(h, lo, c, v.volume.to_numpy(float), n, gv), "rota": x["sale"], "lado": lado}
            for lec in mk.LECTURAS:
                filas += [(s, plazo, lec, t0, t1, f[t0], f[t1], ej[t0], x["normal"][t0], neto)
                          for t0, t1, neto in mk.simular(x["entra"][lec], x["sale"][lec], x["normal"], c, ej, n, lado)]
    return pd.DataFrame(filas, columns=["simbolo", "plazo", "lectura", "t0", "t1", "fecha", "sale", "precio", "normal", "neto"]), datos


def escrito(ops: pd.DataFrame, datos: dict, corre: int) -> tuple[np.ndarray, np.ndarray, dict]:
    """`corre`: cuántas velas se corren las señales. 0 es leer el gráfico; otro valor, leerlo a ciegas."""
    neto, fin, cuenta = np.empty(len(ops)), np.empty(len(ops), int), {}
    S = {k: np.roll(d["S"], corre and corre + zlib.crc32(k[0].encode()) % 2000, axis=0) for k, d in datos.items()}
    for i, o in enumerate(ops.itertuples()):
        d = datos[o.simbolo, o.plazo]
        obj, fre = mk.niveles(o.precio, o.normal)
        op = cr.nueva(o.precio, obj, fre, mk.VENCE * mk.PLAZOS[o.plazo], o.normal)
        neto[i], fin[i], hizo = con_criterio(op, o.t0, d["c"], d["ej"], S[o.simbolo, o.plazo], d["rota"][o.lectura], d["lado"])
        for q in set(hizo):
            cuenta[q] = cuenta.get(q, 0) + 1
    return neto, fin, cuenta


def aprendido(ops: pd.DataFrame, datos: dict, corre: int) -> tuple[np.ndarray, np.ndarray]:
    """Sale en la primera vela en que, por lo que enseñaron las operaciones ya cerradas antes de ese trimestre, quedarse resta."""
    tri = ops.fecha.map(lambda d: d.year * 4 + (d.month - 1) // 3).to_numpy()
    cierra = ops.sale.map(lambda d: d.year * 4 + (d.month - 1) // 3).to_numpy()
    S = {k: np.roll(d["S"], corre and corre + zlib.crc32(k[0].encode()) % 2000, axis=0) for k, d in datos.items()}
    X = [rasgos(o, datos[o.simbolo, o.plazo]["c"], S[o.simbolo, o.plazo], mk.VENCE * mk.PLAZOS[o.plazo]) for o in ops.itertuples()]
    neto, fin, k = ops.neto.to_numpy().copy(), ops.t1.to_numpy().copy(), 12
    A, b = {p: PENA * np.eye(k) for p in mk.PLAZOS}, {p: np.zeros(k) for p in mk.PLAZOS}
    simbolo, plazo, t0, t1, normal, precio = (ops[x].to_numpy() for x in ("simbolo", "plazo", "t0", "t1", "normal", "precio"))
    for q in range(tri.min(), tri.max() + 1):
        for i in np.flatnonzero(cierra == q - 1):
            if len(X[i]):
                ej = datos[simbolo[i], plazo[i]]["ej"]
                y = np.log(ej[t1[i]] / ej[t0[i] + 1 : t1[i]]) / normal[i]
                A[plazo[i]] += X[i].T @ X[i]
                b[plazo[i]] += X[i].T @ y
        W = {p: np.linalg.solve(A[p], b[p]) for p in A}
        for i in np.flatnonzero((tri == q) & (ops.fecha >= EXAMEN).to_numpy()):
            malas = np.flatnonzero(X[i] @ W[plazo[i]] < 0) if len(X[i]) else []
            if len(malas):
                d = datos[simbolo[i], plazo[i]]
                fin[i] = t0[i] + 1 + malas[0]
                neto[i] = d["ej"][fin[i]] / precio[i] * (1 - d["lado"]) / (1 + d["lado"]) - 1
    return neto, fin


def _dia(fechas: pd.Series, y: np.ndarray) -> np.ndarray:
    return pd.Series(y, index=fechas.to_numpy()).groupby(level=0).mean().sort_index().to_numpy()


def estudio(ops: pd.DataFrame, datos: dict) -> dict:
    si = (ops.fecha >= EXAMEN).to_numpy()
    x = ops.loc[si].reset_index(drop=True)
    r, antes = {"casos": len(x), "hoy_pb": 1e4 * float(x.neto.mean()), "hoy_velas": float((x.t1 - x.t0).mean()),
                "hoy_gana": 100 * float((x.neto > 0).mean())}, (x.fecha < MEDIO).to_numpy()
    for k in REGLAS:
        def corre(z: int, k: str = k) -> tuple:
            if k == "escrito":
                return escrito(x, datos, z)
            n, f = aprendido(ops, datos, z)
            return n[si], f[si], {}
        neto, fin, hizo = corre(0)
        ciego = np.mean([corre(3000 * (j + 1))[0] for j in range(CIEGOS)], axis=0)
        d, e = 1e4 * (neto - x.neto.to_numpy()), 1e4 * (neto - ciego)
        a, b = (bootstrap(_dia(x.fecha, y), bloque=BLOQUE, semilla=SEMILLA) for y in (d, e))
        r[k] = {"pb": 1e4 * float(neto.mean()), "gana": 100 * float((neto > 0).mean()), "velas": float((fin - x.t0).mean()),
                "cambia": 100 * float((fin != x.t1).mean()), "contra_hoy": a["media"], "p_hoy": a["p"], "contra_ciego": b["media"], "p_ciego": b["p"],
                "p": max(a["p"], b["p"]), "mitades": [float(d[antes].mean()), float(d[~antes].mean())], "hizo": hizo}
    pasa = holm({k: r[k]["p"] for k in REGLAS})
    r["pasa"] = {k: bool(pasa[k] and min(r[k]["mitades"]) > 0) for k in REGLAS}
    return r


def informe(r: dict) -> str:
    L = ["# LAB-CR1 · Manejar la operación con criterio (resultados)", "", "Protocolo: [LAB_CR1.md](LAB_CR1.md). Generado por `herramientas/labcr1.py`.", "",
         f"{r['casos']:,} operaciones de bolsa, 2018–2021, con las mismas entradas y con costos.", "",
         "| cómo la maneja | pb por operación | ganadoras | velas abierta | cambia la salida |", "|---|---:|---:|---:|---:|",
         f"| el plan fijo de hoy | {r['hoy_pb']:+.1f} | {r['hoy_gana']:.0f} % | {r['hoy_velas']:.1f} | |"]
    L += [f"| {n} | {r[k]['pb']:+.1f} | {r[k]['gana']:.0f} % | {r[k]['velas']:.1f} | {r[k]['cambia']:.0f} % |" for k, n in REGLAS.items()]
    L += ["", "| regla | frente al plan fijo | mitades | p | frente a leer a ciegas | p | ¿pasa? |", "|---|---:|---|---:|---:|---:|---|"]
    for k, n in REGLAS.items():
        z = r[k]
        L.append(f"| {n} | {z['contra_hoy']:+.1f} pb | {z['mitades'][0]:+.1f} y {z['mitades'][1]:+.1f} | {z['p_hoy']:.4f} | {z['contra_ciego']:+.1f} pb | "
                 f"{z['p_ciego']:.4f} | {'pasa' if r['pasa'][k] else 'no pasa'} |")
    h = r["escrito"]["hizo"]
    L += ["", "Con el criterio escrito, en cuántas operaciones hizo cada cosa: " + ", ".join(f"{q} {v:,}" for q, v in sorted(h.items(), key=lambda t: -t[1])) + "."]
    return "\n".join([*L, "", "Los activos son los de hoy, los que sobrevivieron. Es simulación.", ""])


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([])
    r = estudio(*preparar(bajar(list(uni), carpeta), uni, medido))
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
