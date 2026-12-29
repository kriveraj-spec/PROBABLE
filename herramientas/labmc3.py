"""LAB-MC3: el rebote de las coins que cayeron muy por debajo de su precio medio del día, en años no vistos (2018–2020) y en
coins no vistas (2021–2024). Protocolo en investigacion/LAB_MC3.md. Solo LEE archivos públicos de Binance.

    uv run python -m herramientas.labmc3 CARPETA"""

from __future__ import annotations

import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from herramientas import cripto
from herramientas.miles import CASOS
from herramientas.red import reintentar
from probable import cuentas as cu
from probable import miles as mi
from probable import mundos

INFORME = Path(__file__).resolve().parents[1] / "investigacion" / "LAB_MC3_resultados.md"
LISTA = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
PREFIJO = "data/spot/monthly/klines/"
MOVIDO = 60e6  # US$ negociados el mes anterior para entrar en la prueba: unos 2 millones al día
COSTO = 0.0085  # ida y vuelta: la mediana medida en Alpaca para 25 coins (LAB-MC2)
SENAL, VELAS, TROZO, VECINAS = "rebote desde 2.0 del VWAP", 24, 12, 10
NO_SON_COINS = {"USDC", "BUSD", "TUSD", "PAX", "USDP", "USDS", "USDSB", "DAI", "FDUSD", "SUSD", "UST", "USTC", "EUR", "GBP", "AUD", "AEUR", "EURI", "PAXG", "WBTC", "WBETH"}
TRAMOS = {"años no vistos": (date(2018, 1, 1), date(2020, 12, 31)), "coins no vistas": (date(2021, 1, 1), date(2024, 12, 31))}


def simbolos() -> list[str]:
    """Todos los pares contra USDT que alguna vez existieron, también los retirados."""
    out, marca = [], ""
    while True:
        def pedir(m=marca):
            r = requests.get(LISTA, params={"delimiter": "/", "prefix": PREFIJO, "marker": m}, timeout=60)
            r.raise_for_status()
            return r.text
        x = reintentar(pedir)
        lote = re.findall(rf"<Prefix>{PREFIJO}([^<]+)/</Prefix>", x)
        out += lote
        if "<IsTruncated>true" not in x or not lote:
            return coins(out)
        marca = f"{PREFIJO}{lote[-1]}/"


def coins(pares: list[str]) -> list[str]:
    """Fuera las monedas estables y las apalancadas (BTCUP, ETHBEAR…)."""
    q = [s[:-4] for s in pares if s.endswith("USDT")]
    base = set(q)
    return sorted(s for s in base if s not in NO_SON_COINS and not any(s.endswith(f) and s[: -len(f)] in base for f in ("UP", "DOWN", "BULL", "BEAR")) and s not in ("BULL", "BEAR"))


def elegibles(diarias: pd.DataFrame) -> set[tuple[str, str]]:
    """(coin, mes) en que se puede operar: movió bastante el mes anterior. No mira el mes en curso."""
    d = diarias.assign(mes=diarias.timestamp.dt.tz_localize(None).dt.to_period("M"), usd=diarias.volume * diarias.close)
    g = d.groupby(["symbol", "mes"]).usd.sum()
    return {(s, str(m + 1)) for (s, m), v in g.items() if v >= MOVIDO}


def casos(v: pd.DataFrame, sesiones: pd.DataFrame, activos: tuple[str, ...], buenos: set[tuple[str, str]]) -> pd.DataFrame:
    """La primera vez del día que la lectura habla de cada coin; se compra en la vela siguiente y se vende dos horas después."""
    u = mi.Mundo("rebote", {"todas": activos}, {"todo el día": (0, 300)}, 288, 300, 4.9, lambda _: COSTO, cortos=False, huecos=True)
    m = mi.mercado(v.drop_duplicates(["symbol", "timestamp"]), sesiones, None, u)  # algún archivo de Binance repite velas
    x, S = m.x, mi.senales(m, u)[SENAL] == 1
    filas = [np.flatnonzero(m.dia == d) for d in range(len(sesiones))]
    out = []

    def compra(d: int, i: int, a: int) -> float:
        """Lo que da comprar la coin en la vela i+1 de la sesión d y venderla dos horas después; NaN si no se negociaba."""
        f = filas[d]
        if i + 1 >= len(f) or not np.isfinite(x["crudo"][f[i], a]):
            return np.nan
        o, _ = mi._primer_precio(x["o"][f][:, [a]], x["crudo"][f][:, [a]], x["c"][f][:, [a]])
        return o[min(i + 1 + VELAS, len(f) - 1), 0] / o[i + 1, 0] - 1
    for d in range(cu.PREVIAS + 1, len(filas)):
        f, mes = filas[d], sesiones.index[d].strftime("%Y-%m")
        n = len(f)
        h = S[f] & np.isfinite(x["crudo"][f]) & np.isfinite(x["sigma"][f]) & (x["sigma"][f] > 0)
        h[: mi.DESDE] = h[n - mi.SIN_ENTRAR :] = False
        for a in np.flatnonzero(h.any(axis=0)):
            if a == 0 or (activos[a], mes) not in buenos:
                continue
            i = int(h[:, a].argmax())
            otras = [compra(j, i, a) for j in range(max(cu.PREVIAS, d - VECINAS), min(len(filas), d + VECINAS + 1)) if j != d]
            r, b = compra(d, i, a), compra(d, i, 0)
            out.append({"fecha": sesiones.index[d].date(), "coin": activos[a], "vela": i, "sube": r, "aparte": r - x["beta"][f[0], a] * b,
                        "cualquier_dia": np.nanmean(otras) if np.isfinite(otras).any() else np.nan})
    return pd.DataFrame(out)


