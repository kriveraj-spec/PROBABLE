"""Ficha de un activo para decidir a corto plazo: uv run python -m herramientas.analizar SPY

Muestra solo datos en vivo (desde el 2026-12-09); la historia hasta 2024 se usa por dentro para
calibrar la forma del riesgo de cada activo. La volatilidad actual se estima con las barras de 15
minutos en vivo (varianza realizada), así funciona desde el primer día para cualquier activo.
Escribe salidas/fichas/<activo>.md y su gráfico .png (sin versionar)."""

from __future__ import annotations

import functools
import sys
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd

from herramientas import activos
from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from herramientas.lab25 import realizada
from herramientas.lab30 import ETF, PESO
from probable import intradia, monitor, stooq
from probable import pronostico as pn

SALIDA = RAIZ / "salidas" / "fichas"
TARIFA_CRIPTO = intradia.TARIFA_CRIPTO
HORIZONTES = {"2 horas": None, "1 día": 1, "2 días": 2, "5 días": 5}


def barras_por_dia(simbolo: str) -> int:
    return 96 if activos.es_cripto(simbolo) else 26


def calibracion(simbolo: str) -> dict[int, np.ndarray]:
    """z por horizonte con la historia hasta 2024 (Stooq para los 10 ETF; Alpaca para el resto)."""
    try:
        c = stooq.leer(simbolo)["cierre"] if not activos.es_cripto(simbolo) else activos.cierres(simbolo)
    except FileNotFoundError:
        c = activos.cierres(simbolo)
    if len(c) < 300:
        return {}
    return {h: pn.tabla_z(c, pn.vol_propia(c), h)["z"].to_numpy() for h in (1, 2, 5)}


def descargar_vivo(simbolo: str) -> tuple[pd.DataFrame, tuple[float, float] | None]:
    """Barras de 15 minutos desde el inicio de la vigilancia y la última cotización (compra, venta)."""
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.requests import (
        CryptoBarsRequest,
        CryptoLatestQuoteRequest,
        StockBarsRequest,
        StockLatestQuoteRequest,
    )
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

    from herramientas.red import reintentar
    acc, cri = activos._clientes()
    inicio = datetime.combine(monitor.INICIO_VIGILANCIA, datetime.min.time(), UTC)
    tf = TimeFrame(15, TimeFrameUnit.Minute)
    if activos.es_cripto(simbolo):
        df = reintentar(lambda: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=simbolo, timeframe=tf, start=inicio))).df
        q = reintentar(lambda: cri.get_crypto_latest_quote(CryptoLatestQuoteRequest(symbol_or_symbols=simbolo)))[simbolo]
    else:
        fin = datetime.now(UTC) - timedelta(minutes=16)  # SIP gratuito: 15 minutos de retraso
        df = reintentar(lambda: acc.get_stock_bars(StockBarsRequest(symbol_or_symbols=simbolo, timeframe=tf, start=inicio,
                                                                    end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL))).df
        q = reintentar(lambda: acc.get_stock_latest_quote(StockLatestQuoteRequest(symbol_or_symbols=simbolo, feed=DataFeed.IEX)))[simbolo]
    df = df.reset_index() if len(df) else pd.DataFrame(columns=["timestamp", "close"])
    if len(df) and not activos.es_cripto(simbolo):  # solo la sesión regular, como en la calibración
        t = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert("America/New_York")
        m = t.dt.hour * 60 + t.dt.minute
        df = df.loc[(m >= 570) & (m < 960)]
    if len(df) and pd.to_datetime(df["timestamp"]).min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    cot = (float(q.bid_price), float(q.ask_price)) if q and q.bid_price and q.ask_price else None
    return df, cot


def costo(simbolo: str, cot: tuple[float, float] | None) -> float:
    """Ida y vuelta: dos medios spreads (en vivo si hay cotización, si no el medido), 1 pb de deslizamiento por lado
    y la comisión de cripto."""
    if activos.es_cripto(simbolo):  # la cotización de cripto es la del propio Alpaca: es la que se pagaría
        medio = ((cot[1] - cot[0]) / (cot[0] + cot[1])) if cot and cot[1] > cot[0] > 0 else 5e-4
    else:  # la cotización IEX gratuita es poco profunda; se usa el spread SIP medido o 1 pb en acciones muy líquidas
        medio = intradia.MEDIO_SPREAD.get(simbolo, 1e-4)
    return 2 * (medio + intradia.DESLIZAMIENTO + (TARIFA_CRIPTO if activos.es_cripto(simbolo) else 0.0))


