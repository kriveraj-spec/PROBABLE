"""LAB-CM5: «comprar los más fuertes del día» una sola vez por sesión, en 31 acciones que no se habían mirado (protocolo en investigacion/LAB_CM5.md).
Uso: uv run python -m herramientas.labcm5 CARPETA"""

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas import cuentas as h
from herramientas.red import reintentar

# Las mayores empresas del S&P 500 a fines de 2015, fijadas por su tamaño de entonces y no por cómo les fue después.
# Fuera: las 14 de LAB-CM1 y las que cambiaron de símbolo (Facebook, Berkshire).
ACCIONES = ("AMZN", "GOOGL", "XOM", "JNJ", "GE", "WFC", "JPM", "PG", "PFE", "T", "VZ", "KO", "CVX", "HD", "DIS", "MRK", "PEP", "INTC",
            "CSCO", "ORCL", "C", "BAC", "IBM", "GILD", "AMGN", "CMCSA", "UNH", "V", "WMT", "MMM", "SLB")
INICIO, FIN = date(2016, 1, 4), date(2024, 12, 31)
ELIGE, PREVIAS, COSTO_PB = 4, 20, 5.0
RESULTADOS = h.RAIZ / "investigacion" / "LAB_CM5_resultados.md"


def barras(a: datetime, b: datetime) -> pd.DataFrame:
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: h._pedir("/v2/stocks/bars", {
            "symbols": ",".join(("SPY", *ACCIONES)), "timeframe": "30Min", "start": a.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": b.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "feed": "sip", "adjustment": "all", "limit": 10000, **({"page_token": pagina} if pagina else {})}, 1.0), intentos=6)
        partes += [pd.DataFrame(x)[["t", "o", "c"]].assign(symbol=s) for s, x in (d.get("bars") or {}).items() if x]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    return pd.concat(partes, ignore_index=True)


def precios(b: pd.DataFrame, s: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Por sesión y activo: apertura, cierre de la primera hora, precios a la hora y a los 90 minutos de abrir, y precio a media hora del cierre."""
    t = pd.to_datetime(b.t, utc=True)
    out = {}
    ab, ci = s.market_open.dt.tz_convert("UTC"), s.market_close.dt.tz_convert("UTC")
    M = pd.Timedelta(minutes=30)
    for n, momento, col in (("apertura", ab, "o"), ("decide", ab + M, "c"), ("entra", ab + 2 * M, "o"), ("tarde", ab + 3 * M, "o"), ("sale", ci - M, "o")):
        dia = pd.Series(momento.index, index=momento.to_numpy())
        x = b.assign(fecha=t.map(dia)).dropna(subset=["fecha"])
        out[n] = x.pivot_table(index="fecha", columns="symbol", values=col, aggfunc="first").reindex(index=s.index, columns=["SPY", *ACCIONES])
    # Si falta la vela de la salida, se vende al último precio visto antes: la compra ya estaba hecha.
    i = np.clip(np.searchsorted(ab.to_numpy(), t.to_numpy(), side="right") - 1, 0, len(s) - 1)
    antes = (t.to_numpy() >= ab.to_numpy()[i]) & (t.to_numpy() < (ci - M).to_numpy()[i])
    ultimo = b.assign(fecha=s.index[i])[antes].sort_values("t").pivot_table(index="fecha", columns="symbol", values="c", aggfunc="last")
    out["sale"] = out["sale"].fillna(ultimo.reindex_like(out["sale"]))
    return out


def medir(p: dict[str, pd.DataFrame], costo: float = COSTO_PB, entra: str = "entra") -> pd.DataFrame:
    """Por sesión: neto, selección (frente a la media de las 31 en las mismas horas) y SPY, en pb sobre el capital."""
    hora = np.log(p["decide"] / p["apertura"])
    spy = hora["SPY"]
    r = hora[list(ACCIONES)]
    # Beta y ruido de la primera hora con las 20 sesiones anteriores: nada de la sesión que se decide.
    previas = lambda x: x.rolling(PREVIAS, min_periods=PREVIAS).mean().shift(1)
    beta = previas(r.mul(spy, axis=0)).div(previas(spy**2), axis=0)
    propio = r - beta.mul(spy, axis=0)
    z = propio / np.sqrt(previas(propio**2))
    luego = 1e4 * (p["sale"] / p[entra] - 1)
    filas = []
    for f in z.index:
        q = z.loc[f].dropna()  # solo lo que se sabe al decidir
        if len(q) < 25:
            continue
        elige = q[q > 0].nlargest(ELIGE).index
        elige = elige[luego.loc[f, elige].notna()]  # sin precio de entrada no hay compra y esa parte queda en efectivo
        bruto = luego.loc[f, elige].sum() / ELIGE  # si hay menos de 4, el resto queda en efectivo
        canasta = luego.loc[f, q.index].mean() * len(elige) / ELIGE
        filas.append((f, bruto - costo * len(elige) / ELIGE, bruto - canasta, luego.loc[f, "SPY"], len(elige)))
    return pd.DataFrame(filas, columns=["fecha", "neto", "elegir", "spy", "ops"]).set_index("fecha")


def tabla(p: dict[str, pd.DataFrame]) -> str:
    d, rng = medir(p), np.random.default_rng(h.SEMILLA)
    (p1, l1, h1), (p2, l2, h2) = h._p(d.neto.to_numpy(), rng), h._p(d.elegir.to_numpy(), rng)
    pasa = max(p1, p2) <= 0.05
    fin = 1000 * (1 + d[["neto", "spy"]] / 1e4).prod()
    L = ["# LAB-CM5 · «los más fuertes del día», una compra por sesión, en otras 31 acciones (2016–2024)", "", "Generado por `herramientas/labcm5.py`.", "",
         f"- **H1, gana dinero** (costo {COSTO_PB:.0f} pb ida y vuelta): {d.neto.mean():+.2f} pb por sesión, IC 90 % {l1:+.2f} a {h1:+.2f}, p {p1:.3f}.",
         f"- **H2, elegir bien suma** (antes de costos, frente a la media de las 31 en las mismas horas): {d.elegir.mean():+.2f} pb por sesión, IC 90 % {l2:+.2f} a {h2:+.2f}, p {p2:.3f}.", "",
         f"**Veredicto (tienen que cumplirse las dos al 5 %):** {'pasa' if pasa else 'no pasa'}.", "",
         f"US$ 1.000 terminan en {fin.neto:,.0f}; SPY en las mismas horas y sin costos, en {fin.spy:,.0f}. {int(d.ops.sum()):,} compras en {len(d):,} sesiones.", "",
         "Descriptivo: neto con otros costos y entrando 30 minutos más tarde.", "", "| caso | neto por sesión (pb) | elegir (pb) |", "|---|---:|---:|"]
    for n, c, e in (("costo 3 pb", 3.0, "entra"), ("costo 8 pb", 8.0, "entra"), ("entra 30 min más tarde, 5 pb", COSTO_PB, "tarde")):
        q = medir(p, c, e)
        L.append(f"| {n} | {q.neto.mean():+.2f} | {q.elegir.mean():+.2f} |")
    L += ["", "| año | neto por sesión (pb) | elegir (pb) | SPY (pb) |", "|---|---:|---:|---:|"]
    for y, g in d.groupby(d.index.year):
        L.append(f"| {y} | {g.neto.mean():+.1f} | {g.elegir.mean():+.1f} | {g.spy.mean():+.1f} |")
    return "\n".join(L) + "\n"


def main(carpeta: Path) -> None:
    load_dotenv(h.RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "cm5_30m.parquet"
    if not ruta.exists():
        def ano(y: int) -> pd.DataFrame:
            x = barras(datetime(y, 1, 1), datetime(y, 12, 31, 23))
            print(f"velas {y}: {len(x):,}", flush=True)
            return x

        with ThreadPoolExecutor(3) as ex:  # cada página tarda muchos segundos en llegar
            partes = list(ex.map(ano, range(INICIO.year, FIN.year + 1)))
        pd.concat(partes, ignore_index=True).to_parquet(ruta, index=False)
    RESULTADOS.write_text(tabla(precios(pd.read_parquet(ruta), h.sesiones(INICIO, FIN))), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1]))
