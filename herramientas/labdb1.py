"""LAB-DB1: ¿puede PROBABLE dibujar cómo seguirá el gráfico, y mejora si aprende de cada fallo? (protocolo en
investigacion/LAB_DB1.md). Aprende en 2016–2019, elige en 2020–2021, vuelve a aprender hasta 2021 y se juzga una vez en
2022–2024. Uso: uv run python -m herramientas.labdb1 CARPETA"""

from __future__ import annotations

import itertools
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import laboj1
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import dias, ojos
from probable import dibujante as db

RESULTADOS = RAIZ / "investigacion" / "LAB_DB1_resultados.md"
CALIBRACION = RAIZ / "calibraciones" / "dibujante.json"
HISTORIA = RAIZ / "calibraciones" / "dibujante_historia.csv.gz"
CUENTAS = ["SPY", "QQQ", "IWM", "DIA", "XLK", "SMH", "NVDA", "AAPL", "MSFT", "AMD", "TSLA", "GLD", "TLT", "FCX"]  # las que simulan operaciones (LAB-MC1)
ELIGE, CORTE = "2020-01-01", "2022-01-01"
SEMILLA = 81228
MARGEN = 0.002  # con precios inventados al azar ya salen mejoras de hasta 0,1 %: menos de 0,2 % no cuenta
PASOS, OLVIDOS = (0.003, 0.01, 0.03, 0.1), (0.0, 0.01, 0.05)
NOMBRE = {"dia": "la sesión siguiente (26 velas)", "semana": "la semana siguiente (5 sesiones)"}


def por_dia(d: dict, x: np.ndarray) -> np.ndarray:
    """Una observación por sesión: los activos y horas del mismo día no son independientes."""
    return pd.Series(np.asarray(x, float)).groupby(d["dia"]).mean().sort_index().to_numpy()


def prueba(x: np.ndarray) -> dict:
    return bootstrap(x, bloque=10, semilla=SEMILLA)


def ganarle(d: dict, a: np.ndarray, b: np.ndarray) -> dict:
    """¿`a` se equivoca menos que `b` por más del margen?"""
    return {**prueba(por_dia(d, (1 - MARGEN) * b - a)), "a": a, "b": b}


def tramo(d: dict, desde: str, hasta: str) -> dict:
    """Momentos vistos desde `desde` cuyo final también se conoció antes de `hasta`."""
    return db.cortar(d, ((d["t"].fecha >= desde) & (d["t"].fin < hasta)).to_numpy())


def estudiar(previa: dict, d: dict, plazo: str, vueltas: int = 6) -> dict:
    """`previa` usa el perfil horario medido hasta 2019 y `d`, hasta 2021."""
    # 1. Elegir en 2020–2021 con lo aprendido hasta 2019.
    a, e = tramo(previa, "2016-01-01", ELIGE), tramo(previa, ELIGE, CORTE)
    voc = db.vocabulario(a["z"], SEMILLA)
    sabe, y = db.aprender(a, voc, SEMILLA, vueltas), db.cual(e["z"], voc)
    frenos = db.elegir_frenos(sabe, e["t"], y, e["dia"])
    ps = db.prever(sabe, e["t"], frenos)
    notas = {f: float(por_dia(e, db.perdida(p, y)).mean()) for f, p in ps.items()}
    base, forma = min(db.BASES, key=notas.get), min(db.FORMAS, key=notas.get)
    expertos = ("frecuencia", "riesgo", "lineal", "red", "parecidos")
    inicio = min(expertos, key=notas.get)
    vidas = {}
    for paso, olvido in itertools.product(PASOS, OLVIDOS):
        q = db.recorrer(db.Aprendiz(voc, expertos, inicio, paso, olvido), e, ps, voc)
        vidas[paso, olvido] = float(por_dia(e, db.perdida(q, y)).mean())
    paso, olvido = min(vidas, key=vidas.get)
    print(plazo, notas, vidas, flush=True)
    # 2. Aprender hasta 2021 con el mismo vocabulario. El aprendiz llega a 2022 con lo que sacó de sus fallos de 2020–2021.
    maestro = db.Aprendiz(voc, expertos, inicio, paso, olvido)
    db.recorrer(maestro, e, ps, voc)
    sabe = db.aprender(tramo(d, "2016-01-01", CORTE), voc, SEMILLA, vueltas)
    v = tramo(d, CORTE, "2025-01-01")
    ps, y = db.prever(sabe, v["t"], frenos), db.cual(v["z"], voc)
    ps["congelado"] = db.recorrer(maestro.sin_corregir(), v, ps, voc, corregir=False)
    ps["aprende"] = db.recorrer(maestro, v, ps, voc)
    s = {f: db.perdida(p, y) for f, p in ps.items()}
    sube = (ps[forma] @ voc[:, -1] >= 0).astype(float) * 2 - 1
    real = 1e4 * v["z"][:, -1] * v["t"].s.to_numpy(float)
    return {"plazo": plazo, "voc": voc, "notas": notas, "base": base, "forma": forma, "inicio": inicio, "vidas": vidas, "paso": paso,
            "olvido": olvido, "v": v, "y": y, "ps": ps, "s": s, "n": (len(a["dia"]), len(e["dia"]), len(v["dia"])),
            "dibujo": ganarle(v, s[forma], s[base]),
            "fallos": ganarle(v, s["aprende"], s["congelado"]),
            "rumbo": prueba(por_dia(v, sube * real - real)), "sube": sube, "real": real, "sabe": sabe,
            "frenos": frenos, "final": foto(maestro), "lazo": db.lazo(tramo(d, "2016-01-01", CORTE))}


