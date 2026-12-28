"""LAB-DB2: mirar de lo grande a lo chico, como lo hace Rivera, ¿mejora el dibujo? (protocolo en investigacion/LAB_DB2.md).
La serpiente en días, tramos parecidos del mismo gráfico y lo corto, a una semana y a un mes. Aprende en 2016–2019,
elige en 2020–2021, vuelve a aprender hasta 2021 y practica a ciegas una vez en 2022–2024.
Uso: uv run python -m herramientas.labdb2 CARPETA"""

from __future__ import annotations

import itertools
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import labdb1, laboj1
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.labdb1 import CORTE, ELIGE, MARGEN, OLVIDOS, PASOS, SEMILLA, por_dia, tramo
from probable import dias, ojos
from probable import dibujante as db
from probable import serpiente as sp

RESULTADOS = RAIZ / "investigacion" / "LAB_DB2_resultados.md"
PRACTICA = RAIZ / "calibraciones" / "practica_historia.csv.gz"
BLOQUE = {"semana": 10, "mes": 42}  # el doble de lo que se solapan los recorridos
NOMBRE = {"semana": "la semana siguiente (5 sesiones)", "mes": "el mes siguiente (21 sesiones)"}
GRANDE = [*sp.SERPIENTE, "d5", "d20", "d60", "d120", "puesto20", "spy_d20"]
MIRADAS = {"grande": GRANDE, "completo": [*GRANDE, "v4", "v13", "v26", "ap", "dvwap", "sitio", "cuerpo", "gap", *sp.CORTO]}
BASES, FORMAS = ("frecuencia", "riesgo"), ("grande", "mismo", "completo", "mezcla")
EXPERTOS = ("frecuencia", "riesgo", "grande", "mismo", "completo")


def aprender(d: dict, voc: np.ndarray, lejos: int, vueltas: int) -> dict:
    t, y = d["t"], db.cual(d["z"], voc)
    f = db.frecuencias(t, y)
    m = db.red(t[db.AGITACION].to_numpy(np.float32), y, (32,), SEMILLA, vueltas)
    base = np.log(np.maximum(db.leer_red(m, t[db.AGITACION].to_numpy(np.float32)), 1e-6))
    return {"frecuencia": f, "riesgo": m, **{n: sp.empujes(t[c].to_numpy(float), y, base, voc, lejos) for n, c in MIRADAS.items()}}


def crudas(sabe: dict, d: dict, voc: np.ndarray, desde: str, hasta: str) -> tuple[dict, dict]:
    """Lo que dice cada mirada en los momentos de [desde, hasta): `frecuencia` y `riesgo` como probabilidades; las que
    miran el gráfico, como empuje (en logaritmos) sobre ellas. «Mismo gráfico» puede recordar todo lo del activo que
    ya terminó, también lo del propio examen, como haría una persona ese día."""
    t = d["t"]
    f = db.leer_frecuencias(sabe["frecuencia"], t)
    e = ((t.fecha >= desde) & (t.fin < hasta)).to_numpy()
    p = {"frecuencia": f, "riesgo": db.leer_red(sabe["riesgo"], t[db.AGITACION].to_numpy(np.float32)),
         **{n: sp.empujar(sabe[n], t[c].to_numpy(float), voc) for n, c in MIRADAS.items()},
         "mismo": sp.mismo_grafico(t, db.cual(d["z"], voc), d["dia"], d["fin"], e)}
    return db.cortar(d, e), {n: x[e] for n, x in p.items()}


def con_frenos(p: dict, frenos: dict) -> dict:
    out = {"frecuencia": p["frecuencia"], "riesgo": db.frenar(p["frecuencia"], p["riesgo"], frenos["riesgo"])}
    r = np.log(np.maximum(out["riesgo"], 1e-6))
    out |= {n: db._blando(r + frenos[n] * p[n]).astype(np.float32) for n in ("grande", "mismo", "completo") if n in frenos}
    if len(frenos) == len(EXPERTOS) - 1:
        out["mezcla"] = (out["grande"] + out["mismo"] + out["completo"]) / 3
    return out