def prueba(serie: np.ndarray, semilla: int = 291226, n: int = 20_000, bloque: int = 5) -> tuple[float, float, float, float]:
    """Media por sesión con señal, IC 90 % y p unilateral, por bloques de 5 sesiones con señal."""
    x = np.asarray(serie, float)
    x = x[np.isfinite(x)]
    rng, k = np.random.default_rng(semilla), int(np.ceil(len(x) / bloque))
    ini = rng.integers(0, len(x), (n, k))
    med = np.concatenate([x[(ini[j : j + 500, :, None] + np.arange(bloque)) % len(x)].reshape(-1, k * bloque)[:, : len(x)].mean(axis=1) for j in range(0, n, 500)])
    m = x.mean()
    return float(m), *(float(q) for q in np.quantile(med, (0.05, 0.95))), float((1 + (med - m >= m).sum()) / (n + 1))


def informe(c: pd.DataFrame) -> str:
    li = ["# LAB-MC3 · el rebote de las coins, resultados", "", "Generado por `herramientas/labmc3.py`. 1 pb = 0,01 %. Cada sesión con señal vale lo mismo, tenga una coin o veinte.", ""]
    pasan = []
    for nombre, (a, b) in TRAMOS.items():
        q = c.loc[(c.fecha >= a) & (c.fecha <= b)]
        if nombre == "coins no vistas":
            q = q.loc[~q.coin.isin(mundos.CRIPTO.activos)]
        li += [f"## {nombre[0].upper()}{nombre[1:]} ({a.year}–{b.year})", ""]
        if q.fecha.nunique() < 20:
            li += [f"Solo {len(q)} casos: no alcanza para juzgar.", ""]
            pasan.append(False)
            continue
        q = q.assign(h1=q.sube - COSTO, h2=q.aparte - COSTO, h3=q.sube - q.cualquier_dia)
        g = q.groupby("fecha")[["h1", "h2", "h3"]].mean()
        res = {k: prueba(g[k].to_numpy()) for k in g}
        pasan.append(all(r[0] > 0 and r[3] <= 0.05 for r in res.values()))
        li += [(f"{len(q)} casos, {q.coin.nunique()} coins, {len(g)} sesiones con señal. Subieron a las dos horas: {100 * (q.sube > 0).mean():.1f} %; subieron más que el costo: {100 * (q.h1 > 0).mean():.1f} %. "
               f"Mediana antes de costos: {1e4 * q.sube.median():+.0f} pb."), "", "| prueba | pb por sesión con señal | IC 90 % | p |", "|---|---:|---|---:|"]
        for k, que in (("h1", "gana dinero tras costos"), ("h2", "gana aparte de BTC, tras costos"), ("h3", "supera a comprar la misma coin a la misma hora otro día")):
            r = res[k]
            li.append(f"| {k.upper()}, {que} | {1e4 * r[0]:+.1f} | {1e4 * r[1]:+.1f} a {1e4 * r[2]:+.1f} | {r[3]:.4f} |")
        li += ["", "| año | casos | tras costos (pb) | aparte de BTC (pb) |", "|---|---:|---:|---:|"]
        for y, z in q.groupby(q.fecha.map(lambda f: f.year)):
            w = z.groupby("fecha")[["h1", "h2"]].mean().mean()
            li.append(f"| {y} | {len(z)} | {1e4 * w.h1:+.1f} | {1e4 * w.h2:+.1f} |")
        fuera = q.loc[~q.fecha.isin(g.h1.nlargest(max(1, len(g) // 100)).index)].groupby("fecha").h1.mean().mean()
        li += ["", f"Sin el 1 % de sesiones mejores: {1e4 * fuera:+.1f} pb tras costos.", ""]
    li.insert(4, f"**Veredicto (las tres al 5 % en los dos tramos): {'pasa' if all(pasan) else 'no pasa'}.**\n")
    return "\n".join(li)


def main(carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    todas = [f"{s}/USD" for s in simbolos()]
    meses = [str(p) for p in pd.period_range("2017-08", "2024-12", freq="M")]

    def bajar(pares: list[tuple[str, str]], plazo: str) -> pd.DataFrame:
        with ThreadPoolExecutor(16) as ej:
            return pd.concat([x for x in ej.map(lambda q: cripto.mes(q[0], q[1], plazo), pares) if x is not None], ignore_index=True)
    buenos = elegibles(bajar([(s, m) for s in todas for m in meses], "1d"))
    vistas = set(mundos.CRIPTO.activos)
    buenos = {(s, m) for s, m in buenos if m <= "2024-12" and (m < "2021-01" or s not in vistas)}
    activos = sorted({s for s, _ in buenos} - {"BTC/USD"})
    print(f"{len(todas)} coins en el archivo; {len(activos)} con bastante negocio algún mes; {len(buenos)} coin-meses", flush=True)
    s, partes = CASOS["cripto"].sesiones(date(2017, 12, 1), date(2024, 12, 30)), []
    btc = bajar([("BTC/USD", m) for m in meses], "5m")
    for j in range(0, len(activos), TROZO):
        grupo = activos[j : j + TROZO]
        piden = {(a, x) for a, m in buenos if a in grupo for k in (-1, 0, 1) if (x := str(pd.Period(m) + k)) <= "2024-12"}  # los meses vecinos: lo normal y la comparación con otros días
        v = pd.concat([btc, bajar(sorted(piden), "5m")], ignore_index=True)
        partes.append(casos(v, s, ("BTC/USD", *grupo), buenos))
        print(f"{j + len(grupo)}/{len(activos)}: {len(partes[-1])} casos", flush=True)
    INFORME.write_text(informe(pd.concat(partes, ignore_index=True)) + "\n", encoding="utf-8")
    print(INFORME.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
