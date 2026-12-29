"""Revisa la cuenta paper de todos los mercados sin mandar órdenes: ¿lo que falla es la conexión, el precio al que se llena o la regla?

Tres preguntas: qué contestó Alpaca a cada orden que no se llenó; a qué distancia del precio visto se compró y se vendió; y si
las operaciones en vivo son las que la misma regla habría hecho con las velas de esos días. No imprime precios, solo
diferencias.

Uso: uv run python -m herramientas.revisar_mercados datos"""

from __future__ import annotations

import json
import subprocess
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd

from herramientas import cuenta_paper as cp
from herramientas import mercados as hm
from herramientas import paper_relleno as pr
from probable import mercados as mk


def _libro() -> dict:
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "mercados"], cwd=hm.RAIZ, check=True)
    r = subprocess.run(["git", "show", "FETCH_HEAD:salidas/mercados/operaciones.json"], cwd=hm.RAIZ, check=True, capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout)


def ordenes(cli) -> None:
    from alpaca.trading.enums import QueryOrderStatus
    from alpaca.trading.requests import GetOrdersRequest
    todas = cli.get_orders(GetOrdersRequest(status=QueryOrderStatus.ALL, limit=500))
    print(f"\n== {len(todas)} órdenes: {dict(Counter(str(o.status.value) for o in todas))}")
    por = defaultdict(list)
    for o in todas:
        por[o.symbol].append(o)
    tarda = [(o.filled_at - o.submitted_at).total_seconds() for o in todas if o.filled_at]
    print(f"segundos en llenarse: mediana {np.median(tarda):.2f}, 95 % {np.quantile(tarda, 0.95):.1f}, máximo {max(tarda):.1f}"
          if tarda else "ninguna se llenó")
    for s, os_ in sorted(por.items()):
        malas = [o for o in os_ if o.status.value != "filled"]
        if malas:
            print(f"-- {s}: {len(malas)} de {len(os_)} sin llenarse del todo")
            for o in malas[:2]:
                print({k: str(v.value if hasattr(v, "value") else v) for k, v in o.model_dump().items()
                       if v is not None and k in {"status", "side", "qty", "filled_qty", "type", "time_in_force", "submitted_at", "canceled_at",
                                                  "expired_at", "failed_at", "updated_at"}})


def cotizaciones(simbolos: list[str], cri) -> None:
    from alpaca.data.requests import (
        CryptoLatestOrderbookRequest,
        CryptoLatestQuoteRequest,
        CryptoLatestTradeRequest,
    )
    ahora = datetime.now(UTC)
    q = cri.get_crypto_latest_quote(CryptoLatestQuoteRequest(symbol_or_symbols=simbolos))
    t = cri.get_crypto_latest_trade(CryptoLatestTradeRequest(symbol_or_symbols=simbolos))
    b = cri.get_crypto_latest_orderbook(CryptoLatestOrderbookRequest(symbol_or_symbols=simbolos))
    print("\n== cotización: edad en minutos de la última oferta y del último cruce; dólares a la venta en el primer nivel y en todos")
    for s in simbolos:
        a = b[s].asks if s in b else []
        print(s, f"oferta {(ahora - q[s].timestamp).total_seconds() / 60:.1f}" if s in q else "sin oferta",
              f"cruce {(ahora - t[s].timestamp).total_seconds() / 60:.1f}" if s in t else "sin cruces",
              f"US$ {a[0].price * a[0].size:,.0f} / {sum(x.price * x.size for x in a):,.0f}" if a else "sin libro")


