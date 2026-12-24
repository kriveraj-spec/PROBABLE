"""LAB-EX3 · ¿se gana su puesto la defensa de tendencia? Pre-registro: investigacion/LAB_EX3.md.

La regla de la cuenta (medio SPY si la media 50 está bajo la 200) sobre el mercado total de EE. UU. 1926–2015, contra
tener siempre su misma proporción media. Datos gratis de Kenneth French; no se versionan. No opera.

Uso: uv run python -m herramientas.labex3 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab75 import pesos_base

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_EX3_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labex3_resumen.json"
EPOCAS = {"1928–1965": (1928, 1965), "1966–1995": (1966, 1995), "1996–2015": (1996, 2015)}
BLOQUE, REPLICAS, SEMILLA, CAPITAL, VENTANA = 63, 10_000, 20261223, 12_000.0, 756


def cuentas(precio: pd.Series) -> pd.DataFrame:
    """Rendimiento diario de la defensa (con costos), del mercado y de la proporción fija de cada época."""
    r = precio.pct_change().fillna(0)
    w = pesos_base(precio)
    d = pd.DataFrame({"mercado": r, "peso": w, "defensa": w * r - w.diff().abs().fillna(0) * costo("SPY") / 2})
    anio = pd.DatetimeIndex(precio.index).year
    d["epoca"] = [next((k for k, (a, z) in EPOCAS.items() if a <= y <= z), None) for y in anio]
    d = d.loc[d.epoca.notna()]
    d["fija"] = d.groupby("epoca").peso.transform("mean") * d.mercado
    return d


def p_bloques(x: np.ndarray, replicas: int = REPLICAS) -> float:
    """Una cola: fracción de réplicas por bloques con media ≤ 0."""
    rng = np.random.default_rng(SEMILLA)
    k = int(np.ceil(len(x) / BLOQUE))
    s = np.concatenate([[0.0], np.cumsum(np.concatenate([x, x[:BLOQUE]]))])
    bloque = s[BLOQUE:BLOQUE + len(x)] - s[:len(x)]  # suma de cada bloque circular
    return float(np.mean(bloque[rng.integers(0, len(x), (replicas, k))].mean(1) <= 0))


def ventanas(d: pd.DataFrame) -> dict:
    """Todas las ventanas de 3 años que empiezan cada 21 sesiones, contra 100 % invertido."""
    fin, cae = ({c: [] for c in ("mercado", "defensa")} for _ in range(2))
    for i in range(0, len(d) - VENTANA + 1, 21):
        for c, finales in fin.items():
            v = np.cumprod(1 + d[c].to_numpy()[i:i + VENTANA])
            finales.append(v[-1])
            cae[c].append((1 - v / np.maximum(1, np.maximum.accumulate(v))).max())
    f, g = {c: np.array(x) for c, x in fin.items()}, {c: np.array(x) for c, x in cae.items()}
    return {"ventanas": len(f["mercado"]), "dif_mediana_us": CAPITAL * float(np.median(f["defensa"] - f["mercado"])),
            "dif_media_us": CAPITAL * float((f["defensa"] - f["mercado"]).mean()),
            "defensa_gana_%": 100 * float((f["defensa"] > f["mercado"]).mean()),
            **{f"{n}_{c}": v for c in fin for n, v in (("caida_mediana_%", 100 * float(np.median(g[c]))),
                                                      ("caida_p95_%", 100 * float(np.quantile(g[c], 0.95))),
                                                      ("peor5_us", CAPITAL * float(np.quantile(f[c], 0.05))),
                                                      ("pierde_%", 100 * float((f[c] < 1).mean())))}}


def estudio(precio: pd.Series) -> dict:
    d = cuentas(precio)
    x = (d.defensa - d.fija).to_numpy()
    ep = {k: {"pb_dia": 1e4 * float((g.defensa - g.fija).mean()), "proporcion_%": 100 * float(g.peso.mean()), "dias": len(g),
              "p": p_bloques((g.defensa - g.fija).to_numpy()), "ventanas": ventanas(g)} for k, g in d.groupby("epoca")}
    p = p_bloques(x)
    media = 1e4 * float(x.mean())
    return {"pb_dia": media, "p": p, "epocas": ep, "ventanas": ventanas(d),
            "pasa": media > 0 and p < 0.05 and sum(e["pb_dia"] > 0 for e in ep.values()) >= 2}


def informe(s: dict) -> str:
    L = ["# LAB-EX3 · la defensa de tendencia, 1928–2015", "",
         "Generado por `herramientas/labex3.py` con el plan `investigacion/LAB_EX3.md`. Mercado total de EE. UU. (Kenneth French).", "",
         f"**{'PASA' if s['pasa'] else 'NO PASA'}**: contra tener siempre la misma proporción media, {s['pb_dia']:+.2f} pb por día (p {s['p']:.4f}).", "",
         "| época | proporción media invertida % | ventaja sobre la proporción fija (pb/día) | p |", "|---|---:|---:|---:|"]
    L += [f"| {k} | {e['proporcion_%']:.0f} | {e['pb_dia']:+.2f} | {e['p']:.4f} |" for k, e in s["epocas"].items()]
    L += ["", "## Contra 100 % invertido, ventanas de 3 años con US$ 12.000 (descriptivo)", "",
          "| tramo | dif. mediana US$ | dif. media US$ | la defensa gana % | caída mediana defensa / 100 % | caída del 5 % peor | termina perdiendo % | 5 % malo US$ |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, v in [("todo", s["ventanas"]), *((k, e["ventanas"]) for k, e in s["epocas"].items())]:
        L.append(f"| {k} | {v['dif_mediana_us']:+,.0f} | {v['dif_media_us']:+,.0f} | {v['defensa_gana_%']:.0f} | "
                 + " | ".join(f"{v[n + '_defensa']:,.{c}f} / {v[n + '_mercado']:,.{c}f}" for n, c in (
                     ("caida_mediana_%", 1), ("caida_p95_%", 1), ("pierde_%", 0), ("peor5_us", 0))) + " |")
    return "\n".join(L) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas.labe1 import mercado_french

    s = estudio(mercado_french(Path(carpeta) / "labe1", pd.Timestamp("1926-01-01")))
    RESUMEN.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(s), encoding="utf-8")
    print(informe(s))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
