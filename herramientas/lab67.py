"""LAB-67: impulso intradía con «zona de ruido» (Zarattini, Aziz y Barbon 2024) en barras SIP de 15 minutos
(protocolo en investigacion/LAB67.md). Parámetros del artículo, fijados antes: 14 sesiones, multiplicador 1, stop
con el VWAP, cierre a las 16:00. Juzga 2022–2024; 2016–2021 es descriptivo.
Uso: uv run python -m herramientas.lab67 CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import zona_ruido as zr

RESULTADOS = RAIZ / "investigacion" / "LAB67_resultados.md"
INICIO, CORTE, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
SEMILLA = 67
VARIANTES = {"artículo (×1, stop VWAP)": (1.0, True), "zona ×1,5, stop VWAP": (1.5, True),
             "zona ×1, stop solo borde": (1.0, False)}


def tramo(x: pd.Series, desde: str, hasta: str) -> pd.Series:
    return x.loc[(x.index >= desde) & (x.index < hasta)]


def pb(x: float) -> str:
    return f"{x * 1e4:+.2f}"


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    netos: dict[str, dict[str, pd.Series]] = {v: {} for v in VARIANTES}
    brutos, ops = {}, {}
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f)
        a = str(b.symbol.iloc[0])
        b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp(FIN, tz="UTC")]
        m = zr.matrices(b)
        for v, (mult, vw) in VARIANTES.items():
            netos[v][a], n = zr.operar(m, costo(a), mult, vw)
            if v.startswith("artículo"):
                ops[a] = n
                brutos[a], _ = zr.operar(m, 0.0, mult, vw)
        print(f"{a}: {len(m['fechas'])} sesiones, {ops[a]} operaciones", flush=True)
    art = next(iter(VARIANTES))
    cartera = pd.DataFrame(netos[art]).sort_index()
    spy = tramo(cartera["SPY"].dropna(), CORTE, FIN)
    port = tramo(cartera.mean(axis=1).dropna(), CORTE, FIN)
    h1, h2 = bootstrap(spy.to_numpy(), semilla=SEMILLA), bootstrap(port.to_numpy(), semilla=SEMILLA)
    pasa1, pasa2 = h1["p"] < 0.05 and h1["media"] > 0, h2["p"] < 0.05 and h2["media"] > 0

    def sh(x: pd.Series) -> float:
        x = x.dropna()
        return float(x.mean() / x.std() * np.sqrt(252)) if x.std() > 0 else float("nan")

    L = ["# LAB-67 · impulso intradía con zona de ruido (resultados)", "",
         (f"Datos: {cartera.shape[1]} activos, velas SIP de 15 minutos; reglas del artículo fijadas antes; 2022–2024 "
         "juzga, 2016–2021 descriptivo (2025+ sellado). Posición unitaria, sin apalancamiento, neto de costos "
         "(ida y vuelta de la regla N por operación). Nunca duerme con posición."), "",
         f"## Veredicto: {'PASA' if pasa1 and pasa2 else 'NO PASA'}", "",
         (f"- **H1** (SPY 2022–24, neto diario > 0): {pb(h1['media'])} pb/día, p {h1['p']:.3f}, Sharpe {sh(spy):.2f} → "
         f"{'pasa' if pasa1 else 'no pasa'}."),
         (f"- **H2** (cartera de {cartera.shape[1]} activos, igual peso): {pb(h2['media'])} pb/día, p {h2['p']:.3f}, "
         f"Sharpe {sh(port):.2f} → {'pasa' if pasa2 else 'no pasa'}."), "",
         "## Por activo (artículo)", "", ("| activo | operaciones | bruto 16–21 pb/día | neto 16–21 pb/día | bruto 22–24 pb/día | "
         "neto 22–24 pb/día | Sharpe neto 22–24 |"), "|---|---|---|---|---|---|---|"]
    for a in cartera.columns:
        n, g = cartera[a].dropna(), brutos[a]
        L.append(f"| {a} | {ops[a]} | {pb(tramo(g, INICIO, CORTE).mean())} | {pb(tramo(n, INICIO, CORTE).mean())} | "
                 f"{pb(tramo(g, CORTE, FIN).mean())} | {pb(tramo(n, CORTE, FIN).mean())} | {sh(tramo(n, CORTE, FIN)):.2f} |")
    L += ["", "## Variantes (descriptivo, cartera igual peso)", "", ("| variante | neto 16–21 pb/día | neto 22–24 pb/día | "
          "SPY neto 22–24 pb/día |"), "|---|---|---|---|"]
    for v in VARIANTES:
        c = pd.DataFrame(netos[v]).sort_index()
        L.append(f"| {v} | {pb(tramo(c.mean(axis=1), INICIO, CORTE).mean())} | {pb(tramo(c.mean(axis=1), CORTE, FIN).mean())}"
                 f" | {pb(tramo(c['SPY'].dropna(), CORTE, FIN).mean())} |")
    L += ["", "## Por año (artículo)", "", "| año | SPY pb/día | cartera pb/día |", "|---|---|---|"]
    for y in range(2016, 2025):
        d, h = f"{y}-01-01", f"{y + 1}-01-01"
        L.append(f"| {y} | {pb(tramo(cartera['SPY'].dropna(), d, h).mean())} | {pb(tramo(cartera.mean(axis=1), d, h).mean())} |")
    L += ["", ("Lectura: el artículo reporta Sharpe ≈ 1,3 en SPY 2007–2024 con apalancamiento por volatilidad. Aquí se "
          "mide sin apalancar (el signo no cambia) y con costos de PROBABLE. Si el bruto es positivo y el neto no, "
          "la señal existe pero no paga los costos.")]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:9]), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