def estudiar(previa: dict, d: dict, plazo: str, vueltas: int = 6) -> dict:
    """`previa` usa el perfil horario medido hasta 2019 y `d`, hasta 2021."""
    def prueba(v: dict, x: np.ndarray) -> dict:
        return bootstrap(por_dia(v, x), bloque=BLOQUE[plazo], semilla=SEMILLA)

    def ganarle(v: dict, a: np.ndarray, b: np.ndarray) -> dict:
        return {**prueba(v, (1 - MARGEN) * b - a), "a": a, "b": b}

    a = tramo(previa, "2016-01-01", ELIGE)
    voc = db.vocabulario(a["z"], SEMILLA)
    e, p = crudas(aprender(a, voc, db.LEJOS[plazo], vueltas), previa, voc, ELIGE, CORTE)
    y = db.cual(e["z"], voc)

    def nota(q: np.ndarray) -> float:
        return float(por_dia(e, db.perdida(q, y)).mean())
    frenos: dict[str, float] = {}
    for n in EXPERTOS[1:]:  # primero `riesgo`; los que miran el gráfico se frenan encima de él
        frenos[n] = min(db.FRENOS, key=lambda c: nota(con_frenos(p, {**{k: x for k, x in frenos.items() if k == "riesgo"}, n: c})[n]))
    ps = con_frenos(p, frenos)
    notas = {f: nota(q) for f, q in ps.items()}
    base, forma, inicio = (min(x, key=notas.get) for x in (BASES, FORMAS, EXPERTOS))
    vidas = {(paso, olvido): nota(db.recorrer(db.Aprendiz(voc, EXPERTOS, inicio, paso, olvido), e, ps, voc))
             for paso, olvido in itertools.product(PASOS, OLVIDOS)}
    paso, olvido = min(vidas, key=vidas.get)
    print(plazo, notas, vidas, flush=True)
    maestro = db.Aprendiz(voc, EXPERTOS, inicio, paso, olvido)
    db.recorrer(maestro, e, ps, voc)
    hasta21 = tramo(d, "2016-01-01", CORTE)
    v, p = crudas(aprender(hasta21, voc, db.LEJOS[plazo], vueltas), d, voc, CORTE, "2025-01-01")
    ps, y = con_frenos(p, frenos), db.cual(v["z"], voc)
    ps["congelado"] = db.recorrer(maestro.sin_corregir(), v, ps, voc, corregir=False)
    ps["aprende"] = db.recorrer(maestro, v, ps, voc)
    s = {f: db.perdida(q, y) for f, q in ps.items()}
    sube = np.where(ps[forma] @ voc[:, -1] >= 0, 1.0, -1.0)
    real = 1e4 * v["z"][:, -1] * v["t"].s.to_numpy(float)
    return {"plazo": plazo, "voc": voc, "notas": notas, "base": base, "forma": forma, "inicio": inicio, "vidas": vidas, "paso": paso, "olvido": olvido,
            "v": v, "y": y, "ps": ps, "s": s, "n": (len(a["dia"]), len(e["dia"]), len(v["dia"])), "frenos": frenos,
            "dibujo": ganarle(v, s[forma], s[base]), "corto": ganarle(v, s["completo"], s["grande"]),
            "rumbo": prueba(v, sube * real - real), "reparto": prueba(v, (sube - sube.mean()) * real), "sube": sube, "real": real, "lazo": db.lazo(hasta21)}


def escaleras(r: dict) -> list[str]:
    """La serpiente en crudo: con altos y bajos subiendo o bajando, ¿para dónde fue después?"""
    t, real = r["v"]["t"], r["real"]
    L = ["", "### La serpiente y lo que vino después", "", "| altos y bajos | veces | terminó arriba | movimiento medio |", "|---|---|---|---|"]
    for n, m in (("los dos subiendo", t.escalera == 2), ("mezclados", t.escalera.abs() < 2), ("los dos bajando", t.escalera == -2)):
        m = m.to_numpy()
        if m.any():
            L.append(f"| {n} | {m.sum():,} | {100 * (real[m] > 0).mean():.1f} % | {real[m].mean() / 100:+.2f} % |")
    return [*L, f"| cualquier día | {len(real):,} | {100 * (real > 0).mean():.1f} % | {real.mean() / 100:+.2f} % |"]


def ejemplos(r: dict, cuantos: int = 8) -> list[str]:
    """Prácticas a ciegas sorteadas de antemano con la semilla, salgan bien o mal."""
    v, voc = r["v"], r["voc"]
    i = np.sort(np.random.default_rng(SEMILLA).choice(len(r["y"]), min(cuantos, len(r["y"])), replace=False))
    q = r["ps"]["aprende"][i]
    top = voc[q.argmax(axis=1)]
    par = db.parecido(v["z"][i], top)
    lz = v["t"].activo.iloc[i].map(r["lazo"]).fillna(0).to_numpy(float)
    c, _ = db.causas(v["z"][i], top, v["zn"][i], v["spy"][i], lz)
    L = ["", "### Prácticas a ciegas sorteadas", "", "| fecha | activo | dibujó | pasó | parecido | qué falló |", "|---|---|---|---|---|---|"]
    for j, n in enumerate(i):
        s = 100 * float(v["t"].s.iloc[n])
        L.append(f"| {v['t'].fecha.iloc[n]:%Y-%m-%d} | {v['t'].activo.iloc[n]} | {db.nombre(top[j])}, {s * top[j][-1]:+.1f} % ({100 * q[j].max():.0f} % de probabilidad) | "
                 f"{db.nombre(voc[r['y'][n]])}, {s * v['z'][n, -1]:+.1f} % | {100 * par[j]:.0f} % | {'—' if par[j] >= db.PARECIDO else db.CAUSAS[c[j]]} |")
    return L