def regla(d: dict, vs: dict[str, pd.DataFrame], medido: dict) -> None:
    """Lo vivo contra lo mismo hecho con las velas ya cerradas, y contra lo que hizo la coin media en ese rato."""
    # Solo lo que abrió con velas a la vista: el historial que se baja es corto y la cuenta va a durar más.
    desde = max(v.timestamp.iloc[mk.HISTORIA - 1] for v in vs.values()) + pd.Timedelta(minutes=30)
    ini = max(pd.Timestamp(d["inicio"]["fecha"]), desde)
    ops = [o for o in d["ops"] if o["simbolo"] in vs and not o.get("anulada") and o.get("plazo") and pd.Timestamp(o["abierta"]) >= ini]
    grid = pd.DataFrame({s: v.set_index("timestamp").close for s, v in vs.items()}).sort_index().ffill()
    media = np.exp(np.log(grid).diff().mean(axis=1).cumsum())

    def nivel(serie: pd.Series, t: str) -> float:  # la última vela que ya había cerrado a esa hora
        return float(serie[serie.index + pd.Timedelta(minutes=30) <= pd.Timestamp(t)].iloc[-1])
    filas = []
    for o in ops:
        if o.get("control") or o.get("neto_pb") is None:
            continue
        s = grid[o["simbolo"]]
        entra, sale = nivel(s, o["abierta"]), nivel(s, o["cerrada"])
        filas.append({"compra": 1e4 * (o["precio"] / entra - 1), "venta": 1e4 * (o["precio_salida"] / sale - 1),
                      "coin": 1e4 * (sale / entra - 1), "mercado": 1e4 * (nivel(media, o["cerrada"]) / nivel(media, o["abierta"]) - 1),
                      "neto": o["neto_pb"], "lado": 1e4 * mk.costo(o["simbolo"], o["grupo"], medido)})
    if not filas:
        return print("\n== ninguna cerrada con velas a la vista")
    f = pd.DataFrame(filas)
    print(f"\n== {len(f)} cerradas, en puntos básicos. compra y venta: distancia al precio de la vela con que se decidió")
    print(f.describe().loc[["mean", "50%", "min", "max"]].round(1).to_string())
    print(f"suben sin contar costos: {(f.coin > 0).sum()}; el mercado subió en ese rato: {(f.mercado > 0).sum()}")
    ret = 1e4 * (media / media[media.index >= ini - pd.Timedelta(minutes=30)].iloc[0] - 1)
    print("coin media desde el arranque, cada 2 h:", ret[ret.index >= ini - pd.Timedelta(minutes=30)].iloc[::4].round(0).tolist())

    hechas = []
    for s, v in vs.items():
        c, h, t = v.close.to_numpy(float), v.high.to_numpy(float), v.timestamp
        ejecuta, lado = np.append(v.open.to_numpy(float)[1:], np.nan), mk.costo(s, mk.universo([s])[s], medido)
        for plazo, n in mk.PLAZOS.items():
            x = mk.leer(h, c, n)
            for lec in mk.LECTURAS:
                for e, z, g in mk.simular(x["entra"][lec], x["sale"][lec], x["normal"], c, ejecuta, n, lado):
                    hechas.append((s, lec, plazo, t.iloc[e] + pd.Timedelta(minutes=30), z >= len(c) - 3, 1e4 * g))
    r = pd.DataFrame(hechas, columns=["simbolo", "lectura", "plazo", "abre", "sigue", "neto"])
    dias = r[~r.sigue].assign(dia=lambda x: x.abre.dt.date).groupby("dia").neto.agg(["size", "mean", lambda y: 100 * (y > 0).mean()]).round(1)
    print("\n== la misma regla con las velas, por día de entrada: operaciones, neto medio, % ganadoras")
    print(dias.to_string(header=False))
    teo = {(a.simbolo, a.lectura, a.plazo, a.abre) for a in r[r.abre >= ini].itertuples()}
    viv = {(o["simbolo"], o["lectura"], o["plazo"], pd.Timestamp(o["vela"]) + pd.Timedelta(minutes=30)) for o in ops if not o.get("control")}
    viv = {x for x in viv if x[3] >= ini}
    print(f"\n== entradas desde el arranque: la regla {len(teo)}, en vivo {len(viv)}, iguales {len(teo & viv)}")
    print("solo la regla:", dict(Counter(x[0] for x in teo - viv).most_common(12)))
    print("solo en vivo:", dict(Counter(x[0] for x in viv - teo).most_common(12)))


def main(argv=None) -> None:
    ahora, cli = datetime.now(UTC), hm.cuenta_aparte()
    if cli is None:
        return print("Faltan las claves de la cuenta paper nueva.")
    d, medido = _libro(), json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"]
    pares = [s for s in mk.universo(list(hm.lista_cripto(cli))) if mk.es_cripto(s)]
    ordenes(cli)
    cotizaciones(pares, hm._clientes_datos()[1])
    vs = {s: v for s, v in hm.velas(pares, ahora - timedelta(days=20), ahora).items() if len(v) >= mk.HISTORIA}
    print("sin velas suficientes:", sorted(set(pares) - set(vs)))
    regla(d, vs, medido)
    print("\n== qué haría ahora mismo (sin mandar nada)")
    hm.guardar(d)
    hm.pasada(cli, enviar=False)
    print("\n== la cuenta de siempre: qué haría su relleno, y las dos lado a lado (sin mandar nada)")
    pr.main([])
    uni = mk.universo(pares)
    print("\n".join(hm.comparar({}, cli, cp.cliente_paper(), uni, None, ahora)))


if __name__ == "__main__":
    main()
