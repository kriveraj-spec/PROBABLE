"""LAB-TM2: qué hacer con el dinero que la cuenta de todos los mercados deja quieto (protocolo en investigacion/LAB_TM2.md).
2025+ sellado. Uso: uv run python -m herramientas.labtm2 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import mercados as hm
from herramientas.lab76 import permutacion
from herramientas.labtm1 import JUICIO, bajar
from probable import mercados as mk

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_TM2_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labtm2_resumen.json"
MEDIA = pd.Timedelta(minutes=30)


def ejecucion(s: str, v: pd.DataFrame) -> tuple[pd.Series, np.ndarray, np.ndarray]:
    """(precio en cada momento en que se podía operar, precio y momento de quien decide con la vela t). Como en LAB-TM1:
    cripto compra a la apertura siguiente; la bolsa, al cierre de la vela siguiente."""
    cripto = mk.es_cripto(s)
    p, t = v["open" if cripto else "close"].to_numpy(float), v.timestamp if cripto else v.timestamp + MEDIA
    return pd.Series(p, index=pd.DatetimeIndex(t)), np.append(p[1:], np.nan), np.append(t.to_numpy()[1:], np.datetime64("NaT"))


def entradas(vs: dict, uni: dict, lados: dict) -> pd.DataFrame:
    """Todas las operaciones que pide la regla, sin mirar si alcanza el dinero."""
    filas = []
    for s, v in vs.items():
        c, h = v.close.to_numpy(float), v.high.to_numpy(float)
        _, ejecuta, momento = ejecucion(s, v)
        ini = int(np.searchsorted(v.timestamp.dt.date.to_numpy(), JUICIO))
        for n in mk.PLAZOS.values():
            x = mk.leer(h, c, n)
            for lectura in mk.LECTURAS:
                e = x["entra"][lectura].copy()
                e[:ini] = False
                for t0, t1, _ in mk.simular(e, x["sale"][lectura], x["normal"], c, ejecuta, n, lados[s]):
                    filas.append((momento[t0], momento[t1], s, mk.monto(lectura, uni[s], uni, 1.0)))
    return pd.DataFrame(filas, columns=["entra", "sale", "s", "usd"]).sort_values(["entra", "s"], kind="stable").reset_index(drop=True)


def caben(ops: pd.DataFrame, puesto: float, tope: float = mk.TOPE) -> np.ndarray:
    """Cuáles caben sin pasar del tope, en orden de llegada."""
    import heapq
    salen, ok = [], np.zeros(len(ops), bool)
    for i, (a, b, u) in enumerate(zip(ops.entra, ops.sale, ops.usd, strict=True)):
        while salen and salen[0][0] <= a:
            puesto -= heapq.heappop(salen)[1]
        if puesto + u <= tope:
            ok[i], puesto = True, puesto + u
            heapq.heappush(salen, (b, u))
    return ok


def cartera(ops: pd.DataFrame, precios: pd.DataFrame, lados: dict) -> tuple[pd.Series, pd.Series]:
    """(ganancia acumulada, valor de lo comprado) en cada momento, con US$1 de capital que no se reinvierte."""
    n, gana, vale = len(precios), np.zeros(len(precios)), np.zeros(len(precios))
    for s, g in ops.groupby("s"):
        p = precios[s].to_numpy()
        a, b = (precios.index.get_indexer(g[k]) for k in ("entra", "sale"))
        u, q = g.usd.to_numpy(), g.usd.to_numpy() / p[a]
        tiene = np.cumsum(np.bincount(a, q, n + 1) - np.bincount(b, q, n + 1))[:n]
        costo = np.bincount(a, u * lados[s], n) + np.bincount(b, q * p[b] * lados[s], n)
        cambio = np.diff(p, prepend=p[0])
        gana += np.nancumsum(np.append(0.0, tiene[:-1]) * cambio - costo)
        vale += np.nan_to_num(tiene * p)
    return pd.Series(gana, index=precios.index), pd.Series(vale, index=precios.index)


def pesos_diarios(vs: dict, relleno: str) -> dict[date, dict[str, float]]:
    """Adónde va el dinero libre cada día, con velas cerradas hasta el día anterior."""
    dias = sorted({d for d in vs["SPY"].timestamp.dt.date if d >= JUICIO})
    if relleno == "SPY":
        return {d: {"SPY": 1.0} for d in dias}
    n, fz = mk.PLAZOS["larga"], {}
    for s, v in vs.items():
        if mk.es_cripto(s):
            continue
        c, x = v.close.to_numpy(float), mk.leer(v.high.to_numpy(float), v.close.to_numpy(float), n)
        f = np.log(c / pd.Series(c).rolling(4 * n).mean().to_numpy()) / x["normal"]
        f = pd.Series(np.where(x["entra"]["tendencia"], f, np.nan), index=v.timestamp.dt.date).groupby(level=0).tail(1)
        fz[s] = f.reindex(dias, method=None).shift(1)
    t = pd.DataFrame(fz)
    return {d: mk.destinos({s: None if np.isnan(z) else z for s, z in f.items()}, relleno) for d, f in zip(t.index, t.to_dict("records"), strict=True)}


def rellenar(precios: pd.DataFrame, puesto: pd.Series, pesos: dict, momentos: pd.DatetimeIndex, lados: dict) -> pd.Series:
    """Ganancia acumulada del relleno: en cada momento con bolsa abierta lleva lo libre a sus destinos si la diferencia
    pasa de `MUEVE` del capital."""
    cols = sorted({s for w in pesos.values() for s in w})
    p, w0 = precios.loc[momentos, cols].to_numpy(), pd.DataFrame.from_dict(pesos, orient="index").reindex(columns=cols).fillna(0.0)
    fila = {d: i for i, d in enumerate(w0.index)}
    w, libre = w0.to_numpy(), np.maximum(mk.TOPE - puesto.loc[momentos].to_numpy(), 0.0)
    lado, q, gana, out = np.array([lados[s] for s in cols]), np.zeros(len(cols)), 0.0, np.zeros(len(momentos))
    for i, d in enumerate(momentos.tz_convert(hm.NY).date):
        if i:
            gana += float(q @ (p[i] - p[i - 1]))
        meta = w[fila[d]] * libre[i]
        falta = meta - q * p[i]
        mueve = (np.abs(falta) > mk.MUEVE) | ((meta == 0) & (q > 0))
        gana -= float(np.abs(falta[mueve]) @ lado[mueve])
        q[mueve] = meta[mueve] / p[i][mueve]
        out[i] = gana
    return pd.Series(out, index=momentos)


def medir(gana: pd.Series) -> dict:
    d = gana.groupby(gana.index.tz_convert(hm.NY).date).last()
    por_ano = d.groupby([x.year for x in d.index]).last()
    return {"por_ano": {int(a): 100 * float(v) for a, v in por_ano.diff().fillna(por_ano).items()}, "total": 100 * float(d.iloc[-1]),
            "peor_caida": 100 * float((d - d.cummax().clip(lower=0)).min())}


def meses(gana: pd.Series) -> pd.Series:
    t = gana.index.tz_convert(hm.NY)
    m = gana.groupby([date(a, b, 1) for a, b in zip(t.year, t.month, strict=True)]).last()
    return m.diff().fillna(m)


def elegir(spy: pd.Series, mejores: pd.Series) -> dict:
    """«mejores» solo si le gana a SPY con claridad y sin caer bastante más."""
    x = meses(mejores) - meses(spy)
    p = permutacion(list(x.index), x.to_numpy())
    mitad = np.array([d < date(2023, 7, 1) for d in x.index])
    ok = p < 0.05 and x.mean() > 0 and min(x[mitad].mean(), x[~mitad].mean()) > 0 and medir(mejores)["peor_caida"] >= 1.25 * medir(spy)["peor_caida"]
    return {"exceso_mes_pct": 100 * float(x.mean()), "p": float(p), "elige": "mejores" if ok else "SPY"}


def correr(vs: dict, uni: dict, medido: dict) -> dict:
    lados = {s: mk.costo(s, uni[s], medido) for s in vs}
    precios = pd.DataFrame({s: ejecucion(s, v)[0] for s, v in vs.items()}).sort_index().ffill()
    ini = pd.Timestamp(JUICIO, tz=hm.NY)
    ops = entradas(vs, uni, lados)
    momentos = pd.DatetimeIndex(vs["SPY"].timestamp + MEDIA)
    momentos = momentos[momentos >= ini]
    # La presencia se compra en el primer momento con bolsa en que el activo ya tiene precio, y no se vende.
    fin = momentos[-1]
    pres = pd.DataFrame([(max(momentos[0], precios[s].first_valid_index()), fin, s, mk.monto("presencia", uni[s], uni, 1.0)) for s in vs],
                        columns=ops.columns)
    ops = ops.loc[ops.sale <= fin].reset_index(drop=True)
    ops = ops.loc[caben(ops, float(pres.usd.sum()))]
    precios = precios.loc[(precios.index >= momentos[0]) & (precios.index <= fin)]
    ops = ops.loc[ops.entra >= momentos[0]]
    cri = ops.s.map(mk.es_cripto).to_numpy()
    partes = {"siempre adentro": pres, "gráfico en fondos y empresas": ops[~cri], "gráfico en coins": ops[cri]}
    hechas = {k: cartera(o, precios, lados) for k, o in partes.items()}
    actual, vale = (sum(h[i] for h in hechas.values()) for i in (0, 1))
    spy, mejores = (actual.loc[momentos] + rellenar(precios, vale, pesos_diarios(vs, r), momentos, lados) for r in ("SPY", "mejores"))
    solo = mk.TOPE * (precios.SPY.loc[momentos] / precios.SPY.loc[momentos[0]] - 1)
    casos = {"regla actual": actual.loc[momentos], "+ lo libre en SPY": spy, "+ lo libre en los 10 que más suben": mejores, "solo SPY": solo}
    return {"casos": {k: medir(g) for k, g in casos.items()}, "partes": {k: medir(h[0].loc[momentos]) for k, h in hechas.items()},
            "puesto_medio_pct": 100 * float(vale.loc[momentos].mean()), "operaciones": len(ops), "eleccion": elegir(spy, mejores)}


def main(carpeta: Path) -> None:
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    uni = mk.universo([s for s in medido if mk.es_cripto(s)])
    vs = bajar(list(uni), carpeta)
    r = correr(vs, {s: uni[s] for s in vs}, medido)
    e, anos = r["eleccion"], (2022, 2023, 2024)

    def tabla(filas: dict) -> list[str]:
        return ["| | " + " | ".join(map(str, anos)) + " | tres años | peor caída |", "|---|" + "---:|" * 5,
                *[f"| {k} | " + " | ".join(f"{m['por_ano'][a]:+.1f} %" for a in anos) + f" | {m['total']:+.1f} % | {m['peor_caida']:.1f} % |" for k, m in filas.items()], ""]
    txt = ["# LAB-TM2 · resultados", "", f"Protocolo: [LAB_TM2.md](LAB_TM2.md). {len(vs)} activos, 2022 a 2024, {r['operaciones']:,} operaciones que cabían en el dinero.", "",
           (f"**Lo libre va a: {e['elige']}.** Los 10 que más suben contra SPY: {e['exceso_mes_pct']:+.2f} puntos por mes (p {e['p']:.4f}). "
            f"La regla actual tuvo puesto, en promedio, el {r['puesto_medio_pct']:.0f} % del dinero."), "",
           "Ganancia sobre el dinero inicial, sin reinvertir, tras costos:", "", *tabla(r["casos"]), "De dónde sale lo de la regla actual:", "", *tabla(r["partes"]),
           "Las coins de hoy son las que sobrevivieron: su parte sale mejor de lo que habría sido.", ""]
    RESULTADOS.write_text("\n".join(txt), encoding="utf-8")
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