def escribir(rs: dict[str, dict]) -> list[str]:
    sem, mes = rs["semana"], rs["mes"]
    pasa = laboj1.holm({"H1": sem["dibujo"]["p"], "H2": mes["dibujo"]["p"], "H3": sem["corto"]["p"], "H4": max(mes[x]["p"] for x in ("rumbo", "reparto"))})
    t = sem["v"]["t"]
    L = ["# LAB-DB2 · ¿mirar de lo grande a lo chico mejora el dibujo? (resultados)", "",
         (f"{t.activo.nunique()} activos. Aprende en 2016–2021 y practica a ciegas una vez en 2022–2024: {sem['n'][2]:,} dibujos a una semana y "
          f"{mes['n'][2]:,} a un mes. 2025 en adelante sigue sellado."), "",
         "| hipótesis | qué compara | error | error de la base | mejora | p | Holm |", "|---|---|---|---|---|---|---|"]
    for h, r, que, x in (("H1", sem, f"a una semana: {sem['forma']} frente a {sem['base']}", sem["dibujo"]),
                         ("H2", mes, f"a un mes: {mes['forma']} frente a {mes['base']}", mes["dibujo"]),
                         ("H3", sem, "sumar lo corto (15 min) frente a mirar solo lo grande, a una semana", sem["corto"])):
        a, b = (float(por_dia(r["v"], x[c]).mean()) for c in "ab")
        L.append(f"| {h} | {que} | {a:.4f} | {b:.4f} | {100 * (b - a) / b:+.2f} % | {x['p']:.4f} | {'pasa' if pasa[h] else 'no pasa'} |")
    for n, que in (("rumbo", "comprar siempre"), ("reparto", "repartir al azar los mismos sube y baja")):
        x = mes[n]
        L.append(f"| H4 | seguir el rumbo del dibujo a un mes frente a {que} | {x['media']:+.2f} pb | 0 | IC 90 % {x['ic90'][0]:+.2f} a {x['ic90'][1]:+.2f} | "
                 f"{x['p']:.4f} | {'pasa' if pasa['H4'] else 'no pasa'} |")
    L += ["", f"La p de H1 a H3 exige más de {100 * MARGEN:.1f} % de mejora."]
    for p, r in rs.items():
        L += [*labdb1.detalle(r, NOMBRE[p]), *escaleras(r), *ejemplos(r)]
    return [*L, "", "Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: un dibujo probable no dice si conviene comprar."]


def exportar(rs: dict[str, dict]) -> None:
    """Lo que habría dibujado a ciegas en 2022–2024, sin precios, con el formato de la historia de LAB-DB1."""
    x = pd.concat([labdb1.dicho(r, p) for p, r in rs.items()])
    x[x.activo.isin(labdb1.CUENTAS)].to_csv(PRACTICA, index=False, compression={"method": "gzip", "mtime": 0})


def todo(paneles: list[ojos.Panel], vueltas: int = 6) -> dict:
    ts = []
    for hasta in ("2019-12-31", "2021-12-31"):
        prf = ojos.perfil(paneles, hasta)
        ts.append((sp.tabla(db.tabla(paneles, prf), paneles, prf), prf))
    return {p: estudiar(*(db.con_futuro(t, paneles, prf, p) for t, prf in ts), p, vueltas) for p in BLOQUE}


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    laboj1.PAUSA = 0.6  # más despacio: a la vez pueden correr otros estudios y la cuenta paper con el mismo cupo
    if not labdb1.RESULTADOS.exists():  # mismas velas, una sola descarga; cada estudio sigue su propio protocolo
        labdb1.main(carpeta)
    cts = laboj1.cortas(laboj1.INICIO, "2024-12-31")
    with ThreadPoolExecutor(4) as ej:
        barras = dict(zip(dias.UNIVERSO, ej.map(lambda a: laboj1.velas(a, carpeta), dias.UNIVERSO)))
    paneles = [ojos.panel(b, a, cts) for a, b in barras.items()]
    del barras
    print(f"{len(paneles)} activos", flush=True)
    rs = todo(paneles)
    L = escribir(rs)
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    exportar(rs)
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
