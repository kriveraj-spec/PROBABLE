"""LAB-75: más flujos obligados (protocolo en investigacion/LAB75.md).

T1/T2: corto USO / UNG en el «roll» del S&P GSCI (del cierre del 4.º al del 9.º día de bolsa del mes).
T3: la regla de rebalanceo de LAB-74 en QQQ−TLT, IWM−TLT, EFA−TLT y SPY−IEF, juntos.
Descriptivo: cuenta simulada «PROBABLE real» en dólares (US$ 12.000 con margen y US$ 100 sin margen ni cortos).
Uso: uv run python -m herramientas.lab75 CARPETA_DATOS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab45 import holm
from herramientas.lab71 import rendimientos
from herramientas.lab74 import meses

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB75_resultados.md"
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
REPLICAS, SEMILLA = 20000, 75
PARES = [("QQQ", "TLT"), ("IWM", "TLT"), ("EFA", "TLT"), ("SPY", "IEF")]
PATA = 0.25  # US$ 3.000 por pata sobre US$ 12.000, como la cuenta paper


def entre(x: pd.DataFrame | pd.Series, rango: tuple[str, str], col: str = "fecha"):
    a, z = pd.Timestamp(rango[0]), pd.Timestamp(rango[1])
    f = pd.to_datetime(x[col] if isinstance(x, pd.DataFrame) else x.index)
    return x.loc[(f >= a) & (f < z)]


def probar(g: np.ndarray) -> dict:
    g = np.asarray(g, dtype=float)
    if not len(g):
        return {"n": 0, "media_pb": np.nan, "acierto": np.nan, "p": np.nan}
    b = g[np.random.default_rng(SEMILLA).integers(0, len(g), (REPLICAS, len(g)))].mean(1)
    return {"n": len(g), "media_pb": 1e4 * g.mean(), "acierto": 100 * float((g > 0).mean()), "p": float(np.mean(b <= 0))}


def ventanas_roll(sesiones: list) -> list[tuple]:
    """(entrada, salida): cierre del 4.º y del 9.º día de bolsa de cada mes."""
    por_mes: dict[tuple[int, int], list] = {}
    for d in sesiones:
        por_mes.setdefault((d.year, d.month), []).append(d)
    return [(d[3], d[8]) for d in por_mes.values() if len(d) >= 9]


def roll(c: pd.DataFrame, simbolo: str) -> pd.DataFrame:
    """Ganancia neta del corto en cada ventana del roll."""
    x = c[simbolo].dropna()
    filas = [{"fecha": z, "g": -(x[z] / x[a] - 1) - costo(simbolo)} for a, z in ventanas_roll(list(x.index))]
    return pd.DataFrame(filas)


def pares(c: pd.DataFrame) -> pd.DataFrame:
    """Rebalanceo de fin de mes en cada par; ganancia neta media de los pares por mes."""
    todos = []
    for a, b in PARES:
        x = meses(c[[a, b]].dropna().rename(columns={a: "SPY", b: "TLT"}))
        x["g"] = -np.sign(x.mtd) * x.final - costo(a) - costo(b)
        todos.append(x[["mes", "g"]].assign(par=f"{a}−{b}"))
    d = pd.concat(todos)
    return d.groupby("mes", as_index=False).g.mean().rename(columns={"mes": "fecha"}), d


# ---------------- cuenta simulada (descriptiva) ----------------

def pesos_base(spy: pd.Series) -> pd.Series:
    """1 con media 50 ≥ media 200 (cierres hasta ayer), 0,5 si no."""
    m50, m200 = spy.rolling(50).mean().shift(1), spy.rolling(200).mean().shift(1)
    return pd.Series(np.where(m50.isna() | m200.isna() | (m50 >= m200), 1.0, 0.5), index=spy.index)


def cuenta(c: pd.DataFrame, chica: bool, pata: float = PATA, freno: bool = False) -> pd.Series:
    """Rendimiento diario de la cuenta: base SPY + rebalanceo SPY−TLT. `chica`: sin margen ni cortos."""
    r = c[["SPY", "TLT"]].pct_change().fillna(0)
    w = pesos_base(c.SPY)
    wspy, wtlt = w.copy(), pd.Series(0.0, index=c.index)
    gasto = pd.Series(0.0, index=c.index)
    ses = list(c.index)
    racha = 0
    for m in meses(c[["SPY", "TLT"]]).itertuples():
        i, j = ses.index(m.senal), ses.index(m.mes)
        dias = ses[i + 1:j + 1]
        d = -np.sign(m.mtd)  # +1: largo SPY / corto TLT
        resultado = d * m.final
        if not (freno and racha >= 2) and d != 0:
            if not chica:
                wspy.loc[dias] += d * pata
                wtlt.loc[dias] -= d * pata
                gasto.loc[ses[i + 1]] += pata * (costo("SPY") + costo("TLT"))
            elif d < 0:  # favorece a TLT: pasa parte de SPY a TLT, sin apalancarse
                mover = np.minimum(pata, wspy.loc[dias])
                wspy.loc[dias] -= mover
                wtlt.loc[dias] += mover
                gasto.loc[ses[i + 1]] += pata * (costo("SPY") + costo("TLT"))
        racha = racha + 1 if resultado < 0 else 0
    return wspy * r.SPY + wtlt * r.TLT - gasto


def resumen(ret: pd.Series, capital: float) -> tuple[float, float]:
    v = capital * (1 + ret).cumprod()
    return float(v.iloc[-1]), float((1 - v / v.cummax()).max())


def kelly(g: np.ndarray) -> float:
    """¼ de Kelly por pata (fracción del capital), con tope 1."""
    return float(min(1.0, max(0.0, np.mean(g) / np.var(g) / 4))) if len(g) > 1 and np.var(g) > 0 else 0.0


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65

    simbolos = ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA", "USO", "UNG"]
    c = (1 + rendimientos(lab65.barras(Path(carpeta)), simbolos).fillna(0)).cumprod()
    c.index = pd.to_datetime(c.index)
    series = {"T1 roll USO (corto)": roll(c, "USO"), "T2 roll UNG (corto)": roll(c, "UNG"), "T3 rebalanceo en 4 pares": pares(c)[0]}
    filas, ps = [], {}
    for k, s in series.items():
        d, j = probar(entre(s, DISENO).g), probar(entre(s, JUICIO).g)
        ps[k] = j["p"] if j["media_pb"] > 0 and d["media_pb"] > 0 else 1.0
        filas.append((k, d, j))
    pasa = holm(ps)
    txt = ["# LAB-75 · resultados", "",
           "Generado por `herramientas/lab75.py` con el protocolo de `investigacion/LAB75.md` (fusionado antes de la corrida).", "",
           "| prueba | tramo | ventanas | media neta (pb) | gana % | p |", "|---|---|---:|---:|---:|---:|"]
    for k, d, j in filas:
        txt += [f"| {k} | 2016–21 | {d['n']} | {d['media_pb']:+.1f} | {d['acierto']:.0f} | {d['p']:.3f} |",
                f"| {k} | 2022–24 | {j['n']} | {j['media_pb']:+.1f} | {j['acierto']:.0f} | {j['p']:.3f} |"]
    txt += ["", "Holm sobre 3 (α 0,05; exige además el mismo signo en 2016–21):", ""]
    txt += [f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**" for k in series]
    detalle = pares(c)[1]
    txt += ["", "Por par (descriptivo, 2022–24):", ""]
    for par, g in detalle.groupby("par"):
        s = probar(entre(g, JUICIO, "mes").g)
        txt.append(f"- {par}: {s['n']} meses, {s['media_pb']:+.1f} pb, gana {s['acierto']:.0f} %, p {s['p']:.3f}")

    # Cuenta simulada (descriptiva, retrospectiva)
    cc = c[["SPY", "TLT"]].dropna()
    g_dis = entre(meses(cc).assign(g=lambda x: -np.sign(x.mtd) * x.final - costo("SPY") - costo("TLT")), DISENO, "mes").g
    pk = kelly(g_dis.to_numpy())
    variantes = {"SPY comprado y mantenido": (cc.SPY.pct_change().fillna(0), None),
                 "US$ 12.000 con margen: base + rebalanceo": (cuenta(cc, chica=False), None),
                 "US$ 12.000 con margen + freno por racha": (cuenta(cc, chica=False, freno=True), None),
                 f"US$ 12.000 con margen, ¼ de Kelly (pata {pk:.0%})": (cuenta(cc, chica=False, pata=pk), None),
                 "US$ 100 sin margen ni cortos": (cuenta(cc, chica=True), None)}
    txt += ["", "## Cuenta simulada en dólares (descriptivo, retrospectivo; solo base + rebalanceo, sin Fed ni subastas)", "",
            f"¼ de Kelly estimado con 2016–21: pata de {pk:.0%} del capital.", "",
            "| cuenta | tramo | capital inicial | final | caída máx. |", "|---|---|---:|---:|---:|"]
    for nombre, (ret, _) in variantes.items():
        cap = 100.0 if "100" in nombre else 12_000.0
        for tn, tr in (("2016–21", DISENO), ("2022–24", JUICIO)):
            fin, dd = resumen(entre(ret, tr), cap)
            txt.append(f"| {nombre} | {tn} | {cap:,.0f} | {fin:,.2f} | {dd:.1%} |")
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
