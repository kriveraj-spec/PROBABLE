"""Comprueba, señal por señal, que un indicador traído a PROBABLE avisa igual que en TradingView.

VELAS es un CSV con time, open, high, low, close (el que exporta TradingView sirve) y AVISOS uno con time, dir (1 compra,
-1 venta), donde time es la apertura de la vela que avisa. Con las mismas velas, las diferencias son de la fórmula.
Uso: uv run python -m herramientas.comparar_tv INDICADOR VELAS.csv [--avisos AVISOS.csv] [--guardar NUESTROS.csv]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from probable import indicadores_tv as tv
from probable import reglas_tv as rg


def hora(x: pd.Series) -> pd.Series:
    """TradingView exporta segundos Unix o texto ISO."""
    return pd.to_datetime(x, unit="s", utc=True) if pd.api.types.is_numeric_dtype(x) else pd.to_datetime(x, utc=True)


def leer(ruta: Path, columnas: list[str]) -> pd.DataFrame:
    d = pd.read_csv(ruta)
    d.columns = [str(c).strip().lower() for c in d.columns]
    faltan = [c for c in columnas if c not in d.columns]
    if faltan:
        raise SystemExit(f"A {ruta.name} le faltan las columnas: {', '.join(faltan)}")
    return d.assign(time=hora(d.time)).sort_values("time")[columnas].reset_index(drop=True)


def avisos(nombre: str, velas: pd.DataFrame, calentamiento: int = rg.CALENTAMIENTO) -> pd.DataFrame:
    s = tv.calcular(nombre, velas).aviso
    d = pd.DataFrame({"time": velas.time, "dir": s}).iloc[calentamiento:]
    return d.loc[d.dir != 0].reset_index(drop=True)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("indicador", choices=list(tv.INDICADORES))
    ap.add_argument("velas", type=Path)
    ap.add_argument("--avisos", type=Path)
    ap.add_argument("--guardar", type=Path)
    a = ap.parse_args(argv)
    velas = leer(a.velas, ["time", "open", "high", "low", "close"])
    if len(velas) <= rg.CALENTAMIENTO:
        print(f"Hacen falta más de {rg.CALENTAMIENTO} velas y hay {len(velas)}.")
        return 1
    n = avisos(a.indicador, velas)
    print(f"{a.indicador}: {len(n)} avisos en {len(velas)} velas (las primeras {rg.CALENTAMIENTO} son de arranque).")
    if a.guardar:
        n.to_csv(a.guardar, index=False)
    if a.avisos:
        # Los avisos de TradingView durante el arranque no se comparan: ahí PROBABLE todavía no opina.
        r = rg.comparar(n, leer(a.avisos, ["time", "dir"]), velas.time.iloc[[rg.CALENTAMIENTO, -1]])
        print(f"Coinciden {r['iguales']} ({r['porcentaje']:.1f} %). TradingView: {r['exportados']}; PROBABLE: {r['nuestros']}.")
        if len(r["diferencias"]):
            print(r["diferencias"].head(20).to_string(index=False))
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
