"""LAB-PL1: ¿ganan los planes de un gráfico (sesgo, entrada, stop y objetivos en los niveles), y son ciertas sus
probabilidades? (protocolo en investigacion/LAB_PL1.md). 79 activos, velas diarias SIP 2016–2024. Reglas fijas; se juzga una
vez en 2022–2024. Uso: uv run python -m herramientas.labpl1 CARPETA"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import laboj1
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.red import reintentar
from probable import dias, intradia
from probable import plan as pn

RESULTADOS = RAIZ / "investigacion" / "LAB_PL1_resultados.md"
CORTE = "2022-01-01"
SEMILLA = 81228
COSTO = 2 * intradia.DESLIZAMIENTO + 2e-4  # ida y vuelta: 1 pb de medio spread y el deslizamiento por lado


def diarias(carpeta: Path) -> dict[str, pd.DataFrame]:
    """Velas diarias SIP ajustadas, 2016–2024. Nunca pide 2025 en adelante."""
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: laboj1._pedir({
            "symbols": ",".join(dias.UNIVERSO), "timeframe": "1Day", "start": "2016-01-01T00:00:00Z", "end": "2024-12-31T23:59:00Z",
            "feed": "sip", "adjustment": "all", "limit": 10000, **({"page_token": pagina} if pagina else {})}))
        partes += [pd.DataFrame(b).assign(activo=a) for a, b in (d.get("bars") or {}).items() if b]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    b = pd.concat(partes, ignore_index=True).rename(columns={"o": "open", "h": "high", "l": "low", "c": "close"})
    b["fecha"] = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    return {a: x.drop_duplicates("fecha").set_index("fecha").sort_index()[["open", "high", "low", "close"]] for a, x in b.groupby("activo")}


def fijo(v: dict, lado: int) -> dict:
    """El mismo plan sin mirar niveles: stop a 1,5 ATR y objetivos a 1,5 y 2,5 riesgos."""
    return pn.planear({**v, "soportes": [], "resistencias": [], "maximo": v["cierre"], "minimo": v["cierre"]}, lado)


def recorrer(par: tuple[str, pd.DataFrame]) -> pd.DataFrame:
    a, d = par
    p = pn.preparar(d)
    x = np.stack([p[k] for k in "ohlc"], axis=1)
    filas = []
    for t in range(pn.MINIMO - 1, len(d) - pn.PLAZO):
        v = pn.leer(p, t)
        pl = pn.planear(v) if v else None
        if not pl:
            continue
        sigue = x[t + 1:t + 1 + pn.PLAZO]
        r = pn.seguir(pl, sigue)
        if r is None:
            continue
        contra = v["soportes"] if pl["lado"] > 0 else v["resistencias"]
        f = {"activo": a, "fecha": d.index[t], "lado": pl["lado"], "br": pl["beneficio_riesgo"], "riesgo": pl["riesgo_pct"], "fin": r["fin"],
             "pct": r["pct"] - COSTO, "r": r["r"], "figura": v["figura"], "acuerdo": abs(sum(v["votos"].values())),
             "toques": contra[0][1] if contra else 0}
        for n, otro in (("sin_niveles", fijo(v, pl["lado"])), ("siempre_compra", pn.planear(v, 1))):
            z = pn.seguir(otro, sigue) if otro else None
            f[n] = z["pct"] - COSTO if z else np.nan
        ch = pn.chances(p, t, pl, semilla=t, caminos=500)
        f |= {f"p_{k}": q for k, q in ch.items()} if ch else dict.fromkeys(("p_objetivo", "p_stop", "p_ninguno"), np.nan)
        filas.append(f)
    return pd.DataFrame(filas)


FINES = ("objetivo", "stop", "tiempo")


def error(p: np.ndarray, fin: pd.Series) -> np.ndarray:
    return ((p - np.column_stack([fin == f for f in FINES])) ** 2).sum(axis=1)


def por_dia(t: pd.DataFrame, x) -> np.ndarray:
    return pd.Series(np.asarray(x, float), index=t.fecha.to_numpy()).dropna().groupby(level=0).mean().to_numpy()


def juzgar(t: pd.DataFrame) -> dict:
    a, v = t.loc[t.fecha < pd.Timestamp(CORTE) - pd.Timedelta(days=21)], t.loc[t.fecha >= CORTE]
    # Base de las probabilidades: lo que pasó en 2016–2021 con planes de parecido beneficio/riesgo.
    cajas = [0, 1.0001, 1.25, 1.5, 1.75, 9]
    ca, cv = (np.digitize(x.br, cajas) for x in (a, v))
    base = np.array([[(a.fin[ca == k] == f).mean() if (ca == k).any() else (a.fin == f).mean() for f in FINES] for k in range(len(cajas) + 1)])
    m = v[["p_objetivo", "p_stop", "p_ninguno"]].to_numpy()
    e, b = error(m, v.fin), error(base[cv], v.fin)
    pruebas = {"H1": por_dia(v, b - e), "H2": por_dia(v, 1e4 * v.pct), "H3": por_dia(v, 1e4 * (v.pct - v.sin_niveles)),
               "H4": por_dia(v, 1e4 * (v.pct - v.siempre_compra))}
    h = {k: bootstrap(x, bloque=20, semilla=SEMILLA) for k, x in pruebas.items()}
    return {"h": h, "pasa": laboj1.holm({k: x["p"] for k, x in h.items()}), "e": float(np.nanmean(e)), "b": float(np.nanmean(b)), "a": a, "v": v}


def _fila(n: str, x: pd.DataFrame) -> str:
    return (f"| {n} | {len(x):,} | {100 * (x.fin == 'objetivo').mean():.0f} % | {100 * (x.fin == 'stop').mean():.0f} % | {100 * (x.pct > 0).mean():.1f} % | "
            f"{1e4 * x.pct.mean():+.1f} | {1e4 * (x.pct - x.sin_niveles).mean():+.1f} | {1e4 * (x.pct - x.siempre_compra).mean():+.1f} |")


def escribir(r: dict) -> list[str]:
    a, v, h = r["a"], r["v"], r["h"]
    L = ["# LAB-PL1 · ¿sirven los planes de un gráfico? (resultados)", "",
         f"{v.activo.nunique()} activos, velas diarias. Un plan por activo y sesión, {len(v):,} en 2022–2024 ({v.fecha.nunique()} sesiones). Costo de ida y vuelta: {1e4 * COSTO:.0f} pb.", "",
         "| prueba | media | IC 90 % | p | Holm |", "|---|---|---|---|---|"]
    for k, n, u in (("H1", f"probabilidades: error {r['e']:.4f} contra {r['b']:.4f} de la base", ""), ("H2", "ganancia neta por plan", " pb"),
                    ("H3", "frente al mismo plan sin mirar niveles", " pb"), ("H4", "frente a comprar siempre", " pb")):
        x = h[k]
        L.append(f"| {k} {n} | {x['media']:+.4g}{u} | {x['ic90'][0]:+.4g} a {x['ic90'][1]:+.4g} | {x['p']:.4f} | {'pasa' if r['pasa'][k] else 'no pasa'} |")
    cab = ["", "| planes | cuántos | llegó al objetivo 1 | cayó al stop | terminó ganando | pb por plan | contra sin niveles | contra comprar siempre |", "|---|---|---|---|---|---|---|---|"]
    L += cab + [_fila("2016–2021 (contexto)", a), _fila("2022–2024", v)] + [_fila(str(y), v.loc[v.fecha.dt.year == y]) for y in (2022, 2023, 2024)]
    L += ["", "## Por tipo de plan (2022–2024, para describir, sin prueba)", *cab[1:]]
    cortes = [("compras", v.lado > 0), ("ventas", v.lado < 0), ("beneficio/riesgo 1 a 1,25", v.br <= 1.25), ("beneficio/riesgo más de 1,5", v.br > 1.5),
              ("nivel tocado 3 o más veces", v.toques >= 3), ("todo de acuerdo (4 o 5 votos)", v.acuerdo >= 4), ("sin figura", v.figura == "")]
    cortes += [(f, v.figura == f) for f in sorted(set(v.figura) - {""})]
    L += [_fila(n, v.loc[m]) for n, m in cortes if m.any()]
    L += ["", "## Lo que dijo y lo que pasó (2022–2024)", "", "| dijo que llegaba al objetivo | veces | llegó | le habría bastado para empatar |", "|---|---|---|---|"]
    q = np.digitize(v.p_objetivo, [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5])
    L += [f"| {100 * v.p_objetivo[q == k].mean():.0f} % | {(q == k).sum():,} | {100 * (v.fin[q == k] == 'objetivo').mean():.0f} % | {100 * (1 / (1 + v.br[q == k])).mean():.0f} % |" for k in range(8) if (q == k).sum() >= 100]
    L += ["", "Fuente: velas diarias SIP de Alpaca; solo se publican resultados agregados. Es simulación."]
    return L


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    b = diarias(carpeta)
    print(f"{len(b)} activos, {sum(map(len, b.values())):,} sesiones", flush=True)
    with ProcessPoolExecutor(4) as ej:
        t = pd.concat(ej.map(recorrer, b.items()), ignore_index=True)
    L = escribir(juzgar(t))
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
