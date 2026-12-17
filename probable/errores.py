"""Memoria de errores de PROBABLE: por qué falló cada cosa que se probó, en un formato que el modelo lee solo.

- `coordinacion/contexto/errores.json` guarda cada fracaso (laboratorios, liga, cuenta paper, operación) con sus
  causas (códigos de `causas`) y, si aplica, las ideas de dirección que quedaron marcadas (rasgo + sigue/contra).
- `cicatrices()` convierte esas marcas en desconfianza inicial para el explorador (LAB-58): una idea que ya falló
  empieza con fallos de más y tiene que demostrar en vivo que ahora sí sirve.
- `diagnosticar()` mira cualquier lista de apuestas calificadas y dice por qué pierde (costos, sesgo, condición del
  mercado, confianza al revés, muestra pequeña). Lo usan el informe del modelo propio y las apuestas diarias de Claude.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

RUTA = Path(__file__).resolve().parents[1] / "coordinacion" / "contexto" / "errores.json"
PENA = 10.0  # fallos de más por cada vez que una idea falló en un laboratorio


def cargar(ruta: Path = RUTA) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {"causas": {}, "errores": []}


def cicatrices(memoria: dict | None = None, sin: set[str] | None = None) -> dict[tuple[str, int], float]:
    """{(rasgo, +1 sigue / −1 contra): fallos de más}. `sin` excluye ids (para no usar en una prueba lo que se
    aprendió mirando esos mismos años)."""
    memoria = memoria if memoria is not None else cargar()
    out: dict[tuple[str, int], float] = {}
    for e in memoria.get("errores", []):
        if e.get("resultado") != "falla" or (sin and e["id"] in sin):
            continue
        for rasgo, sentido in e.get("rasgos", []):
            for s in ((1, -1) if sentido == "ambos" else ((1,) if sentido == "sigue" else (-1,))):
                out[(rasgo, s)] = out.get((rasgo, s), 0.0) + PENA
    return out


def _tasa(s: pd.Series) -> float:
    return float(s.mean()) if len(s) else float("nan")


def diagnosticar(v: pd.DataFrame, minimo: int = 30) -> dict:
    """Por qué pierde un conjunto de apuestas. Columnas: dir (±1), r (rendimiento), costo; opcionales: fecha, activo,
    franja, p (confianza), contexto (texto de la condición del mercado)."""
    # Un precio plano sigue pagando el costo de ida y vuelta.
    v = v.loc[v.dir.isin([-1, 1]) & np.isfinite(v.r) & np.isfinite(v.costo)].copy()
    if v.empty:
        return {"n": 0, "causas": []}
    v["bien"] = v.dir * v.r > 0
    v["bruto"] = v.dir * v.r
    v["neto"] = v.bruto - v.costo
    sesiones = v.fecha.nunique() if "fecha" in v else 0
    d = {"n": len(v), "sesiones": int(sesiones), "acierto": _tasa(v.bien), "dice_sube": _tasa(v.dir > 0),
         "subio": _tasa(v.r > 0), "bruto_pb": 1e4 * float(v.bruto.mean()), "neto_pb": 1e4 * float(v.neto.mean()),
         "costo_pb": 1e4 * float(v.costo.mean()), "acierto_sube": _tasa(v.bien[v.dir > 0]),
         "acierto_baja": _tasa(v.bien[v.dir < 0]), "causas": [], "peores": []}
    c = d["causas"]
    if d["bruto_pb"] > 0 >= d["neto_pb"]:
        c.append(("costos", f"Gana {d['bruto_pb']:+.1f} pb antes de costos pero el costo es {d['costo_pb']:.1f} pb."))
    elif d["neto_pb"] < 0 and abs(d["acierto"] - 0.5) < 0.02 and d["n"] >= 200:
        c.append(("ruido", f"Acierta {100 * d['acierto']:.1f} %: como una moneda."))
    sesgo = d["dice_sube"] - d["subio"]
    if sesgo > 0.15 and d["acierto"] < 0.5:
        c.append(("sesgo_alcista", f"Dice sube el {100 * d['dice_sube']:.0f} % y subió el {100 * d['subio']:.0f} %."))
    elif sesgo < -0.15 and d["acierto"] < 0.5:
        c.append(("sesgo_bajista", f"Dice baja el {100 * (1 - d['dice_sube']):.0f} % y bajó el {100 * (1 - d['subio']):.0f} %."))
    if "contexto" in v:
        g = v.groupby("contexto").agg(n=("bien", "size"), acierto=("bien", "mean"), sube=("dir", lambda s: (s > 0).mean()))
        g = g.loc[g.n >= minimo].sort_values("acierto")
        d["por_contexto"] = g.reset_index().to_dict("records")
        if len(g) and g.acierto.iloc[0] < 0.45:
            peor = g.index[0]
            c.append(("falla_en_condicion", (f"Con «{peor}» acierta {100 * g.acierto.iloc[0]:.0f} % (dice sube "
                                            f"{100 * g.sube.iloc[0]:.0f} %).")))
            if g.sube.iloc[0] > 0.7 and "baja" in str(peor):
                c.append(("no_adapta_en_el_dia", "Sigue diciendo sube aunque el mercado va bajando en el día."))
    for col in ("franja", "activo"):
        if col in v:
            g = v.groupby(col).agg(n=("bien", "size"), acierto=("bien", "mean"), neto=("neto", "mean"))
            g = g.loc[g.n >= minimo // 3].sort_values("acierto").head(2)
            d["peores"] += [f"{col} {k}: {100 * f.acierto:.0f} % en {int(f.n)}" for k, f in g.iterrows() if f.acierto < 0.45]
    if "p" in v and v.p.notna().sum() >= 2 * minimo:
        conf = (v.p - 0.5).abs() if v.p.max() <= 1 else v.p
        alta = conf >= conf.median()
        if _tasa(v.bien[alta]) + 0.02 < _tasa(v.bien[~alta]):
            c.append(("confianza_invertida", (f"Seguro acierta {100 * _tasa(v.bien[alta]):.0f} %; dudando "
                                             f"{100 * _tasa(v.bien[~alta]):.0f} %.")))
    if d["n"] < 200 or sesiones < 40:
        c.append(("muestra_pequena", f"{d['n']} apuestas en {sesiones} sesiones: aún puede ser suerte o mala racha."))
    return d


def texto(d: dict, titulo: str = "Diagnóstico") -> str:
    if not d.get("n"):
        return f"**{titulo}:** sin apuestas calificadas todavía."
    lin = [(f"**{titulo}:** {d['n']} apuestas, acierta {100 * d['acierto']:.1f} % (cuando dice sube "
           f"{100 * d['acierto_sube']:.0f} %, cuando dice baja {100 * d['acierto_baja']:.0f} %), neto {d['neto_pb']:+.1f} pb."),
           "Por qué pierde:" if d["causas"] else "Sin causa clara de pérdida."]
    lin += [f"- {k}: {m}" for k, m in d["causas"]]
    if d["peores"]:
        lin.append("- Donde más falla: " + "; ".join(d["peores"]) + ".")
    return "\n".join(lin)


def reglas_para_claude(d: dict) -> list[str]:
    """Lo que las apuestas diarias de Claude deben cambiar según su propio diagnóstico."""
    r = []
    k = {c for c, _ in d.get("causas", [])}
    if "sesgo_alcista" in k or (d.get("n") and d["dice_sube"] > 0.65):
        r.append(f"Equilibra: dijiste sube el {100 * d['dice_sube']:.0f} % y el mercado subió el {100 * d['subio']:.0f} %. "
                 "La deriva alcista a 2 h es casi cero: no apuestes sube por costumbre.")
    if "no_adapta_en_el_dia" in k or "falla_en_condicion" in k:
        r.append("Si SPY va en baja en el día, no apuestes sube salvo un motivo concreto y anotado.")
    if "costos" in k:
        r.append("No apuestes en activos de costo alto (XLE, CPER, FCX, SCCO) sin motivo fuerte.")
    for p in d.get("peores", []):
        if p.startswith("franja"):
            r.append(f"Revisa la {p.split(':')[0]}: ahí más fallas ({p.split(': ')[1]}). Usa 0 (pasar) si dudas.")
    return r


def contexto_dia(t: pd.DataFrame) -> pd.Series:
    """Condición del mercado de cada fila de una tabla de la liga: SPY sube o baja en el día hasta esa vela."""
    spy = t.loc[t.activo == "SPY"].sort_values("inicio")
    if spy.empty:
        return pd.Series("sin SPY", index=t.index)
    ap = spy.groupby("fecha").cierre.transform(lambda s: s / s.iloc[0] - 1)
    m = dict(zip(spy.inicio, ap, strict=True))
    vals = [m.get(i, np.nan) for i in t.inicio]
    return pd.Series(["SPY baja en el día" if x <= 0 else "SPY sube en el día" if x > 0 else "sin SPY" for x in vals],
                     index=t.index)
