"""LAB-85: indicadores de TradingView con las reglas de la guía de Rivera (protocolo en investigacion/LAB85.md).

H1: el mejor de 12 (6 indicadores × velas de 15 minutos y diarias), elegido con 2016–2021, gana en 2022–2024 tras costos
y sobre «siempre comprado». H2: el stop de la guía mejora la misma señal. H3: arriesgar 0,5 % por operación la mejora.
Descriptivo: las 24 estrategias diarias y las señales de eventos de PROBABLE con ese mismo stop. 2025+ sellado.
Uso: uv run python -m herramientas.lab85 CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab65
from herramientas.lab39 import bootstrap, costo
from herramientas.lab45 import holm
from probable import estrategias_diarias as ed
from probable import indicadores_tv as tv
from probable import reglas_tv as rg

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB85_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab85_resumen.json"
EXAMEN = RAIZ / "calibraciones" / "examen"
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
FIN = pd.Timestamp("2025-01-01", tz="America/New_York")
MODOS = {"guía": rg.GUIA, "solo stop": rg.SOLO_STOP, "sin reglas": rg.SIN_REGLAS}
SEMILLA = 85
COLUMNAS = ["open", "high", "low", "close", "volume"]


# ---------------- datos ----------------

def quince(barras: pd.DataFrame) -> pd.DataFrame:
    """Velas de 15 minutos de la sesión regular (9:30–16:00 NY), indexadas por su hora de apertura."""
    t = pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert("America/New_York")
    minutos = t.dt.hour * 60 + t.dt.minute - 570
    b = barras.assign(t=t).loc[(minutos >= 0) & (minutos < 390) & (minutos % 15 == 0) & (t < FIN)]
    return b.set_index("t").sort_index()[COLUMNAS].astype(float)


def diarias(barras: pd.DataFrame) -> dict[str, pd.DataFrame]:
    t = pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert("America/New_York")
    b = barras.assign(t=t.dt.normalize()).loc[t < FIN]
    return {str(a): g.set_index("t").sort_index()[COLUMNAS].astype(float) for a, g in b.groupby("symbol")}


# ---------------- cálculo ----------------

def por_dia(ret: np.ndarray, indice: pd.DatetimeIndex) -> pd.Series:
    return pd.Series(ret, index=indice.tz_localize(None).normalize()).groupby(level=0).sum()


def cartera(velas: dict[str, pd.DataFrame], avisos) -> tuple[dict[str, pd.Series], pd.DataFrame]:
    """Rendimiento diario medio entre activos en cada modo y las operaciones (con la fecha de entrada)."""
    dias, ops = {m: {} for m in MODOS}, []
    for a, b in velas.items():
        s = avisos(a, b)
        for m, modo in MODOS.items():
            r, x = rg.operar(b, s, costo(a), modo)
            dias[m][a] = por_dia(r, b.index)
            ops.append(x.assign(activo=a, modo=m, fecha=b.index[x.entra.to_numpy(int)].tz_localize(None)))
    return {m: pd.DataFrame(d).sort_index().mean(axis=1) for m, d in dias.items()}, pd.concat(ops, ignore_index=True)


def comprado(velas: dict[str, pd.DataFrame]) -> pd.Series:
    """Referencia: todos los activos comprados siempre, mismo peso, sin costos."""
    return pd.DataFrame({a: por_dia(b.close.pct_change().fillna(0).to_numpy(), b.index)
                         for a, b in velas.items()}).sort_index().mean(axis=1)


def tramo(x, rango: tuple[str, str]):
    f = x.index if isinstance(x, pd.Series) else x.fecha
    return x.loc[(f >= rango[0]) & (f < rango[1])]


def sharpe(x: pd.Series) -> float:
    return float(x.mean() / x.std() * np.sqrt(252)) if len(x) > 20 and x.std() > 0 else float("nan")


def caida(x: pd.Series) -> float:
    """Peor caída desde un máximo, en %, sumando rendimientos (sin reinvertir)."""
    v = x.cumsum()
    return float(100 * (v - v.cummax().clip(lower=0)).min())


def beta(x: pd.Series, m: pd.Series) -> float:
    d = pd.concat([x, m], axis=1).dropna()
    return float(np.cov(d.iloc[:, 0], d.iloc[:, 1])[0, 1] / d.iloc[:, 1].var())


def mejora(carteras: dict[str, dict[str, pd.Series]], con: str, sin: str) -> dict:
    """Diferencia diaria pareada entre dos modos, cada uno dividido por su σ de 2016–2021, media de las señales."""
    dif = []
    for c in carteras.values():
        x, y = c[con], c[sin]
        sx, sy = tramo(x, DISENO).std(), tramo(y, DISENO).std()
        if sx > 0 and sy > 0:
            dif.append(tramo(x, JUICIO) / sx - tramo(y, JUICIO) / sy)
    r = bootstrap(pd.concat(dif, axis=1).mean(axis=1).to_numpy(), semilla=SEMILLA)
    gana = sum(sharpe(tramo(c[con], JUICIO)) > sharpe(tramo(c[sin], JUICIO)) for c in carteras.values())
    return {"sharpe_extra": r["media"] * np.sqrt(252), "p": r["p"], "gana": int(gana), "de": len(carteras)}


# ---------------- señales de eventos de PROBABLE con el mismo stop ----------------

def tramo_con_stop(b: pd.DataFrame, entra: int, sale: int, lado: int, stop: float) -> tuple[float, bool]:
    """Rendimiento bruto de cierre `entra` a cierre `sale`, saliendo antes si se toca el stop."""
    v = b.iloc[entra + 1:sale + 1]
    toque = rg.primer_toque(v.open.to_numpy(), v.high.to_numpy(), v.low.to_numpy(), lado, stop)
    precio = toque[1] if toque else v.close.iloc[-1]
    return lado * (precio / b.close.iloc[entra] - 1), toque is not None


def eventos(dia: dict[str, pd.DataFrame], q: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Una fila por evento: neto sin stop, neto con el stop de 10 sesiones y cuántas patas lo tocaron."""
    from herramientas.lab50 import FECHAS
    from herramientas.lab74 import meses
    from herramientas.lab75 import PARES
    from probable import calendario
    from probable import cerebro_eventos as ce

    filas = []

    def pata(b: pd.DataFrame, x: pd.DataFrame, entra: int, sale: int, lado: int, t) -> tuple[float, float, bool]:
        """`b` velas del recorrido y `x` diarias del stop: solo sesiones ya cerradas al entrar."""
        previo = x.loc[x.index <= t]
        stop = float(rg.nivel_stop(previo, lado).iloc[-1])
        libre = lado * (b.close.iloc[sale] / b.close.iloc[entra] - 1)
        if not np.isfinite(stop) or lado * (b.close.iloc[entra] - stop) <= 0:
            return libre, libre, False  # sin stop válido se deja como está
        con, toco = tramo_con_stop(b, entra, sale, lado, stop)
        return libre, con, toco

    cierres = pd.DataFrame({a: dia[a].close for a in ("SPY", "TLT", "QQQ", "IWM", "EFA", "IEF")}).dropna()
    for nombre, pares in (("Rebalanceo SPY−TLT", [("SPY", "TLT")]), ("Rebalanceo, 4 pares", PARES)):
        por_mes: dict = {}
        for a, z in pares:
            for m in meses(cierres[[a, z]].rename(columns={a: "SPY", z: "TLT"})).itertuples():
                s = -int(np.sign(m.mtd))
                r = []
                for activo, lado in ((a, s), (z, -s)):
                    b = dia[activo]
                    r.append(pata(b, b, b.index.get_loc(m.senal), b.index.get_loc(m.mes), lado, m.senal))
                cst = costo(a) + costo(z)
                por_mes.setdefault(m.mes, []).append((sum(k[0] for k in r) - cst, sum(k[1] for k in r) - cst,
                                                     sum(k[2] for k in r)))
        for f, v in por_mes.items():
            filas.append((nombre, f.tz_localize(None), *np.mean([k[:2] for k in v], axis=0), sum(k[2] for k in v)))

    tlt = dia["TLT"]
    ses = [t.date() for t in tlt.index]
    pos = {d: i for i, d in enumerate(ses)}
    fechas = [date.fromisoformat(d) for d in json.loads(FECHAS.read_text(encoding="utf-8"))["fechas"]]
    for e in ce.subastas(ses, fechas, pd.Series(tlt.close.to_numpy(), index=ses)).itertuples():
        i, f = pos[e.entrada], pos[e.salida]
        sin, con, toco = pata(tlt, tlt, i, f, -1, tlt.index[i])
        filas.append(("TLT antes de subastas", tlt.index[f].tz_localize(None), sin - costo("TLT"), con - costo("TLT"), int(toco)))

    por_fed: dict = {}
    for a in ("SPY", "QQQ", "IWM", "DIA"):
        b = q[a]
        hora = pd.Series(np.arange(len(b)), index=b.index)
        fomc = {pd.Timestamp(d).date() for d in calendario.FOMC}
        ses_a = sorted({t.date() for t in b.index})
        for ayer, hoy in itertools.pairwise(ses_a):
            if hoy not in fomc:
                continue
            ini = pd.Timestamp(f"{ayer} 13:45", tz="America/New_York")  # vela que cierra a las 14:00
            fin = pd.Timestamp(f"{hoy} 13:30", tz="America/New_York")  # vela que cierra a las 13:45
            if ini not in hora.index or fin not in hora.index:
                continue
            antes = pd.Timestamp(ayer, tz="America/New_York") - pd.Timedelta(seconds=1)  # la víspera aún no cerró
            sin, con, toco = pata(b, dia[a], int(hora[ini]), int(hora[fin]), 1, antes)
            por_fed.setdefault(hoy, []).append((sin - costo(a), con - costo(a), toco))
    for f, v in por_fed.items():
        filas.append(("Víspera de la Fed", pd.Timestamp(f), *np.mean([k[:2] for k in v], axis=0), sum(k[2] for k in v)))
    d = pd.DataFrame(filas, columns=["senal", "fecha", "sin", "con", "toques"])
    return d.loc[d.fecha >= DISENO[0]]


