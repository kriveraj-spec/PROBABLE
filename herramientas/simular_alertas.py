"""Reproduce alertas horarias de riesgo con un parquet de descargar_barras."""

import argparse

import pandas as pd

from probable.riesgo_corto import evaluar

# Protocolo exploratorio fijado antes de evaluar los datos intradía.
CORTE = pd.Timestamp("2021-12-31 16:00", tz="America/New_York")
UMBRAL_CAIDA = 0.01
UMBRAL_AVISO = 0.10


def simular(detalle, modelo):
    d = detalle.copy()
    d["decision"] = "esperar"
    lista = d.aprendidos >= 60
    d.loc[lista, "decision"] = "vigilar"
    d.loc[lista & (d[modelo] >= UMBRAL_AVISO), "decision"] = "alertar"
    evaluadas = d.loc[lista & d.caida.notna()]
    alerta = evaluadas.decision.eq("alertar")
    evento = evaluadas.caida.eq(1)
    aciertos = int((alerta & evento).sum())
    return d, {
        "modelo": modelo,
        "evaluadas": len(evaluadas),
        "alertas": int(alerta.sum()),
        "detectadas": aciertos,
        "falsas": int((alerta & ~evento).sum()),
        "omitidas": int((~alerta & evento).sum()),
        "brier": ((evaluadas[modelo] - evaluadas.caida) ** 2).mean(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet")
    parser.add_argument("--simbolo", default="SPY")
    parser.add_argument("--diario", help="Ruta CSV para revisar cada decisión")
    args = parser.parse_args()
    barras = pd.read_parquet(
        args.parquet,
        columns=["timestamp", "close"],
        filters=[("symbol", "==", args.simbolo), ("timestamp", "<", CORTE.to_pydatetime())],
    )
    if barras.empty:
        parser.error("sin barras de diseño para el símbolo")
    detalle = evaluar(barras.set_index("timestamp").close, "hora", CORTE, UMBRAL_CAIDA)
    resultados = []
    for modelo in ("historica", "normal", "combinada"):
        diario, resultado = simular(detalle, modelo)
        resultados.append(resultado)
        if modelo == "combinada" and args.diario:
            diario.to_csv(args.diario, index=False)
    print(pd.DataFrame(resultados).to_string(index=False))


if __name__ == "__main__":
    main()

