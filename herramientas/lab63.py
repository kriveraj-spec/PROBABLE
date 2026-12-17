"""LAB-63: ¿la venta en corto del día (FINRA) anticipa los días siguientes? Pieza de información fuera del precio del
cerebro (protocolo en investigacion/LAB63.md). Uso: uv run python -m herramientas.lab63 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango
from herramientas.lab45 import cierres, sesiones
from probable import cortos, intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB63_resultados.md"
INICIO, PRUEBA, FIN = date(2018, 8, 1), date(2022, 1, 1), date(2025, 1, 1)
REPLICAS, SEMILLA = 4000, 63
PLAZOS = (1, 5)


def bajar(d: date, simbolos: set[str]) -> pd.DataFrame:
    pedido = urllib.request.Request(cortos.URL.format(d), headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                return cortos.leer(r.read().decode("utf-8", "replace"), simbolos)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return pd.DataFrame()
        except (urllib.error.URLError, TimeoutError):
            continue
    return pd.DataFrame()


def bootstrap(x: pd.Series) -> dict:
    """x indexada por fecha: media por día, remuestreo de días."""
    dia = x.groupby(level=0).mean().dropna().to_numpy()
    if not len(dia):
        return {"media": float("nan"), "p": 1.0, "dias": 0}
    rng = np.random.default_rng(SEMILLA)
    bs = dia[rng.integers(0, len(dia), (REPLICAS, len(dia)))].mean(1)
    return {"media": float(dia.mean()), "p": float(np.mean(bs <= 0)), "dias": len(dia)}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = leer_rango(f, str(FIN))
        cc[str(b.symbol.iloc[0])] = cierres(b)
    precios = pd.DataFrame(cc).sort_index()
    ses = [d for d in sesiones() if INICIO <= d < FIN]
    with ThreadPoolExecutor(16) as ex:
        partes = list(ex.map(lambda d: bajar(d, set(cc)), ses))
    t = pd.concat([p for p in partes if len(p)], ignore_index=True)
    dias_ok = t.fecha.nunique()
    if dias_ok < 0.9 * len(ses):
        raise SystemExit(f"Solo {dias_ok} de {len(ses)} días de FINRA: no se corre (protocolo).")
    s = cortos.senal(t)
    # Entrada al cierre de la sesión siguiente a la publicación (d+1), salida h sesiones después.
    idx = {d: i for i, d in enumerate(precios.index)}
    filas = []
    for r in s.loc[s.dir != 0].itertuples():
        i = idx.get(r.fecha)
        if i is None or r.activo not in precios:
            continue
        for h in PLAZOS:
            if i + 1 + h < len(precios):
                a, b = precios[r.activo].iloc[i + 1], precios[r.activo].iloc[i + 1 + h]
                filas.append({"fecha": r.fecha, "activo": r.activo, "h": h, "dir": r.dir, "r": b / a - 1})
    a = pd.DataFrame(filas).dropna()
    a["neto"] = a.dir * a.r - a.activo.map(intradia.costo_ida_vuelta)
    a["extra"] = a.dir * a.r - a.r  # frente a «siempre comprar» en las mismas ventanas
    p = a.loc[a.fecha >= PRUEBA]
    res = {}
    for h in PLAZOS:
        q = p.loc[p.h == h].set_index("fecha")
        if h > 1:  # sin solapar: solo señales de un día de cada h
            dias = sorted(q.index.unique())
            q = q.loc[q.index.isin(dias[::h])]
        res[h] = {"n": len(q), "neto": bootstrap(q.neto), "extra": bootstrap(q.extra), "acierto": float((q.dir * q.r > 0).mean()),
                  "bajas_%": float(100 * (q.dir < 0).mean())}
    pasa = {h: max(x["neto"]["p"], x["extra"]["p"]) for h, x in res.items()}
    orden = sorted(pasa, key=pasa.get)
    holm = {h: all(pasa[k] < 0.05 / (len(orden) - j) for j, k in enumerate(orden[: orden.index(h) + 1])) for h in orden}
    lin = ["# LAB-63 · resultados (venta en corto del día, FINRA)", "",
           "Generado por `herramientas/lab63.py` con el protocolo `investigacion/LAB63.md`.", "",
           (f"{dias_ok} días de FINRA (ago-2018 a 2024), {t.activo.nunique()} activos. Señal: z > {cortos.UMBRAL} → baja; "
           f"z < −{cortos.UMBRAL} → sube. Entrada al cierre de la sesión siguiente. Se juzga 2022–2024. Holm sobre 2 plazos."), "",
           "| Plazo (sesiones) | Apuestas | Dice baja | Acierto | Neto (pb) | p neto | Sobre «siempre sube» (pb) | p | ¿Pasa? |",
           "|---|---|---|---|---|---|---|---|---|"]
    for h, x in res.items():
        lin.append(f"| {h} | {x['n']} | {x['bajas_%']:.0f} % | {100 * x['acierto']:.1f} % | {1e4 * x['neto']['media']:+.2f} | "
                   f"{x['neto']['p']:.3f} | {1e4 * x['extra']['media']:+.2f} | {x['extra']['p']:.3f} | {'sí' if holm[h] else 'no'} |")
    por = p.loc[p.h == 1].groupby("activo").apply(lambda g: pd.Series({"n": len(g), "neto": 1e4 * g.neto.mean()}),
                                                     include_groups=False)
    lin += ["", "## Por activo (plazo 1, descriptivo)", "", "| Activo | Apuestas | Neto (pb) |", "|---|---|---|",
            *[f"| {k} | {int(r.n)} | {r.neto:+.1f} |" for k, r in por.iterrows()]]
    RESULTADOS.write_text("\n".join(lin) + "\n", encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
