"""LAB-49: modo a presión «como vida real» (protocolo en investigacion/LAB49.md). Un modelo empieza sin saber nada en
una fecha al azar, decide sube o baja en cada ventana de 2 horas solo con lo ya publicado, y al cierre de cada día
aprende de sus aciertos y errores. Miles de simulaciones (arranques, ritmos de aprendizaje, activos) dan la
distribución de aciertos y ganancias netas del modo forzado frente a moneda, «siempre sube» y el modo con abstención.
Uso: uv run python -m herramientas.lab49 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango, sesion_historica
from probable import calendario, intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB49_resultados.md"
FIN = "2025-01-01"
PRUEBA = "2022-01-01"  # las pruebas principales usan solo decisiones de 2022–2024
FRANJAS = (1, 5, 9, 13, 17)
H = 8  # 2 horas = 8 velas de 15 min
SEMILLA, SIMULACIONES, REPLICAS = 20261213, 5000, 10000
RITMOS = (0.003, 0.01, 0.03, 0.1)
RASGOS = ("dia", "previo_2h", "gap", "ayer", "vol_dia", "mercado_dia", "mercado_2h", "fomc_antes", "lunes", "viernes",
          *(f"f{f}" for f in FRANJAS))
EXPERTOS = ("siempre sube", "siempre baja", "sigue el día", "revierte el día", "sigue 2 h", "revierte 2 h",
            "sigue al mercado", "cierra el gap")


def matriz(barras: pd.DataFrame) -> pd.DataFrame:
    """Cierres por día (filas) y vela 0..25 (columnas), con calendario y huecos tratados como en LAB-38."""
    s = sesion_historica(barras, FIN)
    s = s.loc[s.fecha < FIN]
    return s.pivot_table(index="fecha", columns="franja", values="close").reindex(columns=range(26))


def decisiones(m: pd.DataFrame, activo: str, mercado: pd.DataFrame) -> pd.DataFrame:
    """Una fila por (día, franja) con rasgos conocidos al cierre de la vela y el rendimiento de las 2 h siguientes."""
    fomc = set(calendario.FOMC)
    previo = m[25].shift(1)
    filas = []
    for f in FRANJAS:
        c, c_fut = m[f], m[f + H]
        c_atras = m[f - H] if f >= H else previo
        r_dia = np.log(m.loc[:, :f]).diff(axis=1)
        mc = mercado.reindex(m.index)
        mc_atras = mc[f - H] if f >= H else mc[25].shift(1)
        filas.append(pd.DataFrame({
            "fecha": m.index, "franja": f, "activo": activo, "r": c_fut / c - 1,
            "dia": c / m[0] - 1, "previo_2h": c / c_atras - 1, "gap": m[0] / previo - 1, "ayer": previo / m[25].shift(2) - 1,
            "vol_dia": r_dia.std(axis=1), "mercado_dia": mc[f] / mc[0] - 1, "mercado_2h": mc[f] / mc_atras - 1,
            "fomc_antes": [d.date() in fomc for d in pd.to_datetime(m.index)] if f < 17 else False,
            "lunes": pd.to_datetime(m.index).day_of_week == 0, "viernes": pd.to_datetime(m.index).day_of_week == 4,
            **{f"f{g}": f == g for g in FRANJAS}}))
    d = pd.concat(filas, ignore_index=True).dropna()
    d["costo"] = intradia.costo_ida_vuelta(activo)
    return d


def normalizar(x: np.ndarray, escala: np.ndarray) -> np.ndarray:
    return np.clip(x / escala, -5, 5)


def votos_expertos(d: pd.DataFrame) -> np.ndarray:
    s = np.sign
    return np.column_stack([np.ones(len(d)), -np.ones(len(d)), s(d.dia), -s(d.dia), s(d.previo_2h), -s(d.previo_2h),
                            s(d.mercado_dia), -s(d.gap)])


def simular(d: pd.DataFrame, x: np.ndarray, votos: np.ndarray, inicio: str, ritmo: float, margen: float) -> pd.DataFrame:
    """Aprendizaje en línea día a día desde `inicio`, sin memoria previa. Por cada decisión guarda la probabilidad
    de subida del modelo logístico (pesos en cero al empezar), la del mezclador de expertos (Hedge) y sus votos.
    Al terminar el día aprende de TODAS las decisiones de ese día (sus resultados ya se conocen al cierre)."""
    sel = (d.fecha >= inicio).to_numpy()
    fechas = d.fecha.to_numpy()[sel]
    X, V, y = x[sel], votos[sel], (d.r.to_numpy()[sel] > 0).astype(float)
    w = np.zeros(X.shape[1] + 1)
    lw = np.zeros(V.shape[1])
    p_log, p_hedge = np.empty(len(X)), np.empty(len(X))
    cortes = np.flatnonzero(np.r_[True, fechas[1:] != fechas[:-1], True])
    for a, b in itertools.pairwise(cortes):
        xb = np.column_stack([np.ones(b - a), X[a:b]])
        p = 1 / (1 + np.exp(-xb @ w))
        p_log[a:b] = p
        pe = np.exp(lw - lw.max())
        pe /= pe.sum()
        ph = 0.5 + 0.5 * (V[a:b] @ pe) * 0.1  # mezcla de votos ±1 → probabilidad suave (0,45–0,55)
        p_hedge[a:b] = ph
        w -= ritmo * xb.T @ (p - y[a:b]) / (b - a)  # aprende del día
        lw += ritmo * 10 * (V[a:b] * (2 * y[a:b, None] - 1)).mean(0)
    out = d.loc[sel, ["fecha", "franja", "activo", "r", "costo"]].copy()
    out["p_log"], out["p_hedge"] = p_log, p_hedge
    out["abst_log"] = np.where(np.abs(p_log - 0.5) >= margen, np.sign(p_log - 0.5), 0)
    return out


def medir(o: pd.DataFrame, voto: np.ndarray) -> dict:
    m = voto != 0
    if not m.any():
        return {"apuestas": 0}
    r, c = o.r.to_numpy()[m], o.costo.to_numpy()[m]
    v = voto[m]
    return {"apuestas": int(m.sum()), "acierto": float(np.mean(v * r > 0)), "neto_pb": 1e4 * float(np.mean(v * r - c)),
            "sobre_deriva_pb": 1e4 * float(np.mean(v * r - r))}


def boot_dias(o: pd.DataFrame, voto: np.ndarray, rng) -> float:
    """p unilateral de «sobre la deriva > 0», bootstrap por días."""
    x = pd.Series(voto * o.r.to_numpy() - o.r.to_numpy()).groupby(o.fecha.to_numpy()).mean().to_numpy()
    if len(x) < 20:
        return 1.0
    bs = x[rng.integers(0, len(x), (REPLICAS, len(x)))].mean(1)
    return float(np.mean(bs <= 0))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    mats = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = leer_rango(f, FIN)
        mats[str(b.symbol.iloc[0])] = matriz(b)
    texto = analizar(mats, SIMULACIONES)
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


def analizar(mats: dict[str, pd.DataFrame], simulaciones: int) -> list[str]:
    d = pd.concat([decisiones(m, a, mats["SPY"]) for a, m in mats.items()], ignore_index=True)
    d = d.sort_values(["fecha", "franja", "activo"]).reset_index(drop=True)
    cal = d.fecha < "2018-01-01"  # escala de los rasgos: solo con 2016–17 (no mira el futuro de las simulaciones)
    xr = d.loc[:, list(RASGOS)].astype(float).to_numpy()
    escala = np.where(np.nanstd(xr[cal.to_numpy()], 0) > 0, np.nanstd(xr[cal.to_numpy()], 0), 1)
    x = normalizar(xr, escala)
    votos = votos_expertos(d)
    rng = np.random.default_rng(SEMILLA)
    dias = pd.DatetimeIndex(sorted(d.fecha.unique()))
    arranques = dias[(dias >= "2018-01-01") & (dias < "2022-01-01")]

    # Corrida principal (fijada antes): arranca 2018-01-02, ritmo 0,01, margen de abstención 0,02.
    o = simular(d, x, votos, "2018-01-01", 0.01, 0.02)
    t = o.loc[o.fecha >= PRUEBA]
    forz_log = np.sign(t.p_log.to_numpy() - 0.5)
    forz_hedge = np.sign(t.p_hedge.to_numpy() - 0.5)
    forz_log[forz_log == 0], forz_hedge[forz_hedge == 0] = 1, 1
    moneda = rng.choice([-1.0, 1.0], len(t))
    principal = {"forzado logístico": forz_log, "forzado expertos (Hedge)": forz_hedge,
                 "con abstención (logístico, margen 0,02)": t.abst_log.to_numpy(), "moneda": moneda,
                 "siempre sube": np.ones(len(t))}
    filas = []
    ps = {}
    for n, v in principal.items():
        r = medir(t, v)
        p = boot_dias(t.loc[v != 0] if (v == 0).any() else t, v[v != 0], np.random.default_rng(SEMILLA)) if r["apuestas"] else 1
        if n in ("forzado logístico", "forzado expertos (Hedge)"):
            ps[n] = p
        filas.append(f"| {n} | {r['apuestas']} | {100 * r.get('acierto', 0):.2f} % | {r.get('neto_pb', 0):+.2f} | "
                     f"{r.get('sobre_deriva_pb', 0):+.2f} | {p:.4f} |")
    orden = sorted(ps, key=ps.get)
    pasa = {orden[0]: ps[orden[0]] < 0.025, orden[1]: ps[orden[0]] < 0.025 and ps[orden[1]] < 0.05}

    conf = []
    a = np.abs(t.p_log.to_numpy() - 0.5)
    for nombre, lo, hi in (("< 52 %", 0, 0.02), ("52–55 %", 0.02, 0.05), ("55–60 %", 0.05, 0.10), ("≥ 60 %", 0.10, 1)):
        s = (a >= lo) & (a < hi)
        if s.any():
            r = medir(t.loc[s], forz_log[s])
            conf.append(f"| {nombre} | {r['apuestas']} | {100 * r['acierto']:.2f} % | {r['neto_pb']:+.2f} | {r['sobre_deriva_pb']:+.2f} |")

    # Miles de simulaciones: arranque al azar 2018–2021, ritmo al azar, la mitad de los activos al azar.
    activos = np.array(sorted(mats))
    sims = []
    for k in range(simulaciones):
        g = np.random.default_rng(SEMILLA + k + 1)
        ini = str(pd.Timestamp(g.choice(arranques)).date())
        ritmo = float(g.choice(RITMOS))
        elegidos = set(g.choice(activos, len(activos) // 2, replace=False))
        m = d.activo.isin(elegidos).to_numpy()
        ok = simular(d.loc[m], x[m], votos[m], ini, ritmo, 0.02)
        ok = ok.loc[ok.fecha >= PRUEBA]
        fl = np.where(ok.p_log.to_numpy() >= 0.5, 1.0, -1.0)
        fh = np.where(ok.p_hedge.to_numpy() >= 0.5, 1.0, -1.0)
        mo = g.choice([-1.0, 1.0], len(ok))
        sims.append({"arranque": ini, "ritmo": ritmo, **{f"{n}_{c}": medir(ok, v).get(c, np.nan)
                     for n, v in (("log", fl), ("hedge", fh), ("abst", ok.abst_log.to_numpy()), ("moneda", mo))
                     for c in ("acierto", "neto_pb", "sobre_deriva_pb", "apuestas")}})
    s = pd.DataFrame(sims)

    def dist(col: str, esc: float = 1, fmt: str = "{:+.2f}") -> str:
        q = s[col].quantile([0.05, 0.5, 0.95]) * esc
        return f"{fmt.format(q[0.5])} ({fmt.format(q[0.05])} a {fmt.format(q[0.95])})"

    texto = ["# LAB-49 · resultados", "",
             "Generado por `herramientas/lab49.py` con el protocolo de `investigacion/LAB49.md` (fusionado antes de la corrida).",
             f"{len(d)} decisiones (16 activos × 5 franjas, 2016–2024). Todas las medidas en decisiones de 2022–2024.", "",
             "## Corrida principal (arranca en 2018 sin saber nada, aprende cada día)", "",
             "| modo | apuestas | acierto | neto (pb) | sobre la deriva (pb) | p (sobre la deriva) |", "|---|---:|---:|---:|---:|---:|",
             *filas, "",
             "Holm sobre los dos modos forzados: " + "; ".join(f"{n}: {'pasa' if pasa[n] else 'no pasa'}" for n in orden) + ".", "",
             "### Forzado logístico por franja de confianza", "",
             "| confianza | decisiones | acierto | neto (pb) | sobre la deriva (pb) |", "|---|---:|---:|---:|---:|", *conf, "",
             f"## {simulaciones} simulaciones (arranque 2018–2021 al azar, ritmo al azar, 8 de 16 activos al azar)", "",
             "Mediana (5 % a 95 %) de cada simulación:", "",
             "| modo | acierto | neto (pb) | sobre la deriva (pb) |", "|---|---:|---:|---:|",
             *[f"| {n} | {dist(c + '_acierto', 100, '{:.2f} %')} | {dist(c + '_neto_pb')} | {dist(c + '_sobre_deriva_pb')} |"
               for n, c in (("forzado logístico", "log"), ("forzado expertos", "hedge"), ("con abstención", "abst"), ("moneda", "moneda"))],
             "",
             (f"Simulaciones en que el forzado logístico supera a la deriva: {100 * (s.log_sobre_deriva_pb > 0).mean():.1f} %; "
             f"el de expertos: {100 * (s.hedge_sobre_deriva_pb > 0).mean():.1f} %; la moneda: {100 * (s.moneda_sobre_deriva_pb > 0).mean():.1f} %."),
             "Por ritmo de aprendizaje (mediana sobre la deriva, logístico): " +
             "; ".join(f"{r}: {g.log_sobre_deriva_pb.median():+.2f} pb" for r, g in s.groupby("ritmo")) + ".", ""]
    return texto


if __name__ == "__main__":
    main()
