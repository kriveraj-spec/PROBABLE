"""«PROBABLE real»: base en SPY + tres señales con fecha conocida, con órdenes en la cuenta PAPER. Dinero simulado.

Rivera (20-dic): nada de días quietos. La base (`paper_base`) está SIEMPRE invertida en SPY (a la mitad si la
tendencia larga se rompe). Encima, junta los libros `paper_fomc` (víspera de la Fed, LAB-44), `paper_subastas` (TLT antes de las subastas largas,
LAB-50) y `paper_rebalanceo` (fin de mes, LAB-74). Escribe `coordinacion/Probable_real.md` con:

1. **Qué tener puesto hoy**: la base y cada señal con su acción (ENTRAR, MANTENER, SALIR o SOLO BASE), su próxima fecha y lo que
   dice la historia (acierto y ganancia media antes de costos, tal como se midió).
2. **Marcador en dólares** desde el 21-dic-2026: base, señales reales, placebos y SPY con el mismo capital.
3. **Criterio pre-registrado** para proponer dinero real (fijado el 20-dic-2026, antes del primer resultado).
   Cumplirlo solo permite PROPONER a Rivera un monto pequeño; el dinero real sigue requiriendo su sí.

Uso: uv run python -m herramientas.probable_real"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date, datetime, timedelta
from datetime import time as hora
from zoneinfo import ZoneInfo

import pandas as pd

from herramientas import paper_base, paper_fomc, paper_rebalanceo, paper_subastas, subastas
from herramientas.lab4 import RAIZ
from herramientas.paper_fomc import ACTIVO_DESDE, sesiones
from probable import calendario

NY = ZoneInfo("America/New_York")
RESUMEN = RAIZ / "coordinacion" / "Probable_real.md"
CAPITAL = paper_base.CAPITAL  # 12.000 US$ simulados: la base; las señales se apoyan encima

# Lo que dijo la historia de cada señal (fuente entre paréntesis). No se recalcula aquí.
HISTORIA = {
    "fomc": ("Víspera de la Fed", "compra SPY, QQQ, IWM y DIA a las 14:00 de la víspera; vende antes del anuncio",
             "2016–24: sube 61 % de las veces, +24,5 pb de media frente a +5,6 pb de un día cualquiera (LAB-44)"),
    "subastas": ("Subastas largas del Tesoro", "vende TLT en corto 5 sesiones antes; recompra al cierre de la subasta",
                 ("en revisión: 2016–24 dio TLT −4,7 pb por día, p 0,01 (LAB-50), pero contando solo subastas que ya se conocían "
                  "5 sesiones antes baja a p 0,14 y no pasa (LAB-SUB1)")),
    "rebalanceo": ("Rebalanceo de fin de mes", ("6 sesiones antes del fin de mes, contra el ganador del mes: SPY−TLT y "
                   "4 pares más (QQQ, IWM, EFA contra TLT; SPY contra IEF)"),
                   "2022–24: SPY−TLT acierta 67 % de los meses, +83 pb netos (LAB-74); los 4 pares +68 pb, 72 % (LAB-75)"),
}

# Criterio para PROPONER dinero real (pre-registrado el 20-dic-2026; no se cambia después de ver resultados).
CRITERIO = {
    "desde_fecha": date(2027, 2, 1),  # al menos ~6 semanas de libro
    "min_operaciones": 4,             # operaciones reales cerradas a tiempo (cualquier señal)
    "max_tardias": 1,
    "max_caida": 0.03,                # caída máxima de lo acumulado < 3 % del capital del libro
}


def operaciones() -> pd.DataFrame:
    """Dólares por ventana cerrada de los tres libros: libro, estrategia, real/placebo, fecha de salida."""
    filas = []
    for o in paper_fomc.completas(paper_fomc.leer()):  # sin cestas a las que les faltó un índice
        if o.get("precio_entrada") and o.get("precio_salida"):
            filas.append({"libro": "fomc", "estrategia": o["estrategia"], "clave": o["reunion"],
                          "usd": o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]), "tardia": bool(o.get("tardia")),
                          "salida": o.get("salida_prevista")})
    for o in paper_subastas.leer():
        if o.get("precio_entrada") and o.get("precio_salida"):
            filas.append({"libro": "subastas", "estrategia": o["estrategia"], "clave": o["subasta"],
                          "usd": o["cantidad"] * (o["precio_entrada"] - o["precio_salida"]), "tardia": bool(o.get("tardia")),
                          "salida": o.get("salida_prevista")})
    for o in paper_rebalanceo.completas(paper_rebalanceo.leer()):  # sin pares a los que Alpaca rechazó una pata
        if o.get("precio_entrada") and o.get("precio_salida"):
            filas.append({"libro": "rebalanceo", "estrategia": o["estrategia"], "clave": o["fecha"],
                          "usd": o["lado"] * o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]),
                          "tardia": bool(o.get("tardia")), "salida": o.get("salida_prevista")})
    cols = ["libro", "estrategia", "clave", "usd", "tardia", "salida", "placebo"]
    if not filas:
        return pd.DataFrame(columns=cols)
    d = (pd.DataFrame(filas).groupby(["libro", "estrategia", "clave"], as_index=False)
         .agg(usd=("usd", "sum"), tardia=("tardia", "max"), salida=("salida", "max")))
    d["placebo"] = d.estrategia.str.endswith("placebo")
    return d.sort_values("salida").reset_index(drop=True)[cols]


def fuera_del_marcador() -> tuple[int, float]:
    """(pares, US$) de rebalanceo cerrados que no cuentan: entraron al revés o sin una pata. Es dinero simulado que sí se
    movió, así que se enseña aparte; no mide la señal."""
    ops = paper_rebalanceo.leer()
    malos = paper_rebalanceo.excluidos(ops)
    g = [o for o in ops if paper_rebalanceo.clave(o) in malos and o.get("precio_entrada") and o.get("precio_salida")]
    return (len({paper_rebalanceo.clave(o) for o in g}),
            float(sum(o["lado"] * o["cantidad"] * (o["precio_salida"] - o["precio_entrada"]) for o in g)))


def por_cerrar() -> list[str]:
    """Pares abiertos que se cierran en la próxima corrida por haber entrado mal."""
    ops = paper_rebalanceo.leer()
    malos = paper_rebalanceo.excluidos(ops)
    return sorted({o["par"] for o in ops if paper_rebalanceo.clave(o) in malos and o.get("entrada_id") and "salida_id" not in o})


def spy_parejo(base_ops: list[dict], ultimo: float) -> float | None:
    """US$ de poner CAPITAL en SPY al mismo precio al que compró la base (no al cierre de la víspera)."""
    p = next((o["precio"] for o in base_ops if o.get("orden_id") and o.get("precio")), None)
    return CAPITAL * (ultimo / p - 1) if p else None


def caida_maxima(usd: pd.Series) -> float:
    """Peor caída de lo acumulado (en US$, ≥ 0) contando desde 0."""
    acum = pd.concat([pd.Series([0.0]), usd.cumsum()], ignore_index=True)
    return float((acum.cummax() - acum).max())


def veredicto(d: pd.DataFrame, hoy: date, base_usd: float = 0.0, spy_usd: float | None = None) -> tuple[bool, list[str]]:
    """¿Se cumple el criterio pre-registrado? Devuelve (cumple, motivos línea a línea)."""
    r, p = d.loc[~d.placebo], d.loc[d.placebo]
    a_tiempo = r.loc[~r.tardia]
    c = CRITERIO
    pruebas = [
        (hoy >= c["desde_fecha"], f"tiempo: hoy {hoy} ≥ {c['desde_fecha']}"),
        (len(a_tiempo) >= c["min_operaciones"], f"operaciones reales a tiempo: {len(a_tiempo)} (mín. {c['min_operaciones']})"),
        (int(r.tardia.sum()) <= c["max_tardias"], f"tardías: {int(r.tardia.sum())} (máx. {c['max_tardias']})"),
        (float(r.usd.sum()) > 0, f"ganancia real: US$ {r.usd.sum():+,.2f} (> 0)"),
        (float(r.usd.sum()) > float(p.usd.sum()), f"real {r.usd.sum():+,.2f} vs placebo {p.usd.sum():+,.2f} (real mayor)"),
        (caida_maxima(r.usd) < c["max_caida"] * CAPITAL,
         f"caída máx.: US$ {caida_maxima(r.usd):,.2f} (< {c['max_caida']:.0%} de {CAPITAL:,.0f})"),
        (spy_usd is not None and base_usd + float(r.usd.sum()) >= spy_usd,
         f"total (base + señales) US$ {base_usd + r.usd.sum():+,.2f} vs SPY mantenido "
         + (f"US$ {spy_usd:+,.2f}" if spy_usd is not None else "sin dato") + " (no peor)"),
    ]
    return all(ok for ok, _ in pruebas), [f"{'✓' if ok else '✗'} {txt}" for ok, txt in pruebas]


def _accion(planes: list[dict], hoy: date, abiertas: bool, entra: str, sale: str) -> tuple[str, str]:
    """(ACCIÓN, detalle) para una señal a partir de sus ventanas reales (no placebo)."""
    reales = sorted((p for p in planes if not p["estrategia"].endswith("placebo")), key=lambda p: p["entrada"])
    for p in reales:
        if p["entrada"] == hoy:
            return "ENTRAR", f"hoy {entra}; sale el {p['salida']}"
        if p["salida"] == hoy and abiertas:
            return "SALIR", f"hoy {sale}"
        if p["entrada"] < hoy < p["salida"] and abiertas:
            return "MANTENER", f"hasta el {p['salida']}"
    prox = next((p for p in reales if p["entrada"] > hoy), None)
    return ("SOLO BASE", f"próxima entrada el {prox['entrada']} (sale el {prox['salida']})") if prox else ("SOLO BASE", "sin fecha anunciada aún")


def que_hacer(hoy: date, ahora: datetime) -> list[tuple[str, str, str, str]]:
    """(señal, acción, detalle, historia) para cada una de las tres."""
    out = []
    fomc = calendario.proximas()
    planes = paper_fomc.plan(fomc, sesiones(min(fomc) - timedelta(days=20), max(fomc))) if fomc else []
    accion = _accion(planes, hoy, bool(paper_fomc.abiertas()), "14:00–15:30 NY", "13:30 NY, antes del anuncio")
    out.append(("fomc", *accion))
    prox = subastas.leer()
    if prox:
        fechas = [date.fromisoformat(x["fecha"]) for x in prox]
        planes = paper_subastas.plan(prox, sesiones(min(fechas) - timedelta(days=40), max(fechas)), ahora)
    else:
        planes = []
    out.append(("subastas", *_accion(planes, hoy, bool(paper_subastas.abiertas()), "15:30–16:00 NY", "15:30–16:00 NY")))
    planes = paper_rebalanceo.plan(hoy)
    sig = date(hoy.year + hoy.month // 12, hoy.month % 12 + 1, 1)
    planes += paper_rebalanceo.plan(sig)
    out.append(("rebalanceo", *_accion(planes, hoy, bool(paper_rebalanceo.abiertas()), "15:30–16:00 NY", "15:30 NY")))
    return [(k, a, det, HISTORIA[k][2]) for k, a, det in out]


def informe(hoy: date, acciones: list[tuple[str, str, str, str]], d: pd.DataFrame, spy: tuple[float, float] | None,
            base_ops: list[dict] | None = None, fuera: tuple[int, float] = (0, 0.0), mal: list[str] | None = None) -> str:
    base_ops = base_ops if base_ops is not None else []
    expo = next((o["exposicion"] for o in reversed(base_ops) if o.get("orden_id")), 1.0)
    activas = [x for x in acciones if x[1] != "SOLO BASE"]
    puesto = f"SPY por US$ {CAPITAL * expo:,.0f} (base al {expo:.0%})"
    resumen = (f"Hoy: tener {puesto}. Ninguna señal de evento activa." if not activas else
               f"Hoy: tener {puesto} y además " + "; ".join(f"{HISTORIA[k][0]} → {a}" for k, a, _, _ in activas) + ".")
    lineas = ["# PROBABLE real: base en el índice + tres señales con fecha conocida, en la cuenta paper", "",
              (f"Generado por `herramientas/probable_real.py` para el {hoy}. **Dinero simulado** (cuenta paper de Alpaca). "
              f"Base US$ {CAPITAL:,.0f} siempre en SPY; las señales se suman encima. Activo desde el {ACTIVO_DESDE}."), "",
              "## Qué tener puesto hoy", "", f"**{resumen}**", "",
              "| pieza | acción | cuándo | qué hace | qué dijo la historia |", "|---|---|---|---|---|",
              (f"| Base en el índice | **{'MANTENER' if base_ops else 'ENTRAR'}** | 15:30–16:00 NY si se aparta de la meta | "
              f"{puesto}; a la mitad si la media de 50 sesiones cae bajo la de 200 | el índice sube ~2 de cada 3 años; "
              "la defensa evitó parte de 2018 y 2022 (LAB-70) |")]
    lineas += [f"| {HISTORIA[k][0]} | **{a}** | {det} | {HISTORIA[k][1]} | {h} |" for k, a, det, h in acciones]
    if mal:
        lineas += ["", f"Se cierran en la próxima corrida por haber entrado mal, y no cuentan: {', '.join(mal)}."]
    lineas += ["", ("Las señales aciertan entre 6 y 7 de cada 10 veces en la historia, no siempre. Cuando ninguna está activa "
               "el dinero no queda quieto: sigue en el índice."), "", "## Marcador en dólares", ""]
    r, p = d.loc[~d.placebo], d.loc[d.placebo]
    base_usd = paper_base.resultado(base_ops, spy[1]) if spy else 0.0
    spy_usd = CAPITAL * (spy[1] / spy[0] - 1) if spy else None
    if spy:
        lineas.append(f"- Base en SPY: US$ {base_usd:+,.2f}.")
    if d.empty:
        lineas.append("- Señales: aún sin operaciones cerradas que cuenten.")
    else:
        lineas += ["", "| libro | estrategia | ventana | US$ | tardía |", "|---|---|---|---:|---|"]
        lineas += [f"| {x.libro} | {x.estrategia} | {x.clave} | {x.usd:+,.2f} | {'sí' if x.tardia else 'no'} |"
                   for x in d.itertuples()]
        lineas += ["", (f"- Señales reales: US$ {r.usd.sum():+,.2f} en {len(r)} operaciones "
                   f"({100 * (r.usd > 0).mean() if len(r) else 0:.0f} % ganadoras)."),
                   f"- Placebos (misma regla en fechas sin evento): US$ {p.usd.sum():+,.2f} en {len(p)}."]
    if spy:
        lineas += [(f"- **Total PROBABLE real: US$ {base_usd + r.usd.sum():+,.2f}** frente a SPY comprado y mantenido con "
                   f"US$ {CAPITAL:,.0f} desde el {ACTIVO_DESDE}: US$ {spy_usd:+,.2f}.")]
        parejo = spy_parejo(base_ops, spy[1])
        if parejo is not None:
            lineas.append(f"- SPY comprado en el mismo momento que la base: US$ {parejo:+,.2f}. La diferencia de "
                          f"US$ {spy_usd - parejo:+,.2f} con la línea anterior es solo que esa parte del cierre de la víspera, un "
                          "precio al que la base no pudo comprar. El criterio de abajo no se cambia.")
    if fuera[0]:
        lineas.append(f"- Fuera del marcador ({fuera[0]} pares de rebalanceo mal entrados, ya cerrados): US$ {fuera[1]:+,.2f}.")
    cumple, motivos = veredicto(d, hoy, base_usd, spy_usd)
    lineas += ["", "## ¿Cuándo proponer dinero real? (criterio fijado el 20-dic-2026)", "",
               *[f"- {m}" for m in motivos], "",
               ("**Se cumple: Claude puede PROPONER a Rivera probar con un monto pequeño (US$ 50–100). Sin su sí no se hace.**"
                if cumple else "**Aún no se cumple: seguir en paper.**"), ""]
    return "\n".join(lineas)


def _spy(desde: date) -> tuple[float, float] | None:
    """Cierre de SPY antes de `desde` y último precio (SIP con ~20 min de demora). None si falla."""
    try:
        from alpaca.data.enums import Adjustment, DataFeed
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        datos = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
        b = datos.get_stock_bars(StockBarsRequest(symbol_or_symbols="SPY", timeframe=TimeFrame.Day,
                                                  start=datetime.combine(desde - timedelta(days=10), hora(0), NY),
                                                  end=datetime.now(NY) - timedelta(minutes=20), feed=DataFeed.SIP,
                                                  adjustment=Adjustment.ALL)).df.reset_index()
        b["dia"] = pd.to_datetime(b.timestamp).dt.tz_convert(NY).dt.date
        antes = b.loc[b.dia < desde]
        return (float(antes.close.iloc[-1]), float(b.close.iloc[-1])) if len(antes) else None
    except Exception as e:  # noqa: BLE001 — el marcador sigue sin SPY
        print(f"SPY no disponible: {e}")
        return None


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sin-red", action="store_true", help="no pide el precio de SPY")
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    ahora = datetime.now(NY)
    hoy = ahora.date()
    if ahora.time() >= hora(16, 0) or hoy.weekday() >= 5 or hoy not in sesiones(hoy, hoy):  # tras el cierre: la próxima sesión
        hoy = sesiones(hoy + timedelta(days=1), hoy + timedelta(days=10))[0]
    texto = informe(hoy, que_hacer(hoy, ahora), operaciones(), None if args.sin_red else _spy(ACTIVO_DESDE),
                    paper_base.leer(), fuera_del_marcador(), por_cerrar())
    RESUMEN.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
