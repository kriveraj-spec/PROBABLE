"""LAB-PR3: ¿gana PROBABLE si aprende cuánto se va a mover cada acción y solo opera cuando lo esperado supera el costo?

Protocolo en investigacion/LAB_PR3.md. Uso: uv run python -m herramientas.labpr3 CARPETA"""

import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

from herramientas import cuentas as h
from herramientas import practica as hp
from probable import practica as pr

# Movidas y muy negociadas a fines de 2015, escritas de memoria sin mirar cómo les fue. Incluye varias que ya no existen (compradas entre 2019 y 2024).
MOVIDAS = ("MU", "WDC", "AMAT", "LRCX", "KLAC", "SWKS", "STX", "XLNX", "DAL", "UAL", "AAL", "LUV", "CCL", "RCL", "NCLH", "MGM", "WYNN", "LVS",
           "DVN", "APA", "HAL", "MRO", "NBL", "APC", "CXO", "PXD", "HES", "NEM", "X", "RIO", "BHP", "BABA", "BIDU", "JD",
           "VRTX", "REGN", "BIIB", "ILMN", "INCY", "CELG", "ALXN", "M", "KSS", "BBY", "ULTA", "CMG", "URBN", "EXPE", "TWTR", "YELP", "EA", "TTWO", "ATVI", "FSLR")
ACTIVOS = (*MOVIDAS, "SPY")  # SPY solo como medida del mercado; no se juzga
DESDE = "2017-01-01"  # 2016 es de aprendizaje
CIERRE = pr.PLAZOS.index("cierre")
LADO, COSTO_PB, TOPE = 5, 8.0, 3.0
UMBRALES = (0.0, 4.0, COSTO_PB, 12.0, 16.0)
RESULTADOS = h.RAIZ / "investigacion" / "LAB_PR3_resultados.md"


def movimiento(d: pr.Datos) -> np.ndarray:
    """[sesión, momento, activo]: cuánto suele moverse de ahí al cierre, con las 20 sesiones que terminan ayer."""
    ln = np.log(pr._ultimo(d.ci))
    r = np.vstack([np.full((1, ln.shape[1]), np.nan), np.diff(ln, axis=0)])
    out = np.full((len(ln), len(pr.MOMENTOS), ln.shape[1]), np.nan)
    for s in range(21, len(ln)):
        v = r[s - 20 : s]
        n = np.isfinite(v).sum(0)
        media = np.nansum(v, 0) / np.maximum(n, 1)
        sd = np.sqrt(np.nansum((v - media) ** 2, 0) / np.maximum(n, 1))
        for j, b in enumerate(pr.MOMENTOS):
            out[s, j] = np.where((n >= 15) & (sd > 0), sd * np.sqrt((pr.VELAS - 1 - b) / pr.VELAS), np.nan)
    return out


def esperar(X: np.ndarray, rel: np.ndarray, mov: np.ndarray) -> np.ndarray:
    """[sesión, momento, activo]: ganancia esperada frente al grupo hasta el cierre, en pb. Aprende solo de sesiones anteriores."""
    F = X.shape[-1]
    A, b, out = np.zeros((F, F)), np.zeros(F), np.full(mov.shape, np.nan)
    y = np.clip(rel / mov, -TOPE, TOPE)
    for s in range(len(X)):
        if s:
            v = np.isfinite(y[s - 1]) & np.isfinite(X[s - 1]).all(-1)
            if v.sum() >= pr.MINIMO:
                Z, t = X[s - 1][v], y[s - 1][v]
                A = pr.OLVIDO * A + Z.T @ Z / len(Z)
                b = pr.OLVIDO * b + Z.T @ t / len(Z)
        out[s] = 1e4 * mov[s] * (X[s] @ np.linalg.solve(A + pr.DUDA * np.eye(F), b))
    return out