# ---------------- informe ----------------

def fila_cartera(nombre: str, c: dict[str, pd.Series], ops: pd.DataFrame) -> str:
    g = tramo(ops.loc[ops.modo == "guía"], JUICIO)
    return (f"| {nombre} | {sharpe(tramo(c['guía'], DISENO)):+.2f} | {sharpe(tramo(c['guía'], JUICIO)):+.2f} | "
            f"{1e4 * tramo(c['guía'], JUICIO).mean():+.2f} | {caida(tramo(c['guía'], JUICIO)):.1f} | "
            f"{sharpe(tramo(c['solo stop'], JUICIO)):+.2f} | {sharpe(tramo(c['sin reglas'], JUICIO)):+.2f} | {len(g):,} | "
            f"{100 * (g.neto > 0).mean():.1f} | {1e4 * g.neto.mean():+.1f} |")


def ficha(c: dict[str, pd.Series], ops: pd.DataFrame) -> dict:
    """Historial de un candidato con las reglas de la guía, para que PROBABLE lo cite junto a cada aviso."""
    g = tramo(ops.loc[ops.modo == "guía"], JUICIO)
    return {"sharpe_2016_21": round(sharpe(tramo(c["guía"], DISENO)), 2), "sharpe_2022_24": round(sharpe(tramo(c["guía"], JUICIO)), 2),
            "pb_dia_2022_24": round(1e4 * tramo(c["guía"], JUICIO).mean(), 2), "operaciones": len(g),
            "acierto_%": round(100 * float((g.neto > 0).mean()), 1), "pb_por_operacion": round(1e4 * float(g.neto.mean()), 1)}


