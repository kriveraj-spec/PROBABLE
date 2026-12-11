"""LAB-41: dirección a 2 horas solo cuando el modelo está muy seguro (protocolo en investigacion/LAB41.md).
Uso: uv run python -m herramientas.lab41 CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score

from herramientas.lab4 import RAIZ
from herramientas.lab25 import realizada
from herramientas.lab39 import bootstrap, costo
from probable import intradia

FIN_ENT, FIN_VAL, FIN = "2020-01-01", "2022-01-01", "2025-01-01"
FRANJAS = (1, 5, 9, 13, 17)
SEMILLA, FRACCION = 41, 0.10
PROPIOS = ["r1", "r4", "desde_ap", "gap", "pos", "dvwap", "zdia", "r_ayer", "r5d"]
MERCADO = ["spy_ap", "tlt_ap", "gld_ap", "rel_spy", "dispersion"]
CONTEXTO = ["vix", "franja", "dow", "activo_id"]
RASGOS = PROPIOS + MERCADO + CONTEXTO


def rasgos_activo(barras: pd.DataFrame) -> pd.DataFrame:
    """Una fila por (fecha, franja de decisión) con rasgos de barras ya cerradas y el objetivo r a 8 barras."""
    d = barras.copy()
    t = pd.to_datetime(d["timestamp"], utc=True).dt.tz_convert(intradia.ZONA)
    m = t.dt.hour * 60 + t.dt.minute - (9 * 60 + 30)
    d = d.assign(fecha=t.dt.normalize().dt.tz_localize(None), franja=m // 15)
    d = d.loc[(m >= 0) & (m < 390) & (m % 15 == 0)].sort_values("timestamp").reset_index(drop=True)
    d = d.loc[d.fecha < FIN]
    g = d.groupby("fecha")
    d["o0"] = g["open"].transform("first")
    d["hi"] = g["high"].cummax()
    d["lo"] = g["low"].cummin()
    pv = (d.vwap * d.volume).groupby(d.fecha).cumsum()
    d["vwap_ses"] = pv / d.volume.groupby(d.fecha).cumsum().replace(0, np.nan)
    cierre = g["close"].last()
    previo = cierre.shift(1)
    d["previo"] = d.fecha.map(previo)
    d["r_ayer"] = d.fecha.map((cierre / cierre.shift(1) - 1).shift(1))
    d["r5d"] = d.fecha.map((cierre / cierre.shift(5) - 1).shift(1))
    s = intradia.sesion(barras).sort_values("inicio")
    sigma = (realizada(s)[1] / 100).shift(1)
    d["sigma"] = d.fecha.map(sigma)
    d["c1"] = g["close"].shift(1)
    d["c4"] = g["close"].shift(4)
    d["futuro"] = g["close"].shift(-intradia.BARRAS)
    d["franja_fin"] = g["franja"].shift(-intradia.BARRAS)
    x = d.loc[d.franja.isin(FRANJAS) & (d.franja_fin - d.franja == intradia.BARRAS)].copy()
    x["r1"] = x.close / x.c1 - 1
    x["r4"] = x.close / x.c4.fillna(x.o0) - 1
    x["desde_ap"] = x.close / x.o0 - 1
    x["gap"] = x.o0 / x.previo - 1
    x["pos"] = (x.close - x.lo) / (x.hi - x.lo).replace(0, np.nan)
    x["dvwap"] = x.close / x.vwap_ses - 1
    x["zdia"] = (x.close / x.previo - 1) / (x.sigma / np.sqrt(252))
    x["r"] = x.futuro / x.close - 1
    x["activo"] = barras.symbol.iloc[0]
    return x[["fecha", "franja", "activo", "r"] + PROPIOS].dropna(subset=["r", "r1", "desde_ap"])


def con_mercado(x: pd.DataFrame, vix: pd.Series) -> pd.DataFrame:
    """Añade rasgos de todos los activos en el mismo instante (solo barras cerradas a la misma hora) y el VIX previo."""
    ap = x.pivot_table(index=["fecha", "franja"], columns="activo", values="desde_ap")
    m = pd.DataFrame({"spy_ap": ap.get("SPY"), "tlt_ap": ap.get("TLT"), "gld_ap": ap.get("GLD"),
                      "dispersion": ap.std(axis=1)}).reset_index()
    x = x.merge(m, on=["fecha", "franja"], how="left")
    x["rel_spy"] = x.desde_ap - x.spy_ap
    v = vix.sort_index()
    # VIX del día anterior: valor publicado con fecha estrictamente menor
    previo = v.copy()
    previo.index = previo.index + pd.Timedelta(days=1)
    x["vix"] = previo.reindex(pd.DatetimeIndex(x.fecha), method="ffill").to_numpy()
    x["dow"] = x.fecha.dt.day_of_week
    x["activo_id"] = x.activo.astype("category").cat.codes
    return x


def modelo() -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200,
                                          l2_regularization=1.0, random_state=SEMILLA,
                                          categorical_features=[RASGOS.index("activo_id")])


def operar(x: pd.DataFrame, p: np.ndarray, umbral: float) -> pd.DataFrame:
    sel = np.abs(p - 0.5) >= umbral
    e = x.loc[sel].copy()
    e["dir"] = np.sign(p[sel] - 0.5)
    e["bruto"] = e.dir * e.r
    e["neto"] = e.bruto - e.activo.map(costo)
    return e


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = pd.concat([rasgos_activo(pd.read_parquet(f)) for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet"))])
    vix = pd.read_csv(RAIZ / "datos" / "fred" / "VIXCLS.csv", parse_dates=["observation_date"], index_col=0)["VIXCLS"]
    x = con_mercado(x, pd.to_numeric(vix, errors="coerce").dropna())
    x = x.dropna(subset=["r"]).loc[x.r != 0]
    y = (x.r > 0).astype(int)
    ent, val, pru = x.fecha < FIN_ENT, (x.fecha >= FIN_ENT) & (x.fecha < FIN_VAL), x.fecha >= FIN_VAL
    clf = modelo().fit(x.loc[ent, RASGOS], y[ent])
    pv = clf.predict_proba(x.loc[val, RASGOS])[:, 1]
    umbral = float(np.quantile(np.abs(pv - 0.5), 1 - FRACCION))
    pp = clf.predict_proba(x.loc[pru, RASGOS])[:, 1]
    xv, xp = x.loc[val], x.loc[pru]
    ev, ep = operar(xv, pv, umbral), operar(xp, pp, umbral)

    d_neto = ep.groupby("fecha").neto.mean()
    d_dif = (ep.bruto - ep.r).groupby(ep.fecha).mean()
    h1, h1b = bootstrap(d_neto.to_numpy(), semilla=SEMILLA), bootstrap(d_dif.to_numpy(), semilla=SEMILLA)
    pasa = h1["p"] < 0.05 and h1b["p"] < 0.05
    rng = np.random.default_rng(SEMILLA)
    azar = np.where(rng.random(len(ep)) < (ep.dir > 0).mean(), 1.0, -1.0) * ep.r.to_numpy()
    imp = permutation_importance(clf, xv[RASGOS], y[val], scoring="roc_auc", n_repeats=3, random_state=SEMILLA)
    orden = np.argsort(-imp.importances_mean)[:8]

    def pb(v: float) -> str:
        return f"{1e4 * v:+.2f}"

    def fila(nombre: str, e: pd.DataFrame) -> str:
        return (f"| {nombre} | {len(e)} | {100 * (e.bruto > 0).mean():.1f} % | {100 * (e.r > 0).mean():.1f} % | "
                f"{100 * (e.dir > 0).mean():.0f} % | {pb(e.bruto.mean())} | {pb(e.neto.mean())} |")

    cab = ["| Grupo | Operaciones | Acierto | Subió | Compras | Bruto (pb) | Neto (pb) |", "|---|---|---|---|---|---|---|"]
    texto = ["# LAB-41 · resultados", "", "Generado por `herramientas/lab41.py` con el protocolo de la etiqueta `LAB-41`.", "",
             (f"Decisiones: entrenamiento {int(ent.sum())}, validación {int(val.sum())}, prueba {int(pru.sum())}. "
              f"Umbral de confianza |p − 0,5| ≥ {umbral:.4f} (10 % más seguro en validación)."), "",
             f"- AUC en todas las decisiones: validación {roc_auc_score(y[val], pv):.4f}, prueba {roc_auc_score(y[pru], pp):.4f}.",
             (f"- **H1 (neto > 0):** {pb(h1['media'])} pb por fecha, IC 90 % {pb(h1['ic90'][0])} a {pb(h1['ic90'][1])}, "
              f"p {h1['p']:.4f}, {h1['n']} fechas."),
             (f"- **H1b (mejor que comprar siempre en las mismas ventanas):** {pb(h1b['media'])} pb por fecha, "
              f"p {h1b['p']:.4f}."),
             f"- **Veredicto: {'PASA' if pasa else 'no pasa'}.**",
             f"- Control al azar con la misma proporción de compras: {pb(azar.mean())} pb bruto por operación.", "",
             "## Operaciones elegidas", ""] + cab + [fila("Validación 2020–21", ev), fila("Prueba 2022–24", ep)]
    texto += [fila(str(a), ep.loc[ep.fecha.dt.year == a]) for a in sorted(ep.fecha.dt.year.unique())]
    texto += ["", "## Prueba por franja de decisión", ""] + cab
    texto += [fila(f"franja {f}", e) for f, e in ep.groupby("franja")]
    texto += ["", "## Prueba por activo", ""] + cab + [fila(a, e) for a, e in ep.groupby("activo")]
    texto += ["", "## Rasgos más útiles en validación (caída de AUC al permutar)", "",
              "| Rasgo | Caída de AUC |", "|---|---|"]
    texto += [f"| {RASGOS[i]} | {imp.importances_mean[i]:+.4f} |" for i in orden]
    texto += [""]
    (RAIZ / "investigacion" / "LAB41_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
