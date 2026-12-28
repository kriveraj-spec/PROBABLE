"""LAB-R10: el hueco invertido (IFVG) en el Nasdaq 100 a 1 minuto (protocolo en investigacion/LAB_R10.md).

Uso: uv run python -m herramientas.labr10 CARPETA_DATOS (SONDEO=1: solo revisar los datos)"""

from __future__ import annotations

import io
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labr9 import BAJADA, formulario

PAGINA = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{}/{}"
ANIOS = range(2011, 2025)  # 2010 solo trae noviembre y diciembre


def bajar(par: str, anio: int, carpeta: Path) -> pd.DataFrame:
    """Un zip anual de HistData en hora de Nueva York, como lo trae la fuente (comprobado en LAB-R9)."""
    ruta = carpeta / f"{par}_{anio}.zip"
    if not ruta.exists():
        url = PAGINA.format(par, anio)
        campos = formulario(url)
        time.sleep(2)
        pedido = urllib.request.Request(BAJADA, urllib.parse.urlencode(campos).encode(), {"Referer": url})
        with urllib.request.urlopen(pedido, timeout=180) as f:
            ruta.write_bytes(f.read())
        time.sleep(2)
    with zipfile.ZipFile(ruta) as z:
        nombre = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        d = pd.read_csv(io.BytesIO(z.read(nombre)), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"])
    d.index = pd.DatetimeIndex(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S"))
    if d.empty or (d.h < d.l).any() or (d.l <= 0).any():
        raise ValueError("el archivo no tiene el formato esperado")
    return d.loc[~d.index.duplicated(), ["o", "h", "l", "c"]].sort_index()


def revisar(par: str, carpeta: Path) -> None:
    """Cobertura, tamaño típico de vela y reloj por año. No enseña ningún resultado."""
    for a in ANIOS:
        d = bajar(par, a, carpeta)
        m = d.index.hour * 60 + d.index.minute
        ses = d[(m >= 570) & (m < 960)]
        rango = ses.h - ses.l
        pasos = np.diff(np.unique(np.round(ses.c.to_numpy(), 3)))
        salto = {k: ses_rango(d, k) for k in (("invierno", (1, 2, 12)), ("verano", (6, 7, 8)))}
        print("datos", par, a, d.index[0].date(), "velas", len(d), "días", ses.index.normalize().nunique(), "minutos/día 9:30-16:00",
              int(ses.groupby(ses.index.normalize()).size().median()), "Asia", int((m >= 1200).sum() / max(1, ses.index.normalize().nunique())),
              "Londres", int(((m >= 120) & (m < 300)).sum() / max(1, ses.index.normalize().nunique())),
              f"precio {ses.c.median():.0f} vela {rango.median():.2f} planas {100 * (rango == 0).mean():.0f} % paso {np.median(pasos):.3f} actividad 8:30/9:30 {salto}", flush=True)


def ses_rango(d: pd.DataFrame, k: tuple[str, tuple[int, ...]]) -> str:
    """¿A qué media hora hay más movimiento? Si el reloj es Nueva York, la de las 9:30 todo el año."""
    x = d[d.index.month.isin(k[1])]
    r = (x.h - x.l).groupby(x.index.hour * 2 + x.index.minute // 30).mean()
    q = int(r.idxmax())
    return f"{k[0]} {q // 2:02d}:{30 * (q % 2):02d}"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(carpeta) / "labr10"
    datos.mkdir(parents=True, exist_ok=True)
    if os.environ.get("SONDEO"):
        revisar("nsxusd", datos)


if __name__ == "__main__":
    main(sys.argv[1])
