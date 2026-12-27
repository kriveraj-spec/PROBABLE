"""LAB-CC2 · comprar cuando el índice vuelve a máximos, en otros países y antes de 1991.

Protocolo: investigacion/LAB_CC2.md. Corre en la nube (laboratorio.yml, opción `labcc2`). No opera.
Uso: uv run python -m herramientas.labcc2 datos   (con SONDEO=1 solo dice qué países llegaron, sin resultados)
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labcc1 import ventajas
from herramientas.labti1 import fred

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labcc2_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_CC2_resultados.md"
PAISES = {"DE": "Alemania", "GB": "Reino Unido", "FR": "Francia", "IT": "Italia", "CA": "Canadá", "AU": "Australia", "JP": "Japón",
          "NL": "Países Bajos", "SE": "Suecia", "CH": "Suiza", "BE": "Bélgica", "DK": "Dinamarca", "NO": "Noruega", "FI": "Finlandia",
          "ES": "España", "IE": "Irlanda", "AT": "Austria", "NZ": "Nueva Zelanda", "IL": "Israel", "ZA": "Sudáfrica", "IN": "India"}
INICIO, FIN, H, SEMILLA, MIN_PAISES = "1960-01", "1990-12", 6, 20261230, 8


def senal(p: pd.Series) -> np.ndarray:
    """El promedio del mes es el más alto de 12 y en los tres meses anteriores no hubo ninguno."""
    alto = (p >= p.rolling(12).max()).astype(float).where(p.rolling(12).max().notna())
    return ((alto == 1) & (alto.shift(1).rolling(3).max() == 0)).to_numpy()


def futuro(p: pd.Series) -> np.ndarray:
    return (p.shift(-1 - H) / p.shift(-1) - 1).to_numpy()


def completos(crudos: dict[str, pd.Series]) -> dict[str, pd.Series]:
    """Países con todos los meses que hacen falta: 1960–1990 y los que cierran la última compra."""
    meses = pd.period_range(INICIO, pd.Period(FIN) + 1 + H, freq="M")
    out = {}
    for k, s in crudos.items():
        x = pd.Series(s.to_numpy(float), pd.DatetimeIndex(s.index).to_period("M")).reindex(meses)
        if x.notna().all() and (x > 0).all():
            out[k] = x
    return out


def estudio(precios: dict[str, pd.Series]) -> dict:
    n = len(pd.period_range(INICIO, FIN, freq="M"))
    series = {k: (senal(p)[14:n], futuro(p)[14:n]) for k, p in precios.items()}  # los 14 primeros meses no pueden dar señal
    r = ventajas(list(series.values()), np.random.default_rng(SEMILLA), anio=12)
    r["paises"] = {k: {"n": int(s.sum()), "ventaja": float(y[s].mean() - y.mean()) if s.any() else 0.0, "sube_%": 100 * float((y[s] > 0).mean()) if s.any() else None,
                       "cualquiera_%": 100 * float((y > 0).mean())} for k, (s, y) in series.items()}
    ganan = sum(x["ventaja"] > 0 for x in r["paises"].values())
    r["ganan"] = ganan
    r["pasa"] = len(series) >= MIN_PAISES and r["p"] < 0.05 and ganan > len(series) / 2
    return r


def informe(r: dict) -> str:
    t = ["# LAB-CC2 · Comprar cuando el índice vuelve a máximos, otros países 1960–1990 (resultados)", "",
         "Generado por `herramientas/labcc2.py` con el protocolo de `investigacion/LAB_CC2.md`, escrito antes de bajar los datos.", "",
         (f"{len(r['paises'])} países, {r['n']} compras a seis meses. Ventaja sobre un mes cualquiera: **{100 * r['ventaja']:+.2f} %** (p {r['p']:.4f}). "
          f"Gana en {r['ganan']} de {len(r['paises'])} países."), "", f"**Veredicto: {'PASA' if r['pasa'] else 'NO PASA'}.**", "",
         "| país | compras | ventaja | sube | un mes cualquiera sube |", "|---|---:|---:|---:|---:|"]
    t += [f"| {PAISES.get(k, k)} | {x['n']} | {100 * x['ventaja']:+.2f} % | {x['sube_%'] or 0:.0f} % | {x['cualquiera_%']:.0f} % |" for k, x in r["paises"].items()]
    return "\n".join([*t, "", "Fuente: OCDE en FRED, promedios mensuales sin dividendos. Solo se publican agregados."]) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    destino = Path(carpeta) / "labcc2"
    destino.mkdir(parents=True, exist_ok=True)
    crudos = {}
    for k in PAISES:
        try:
            crudos[k] = fred(f"SPASTT01{k}M661N", destino, "1950-01-01")
        except urllib.error.HTTPError as e:
            print(f"{k}: FRED no tiene la serie ({e.code})")
    p = completos(crudos)
    print("Primer mes por país:", {k: f"{s.index[0]:%Y-%m}" for k, s in crudos.items()}, "\nCompletos:", list(p), flush=True)
    if os.getenv("SONDEO"):
        return
    r = estudio(p)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