def var_barra(cierres: pd.Series) -> float:
    """Varianza por barra de 15 minutos (realizada en vivo), ignorando los saltos entre sesiones."""
    r = np.log(cierres).diff().dropna()
    r = r[r.index.to_series().diff().dt.total_seconds().fillna(900).le(900)]
    return float(np.mean(r**2)) if len(r) >= 8 else float("nan")


def rangos(simbolo: str, vb: float, z: dict[int, np.ndarray], c_ida_vuelta: float) -> list[dict]:
    """Rango 5–95 %, P(caída), tamaño máximo y decisión por horizonte; el de 2 horas usa la forma a 1 día."""
    filas = []
    for nombre, h in HORIZONTES.items():
        barras = intradia.BARRAS if h is None else h * barras_por_dia(simbolo)
        zz = z.get(h or 1)
        if zz is None or not np.isfinite(vb):
            continue
        s = np.sqrt(vb * barras)
        q05, q50, q95 = (float(np.quantile(zz, q)) * s for q in pn.CUANTILES)
        dias = barras / barras_por_dia(simbolo)
        perdida = pn.PERDIDA_MAX * np.sqrt(dias / pn.H)
        caida = -0.03 * np.sqrt(dias)
        deriva_dia = float(np.mean(z[1])) * np.sqrt(vb * barras_por_dia(simbolo))
        ventaja = deriva_dia * dias  # la deriva crece con el tiempo, no con su raíz
        filas.append({"horizonte": nombre, "p05": q05, "p50": q50, "p95": q95,
                      "p_caida": float(np.mean(zz * s < caida)), "umbral": caida,
                      "tamano": 1.0 if q05 >= 0 else min(1.0, perdida / -q05), "perdida": perdida,
                      "ventaja": ventaja, "costo": c_ida_vuelta, "cubre": ventaja > c_ida_vuelta})
    return filas


def proximo_reporte(simbolo: str, hoy: pd.Timestamp) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """Último 8-K de resultados en EDGAR y el próximo esperado (último + intervalo mediano entre reportes)."""
    from herramientas import lab24
    if simbolo not in lab24.ACCIONES:
        return None
    try:
        f = [x for x in lab24.reportes(simbolo) if x <= hoy]
    except OSError:
        return None
    if len(f) < 4:
        return None
    gap = pd.Series(f).diff().dt.days.iloc[-8:].median()
    prox = f[-1] + pd.Timedelta(days=int(gap))
    while prox < hoy:
        prox += pd.Timedelta(days=int(gap))
    return f[-1], prox


def confianza(simbolo: str, n_barras: int, z: dict) -> tuple[str, list[str]]:
    razones = []
    if not z:
        razones.append("sin historia propia para calibrar (Alpaca no tiene datos antes de 2025)")
    dias = n_barras / barras_por_dia(simbolo)
    if dias < 5:
        razones.append(f"solo {dias:.1f} días de barras en vivo: la volatilidad actual aún es una estimación gruesa")
    if not activos.es_cripto(simbolo) and simbolo not in pdx.ACTIVOS:
        razones.append("acción individual: un reporte de resultados puede mover el precio mucho más que el rango; "
                       "revisa la fecha antes de entrar")
    nivel = "baja" if not z or len(razones) >= 2 else ("media" if razones else "alta")
    return nivel, razones


