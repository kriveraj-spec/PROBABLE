"""LAB-84 · las señales con fecha juntas en una sola cuenta simulada (descriptivo, retrospectivo). Protocolo en
investigacion/LAB84.md.

Rivera (23-dic): «sigue con el desarrollo… mucho más en todo». Las señales que pasaron se probaron cada una por su
lado. Aquí se suman como en el libro paper «PROBABLE real»: base en SPY (mitad si la media 50 cae bajo la 200), víspera
de la Fed, subastas largas del Tesoro, rebalanceo de fin de mes SPY−TLT y en 4 pares. Se mide cuánto aporta cada una,
cuándo se solapan o se contradicen y qué cambia con otro tamaño. No es una prueba nueva: las señales se eligieron
mirando 2022–24, así que ese tramo no es independiente.

Uso: uv run python -m herramientas.lab84 datos
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import costo
from herramientas.lab71 import rendimientos
from herramientas.lab74 import meses
from herramientas.lab75 import PARES, pesos_base

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB84_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab84_resumen.json"
CAPITAL = 12_000.0
# Fracción del capital por pata, como el libro paper (US$ sobre 12.000).
PAPER = {"rebalanceo": 3_000 / CAPITAL, "pares": 1_500 / CAPITAL, "fed": 6_000 / CAPITAL, "subastas": 1_500 / CAPITAL}
TRAMOS = {"2016–21": ("2016-01-01", "2022-01-01"), "2022–24": ("2022-01-01", "2025-01-01")}
COMPONENTES = ("base", "rebalanceo", "pares", "fed", "subastas")


def rebalanceo(c: pd.DataFrame, a: str, b: str) -> tuple[pd.Series, pd.Series]:
    """Rendimiento diario por unidad de pata del rebalanceo en el par (a acciones, b bonos) y su posición en b
    (+1 largo b, −1 corto b, 0 fuera). Entra al cierre de la señal y sale al cierre del último día del mes."""
    x = c[[a, b]].dropna()
    r = x.pct_change().fillna(0)
    ret, pos = pd.Series(0.0, index=c.index), pd.Series(0.0, index=c.index)
    ses = list(x.index)
    for m in meses(x.rename(columns={a: "SPY", b: "TLT"})).itertuples():
        d = -np.sign(m.mtd)  # +1: largo acciones / corto bonos
        if d == 0:
            continue
        i, j = ses.index(m.senal), ses.index(m.mes)
        dias = ses[i + 1:j + 1]
        ret.loc[dias] += d * (r.loc[dias, a] - r.loc[dias, b])
        ret.loc[ses[i + 1]] -= costo(a) + costo(b)
        pos.loc[dias] -= d
    return ret, pos


def eventos(ev: pd.DataFrame, indice: pd.Index, tipo: str) -> tuple[pd.Series, pd.Series]:
    """Ganancia neta por unidad de pata de cada evento, sumada el día de salida; y la posición en TLT (−1 en subastas)
    durante el evento."""
    e = ev.loc[ev.tipo == tipo]
    ret, pos = pd.Series(0.0, index=indice), pd.Series(0.0, index=indice)
    cst = costo("TLT") if tipo == "subasta" else float(np.mean([costo(s) for s in ("SPY", "QQQ", "IWM", "DIA")]))
    for f in e.itertuples():
        if f.salida in ret.index:
            ret.loc[f.salida] += f.dir * f.r - cst
            if tipo == "subasta":
                pos.loc[(pos.index > f.entrada) & (pos.index <= f.salida)] -= 1
    return ret, pos


def componentes(c: pd.DataFrame, ev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    r = c.pct_change().fillna(0)
    u = pd.DataFrame(index=c.index)
    u["base"] = pesos_base(c.SPY) * r.SPY
    u["rebalanceo"], pos_reb = rebalanceo(c, "SPY", "TLT")
    pares = [rebalanceo(c, a, b) for a, b in PARES]
    u["pares"] = sum(p[0] for p in pares)
    u["fed"], _ = eventos(ev, c.index, "fed")
    u["subastas"], pos_sub = eventos(ev, c.index, "subasta")
    pos = pd.DataFrame({"rebalanceo_tlt": pos_reb, "subastas_tlt": pos_sub,
                        "pares_tlt": sum(p[1] for (a, b), p in zip(PARES, pares, strict=True) if b == "TLT")})
    return u, pos


def cuenta(u: pd.DataFrame, pesos: dict[str, float], incluir: tuple[str, ...]) -> pd.Series:
    return sum(u[k] * (1.0 if k == "base" else pesos[k]) for k in incluir)


def medir(ret: pd.Series, spy: pd.Series, tramo: tuple[str, str]) -> dict:
    a, z = pd.Timestamp(tramo[0]).date(), pd.Timestamp(tramo[1]).date()
    x = ret.loc[(ret.index >= a) & (ret.index < z)]
    s = spy.loc[x.index]
    v = CAPITAL * (1 + x).cumprod()
    anios = len(x) / 252
    mes = pd.Series([(d.year, d.month) for d in x.index], index=x.index)
    gm, sm = (1 + x).groupby(mes).prod() - 1, (1 + s).groupby(mes).prod() - 1
    return {"final": float(v.iloc[-1]), "anual_%": 100 * float((v.iloc[-1] / CAPITAL) ** (1 / anios) - 1),
            "caida_%": 100 * float((1 - v / v.cummax()).max()),
            "sharpe": float(x.mean() / x.std() * np.sqrt(252)) if x.std() > 0 else 0.0,
            "meses_gana_spy_%": 100 * float((gm > sm).mean())}


def solapes(u: pd.DataFrame, pos: pd.DataFrame, pesos: dict[str, float], tramo: tuple[str, str]) -> dict:
    a, z = pd.Timestamp(tramo[0]).date(), pd.Timestamp(tramo[1]).date()
    p = pos.loc[(pos.index >= a) & (pos.index < z)]
    choque = (p.subastas_tlt < 0) & (p.rebalanceo_tlt > 0)
    juntos = (p.subastas_tlt < 0) & (p.rebalanceo_tlt < 0)
    neto = p.rebalanceo_tlt * pesos["rebalanceo"] + p.pares_tlt * pesos["pares"] + p.subastas_tlt * pesos["subastas"]
    return {"dias": len(p), "dias_rebalanceo": int((p.rebalanceo_tlt != 0).sum()),
            "dias_subastas": int((p.subastas_tlt != 0).sum()), "subastas_contra_rebalanceo": int(choque.sum()),
            "subastas_con_rebalanceo": int(juntos.sum()), "max_tlt_neto_%": 100 * float(neto.abs().max())}


def igual_riesgo(u: pd.DataFrame) -> dict[str, float]:
    """Pata de cada señal para que su desvío diario en 2016–21 iguale al del rebalanceo SPY−TLT con su pata paper."""
    d = u.loc[u.index < pd.Timestamp("2022-01-01").date()]
    ref = d.rebalanceo.std() * PAPER["rebalanceo"]
    return {k: float(min(1.0, ref / d[k].std())) if d[k].std() > 0 else 0.0 for k in COMPONENTES if k != "base"}


def tabla(u: pd.DataFrame, spy: pd.Series, pesos: dict[str, float]) -> list[tuple[str, str, dict]]:
    filas = []
    for nombre, incl in [("solo base", ("base",)), ("base + rebalanceo", ("base", "rebalanceo")),
                         ("+ pares", ("base", "rebalanceo", "pares")), ("+ Fed", ("base", "rebalanceo", "pares", "fed")),
                         ("todo (+ subastas)", COMPONENTES)]:
        for t, rango in TRAMOS.items():
            filas.append((nombre, t, medir(cuenta(u, pesos, incl), spy, rango)))
    return filas


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab62, lab65

    d = Path(carpeta)
    c = (1 + rendimientos(lab65.barras(d), ["SPY", "TLT", "IEF", "QQQ", "IWM", "EFA"]).fillna(0)).cumprod()
    ev = lab62.cargar(d)
    u, pos = componentes(c, ev)
    spy = c.SPY.pct_change().fillna(0)
    riesgo = igual_riesgo(u)
    salida = {"pesos_paper": PAPER, "pesos_igual_riesgo": riesgo, "spy": {t: medir(spy, spy, r) for t, r in TRAMOS.items()}}
    L = ["# LAB-84 · las señales con fecha juntas en una cuenta simulada (descriptivo)", "",
         ("Retrospectivo: las señales se eligieron mirando 2022–24, así que ese tramo no es independiente. Cuenta de "
          f"US$ {CAPITAL:,.0f}; cada evento se anota completo el día en que sale; costos de `lab39.costo`."), "",
         "| cuenta | tramo | final US$ | anual % | caída máx. % | Sharpe | meses que gana a SPY % |", "|---|---|---:|---:|---:|---:|---:|"]
    for t in TRAMOS:
        m = salida["spy"][t]
        L.append(f"| SPY comprado | {t} | {m['final']:,.0f} | {m['anual_%']:.1f} | {m['caida_%']:.1f} | {m['sharpe']:.2f} | — |")
    for etiqueta, pesos in (("tamaños del libro paper", PAPER), ("igual riesgo por señal", riesgo)):
        filas = tabla(u, spy, pesos)
        salida[etiqueta] = {f"{n} {t}": m for n, t, m in filas}
        L += ["", f"**{etiqueta.capitalize()}** ({', '.join(f'{k} {100 * v:.0f} %' for k, v in pesos.items())} por pata)", "",
              "| cuenta | tramo | final US$ | anual % | caída máx. % | Sharpe | meses que gana a SPY % |",
              "|---|---|---:|---:|---:|---:|---:|"]
        L += [f"| {n} | {t} | {m['final']:,.0f} | {m['anual_%']:.1f} | {m['caida_%']:.1f} | {m['sharpe']:.2f} | "
              f"{m['meses_gana_spy_%']:.0f} |" for n, t, m in filas]
    ap = {k: {t: 1e4 * float(u[k].loc[(u.index >= pd.Timestamp(r[0]).date()) & (u.index < pd.Timestamp(r[1]).date())].sum())
              / (pd.Timestamp(r[1]).year - pd.Timestamp(r[0]).year) for t, r in TRAMOS.items()} for k in COMPONENTES}
    sol = {t: solapes(u, pos, PAPER, r) for t, r in TRAMOS.items()}
    cor = u.loc[u.index >= pd.Timestamp("2016-01-01").date(), list(COMPONENTES)]
    cor = cor.loc[(cor[list(COMPONENTES[1:])] != 0).any(axis=1)].corr()
    salida |= {"aporte_pb_por_anio_por_unidad": ap, "solapes": sol, "correlacion": cor.round(3).to_dict()}
    L += ["", "**Aporte por unidad de pata (pb por año, suma de días)**", "", "| señal | 2016–21 | 2022–24 |", "|---|---:|---:|"]
    L += [f"| {k} | {v['2016–21']:+.0f} | {v['2022–24']:+.0f} |" for k, v in ap.items()]
    L += ["", "**Solapes en TLT (libro paper)**", ""]
    for t, s in sol.items():
        L.append(f"- {t}: {s['dias_rebalanceo']} días con rebalanceo y {s['dias_subastas']} con subasta; la subasta vende TLT "
                 f"mientras el rebalanceo lo compra {s['subastas_contra_rebalanceo']} días y van en el mismo sentido "
                 f"{s['subastas_con_rebalanceo']}; TLT neto máximo {s['max_tlt_neto_%']:.0f} % del capital.")
    L += ["", "**Correlación diaria entre señales (días con alguna señal activa)**", "",
          "| | " + " | ".join(COMPONENTES) + " |", "|---|" + "---:|" * len(COMPONENTES)]
    L += [f"| {a} | " + " | ".join(f"{cor.loc[a, b]:+.2f}" for b in COMPONENTES) + " |" for a in COMPONENTES]
    RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    RESUMEN.write_text(json.dumps(salida, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
