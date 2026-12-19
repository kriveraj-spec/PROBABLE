"""LAB-68: ruptura del rango de apertura (ORB) y «acciones en juego» por volumen relativo, en velas SIP de 15 min
(protocolo en investigacion/LAB68.md). Parámetros fijados antes: dirección de la primera vela, stop en su extremo
opuesto, objetivo 10R o cierre a las 16:00; RVOL con 14 sesiones. Juzga 2022–2024; 2016–2021 descriptivo.
Uso: uv run python -m herramientas.lab68 CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import apertura as ap

RESULTADOS = RAIZ / "investigacion" / "LAB68_resultados.md"
INICIO, CORTE, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
SEMILLA = 68
UMBRAL = 1.5
MIN_DIAS = 100


def tramo(x, desde: str, hasta: str):
    return x.loc[(x.index >= desde) & (x.index < hasta)]


def pb(x: float) -> str:
    return f"{x * 1e4:+.2f}"


def sh(x: pd.Series) -> float:
    x = x.dropna()
    return float(x.mean() / x.std() * np.sqrt(252)) if len(x) > 20 and x.std() > 0 else float("nan")


def en_juego(t: pd.DataFrame, umbral: float) -> pd.Series:
    """Retorno medio por día de las operaciones con RVOL ≥ umbral (solo días con alguna)."""
    s = t.loc[(t.rvol >= umbral) & (t.dir != 0)]
    return s.groupby(level=0).neto.mean()


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    partes = []
    for f in sorted(carpeta.glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f)
        a = str(b.symbol.iloc[0])
        b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp(FIN, tz="UTC")]
        m = ap.matrices(b)
        t = ap.operar(m, costo(a)).assign(activo=a, rvol=ap.rvol(m), bruto=lambda x, a=a: x.neto + costo(a) * (x.dir != 0))
        partes.append(t)
        print(f"{a}: {len(t)} sesiones, {int((t.dir != 0).sum())} operaciones", flush=True)
    t = pd.concat(partes).sort_index()
    qqq = t.loc[t.activo == "QQQ", "neto"]
    v_qqq = tramo(qqq, CORTE, FIN)
    juego = en_juego(t, UMBRAL)
    v_juego = tramo(juego, CORTE, FIN)
    h1 = bootstrap(v_qqq.to_numpy(), semilla=SEMILLA)
    h2 = bootstrap(v_juego.to_numpy(), semilla=SEMILLA) if len(v_juego) >= 2 else {"media": np.nan, "p": 1.0}
    pasa1 = h1["p"] < 0.05 and h1["media"] > 0
    pasa2 = h2["p"] < 0.05 and h2["media"] > 0 and len(v_juego) >= MIN_DIAS
    L = ["# LAB-68 · ruptura del rango de apertura y acciones en juego (resultados)", "",
         (f"Datos: {t.activo.nunique()} activos, velas SIP de 15 minutos; parámetros fijados antes; 2022–2024 juzga, "
         "2016–2021 descriptivo (2025+ sellado). Posición unitaria, neto de costos. Nunca duerme con posición."), "",
         f"## Veredicto: {'PASA' if pasa1 and pasa2 else 'NO PASA'}", "",
         (f"- **H1** (QQQ, todos los días, neto > 0): {pb(h1['media'])} pb/día, p {h1['p']:.3f}, Sharpe {sh(v_qqq):.2f} → "
         f"{'pasa' if pasa1 else 'no pasa'}."),
         (f"- **H2** (en juego: RVOL ≥ {UMBRAL:g}, media de las operaciones del día): {pb(h2['media'])} pb/día en "
         f"{len(v_juego)} días, p {h2['p']:.3f} → {'pasa' if pasa2 else 'no pasa'}."), "",
         "## Por activo", "", ("| activo | ops 22–24 | % aciertos 22–24 | R medio 22–24 | bruto 22–24 pb/op | neto 22–24 pb/op | "
         "neto 16–21 pb/op |"), "|---|---|---|---|---|---|---|"]
    for a, g in t.groupby("activo"):
        o = g.loc[g.dir != 0]
        v, d = tramo(o, CORTE, FIN), tramo(o, INICIO, CORTE)
        L.append(f"| {a} | {len(v)} | {100 * (v.neto > 0).mean():.0f} | {v.r.mean():+.3f} | {pb(v.bruto.mean())} | "
                 f"{pb(v.neto.mean())} | {pb(d.neto.mean())} |")
    L += ["", "## Volumen relativo (todas las operaciones de los 16 activos)", "",
          "| RVOL ≥ | días 22–24 | neto 22–24 pb/día | p | neto 16–21 pb/día |", "|---|---|---|---|---|"]
    for u in (0.0, 1.0, 1.5, 2.0, 3.0):
        j = en_juego(t, u)
        v = tramo(j, CORTE, FIN)
        p = bootstrap(v.to_numpy(), semilla=SEMILLA)["p"] if len(v) > 20 else float("nan")
        L.append(f"| {u:g} | {len(v)} | {pb(v.mean())} | {p:.3f} | {pb(tramo(j, INICIO, CORTE).mean())} |")
    L += ["", "## Por año", "", "| año | QQQ pb/día | en juego pb/día |", "|---|---|---|"]
    for y in range(2016, 2025):
        d, h = f"{y}-01-01", f"{y + 1}-01-01"
        L.append(f"| {y} | {pb(tramo(qqq, d, h).mean())} | {pb(tramo(juego, d, h).mean())} |")
    L += ["", ("Lectura: los artículos usan velas de 5 min, apalancamiento y miles de acciones para elegir las «en juego». "
          "Aquí, 15 min y 16 activos líquidos: si no pasa, la idea no sirve con los datos y activos de PROBABLE.")]
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:9]), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
