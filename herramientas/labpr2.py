"""LAB-PR2: ¿se repite en 44 acciones nuevas la pista de LAB-PR1 (acertar quién le gana a su grupo en horas), y se puede cobrar?

Protocolo en investigacion/LAB_PR2.md. Uso: uv run python -m herramientas.labpr2 CARPETA"""

import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

from herramientas import cuentas as h
from herramientas import practica as hp
from probable import practica as pr

# Otras grandes del S&P 500 a fines de 2015, de memoria y sin mirar rendimientos. Fuera: las ya vistas y las que cambiaron de símbolo.
NUEVAS = ("MO", "PM", "BA", "HON", "UNP", "MCD", "SBUX", "NKE", "LLY", "ABBV", "ABT", "BMY", "MDT", "USB", "GS", "MS", "AXP", "BLK", "AIG", "TXN", "QCOM",
          "ADBE", "CRM", "CVS", "LOW", "COST", "TGT", "CAT", "LMT", "UPS", "COP", "EOG", "OXY", "DUK", "SO", "NEE", "ACN", "MA", "TMO", "MDLZ", "CL", "F", "GM", "SPG")
ACTIVOS = (*NUEVAS, "SPY")  # SPY solo como medida del mercado; no se juzga
DESDE = "2017-01-01"  # 2016 es de aprendizaje
PLAZOS = ("1 hora", "cierre")
LADO, COSTO_PB = 5, 5.0
RESULTADOS = h.RAIZ / "investigacion" / "LAB_PR2_resultados.md"


def cobrar(P: np.ndarray, R: np.ndarray, plazo: int) -> np.ndarray:
    """[sesión]: a las 10:30 compra las 5 con más probabilidad de ganarle al grupo y vende en corto las 5 con menos. pb por operación, sin costos."""
    n = len(NUEVAS)
    p, r = P[:, 0, :n, plazo, 1], R[:, 0, :n, plazo]
    out = np.full(len(p), np.nan)
    for s in range(len(p)):
        q = np.flatnonzero(np.isfinite(p[s]))
        if len(q) < 25:
            continue
        orden = q[np.argsort(p[s, q], kind="stable")]
        # Sin precio de salida la operación cuenta cero: se eligió sin saberlo.
        out[s] = 1e4 * (np.nan_to_num(r[s, orden[-LADO:]]).mean() - np.nan_to_num(r[s, orden[:LADO]]).mean()) / 2
    return out


def tabla(d: pr.Datos, P: np.ndarray, Y: np.ndarray, R: np.ndarray) -> str:
    rng, f, n = np.random.default_rng(h.SEMILLA), np.array(d.fechas), len(NUEVAS)
    juicio = f >= DESDE
    M = hp.medir(d, P[:, :, :n], Y[:, :, :n])
    casos, ps = {}, {}
    for plazo in PLAZOS:
        m = M[plazo, "gana"]
        x = hp._media_sesion(m["hit"] - m["base"])
        casos[f"acierta a {plazo}"] = (100 * x, "puntos")
    c = cobrar(P, R, pr.PLAZOS.index("cierre"))
    casos["cobra: 5 y 5 al cierre, tras costos"] = (c - COSTO_PB, "pb por operación")
    L = ["# LAB-PR2 · la pista de la práctica en 44 acciones nuevas (2017–2024)", "", "Generado por `herramientas/labpr2.py`.", "",
         "| prueba | media por sesión | IC 90 % | p |", "|---|---:|---|---:|"]
    for k, (x, u) in casos.items():
        z = x[juicio & np.isfinite(x)]
        p, lo, hi = h._p(z, rng)
        ps[k] = p
        L.append(f"| {k} | {z.mean():+.2f} {u} | {lo:+.2f} a {hi:+.2f} | {p:.4f} |")
    pasa = []
    for i, k in enumerate(sorted(ps, key=ps.get)):
        if ps[k] > 0.05 / (len(ps) - i):
            break
        pasa.append(k)
    L += ["", f"**Veredicto (Holm, 3 pruebas al 5 %):** {'pasa: ' + '; '.join(pasa) if pasa else 'no pasa ninguna'}.", "",
          "| plazo | predicciones | acierto | siempre lo mismo | acierto del 20 % más seguro | siempre lo mismo ahí |", "|---|---:|---:|---:|---:|---:|"]
    for plazo in PLAZOS:
        m = M[plazo, "gana"]
        hit, base, top = (m[k][juicio] for k in ("hit", "base", "top"))
        L.append(f"| {plazo} | {int(m['n'][juicio].sum()):,} | {100 * np.nanmean(hit):.1f} % | {100 * np.nanmean(base):.1f} % | {100 * np.nanmean(np.where(top, hit, np.nan)):.1f} % | "
                 f"{100 * np.nanmean(np.where(top, base, np.nan)):.1f} % |")
    c1 = cobrar(P, R, pr.PLAZOS.index("1 hora"))
    L += ["", f"Antes de costos, 5 compradas y 5 en corto a las 10:30 dejan {np.nanmean(c1[juicio]):+.2f} pb por operación en una hora y {np.nanmean(c[juicio]):+.2f} hasta el cierre. Ida y vuelta cuesta unos {COSTO_PB:.0f}.", "",
          "| año | acierta a 1 hora (puntos) | acierta al cierre (puntos) | 5 y 5 al cierre antes de costos (pb) |", "|---|---:|---:|---:|"]
    for y in sorted({z[:4] for z in f[juicio]}):
        v = np.char.startswith(f, y)
        a, b = (np.nanmean(casos[f"acierta a {p}"][0][v]) for p in PLAZOS)
        L.append(f"| {y} | {a:+.1f} | {b:+.1f} | {np.nanmean(c[v]):+.1f} |")
    return "\n".join(L) + "\n"


def main(carpeta: Path) -> None:
    load_dotenv(h.RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    d = hp.datos(hp.bajar_historia(carpeta / "pr2_30m.parquet", ACTIVOS), h.sesiones(hp.INICIO, hp.FIN), ACTIVOS)
    X, R = pr.rasgos(d), pr.resultados(d)
    Y = pr.verdad(d, R)
    P, _ = pr.practicar(X, Y)
    RESULTADOS.write_text(tabla(d, P, Y, R), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1]))
