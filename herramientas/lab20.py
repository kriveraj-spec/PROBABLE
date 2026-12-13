"""LAB-20 (investigacion/LAB20.md): validación 2022–2024 de las alertas horarias de caída en SPY.
Uso: uv run python -m herramientas.lab20 [parquet]"""

import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.simular_alertas import UMBRAL_AVISO, UMBRAL_CAIDA, simular
from probable.riesgo_corto import evaluar

PARQUET = RAIZ / "datos" / "spy_15m_sip_20160101_20250101.parquet"
CORTE = pd.Timestamp("2024-12-31 16:00", tz="America/New_York")
INICIO_PRUEBA = pd.Timestamp("2022-01-01", tz="America/New_York")
SEMILLA, REPLICAS, ALFA = 20261209, 4000, 0.025


def prueba(e: pd.DataFrame, modelo: str, referencia: str) -> dict:
    """Bootstrap por día de la diferencia de Brier (modelo − referencia); p unilateral de que no mejore."""
    dif = (e[modelo] - e.caida) ** 2 - (e[referencia] - e.caida) ** 2
    dias = pd.to_datetime(e.desde, utc=True).dt.tz_convert("America/New_York").dt.date
    v = dif.groupby(dias.to_numpy()).sum().to_numpy()
    rng = np.random.default_rng(SEMILLA)
    bs = np.array([v[rng.integers(0, len(v), len(v))].sum() for _ in range(REPLICAS)]) / len(e)
    return {"diferencia": float(dif.mean()), "ic95": [float(x) for x in np.quantile(bs, [0.025, 0.975])],
            "p": float(np.mean(bs >= 0))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ruta = sys.argv[1] if len(sys.argv) > 1 else PARQUET
    barras = pd.read_parquet(ruta, columns=["timestamp", "close"],
                             filters=[("symbol", "==", "SPY"), ("timestamp", "<", CORTE.to_pydatetime())])
    det = evaluar(barras.set_index("timestamp").close, "hora", CORTE, UMBRAL_CAIDA)
    det = det.loc[pd.to_datetime(det.desde, utc=True) >= INICIO_PRUEBA]
    e = det.loc[det.aprendidos.ge(60)].dropna(subset=["caida"])
    h1, h2 = prueba(e, "combinada", "historica"), prueba(e, "combinada", "normal")
    t = pd.DataFrame([simular(det, m)[1] for m in ("historica", "normal", "combinada")])

    def veredicto(h):
        return "pasa" if h["p"] < ALFA and h["diferencia"] < 0 else "no pasa"

    texto = ["# LAB-20 · resultados", "", "Generado por `herramientas/lab20.py` con el protocolo de la etiqueta `LAB-20`.", "",
             f"Ventanas evaluadas 2022–2024: {len(e)}; caídas de más de {100 * UMBRAL_CAIDA:.0f} % en una hora: {int(e.caida.sum())}.", "",
             "| método | alertas | detectadas | falsas | omitidas | Brier |", "|---|---:|---:|---:|---:|---:|",
             *[f"| {r.modelo} | {r.alertas} | {r.detectadas} | {r.falsas} | {r.omitidas} | {r.brier:.6f} |" for r in t.itertuples()], ""]
    for nombre, h in (("H1 combinada frente a histórica", h1), ("H2 combinada frente a normal", h2)):
        texto.append(f"- {nombre}: diferencia {h['diferencia']:.6f}, IC 95 % {h['ic95'][0]:.6f} a {h['ic95'][1]:.6f}, "
                     f"p = {h['p']:.4f} → **{veredicto(h)}**.")
    texto += [f"- Umbral de aviso descriptivo: {100 * UMBRAL_AVISO:.0f} %.", ""]
    (RAIZ / "investigacion" / "LAB20_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