def foto(a: db.Aprendiz) -> dict:
    return {"expertos": list(a.expertos), "w": a.w.tolist(), "b": a.b.tolist(), "tam": dict(a.tam), "rum": dict(a.rum),
            "paso": a.paso, "olvido": a.olvido}


def parecidos(r: dict) -> pd.DataFrame:
    """Por momento, el porcentaje de velas parecidas de cada manera de dibujar."""
    v, voc = r["v"], r["voc"]
    rng = np.random.default_rng(SEMILLA)
    out = {"quieto": db.parecido(v["z"], np.zeros_like(v["z"])),
           "azar": db.parecido(v["z"], voc[rng.integers(0, db.DIBUJOS, len(v["z"]))])}
    for f in (r["base"], r["forma"], "aprende"):
        orden = np.argsort(-r["ps"][f], axis=1)[:, :3]
        tres = np.stack([db.parecido(v["z"], voc[orden[:, j]]) for j in range(3)])
        out[f], out[f + "3"] = tres[0], tres.max(axis=0)
    azar = np.stack([db.parecido(v["z"], voc[rng.integers(0, db.DIBUJOS, len(v["z"]))]) for _ in range(3)])
    return pd.DataFrame({**out, "azar3": azar.max(axis=0)})


def detalle(r: dict, titulo: str) -> list[str]:
    """Todo lo que se cuenta de un plazo: elección, parecido, dibujos, calibración, causas y cortes."""
    w, voc, y = r["v"], r["voc"], r["y"]
    L = ["", f"## {titulo.capitalize()}", "", "Elección en 2020–2021 (error): " + ", ".join(f"{f} {x:.4f}" for f, x in r["notas"].items()) +
          f". Base {r['base']}, elegida {r['forma']}. Frenos: {', '.join(f'{n} {x:g}' for n, x in r['frenos'].items())}. Aprendiz: parte de {r['inicio']}, paso {r['paso']}, olvido {r['olvido']} (de {len(r['vidas'])} vidas, "
          f"error de {min(r['vidas'].values()):.4f} a {max(r['vidas'].values()):.4f}).", "",
          "Error en 2022–2024: " + ", ".join(f"{f} {por_dia(w, x).mean():.4f}" for f, x in r["s"].items()) + ".", "",
          "### ¿Se movió como el dibujo?", "",
          f"Parecido: porcentaje de velas a medio movimiento normal o menos del dibujo. Acierto: {100 * db.PARECIDO:.0f} % de parecido o más.", "",
          "| dibujo | parecido medio | acierto | el mejor de tres | acierto con tres |", "|---|---|---|---|---|"]
    m = parecidos(r)
    for f, n in (("azar", "al azar"), ("quieto", "línea quieta"), (r["base"], f"{r['base']} (sin mirar el dibujo)"), (r["forma"], f"{r['forma']} (mira el dibujo)"),
                 ("aprende", "aprendiz (se corrige)")):
        tres = f"{100 * m[f + '3'].mean():.1f} % | {100 * (m[f + '3'] >= db.PARECIDO).mean():.1f} %" if f + "3" in m else "— | —"
        L.append(f"| {n} | {100 * m[f].mean():.1f} % | {100 * (m[f] >= db.PARECIDO).mean():.1f} % | {tres} |")
    L += ["", "### Los dibujos", "", "| dibujo | termina en | salió | se le dio (aprendiz) |", "|---|---|---|---|"]
    L += [f"| {db.nombre(voc[j])} | {voc[j][-1]:+.2f} | {100 * (y == j).mean():.1f} % | {100 * r['ps']['aprende'][:, j].mean():.1f} % |" for j in range(db.DIBUJOS)]
    q, si = r["ps"]["aprende"].ravel(), np.eye(db.DIBUJOS, dtype=bool)[y].ravel()
    caja = np.digitize(q, (0.02, 0.05, 0.1, 0.15, 0.2, 0.3))
    L += ["", "### Lo que dijo y lo que pasó (aprendiz)", "", "| dijo | veces | pasó |", "|---|---|---|"]
    L += [f"| {100 * q[caja == j].mean():.1f} % | {(caja == j).sum():,} | {100 * si[caja == j].mean():.1f} % |" for j in range(7) if (caja == j).any()]
    top = voc[r["ps"]["aprende"].argmax(axis=1)]
    falla = db.parecido(w["z"], top) < db.PARECIDO
    lz = w["t"].activo.map(r["lazo"]).fillna(0).to_numpy(float)
    c, _ = db.causas(w["z"][falla], top[falla], w["zn"][falla], w["spy"][falla], lz[falla])
    L += ["", "### Qué falló", "", f"{falla.sum():,} dibujos fallados de {len(falla):,}. Causa: lo que, sabido de antemano, más habría bajado el error.", "",
          "| causa | parte de los fallos |", "|---|---|"]
    L += [f"| {db.CAUSAS[k]} | {100 * x:.1f} % |" for k, x in pd.Series(c).value_counts(normalize=True).items()]
    if r["plazo"] == "dia":  # en los demás, dos dibujos seguidos comparten días y la causa se repite sola
        g = pd.DataFrame({"a": w["t"].activo[falla].to_numpy(), "k": w["t"].k[falla].to_numpy(), "c": c})
        antes = g.groupby(["a", "k"]).c.shift(1)
        L += ["", (f"La causa se repite en el fallo siguiente del mismo activo el {100 * (g.c == antes)[antes.notna()].mean():.1f} % de las veces; "
              f"por pura frecuencia sería {100 * (pd.Series(c).value_counts(normalize=True)**2).sum():.1f} %.")]
    L += ["", "### Por cortes (mejora del error)", "", "| corte | dibujo frente a base | aprendiz frente a congelado | aprendiz frente a base |", "|---|---|---|---|"]
    s, t = r["s"], w["t"]
    cortes = [(str(z), t.fecha.dt.year.to_numpy() == z) for z in (2022, 2023, 2024)]
    cortes += [(f"{(570 + 15 * (k + 1)) // 60}:{(570 + 15 * (k + 1)) % 60:02d}", t.k.to_numpy() == k) for k in sorted(t.k.unique())]
    for n, z in cortes:
        if z.any():
            L.append(f"| {n} | " + " | ".join(f"{100 * (1 - s[a][z].mean() / s[b][z].mean()):+.2f} %" for a, b in
                                             ((r["forma"], r["base"]), ("aprende", "congelado"), ("aprende", r["base"]))) + " |")
    x = r["rumbo"]
    L += ["", (f"Rumbo: {r['forma']} acierta si termina arriba o abajo el {100 * ((r['sube'] > 0) == (r['real'] > 0)).mean():.1f} % (subió el {100 * (r['real'] > 0).mean():.1f} %). "
               f"Frente a comprar siempre, {x['media']:+.2f} pb (p {x['p']:.4f}).")]
    return L


