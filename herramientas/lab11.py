"""LAB-11 (investigacion/LAB11.md): lector de mercado propio. Uso:
    uv run python -m herramientas.lab11
Entrena en la GPU si está disponible. Guarda las probabilidades en salidas/ (no se publican)."""

import sys
import time

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab8 import caida_maxima
from probable import french, lab11
from probable import laboratorio as lab

DISENO = lab11.bloques(1995, 2009)
VALIDACION = lab11.bloques(2010, 2024)
SALIDAS = RAIZ / "salidas"


def predicciones(m, h, tramos, nombre):
    ruta = SALIDAS / f"lab11_{nombre}_h{h}.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta)
    t = time.time()
    pr = lab11.walk_forward(m, h, tramos)
    rng = np.random.default_rng(lab11.SEMILLA + h)
    pr["AZAR"] = rng.uniform(0, 1, len(pr))
    SALIDAS.mkdir(exist_ok=True)
    pr.to_parquet(ruta)
    print(f"  {nombre} h={h}: {len(pr)} predicciones en {time.time() - t:.0f} s", flush=True)
    return pr


def evaluar(r, costo, rf, mercado, prs, variantes):
    series, filas = {}, {}
    for h, pr in prs.items():
        for v in variantes:
            k = f"{v}_h{h}"
            c = lab11.rendimiento(lab11.posiciones(pr, v, h), r, costo, h, rf)
            ini, fin = pr["fecha"].min(), pr["fecha"].max()
            c = c.loc[(c.index > ini) & (c.index <= fin + pd.tseries.offsets.BDay(h))]
            series[k] = c
            y = (pr["futuro"] > 0).astype(float)
            ok = pr["futuro"].notna()
            top = pr.loc[ok].assign(conf=(pr[v] - 0.5).abs())
            top = top.loc[top["conf"] >= top.groupby("fecha")["conf"].transform(lambda s: s.quantile(0.8))]
            filas[k] = {"días": len(c), "neto anual %": 25200 * c["neto"].mean(),
                        "bruto anual %": 25200 * c["bruto"].mean(), "costo anual %": 25200 * c["costo"].mean(),
                        "Sharpe": np.sqrt(252) * c["neto"].mean() / c["neto"].std(),
                        "caída máx %": 100 * caida_maxima(c["neto"]),
                        "acierto %": 100 * ((pr.loc[ok, v] > 0.5) == (y[ok] == 1)).mean(),
                        "AUC": roc_auc_score(y[ok], pr.loc[ok, v]),
                        "acierto top 20 %": 100 * ((top[v] > 0.5) == (top["futuro"] > 0)).mean()}
    m = mercado
    x = {}
    for k, c in series.items():
        eq = m.reindex(c.index).fillna(0.0)
        x[k] = c["neto"] * (eq.std() / c["neto"].std()) - eq
    largo = pd.concat([pd.DataFrame({"estrategia": k, "sesion": s.index.map(pd.Timestamp.toordinal), "x": s.to_numpy()})
                       for k, s in x.items() if not k.startswith("AZAR")], ignore_index=True)
    b = lab.bootstrap_max_t(largo, bloque=10.0).set_index("estrategia")
    t = pd.DataFrame(filas).T
    for col, src in (("t (Sharpe > mercado)", "t"), ("p bruto", "p_bruto"), ("p ajustado", "p_ajustado"),
                     ("p SPA", "p_spa")):
        t[col] = b[src].reindex(t.index)
    eq_all = m.loc[(m.index >= min(s.index.min() for s in series.values()))
                   & (m.index <= max(s.index.max() for s in series.values()))]
    t.loc["MERCADO_EEUU"] = {"días": len(eq_all), "neto anual %": 25200 * eq_all.mean(),
                             "Sharpe": np.sqrt(252) * eq_all.mean() / eq_all.std(),
                             "caída máx %": 100 * caida_maxima(eq_all)}
    return t


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    rf, mercado = f["RF"], f["Mkt-RF"]
    m = lab11.muestras(r, clase)
    print(f"{len(m.fecha)} ejemplos de {r.shape[1]} mercados", flush=True)
    variantes = [*lab11.VARIANTES, "AZAR"]
    prs = {h: predicciones(m, h, DISENO, "diseno") for h in lab11.HORIZONTES}
    d = evaluar(r, costo, rf, mercado, prs, variantes)
    pasan = [k for k in d.index if not k.startswith(("AZAR", "MERCADO"))
             and d.at[k, "p ajustado"] < 0.05 and d.at[k, "neto anual %"] > 0]
    texto = ["# LAB-11 · resultados", "", "Generado por `herramientas/lab11.py` con el protocolo de la etiqueta `LAB-11`.",
             "", "## Diseño (bloques de prueba 1995 a 2009)", "", md(d), "",
             f"Pasan el diseño (p ajustado < 0,05 y neto > 0): {', '.join(pasan) or 'ninguna'}.", ""]
    if pasan:
        assert max(b[1] for b in VALIDACION) <= pd.Timestamp("2024-12-31"), "prueba final sellada"
        hs = sorted({int(k.rsplit("_h", 1)[1]) for k in pasan})
        prv = {h: predicciones(m, h, VALIDACION, "validacion") for h in hs}
        v = evaluar(r, costo, rf, mercado, prv, variantes)
        k = len(pasan)
        sel = [*pasan, "MERCADO_EEUU"]
        v = v.loc[[i for i in sel if i in v.index]]
        # El p bruto de validación se recalcula solo con las variantes que pasaron.
        largo_k = v.index.drop("MERCADO_EEUU")
        v["pasa"] = [bool(v.at[n, "p bruto"] < 0.05 / k and v.at[n, "neto anual %"] > 0) if n in largo_k else None
                     for n in v.index]
        texto += [f"## Validación (bloques 2010 a 2024), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna variante pasó el diseño.", ""]
    (RAIZ / "investigacion" / "LAB11_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