def para_examen(pieza: str, nota: str, x: pd.Series) -> dict:
    """Neto diario de una cartera, sin precios, para el examen de todo el cerebro (2025+ sellado)."""
    x = tramo(x, (DISENO[0], JUICIO[1])).dropna()
    return {"pieza": pieza, "unidad": "pb por día sobre el capital", "nota": nota,
            "diario": {f.strftime("%Y-%m-%d"): round(1e4 * float(v), 4) for f, v in x.items()}}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ruta = Path(carpeta)
    dia = diarias(lab65.barras(ruta))
    q = {}
    for f in sorted(ruta.glob("*_15m_sip_*.parquet")):
        x = pd.read_parquet(f)
        q[str(x.symbol.iloc[0])] = quince(x)
    print(f"{len(q)} activos en 15 minutos, {len(dia)} en diario", flush=True)
    mercados = {"15 min": comprado(q), "diario": comprado(dia)}
    carteras, ops = {}, {}
    for plazo, velas in (("15 min", q), ("diario", dia)):
        for n in tv.INDICADORES:
            k = f"{n} · {plazo}"
            carteras[k], ops[k] = cartera(velas, lambda _a, b, n=n: tv.calcular(n, b))
            print(f"{k}: Sharpe diseño {sharpe(tramo(carteras[k]['guía'], DISENO)):+.2f}", flush=True)

    # H1: se elige con 2016–2021 y se mira 2022–2024 solo para la elegida
    elegida = max(carteras, key=lambda k: sharpe(tramo(carteras[k]["guía"], DISENO)))
    m = mercados[elegida.split(" · ")[1]]
    x = carteras[elegida]["guía"]
    bt = beta(tramo(x, DISENO), tramo(m, DISENO))
    j = tramo(x, JUICIO)
    neto = bootstrap(j.to_numpy(), semilla=SEMILLA)
    alfa = bootstrap((j - bt * tramo(m, JUICIO).reindex(j.index).fillna(0)).to_numpy(), semilla=SEMILLA)
    pasa1 = neto["media"] > 0 and alfa["media"] > 0 and neto["p"] < 0.05 and alfa["p"] < 0.05

    # H2 y H3 sobre las 12
    h2, h3 = mejora(carteras, "solo stop", "sin reglas"), mejora(carteras, "guía", "solo stop")
    firmes = holm({"h2": h2["p"], "h3": h3["p"]})
    pasa2, pasa3 = firmes["h2"] and h2["sharpe_extra"] > 0, firmes["h3"] and h3["sharpe_extra"] > 0

    # Descriptivo: estrategias diarias y eventos de PROBABLE
    senales = {a: ed.senales(b) for a, b in dia.items()}
    propias, ops_propias = {}, {}
    for e in ed.ESTRATEGIAS:
        propias[e], ops_propias[e] = cartera(dia, lambda a, b, e=e: pd.DataFrame(
            {"aviso": tv.giros(senales[a][e]), "linea": np.nan}, index=b.index))
    d2, d3 = mejora(propias, "solo stop", "sin reglas"), mejora(propias, "guía", "solo stop")
    ev = eventos(dia, q)

    cab = [("| señal | Sharpe guía 16–21 | Sharpe guía 22–24 | pb/día guía 22–24 | peor caída % | Sharpe solo stop 22–24 | "
           "Sharpe sin reglas 22–24 | operaciones 22–24 | acierto % | pb por operación |"), "|---|---|---|---|---|---|---|---|---|---|"]

    def veredicto(p: bool) -> str:
        return "PASA" if p else "no pasa"

    L = ["# LAB-85 · indicadores de TradingView con las reglas de la guía (resultados)", "",
         (f"{len(q)} activos en velas de 15 minutos y {len(dia)} en diario, 2016–2024 (2025+ sellado). «Guía» = stop y riesgo "
          "de 0,5 %; «solo stop» y «sin reglas» usan 1 vez la cuenta. Todo neto de costos, sin préstamo de cortos."), "",
         f"## Veredicto: {'PASA' if pasa1 else 'NO PASA'}", "",
         (f"- **H1** ({elegida}, elegida con 2016–21): {1e4 * neto['media']:+.2f} pb/día en 2022–24 (p {neto['p']:.3f}); sobre "
          f"«siempre comprado» {1e4 * alfa['media']:+.2f} (p {alfa['p']:.3f}, β {bt:.2f}). {veredicto(pasa1)}."),
         (f"- **H2** (el stop mejora la señal): Sharpe {h2['sharpe_extra']:+.2f}, p {h2['p']:.3f}; mejora en {h2['gana']} "
          f"de {h2['de']}. {veredicto(pasa2)}."),
         (f"- **H3** (arriesgar 0,5 % la mejora): Sharpe {h3['sharpe_extra']:+.2f}, p {h3['p']:.3f}; mejora en "
          f"{h3['gana']} de {h3['de']}. {veredicto(pasa3)}."),
         (f"- Referencia «siempre comprado» 2022–24: Sharpe {sharpe(tramo(mercados['15 min'], JUICIO)):.2f} en los activos de "
          f"15 min y {sharpe(tramo(mercados['diario'], JUICIO)):.2f} en los diarios."), "",
         "## Los 12 candidatos", "", *cab, *[fila_cartera(k, carteras[k], ops[k]) for k in carteras], "",
         "## Las 24 estrategias diarias de PROBABLE con las mismas reglas (descriptivo)", "",
         (f"El stop cambia el Sharpe en {d2['sharpe_extra']:+.2f} (mejora {d2['gana']} de {d2['de']}) y el tamaño por riesgo en "
          f"{d3['sharpe_extra']:+.2f} (mejora {d3['gana']} de {d3['de']})."), "",
         *cab, *[fila_cartera(k, propias[k], ops_propias[k]) for k in propias], "",
         "## Las señales de eventos de PROBABLE con el stop de 10 sesiones (descriptivo)", "",
         "| señal | tramo | eventos | sin stop pb | con stop pb | peor evento sin stop % | peor con stop % | eventos que lo tocan |",
         "|---|---|---|---|---|---|---|---|"]
    resumen_ev = []
    for s, g in ev.groupby("senal", sort=False):
        for t, r in (("2016–21", DISENO), ("2022–24", JUICIO)):
            y = tramo(g, r)
            L.append(f"| {s} | {t} | {len(y)} | {1e4 * y['sin'].mean():+.1f} | {1e4 * y['con'].mean():+.1f} | "
                     f"{100 * y['sin'].min():.1f} | {100 * y['con'].min():.1f} | {int((y.toques > 0).sum())} |")
            resumen_ev.append({"senal": s, "tramo": t, "eventos": len(y), "sin_pb": round(1e4 * y["sin"].mean(), 1),
                               "con_pb": round(1e4 * y["con"].mean(), 1)})
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"elegida": elegida, "beta": bt, "neto": neto, "alfa": alfa, "pasa_h1": bool(pasa1),
                                   "h2": h2 | {"pasa": bool(pasa2)}, "h3": h3 | {"pasa": bool(pasa3)},
                                   "candidatos": {k: ficha(carteras[k], ops[k]) for k in carteras},
                                   "propias_stop": d2, "propias_tamano": d3, "eventos": resumen_ev},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    EXAMEN.mkdir(parents=True, exist_ok=True)
    for pieza, nota, x in (
            ("indicadores_tv", f"{elegida}, reglas de la guía; elegida con 2016–2021", carteras[elegida]["guía"]),
            ("indicadores_tv_media", "media de los 12 candidatos de LAB-85, reglas de la guía",
             pd.DataFrame({k: c["guía"] for k, c in carteras.items()}).fillna(0).mean(axis=1))):
        (EXAMEN / f"{pieza}.json").write_text(json.dumps(para_examen(pieza, nota, x), ensure_ascii=False, indent=0), encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
