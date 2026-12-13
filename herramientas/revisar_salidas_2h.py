"""Reconstruye las salidas posibles de las compras históricas del selector de dos horas."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.entrenar_entradas import cargar, evaluar, leer_bloques
from probable.entradas_dos_horas import COSTO_POR_LADO

PLAZOS = tuple(range(15, 121, 15))


def reconstruir(decisiones, aperturas):
    """Solo posiciones abiertas. Cada venta usa la apertura exacta y un único costo por lado."""
    compras = decisiones.loc[decisiones.accion == "abrir_simulado"].copy()
    panel = pd.DataFrame(index=compras.index, columns=PLAZOS, dtype=float)
    for activo, f in compras.groupby("activo"):
        p = aperturas[activo]
        entrada = p.reindex(f.entrada).to_numpy()
        for minutos in PLAZOS:
            venta = p.reindex(f.entrada + pd.Timedelta(minutes=minutos)).to_numpy()
            if (
                not np.isfinite(venta).all()
                or not np.isfinite(entrada).all()
                or ((venta <= 0) | (entrada <= 0)).any()
            ):
                raise ValueError(
                    f"{activo}: apertura ausente o inválida en trayectoria de {minutos} min"
                )
            panel.loc[f.index, minutos] = (
                venta * (1 - COSTO_POR_LADO) / (entrada * (1 + COSTO_POR_LADO)) - 1
            )
    if not np.allclose(panel[120], compras.neto, rtol=0, atol=1e-12):
        raise ValueError("La salida a 120 minutos no reproduce el rendimiento original")
    return panel


def comparar(panel):
    """Referencia entrenable: elegir anualmente un plazo con las compras de años ya vencidos."""
    f = pd.DataFrame(index=panel.index, columns=["n_previo", "plazo_aprendido", "neto_aprendido"])
    for anio, actual in panel.groupby(panel.index.year):
        pasadas = panel.loc[panel.index.year < anio]
        # Sin histórico se conserva la salida original. En un empate se elige el plazo más largo.
        plazo = int(pasadas.mean().sort_index(ascending=False).idxmax()) if len(pasadas) else 120
        f.loc[actual.index, "n_previo"] = len(pasadas)
        f.loc[actual.index, "plazo_aprendido"] = plazo
        f.loc[actual.index, "neto_aprendido"] = actual[plazo]
    return f.astype({"n_previo": int, "plazo_aprendido": int, "neto_aprendido": float}).assign(
        neto_60=panel[60], neto_120=panel[120], techo_retrospectivo=panel.max(axis=1)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path, nargs="+")
    parser.add_argument("--salidas", type=Path, default=Path("salidas/entradas_2h"))
    args = parser.parse_args()
    decisiones = evaluar(cargar(args.parquet))
    precios = {}
    for activo, barras in leer_bloques(args.parquet):
        s = barras.set_index("timestamp").open
        precios[activo] = pd.concat([precios[activo], s]) if activo in precios else s
    panel = reconstruir(decisiones, precios)
    registro = (
        comparar(panel)
        .join(decisiones[["activo", "entrada", "salida"]])
        .join(panel.add_prefix("neto_min_"))
    )
    args.salidas.mkdir(parents=True, exist_ok=True)
    registro.to_csv(args.salidas / "salidas_por_compra.csv")
    print(f"{len(registro)} compras de {len(decisiones)} turnos")
    if not registro.empty:
        print("Promedios netos por compra (pb)")
        print(
            (
                registro[["neto_60", "neto_120", "neto_aprendido", "techo_retrospectivo"]].mean()
                * 1e4
            ).round(2)
        )
        print("Compras con alguna salida positiva:", int(registro.techo_retrospectivo.gt(0).sum()))


if __name__ == "__main__":
    main()
