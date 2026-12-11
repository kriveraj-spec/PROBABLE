"""LAB-39: ¿el mercado sube de noche y no de día? (protocolo en investigacion/LAB39.md).
Uso: uv run python -m herramientas.lab39 CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import intradia

DESCRIPTIVO, PRUEBA, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
CARTERA = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV"]
BLOQUE, REPLICAS, SEMILLA = 20, 4000, 39


def costo(activo: str) -> float:
    """Ida y vuelta de la regla N: 2 × (medio spread medido, o 2 pb, + deslizamiento)."""
    return 2 * (intradia.MEDIO_SPREAD.get(activo, 2e-4) + intradia.DESLIZAMIENTO)


def tramos(barras: pd.DataFrame) -> pd.DataFrame:
    """Por sesión regular: apertura (open de la vela 9:30), cierre (close de la última vela) y los tramos noche y día.
    La noche de t usa solo el cierre de t−1 y la apertura de t; un día sin vela de 9:30 no se usa."""
    d = barras.copy()
    t = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    minutos = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = d.assign(fecha=t.dt.normalize().dt.tz_localize(None), m=minutos)
    d = d.loc[(minutos >= 0) & (minutos < 390)].sort_values("timestamp")
    g = d.groupby("fecha")
    apertura = d.loc[d.m == 0].groupby("fecha")["open"].first()
    cierre = g["close"].last()
    s = pd.DataFrame({"apertura": apertura, "cierre": cierre}).dropna(subset=["cierre"])
    s = s.assign(noche=s.apertura / s.cierre.shift(1) - 1, dia=s.cierre / s.apertura - 1)
    return s.loc[(s.index < FIN)].dropna(subset=["noche", "dia"])


def bootstrap(x: np.ndarray, bloque: int = BLOQUE, replicas: int = REPLICAS, semilla: int = SEMILLA) -> dict:
    """Media y p unilateral (H0: media ≤ 0) con bootstrap por bloques circulares, centrado en la media observada."""
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(semilla)
    k = -(-n // bloque)
    inicios = rng.integers(0, n, size=(replicas, k))
    idx = (inicios[:, :, None] + np.arange(bloque)).reshape(replicas, -1)[:, :n] % n
    medias = x[idx].mean(axis=1)
    m = x.mean()
    p = float((medias - m >= m).mean())
    return {"media": float(m), "p": p, "ic90": (float(np.quantile(medias, 0.05)), float(np.quantile(medias, 0.95))),
            "n": n, "sigma": float(x.std(ddof=1))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    partes = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "open", "close"])
        a = b.symbol.iloc[0]
        partes[a] = tramos(b).assign(neta=lambda s, a=a: s.noche - costo(a))
    todos = pd.concat({a: p for a, p in partes.items()}, names=["activo", "fecha"]).reset_index()
    port = todos.loc[todos.activo.isin(CARTERA)].groupby("fecha")[["noche", "dia", "neta"]].mean()
    port = port.assign(dif=port.noche - port.dia)
    pr, ds = port.loc[port.index >= PRUEBA], port.loc[port.index < PRUEBA]
    h1, h2 = bootstrap(pr.neta.to_numpy()), bootstrap(pr.dif.to_numpy())
    pasa1, pasa2 = h1["p"] < 0.05, h2["p"] < 0.05

    def pb(x: float) -> str:
        return f"{1e4 * x:+.2f}"

    texto = ["# LAB-39 · resultados", "", "Generado por `herramientas/lab39.py` con el protocolo de la etiqueta `LAB-39`.", "",
             f"Cartera igual peso de 8 ETF, prueba 2022–2024: {h1['n']} sesiones.", "",
             (f"- **H1 (comprar al cierre y vender a la apertura, neto):** {pb(h1['media'])} pb por día, "
             f"IC 90 % {pb(h1['ic90'][0])} a {pb(h1['ic90'][1])}, p {h1['p']:.4f} → **{'PASA' if pasa1 else 'no pasa'}**. "
             f"σ diaria de la regla {100 * h1['sigma']:.2f} %."),
             (f"- **H2 (noche bruta menos día):** {pb(h2['media'])} pb por día, IC 90 % {pb(h2['ic90'][0])} a {pb(h2['ic90'][1])}, "
             f"p {h2['p']:.4f} → **{'PASA' if pasa2 else 'no pasa'}**."), "",
             "## Cartera por periodo (pb por día; acumulado en %)", "",
             "| Periodo | Noche | Día | Noche neta | Acum. noche | Acum. día | Sube de noche | Sube de día |", "|---|---|---|---|---|---|---|---|"]
    for nombre, x in [("2016–2021 (descriptivo)", ds), ("2022–2024 (prueba)", pr)] + \
            [(str(y), port.loc[port.index.year == y]) for y in sorted(set(port.index.year))]:
        texto.append(f"| {nombre} | {pb(x.noche.mean())} | {pb(x.dia.mean())} | {pb(x.neta.mean())} | "
                     f"{100 * ((1 + x.noche).prod() - 1):+.1f} | {100 * ((1 + x.dia).prod() - 1):+.1f} | "
                     f"{100 * (x.noche > 0).mean():.1f} % | {100 * (x.dia > 0).mean():.1f} % |")
    texto += ["", "## Cada activo, prueba 2022–2024 (pb por día)", "",
              "| Activo | Noche | Día | Costo ida/vuelta | Noche neta | p noche neta > 0 | Noche 2016–21 | Día 2016–21 |",
              "|---|---|---|---|---|---|---|---|"]
    for a, p in partes.items():
        x, y = p.loc[p.index >= PRUEBA], p.loc[p.index < PRUEBA]
        texto.append(f"| {a} | {pb(x.noche.mean())} | {pb(x.dia.mean())} | {1e4 * costo(a):.2f} | {pb(x.neta.mean())} | "
                     f"{bootstrap(x.neta.to_numpy())['p']:.3f} | {pb(y.noche.mean())} | {pb(y.dia.mean())} |")
    texto += ["", "Los p por activo son descriptivos (15 comparaciones sin corregir); solo H1 y H2 deciden.", ""]
    salida = RAIZ / "investigacion" / "LAB39_resultados.md"
    salida.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
