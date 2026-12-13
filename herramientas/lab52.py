"""LAB-52: la cripto de la noche anticipa la primera parte de la sesión de acciones (protocolo en
investigacion/LAB52.md). Uso: uv run python -m herramientas.lab52 CARPETA_DATOS"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB52_resultados.md"
INICIO, FIN = "2021-01-04", "2025-01-01"
ACTIVOS = ("QQQ", "SPY")  # prueba; el resto, descriptivo
DESCRIPTIVOS = ("IWM", "NVDA", "XLK", "GLD", "TLT")
ENTRADA, SALIDA = 0, 8  # cierre de la vela de 9:30 (9:45 NY) → cierre de la vela de 11:30 (11:45 NY)
REPLICAS, SEMILLA = 10000, 20261213
Z_FUERTE = 1.0  # H2: noches con |movimiento| mayor que 1 desviación típica (calculada con lo ya visto)


def noche(cripto: pd.DataFrame, dias: pd.DatetimeIndex) -> pd.Series:
    """Rendimiento logarítmico de la cripto de las 16:00 NY del día hábil previo a las 9:45 NY del día
    (precio = cierre de la vela que termina a esa hora). Solo usa velas cerradas antes de la decisión."""
    t = pd.to_datetime(cripto["timestamp"], utc=True).dt.tz_convert(intradia.ZONA) + intradia.VELA  # hora de cierre
    p = pd.Series(cripto["close"].to_numpy(), index=t).sort_index()
    p = p[~p.index.duplicated()]
    out = {}
    for d0, d1 in itertools.pairwise(dias):
        a = pd.Timestamp(f"{d0.date()} 16:00", tz=intradia.ZONA)
        b = pd.Timestamp(f"{d1.date()} 09:45", tz=intradia.ZONA)
        pa, pb = p.asof(a), p.asof(b)
        if np.isfinite(pa) and np.isfinite(pb) and pa > 0:
            out[d1] = np.log(pb / pa)
    return pd.Series(out)


def objetivo(barras: pd.DataFrame) -> pd.Series:
    s = intradia.sesion(barras)
    m = s.pivot_table(index="fecha", columns="franja", values="close")
    return (m[SALIDA] / m[ENTRADA] - 1).dropna()


def probar(r: pd.Series, voto: pd.Series, costo: float) -> dict:
    x = pd.concat({"r": r, "v": voto}, axis=1, join="inner").dropna()
    x = x.loc[x.v != 0]
    extra = x.v * x.r - x.r
    neto = x.v * x.r - costo
    rng = np.random.default_rng(SEMILLA)
    k = rng.integers(0, len(x), (REPLICAS, len(x))) if len(x) else np.zeros((REPLICAS, 0), int)
    return {"n": len(x), "acierto_%": 100 * float((x.v * x.r > 0).mean()) if len(x) else 0,
            "neto_pb": 1e4 * float(neto.mean()) if len(x) else 0, "sobre_deriva_pb": 1e4 * float(extra.mean()) if len(x) else 0,
            "p": float(np.mean(extra.to_numpy()[k].mean(1) <= 0)) if len(x) else 1.0,
            "p_neto": float(np.mean(neto.to_numpy()[k].mean(1) <= 0)) if len(x) else 1.0}


def votos(n: pd.Series) -> tuple[pd.Series, pd.Series]:
    """H1: sigue el signo de la noche. H2: igual, solo si |noche| > 1 desviación típica de las 250 noches previas."""
    sd = n.rolling(250, min_periods=60).std().shift(1)
    h1 = np.sign(n)
    h2 = h1.where(n.abs() > Z_FUERTE * sd, 0.0).where(sd.notna(), 0.0)
    return h1, h2


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1])
    acciones = {}
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        a = str(b.symbol.iloc[0])
        if a in ACTIVOS + DESCRIPTIVOS:
            acciones[a] = objetivo(b)
    dias = acciones["SPY"].index
    dias = dias[(dias >= INICIO) & (dias < FIN)]
    texto = ["# LAB-52 · resultados", "",
             "Generado por `herramientas/lab52.py` con el protocolo de `investigacion/LAB52.md` (fusionado antes de la corrida).",
             f"{len(dias)} sesiones 2021–2024. Objetivo: de las 9:45 a las 11:45 NY. Holm sobre 4 pruebas (BTC × QQQ/SPY × H1/H2).", "",
             "| cripto | activo | regla | días | acierto | neto (pb) | sobre la deriva (pb) | p (sobre la deriva) | ¿pasa? |",
             "|---|---|---|---:|---:|---:|---:|---:|---|"]
    filas, ps = [], {}
    for cripto in ("BTC", "ETH"):
        archivos = sorted(carpeta.glob(f"{cripto.lower()}_usd_15m_*.parquet"))
        if not archivos:
            continue
        n = noche(pd.read_parquet(archivos[0]), pd.DatetimeIndex(dias))
        h1, h2 = votos(n)
        for a in ACTIVOS + DESCRIPTIVOS:
            if a not in acciones:
                continue
            costo = intradia.costo_ida_vuelta(a)
            for regla, v in (("H1 sigue la noche", h1), ("H2 solo noches fuertes", h2)):
                r = probar(acciones[a], v, costo)
                clave = (cripto, a, regla)
                if cripto == "BTC" and a in ACTIVOS:
                    ps[clave] = r["p"]
                filas.append((clave, r))
    if len(ps) < 4:
        raise SystemExit(f"Faltan datos: solo {len(ps)} de las 4 pruebas (¿no se encontraron las barras de BTC?).")
    orden = sorted(ps, key=ps.get)
    pasa, seguir = {}, True
    for i, k in enumerate(orden):
        seguir = seguir and ps[k] < 0.05 / (len(orden) - i)
        pasa[k] = seguir
    for (cripto, a, regla), r in filas:
        etiqueta = ("sí" if pasa[(cripto, a, regla)] else "no") if (cripto, a, regla) in pasa else "descriptivo"
        texto.append(f"| {cripto} | {a} | {regla} | {r['n']} | {r['acierto_%']:.1f} % | {r['neto_pb']:+.2f} | "
                     f"{r['sobre_deriva_pb']:+.2f} | {r['p']:.4f} | {etiqueta} |")
    texto += ["", "«Sobre la deriva»: frente a comprar siempre en la misma ventana. p unilateral, bootstrap por días.", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