def grafico(simbolo: str, cierres: pd.Series, filas: list[dict], destino) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=120)
    t = cierres.index.tz_convert("America/New_York")
    ax.plot(range(len(cierres)), cierres.to_numpy(), color="#3b6ea5", lw=1.4, label="precio (barras de 15 min)")
    ultimo, n = float(cierres.iloc[-1]), len(cierres)
    for f in filas[:2]:
        pasos = intradia.BARRAS if f["horizonte"] == "2 horas" else barras_por_dia(simbolo)
        x = [n - 1, n - 1 + pasos]
        ax.fill_between(x, [ultimo, ultimo * (1 + f["p05"])], [ultimo, ultimo * (1 + f["p95"])],
                        alpha=0.18 if f["horizonte"] == "2 horas" else 0.10, color="#d08c2b",
                        label=f"rango razonable a {f['horizonte']}")
    marcas = list(range(0, n, max(1, n // 5)))
    formato = "%H:%M" if t[0].date() == t[-1].date() else "%d/%m %H:%M"
    ax.set_xticks(marcas, [t[i].strftime(formato) for i in marcas], fontsize=8)
    ax.set_xlabel("hora de Nueva York", fontsize=8)
    ax.set_title(f"{simbolo}: en vivo desde el {monitor.INICIO_VIGILANCIA:%d/%m/%Y}", fontsize=11)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8, loc="upper left", frameon=False)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    fig.savefig(destino)
    plt.close(fig)


@functools.cache
def vix_hoy() -> float | None:
    """Último VIX publicado (FRED); None si no se puede leer, y entonces la ficha usa solo la realizada."""
    try:
        v = pdx.vix_vivo()
        return float(v.iloc[-1]) if len(v) else None
    except Exception:  # noqa: BLE001
        return None


def _pct(x: float, signo: bool = False) -> str:
    return f"{100 * x:+.2f} %" if signo else f"{100 * x:.0f} %"


def ficha(simbolo: str, barras: pd.DataFrame, cot, z: dict) -> tuple[str, pd.Series, list[dict]]:
    cierres = pd.Series(barras["close"].astype(float).to_numpy(),
                        index=pd.to_datetime(barras["timestamp"], utc=True)).sort_index() if len(barras) else pd.Series(dtype=float)
    if cierres.empty:
        return f"# {simbolo}\n\nAún no hay barras en vivo desde el {monitor.INICIO_VIGILANCIA}.\n", cierres, []
    vb, c = var_barra(cierres), costo(simbolo, cot)
    if not activos.es_cripto(simbolo):  # LAB-25: varianza realizada con el salto de la noche, en cuanto hay 2 días
        s = intradia.sesion(barras.assign(close=barras["close"].astype(float)))
        if s["fecha"].nunique() >= 2:
            sig = realizada(s.sort_values("inicio"), minimo=2)[1].iloc[-1]
            if simbolo in ETF:  # LAB-30: mitad VIX, mitad realizada
                v = vix_hoy()
                if v is not None:
                    sig = PESO * v + (1 - PESO) * sig
            vb = (sig / 100) ** 2 / 252 / 26
    filas = rangos(simbolo, vb, z, c)
    nivel, razones = confianza(simbolo, len(cierres), z)
    vol_anual = np.sqrt(vb * barras_por_dia(simbolo) * (365 if activos.es_cripto(simbolo) else 252))
    desc = activos.LISTA.get(simbolo, "")
    t = [f"# {simbolo}{f' ({desc})' if desc else ''}", "",
         (f"Último precio {cierres.iloc[-1]:,.4g} ({cierres.index[-1].tz_convert('America/New_York'):%d/%m %H:%M} hora de Nueva York). "
         f"Desde el {monitor.INICIO_VIGILANCIA:%d/%m}: {_pct(cierres.iloc[-1] / cierres.iloc[0] - 1, True)}, "
         f"máximo {cierres.max():,.4g}, mínimo {cierres.min():,.4g}. "
         f"Volatilidad actual ≈ {_pct(vol_anual)} anual. Costo de entrar y salir ≈ {1e4 * c:.1f} pb."), "",
         f"![gráfico]({simbolo.replace('/', '_')}.png)", "",
         "| Horizonte | Rango razonable (5–95 %) | Mediana | P(caer más del umbral) | Tamaño máx. | ¿La deriva cubre el costo? |",
         "|---|---|---|---|---|---|"]
    t += [f"| {f['horizonte']} | {_pct(f['p05'], True)} a {_pct(f['p95'], True)} | {_pct(f['p50'], True)} | "
          f"{_pct(f['p_caida'])} (> {100 * -f['umbral']:.1f} %) | {_pct(f['tamano'])} | {'sí' if f['cubre'] else 'no'} |" for f in filas]
    rep = proximo_reporte(simbolo, pd.Timestamp(cierres.index[-1].date()))
    if rep:
        faltan = np.busday_count(cierres.index[-1].date(), rep[1].date())
        t += ["", f"**Reporte de resultados:** el último fue el {rep[0]:%d/%m/%Y}; el próximo se espera hacia el {rep[1]:%d/%m/%Y} "
              f"(unas {faltan} sesiones). En ventanas con reporte el rango falló 1 de cada 4 veces (LAB-24)"
              + (": **está dentro del horizonte de 5 días; por precaución, usa como mucho la mitad del tamaño.**" if faltan <= 5 else ".")]
    from herramientas import vigilar_reportes
    senal = vigilar_reportes.activas(vigilar_reportes.leer()).get(simbolo)
    if senal:
        t += ["", (f"**Reacción fuerte a su reporte del {senal['reporte']}:** {_pct(senal['reaccion'], True)} frente a SPY. "
              f"La regla de deriva diría {'abrir al alza' if senal['senal'] > 0 else 'evitar o vender'} 20 sesiones, pero está "
              "**en observación, no validada** (LAB-27 no pasó; LAB-28 la mide solo con reportes futuros).")]
    t += ["", f"**Confianza {nivel}.**" + ("" if not razones else " " + " ".join(r[0].upper() + r[1:] + "." for r in razones)), "",
          "## Qué haría y por qué", ""]
    if not filas:
        t.append("- Nada todavía: falta historia o barras en vivo para estimar el riesgo.")
    else:
        corto = next(f for f in filas if f["horizonte"] == "2 horas")
        semana = filas[-1]
        cubre = [f["horizonte"] for f in filas if f["cubre"]]
        if corto["cubre"]:
            t.append(f"- **A 2 horas** la subida histórica media ({1e4 * corto['ventaja']:.1f} pb) supera el costo ({1e4 * c:.1f} pb), "
                     "pero eso es la tendencia de años pasados, no una señal de dirección para estas dos horas: "
                     "no basta para entrar y salir.")
        else:
            t.append(f"- **Operar a 2 horas no conviene:** la ganancia esperada ({1e4 * corto['ventaja']:.2f} pb) no cubre el costo "
                     f"de entrar y salir ({1e4 * c:.1f} pb). Sin una señal de dirección validada, operar seguido solo regala el spread.")
        if not activos.es_cripto(simbolo) and simbolo not in pdx.ACTIVOS:
            t.append("- **Ojo con la subida histórica de una empresa elegida:** la elegimos sabiendo que subió mucho hasta 2024, "
                     "así que su media pasada exagera lo que cabe esperar.")
        if cubre:
            t.append(f"- **Mantener sí puede compensar:** la subida histórica media cubre el costo a {', '.join(cubre)}. Eso favorece "
                     f"quedarse días, no entrar y salir. Como máximo {_pct(semana['tamano'])} de la cuenta a 5 días, para que "
                     f"un escenario malo (5 %) cueste cerca de {_pct(semana['perdida'])}.")
        else:
            t.append("- **Ni siquiera a 5 días** la subida histórica media cubre el costo: no es un buen activo para operar ahora.")
        t.append("- **Lo que haría cambiar esto:** que el diario en vivo muestre una ventaja de dirección mayor que el costo, "
                 "o que la volatilidad suba (el tamaño máximo bajaría solo).")
    t += ["", "Simulación: el agente no envía órdenes. La historia hasta 2024 solo calibra la forma del riesgo."]
    return "\n".join(t) + "\n", cierres, filas


def generar(simbolo: str) -> str:
    barras, cot = descargar_vivo(simbolo)
    texto, cierres, filas = ficha(simbolo, barras, cot, calibracion(simbolo))
    SALIDA.mkdir(parents=True, exist_ok=True)
    nombre = simbolo.replace("/", "_")
    if len(cierres) > 1:
        grafico(simbolo, cierres, filas, SALIDA / f"{nombre}.png")
    (SALIDA / f"{nombre}.md").write_text(texto, encoding="utf-8")
    return texto


def todas() -> None:
    """Fichas de SPY y de toda la lista de seguimiento (la usa la rutina diaria); un fallo no frena a los demás."""
    for simbolo in ["SPY", *activos.LISTA]:
        try:
            generar(simbolo)
        except Exception as exc:  # noqa: BLE001
            print(f"ficha {simbolo}: {type(exc).__name__}: {exc}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    simbolo = (sys.argv[1] if len(sys.argv) > 1 else "SPY").upper()
    print(generar(simbolo))


if __name__ == "__main__":
    main()