def operar(E: np.ndarray, rel: np.ndarray, umbral: float | None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Por sesión: pb por operación antes de costos (NaN si no operó), operaciones y pb que esperaba.

    En cada momento compra las que más espera que ganen y vende en corto las que menos, tantas de un lado como del otro y hasta cinco.
    Con umbral, solo cuentan las que esperan ganar más que eso; sin umbral, siempre cinco y cinco."""
    S = len(E)
    pb, n, esp = np.full(S, np.nan), np.zeros(S, int), np.full(S, np.nan)
    for s in range(S):
        gana, espera = [], []
        for e, r in zip(E[s], rel[s], strict=True):
            q = np.flatnonzero(np.isfinite(e))
            if len(q) < 25:
                continue
            q = q[np.argsort(e[q], kind="stable")]
            k = LADO if umbral is None else min(LADO, int((e[q] > umbral).sum()), int((e[q] < -umbral).sum()))
            if not k:
                continue
            lado = np.r_[-np.ones(k), np.ones(k)]
            i = np.r_[q[:k], q[-k:]]
            # Sin precio de salida la operación cuenta cero: se eligió sin saberlo.
            gana += list(1e4 * lado * np.nan_to_num(r[i]))
            espera += list(lado * e[i])
        if gana:
            pb[s], n[s], esp[s] = np.mean(gana), len(gana), np.mean(espera)
    return pb, n, esp


def por_operacion(rng: np.random.Generator, *lados: tuple[np.ndarray, np.ndarray], bloque: int = 5, veces: int = 5000) -> tuple[float, float, float, float]:
    """Media por operación (o diferencia entre dos reglas), p unilateral de que sea mayor que 0 e intervalo de 90 %.

    Cada lado es (pb medio de la sesión, operaciones). Cada operación pesa igual y los bloques son de sesiones seguidas del calendario, con las que no operaron."""
    T = len(lados[0][0])
    idx = ((rng.integers(0, T, (veces, T // bloque + 1))[:, :, None] + np.arange(bloque)) % T).reshape(veces, -1)[:, :T]
    media, b = 0.0, np.zeros(veces)
    for signo, (pb, n) in zip((1, -1), lados, strict=False):
        total = np.where(n > 0, np.nan_to_num(pb) * n, 0.0)
        media += signo * total.sum() / n.sum()
        k = n[idx].sum(1)
        b += signo * total[idx].sum(1) / np.where(k > 0, k, np.nan)
    b = b[np.isfinite(b)]
    return float(media), float(((b - media) >= media).mean()), float(np.quantile(b, 0.05)), float(np.quantile(b, 0.95))


def tabla(d: pr.Datos, P: np.ndarray, Y: np.ndarray, E: np.ndarray, rel: np.ndarray) -> str:
    rng, f, n = np.random.default_rng(h.SEMILLA), np.array(d.fechas), len(MOVIDAS)
    juicio = f >= DESDE
    m = hp.medir(d, P[:, :, :n], Y[:, :, :n])["cierre", "gana"]
    E, rel = E[:, :, :n], rel[:, :, :n]
    pb, ops, _ = operar(E, rel, COSTO_PB)
    todo, siempre, _ = operar(E, rel, None)
    siempre = np.where(ops > 0, siempre, 0)  # los mismos días
    acierto = 100 * hp._media_sesion(m["hit"] - m["base"])
    H1, H2, H3 = "acierta qué acción le gana a su grupo al cierre", "gana operando solo si espera más que el costo", "esperar rinde más que operar siempre"
    L = ["# LAB-PR3 · operar solo donde lo esperado supera el costo, en 54 acciones movidas (2017–2024)", "", "Generado por `herramientas/labpr3.py`.", "",
         "| prueba | sesiones | media | IC 90 % | p |", "|---|---:|---:|---|---:|"]
    z = acierto[juicio & np.isfinite(acierto)]
    p, lo, hi = h._p(z, rng)
    ps = {H1: p}
    L.append(f"| {H1} | {len(z):,} | {z.mean():+.2f} puntos por sesión | {lo:+.2f} a {hi:+.2f} | {p:.4f} |")
    dias = int((ops[juicio] > 0).sum())
    for k, lados in ((H2, ((pb - COSTO_PB, ops),)), (H3, ((pb, ops), (todo, siempre)))):
        if dias < 100:  # fijado en el protocolo: con menos no se juzga
            ps[k] = 1.0
            L.append(f"| {k} | {dias} | muy pocas | – | – |")
            continue
        x, ps[k], lo, hi = por_operacion(rng, *((a[juicio], n[juicio]) for a, n in lados))
        L.append(f"| {k} | {dias:,} | {x:+.2f} pb por operación | {lo:+.2f} a {hi:+.2f} | {ps[k]:.4f} |")
    pasa = []
    for i, k in enumerate(sorted(ps, key=ps.get)):
        if ps[k] > 0.05 / (len(ps) - i):
            break
        pasa.append(k)
    hit, base, top = (m[k][juicio] for k in ("hit", "base", "top"))
    L += ["", f"**Veredicto (Holm, 3 pruebas al 5 %):** {'pasa: ' + '; '.join(pasa) if pasa else 'no pasa ninguna'}.", "",
          (f"Acierto al cierre: {100 * np.nanmean(hit):.1f} % en {int(m['n'][juicio].sum()):,} predicciones (siempre lo mismo, {100 * np.nanmean(base):.1f} %); "
          f"en el 20 % más seguro, {100 * np.nanmean(np.where(top, hit, np.nan)):.1f} % (siempre lo mismo, {100 * np.nanmean(np.where(top, base, np.nan)):.1f} %)."), "",
          f"## ¿Mientras más segura, mejor? (antes de costos; ida y vuelta cuesta {COSTO_PB:.0f} pb)", "",
          "Cada operación pesa igual. La última columna promedia primero cada sesión.", "",
          "| opera si espera más de | operaciones | sesiones | esperaba (pb) | ganó (pb) | tras costos (pb) | tras costos, por sesión (pb) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for u in (None, *UMBRALES):
        a, k, e = (x[juicio] for x in operar(E, rel, u))
        v = np.isfinite(a)
        nombre = "siempre 5 y 5" if u is None else f"{u:.0f} pb"
        L.append(f"| {nombre} | {k.sum():,} | {v.sum():,} | " + (f"{np.average(e[v], weights=k[v]):+.1f} | {np.average(a[v], weights=k[v]):+.1f} | {np.average(a[v], weights=k[v]) - COSTO_PB:+.1f} | {a[v].mean() - COSTO_PB:+.1f} |"
                                                                              if v.any() else "– | – | – | – |"))
    L += ["", "## Por año", "", "| año | acierto (puntos) | operaciones | tras costos (pb por operación) |", "|---|---:|---:|---:|"]
    for y in sorted({z[:4] for z in f[juicio]}):
        v = np.char.startswith(f, y)
        o = v & np.isfinite(pb)
        L.append(f"| {y} | {np.nanmean(acierto[v]):+.1f} | {ops[v].sum():,} | " + (f"{np.average(pb[o], weights=ops[o]) - COSTO_PB:+.1f} |" if o.any() else "– |"))
    faltan = [a for i, a in enumerate(MOVIDAS) if not np.isfinite(d.ci[:, :, i]).any()]
    L += ["", f"Acciones sin ninguna vela en la fuente: {', '.join(faltan) or 'ninguna'}."]
    return "\n".join(L) + "\n"


def estudiar(d: pr.Datos) -> str:
    X, R = pr.rasgos(d), pr.resultados(d)
    Y = pr.verdad(d, R)
    X[:, :, d.activos.index("SPY")] = np.nan  # ni enseña ni se opera
    rel = pr._menos_grupo(R[..., CIERRE], d.grupo)
    return tabla(d, pr.practicar(X, Y)[0], Y, esperar(X, rel, movimiento(d)), rel)


def main(carpeta: Path) -> None:
    load_dotenv(h.RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    RESULTADOS.write_text(estudiar(hp.datos(hp.bajar_historia(carpeta / "pr3_30m.parquet", ACTIVOS), h.sesiones(hp.INICIO, hp.FIN), ACTIVOS)), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1]))
