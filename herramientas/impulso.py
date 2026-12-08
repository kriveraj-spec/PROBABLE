"""Ejecutar con --demo o --datos datos --activo SPY. Las salidas son locales."""

import argparse
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from probable.g01 import ET
from probable.impulso import DESDE, HASTA, PASO, calendario, informe, preparar, simular
from probable.laboratorio import DIFERENCIAL_P90_PB

FIN_DEMO = date(2016, 12, 30)


def ficticias():
    """Escenario sin deriva programada. No contiene precios históricos."""
    dias = calendario(DESDE, FIN_DEMO)
    rng = np.random.default_rng(20261208)
    tiempos = pd.DatetimeIndex([d + i * PASO for d in dias for i in range(26)])
    cierre = 100 * np.exp(rng.normal(0, 0.002, len(tiempos)).cumsum())
    apertura = np.r_[100, cierre[:-1]]
    return pd.DataFrame(
        {
            "timestamp": tiempos,
            "open": apertura,
            "close": cierre,
            "high": np.maximum(apertura, cierre) * (1 + rng.uniform(0, 0.001, len(tiempos))),
            "low": np.minimum(apertura, cierre) * (1 - rng.uniform(0, 0.001, len(tiempos))),
            "volume": rng.integers(100, 2000, len(tiempos)),
        }
    )


def leer(carpeta, activo):
    ruta = carpeta / f"{activo.lower()}_15m_sip_20160101_20250101.parquet"
    inicio = pd.Timestamp(DESDE, tz=ET).tz_convert("UTC")
    fin = pd.Timestamp("2022-01-01", tz=ET).tz_convert("UTC")
    return pd.read_parquet(
        ruta, engine="pyarrow", filters=[("timestamp", ">=", inicio), ("timestamp", "<", fin)]
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modo = p.add_mutually_exclusive_group(required=True)
    modo.add_argument("--demo", action="store_true")
    modo.add_argument("--datos", type=Path)
    p.add_argument("--activo", choices=sorted(DIFERENCIAL_P90_PB), default="SPY")
    args = p.parse_args()
    if args.demo:
        datos, fin, modo = ficticias(), FIN_DEMO, "ficticio"
    else:
        datos, fin, modo = leer(args.datos, args.activo), HASTA, "diseno"
    # Con datos reales, una sesión con una barra faltante se omite entera y se informa.
    detalle = simular(datos, args.activo, DESDE, fin, omitir_incompletas=not args.demo)
    resumen = informe(detalle)
    carpeta = Path("salidas") / "impulso" / modo / args.activo
    carpeta.mkdir(parents=True, exist_ok=True)
    detalle.to_parquet(carpeta / "sesiones.parquet", index=False)
    resumen.to_csv(carpeta / "resumen.csv", index=False)
    omitidas = getattr(preparar, "omitidas", [])
    print(f"Modo {modo} | {args.activo} | {len(resumen)} variantes | {carpeta} | "
          f"sesiones omitidas por barras faltantes: {len(omitidas)} {omitidas[:5]}")
    print("Retornos diarios en fracción. El control opera con igual frecuencia esperada.")
    print(resumen.to_string(index=False))


if __name__ == "__main__":
    main()