def escribir(rs: dict[str, dict]) -> list[str]:
    ps = {}
    for n, p in enumerate(db.PLAZOS):
        ps[f"H{n + 1}"] = rs[p]["dibujo"]["p"]
    ps |= {"H3": rs["dia"]["fallos"]["p"], "H4": rs["dia"]["rumbo"]["p"]}
    pasa = laboj1.holm(ps)
    d = rs["dia"]
    v = d["v"]["t"]
    L = ["# LAB-DB1 · ¿se puede dibujar cómo seguirá el gráfico? (resultados)", "",
         (f"{v.activo.nunique()} activos, velas SIP de 15 min. Aprende en 2016–2021 y se juzga una vez en 2022–2024: "
          f"{d['n'][2]:,} dibujos a una sesión y {rs['semana']['n'][2]:,} a una semana, en {v.fecha.nunique()} sesiones. 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | error | error de la base | mejora | p | Holm |", "|---|---|---|---|---|---|---|"]
    for h, r, que, x in (("H1", d, f"el dibujo de la sesión siguiente: {d['forma']} frente a {d['base']}", d["dibujo"]),
                         ("H2", rs["semana"], f"el de la semana siguiente: {rs['semana']['forma']} frente a {rs['semana']['base']}", rs["semana"]["dibujo"]),
                         ("H3", d, "corregirse con cada fallo frente a quedarse como en 2021", d["fallos"])):
        a, b = (float(por_dia(r["v"], x[c]).mean()) for c in "ab")
        L.append(f"| {h} | {que} | {a:.4f} | {b:.4f} | {100 * (b - a) / b:+.2f} % | {x['p']:.4f} | {'pasa' if pasa[h] else 'no pasa'} |")
    x = d["rumbo"]
    L += [(f"| H4 | seguir el rumbo del dibujo frente a comprar siempre | {x['media']:+.2f} pb | 0 | IC 90 % {x['ic90'][0]:+.2f} a {x['ic90'][1]:+.2f} | "
          f"{x['p']:.4f} | {'pasa' if pasa['H4'] else 'no pasa'} |"), "",
          f"El error es la sorpresa media. Repartir a ciegas entre los {db.DIBUJOS} dibujos da {np.log(db.DIBUJOS):.4f}. La p de H1 a H3 exige más de {100 * MARGEN:.1f} % de mejora."]
    for p, r in rs.items():
        L += detalle(r, NOMBRE[p])
    return [*L, "", "Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: un dibujo probable no dice si conviene comprar."]


def guardar(rs: dict[str, dict], prf: np.ndarray) -> None:
    """Lo aprendido, en números redondeados, para dibujar a diario sin volver a entrenar (sin la biblioteca de parecidos)."""
    def lista(x):
        return np.round(np.asarray(x, float), 5).tolist()
    out = {"version": "dibujante-v1", "aprendido": "2016–2021, velas SIP de 15 min", "perfil": prf.tolist(), "plazos": {}}
    for p, r in rs.items():
        redes = {f: {"mu": lista(m["mu"]), "sd": lista(m["sd"]), "w": [lista(w) for w in m["w"]], "b": [lista(b) for b in m["b"]]}
                 for f, m in r["sabe"].items() if f in ("riesgo", "lineal", "red")}
        out["plazos"][p] = {"vocabulario": lista(r["voc"]), "base": r["base"], "forma": r["forma"], "frenos": r["frenos"], "redes": redes, "aprendiz": r["final"],
                            "frecuencia": {f"{a}|{k}": lista(x) for (a, k), x in r["sabe"]["frecuencia"].items()}, "lazo": r["lazo"]}
    CALIBRACION.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def dicho(r: dict, plazo: str) -> pd.DataFrame:
    """Lo que dijo el aprendiz en cada momento, sin precios: probabilidad de terminar arriba y movimientos en %."""
    t, q, fin = r["v"]["t"], r["ps"]["aprende"], r["voc"][:, -1]
    s = 100 * t.s.to_numpy(float)
    return pd.DataFrame({"fecha": t.fecha.dt.date, "k": t.k, "activo": t.activo, "plazo": plazo, "sube": (q @ (fin > 0)).round(4),
                         "espera_pct": (s * (q @ fin)).round(4), "normal_pct": s.round(3), "dibujo": q.argmax(axis=1)})


def exportar(rs: dict[str, dict]) -> None:
    """Lo que el aprendiz habría dicho en 2022–2024 con solo lo anterior a cada sesión, para probar cuentas simuladas."""
    x = pd.concat([dicho(r, p) for p, r in rs.items()])
    x[x.activo.isin(CUENTAS)].to_csv(HISTORIA, index=False, compression={"method": "gzip", "mtime": 0})


def todo(paneles: list[ojos.Panel], vueltas: int = 6) -> tuple[dict, np.ndarray]:
    prf0, prf = ojos.perfil(paneles, "2019-12-31"), ojos.perfil(paneles, "2021-12-31")
    t0, t = db.tabla(paneles, prf0), db.tabla(paneles, prf)
    return {p: estudiar(db.con_futuro(t0, paneles, prf0, p), db.con_futuro(t, paneles, prf, p), p, vueltas) for p in db.PLAZOS}, prf


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cts = laboj1.cortas(laboj1.INICIO, "2024-12-31")
    with ThreadPoolExecutor(4) as ej:
        barras = dict(zip(dias.UNIVERSO, ej.map(lambda a: laboj1.velas(a, carpeta), dias.UNIVERSO)))
    paneles = [ojos.panel(b, a, cts) for a, b in barras.items()]
    del barras
    print(f"{len(paneles)} activos", flush=True)
    rs, prf = todo(paneles)
    L = escribir(rs)
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    guardar(rs, prf)
    exportar(rs)
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
