"""Pronóstico a dos horas en vivo, con diario de aciertos (salidas/intradia.jsonl, sin versionar).

Cada corrida descarga las barras de 15 minutos desde el inicio de la vigilancia (SIP, con retraso),
califica los pronósticos que ya vencieron y agrega los de todas las barras nuevas, cada uno usando
solo lo que se sabía al cierre de su barra (el σ del cierre anterior, el perfil y la calibración
hasta 2024). Así una sola corrida al final del día deja la evidencia de toda la sesión; con --ahora
imprime además el pronóstico de la última barra para decidir en el momento.
Uso: uv run python -m herramientas.intradia_vivo [--ahora]"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd

from herramientas import activos, descargar_cripto
from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from herramientas.lab25 import realizada
from herramientas.lab30 import ETF, mezcla
from probable import intradia, monitor, stooq
from probable import pronostico as pn
from probable.lab7 import fred

DIARIO = RAIZ / "salidas" / "intradia.jsonl"
CAL = RAIZ / "salidas" / "intradia_calibracion.npz"
RESUMEN = RAIZ / "coordinacion" / "Pronostico_intradia.md"
EXTRA = ["CPER", "FCX", "SCCO", "NVDA", "AAPL", "MSFT"]  # activos concretos (herramientas/activos.py)
CRIPTO = ["BTC/USD", "ETH/USD"]  # operan siempre: día UTC completo
ACCIONES = pdx.ACTIVOS + EXTRA
SIMBOLOS = ACCIONES + CRIPTO
VOL_PROPIA = set(pdx.VOL_PROPIA) | set(EXTRA)  # el VIX no describe su riesgo propio
PERDIDA = pn.PERDIDA_MAX * (intradia.BARRAS / 26 / pn.H) ** 0.5  # presupuesto semanal escalado a 2 horas


def calibracion() -> dict[str, dict]:
    """z y perfil por activo con las barras SIP 2016–2024 (se guarda en salidas/ para no recalcular)."""
    if CAL.exists():
        d = np.load(CAL, allow_pickle=True)["cal"].item()
        if set(d) >= set(SIMBOLOS):
            return d
    vix, salida = fred("VIXCLS"), {}
    for a in SIMBOLOS:
        archivo = (descargar_cripto.ruta(a) if a in CRIPTO
                   else RAIZ / "datos" / f"{a.lower()}_15m_sip_20160101_20250101.parquet")
        s = intradia.sesion(pd.read_parquet(archivo, columns=["timestamp", "close"]), cripto=a in CRIPTO)
        prf = intradia.perfil(s)
        if a in VOL_PROPIA and a not in CRIPTO:  # LAB-25: volatilidad realizada con las barras de 15 minutos
            sig = realizada(s)[1] / 100
        elif a in ETF:  # LAB-30: mitad VIX, mitad volatilidad realizada
            sig = mezcla(vix, realizada(s)[1]) / 100
        else:
            diarios = stooq.leer(a)["cierre"] if a in pdx.ACTIVOS else activos.cierres(a)
            sig = intradia.sigma_diaria(a, diarios, vix, VOL_PROPIA)
        t = intradia.tabla(s, sig, prf)
        salida[a] = {"z": t["z"].to_numpy(), "perfil": prf}
    CAL.parent.mkdir(exist_ok=True)
    np.savez(CAL, cal=np.array(salida, dtype=object))
    return salida


def descargar() -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    inicio = datetime.combine(monitor.INICIO_VIGILANCIA, datetime.min.time(), UTC)
    fin = datetime.now(UTC) - timedelta(minutes=20)
    if fin <= inicio:
        return pd.DataFrame(columns=["symbol", "timestamp", "close"])
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=ACCIONES, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                              start=inicio, end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    df = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    from alpaca.data.requests import CryptoBarsRequest
    _, cri = activos._clientes()
    cr = reintentar(lambda: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=CRIPTO, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                                                                   start=inicio, end=fin))).df.reset_index()
    df = pd.concat([df, cr], ignore_index=True)
    if not df.empty and pd.to_datetime(df["timestamp"]).min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    return df


def actualizar(diario: list[dict], barras: pd.DataFrame, vix: pd.Series, cal: dict[str, dict]) -> list[dict]:
    """Califica lo vencido y agrega los pronósticos de las barras nuevas (sin duplicar ni mirar adelante)."""
    hechos = {(p["inicio"], p["activo"]) for p in diario}
    for a in SIMBOLOS:
        b = barras.loc[barras["symbol"] == a] if "symbol" in barras else barras.iloc[0:0]
        if b.empty:
            continue
        s = intradia.sesion(b, cripto=a in CRIPTO).sort_values("inicio").reset_index(drop=True)
        ultima = 95 if a in CRIPTO else 25
        cierre_dia = s.groupby("fecha")["close"].last()
        if a in VOL_PROPIA and a not in CRIPTO:
            # LAB-25 (adoptado): varianza realizada. En vivo arranca con 5 días en vez de 20 para no esperar un mes;
            # ese arranque no se validó aparte: la escala aprendida y la confianza lo vigilan.
            sigma = (realizada(s, minimo=5)[1] / 100).shift(1)
        elif a in ETF:  # LAB-30 (adoptado): mitad VIX, mitad realizada; solo VIX hasta tener 5 días de realizada
            v = vix.reindex(cierre_dia.index).ffill()
            rv = realizada(s, minimo=5)[1].reindex(cierre_dia.index)
            sigma = (mezcla(v, rv).reindex(cierre_dia.index).fillna(v) / 100).shift(1)
        else:
            sigma = intradia.sigma_diaria(a, cierre_dia, vix.reindex(cierre_dia.index), VOL_PROPIA).shift(1)
        por_inicio = {str(x.inicio): i for i, x in s.iterrows()}
        z, prf = cal[a]["z"], cal[a]["perfil"]
        acum = prf.cumsum()
        vivos = np.array([p["resultado"]["r"] / p["s"] for p in diario if p["activo"] == a and "resultado" in p])
        k = pn.ajuste_aprendido(z, vivos)
        for _, x in s.iterrows():
            if x["franja"] + intradia.BARRAS > ultima or (str(x.inicio), a) in hechos or pd.isna(sigma.get(x["fecha"])):
                continue
            parte = float(acum.get(x["franja"] + intradia.BARRAS, 1.0) - acum.get(x["franja"], 0.0))
            esc = float(sigma[x["fecha"]]) * np.sqrt(parte / 252)
            q05, q50, q95 = (float(np.quantile(z, q)) * esc * k for q in pn.CUANTILES)
            ventaja = float(np.mean(z)) * esc * k  # deriva histórica: no hay señal de dirección validada
            entrar, porque = intradia.decidir(ventaja, a)
            diario.append({"inicio": str(x.inicio), "fecha": str(x["fecha"].date()), "activo": a, "cierre": float(x["close"]),
                           "s": esc, "ajuste": k, "p05": q05, "p50": q50, "p95": q95,
                           "p_caida": float(np.mean(z * esc * k < intradia.CAIDA)),
                           "tamano": 1.0 if q05 >= 0 else min(1.0, PERDIDA / -q05),
                           "ventaja": ventaja, "costo": float(intradia.costo_ida_vuelta(a)), "entrar": bool(entrar), "porque": porque})
        for p in diario:  # califica lo vencido, también lo recién agregado
            if p["activo"] == a and "resultado" not in p and p["inicio"] in por_inicio:
                i = por_inicio[p["inicio"]] + intradia.BARRAS
                if i < len(s) and s.at[i, "fecha"] == s.at[i - intradia.BARRAS, "fecha"]:
                    r = float(s.at[i, "close"] / p["cierre"] - 1)  # tipos de Python: el diario se guarda en JSON
                    p["resultado"] = {"r": r, "dentro": bool(p["p05"] <= r <= p["p95"]), "cayo": bool(r < intradia.CAIDA),
                                      "brier_caida": (p["p_caida"] - float(r < intradia.CAIDA)) ** 2}
    return diario


def agregados(diario: list[dict]) -> dict:
    cal = [p for p in diario if "resultado" in p]
    if not cal:
        return {"pronosticos": len(diario), "calificados": 0}
    return {"pronosticos": len(diario), "calificados": len(cal),
            "cobertura_5_95": float(np.mean([p["resultado"]["dentro"] for p in cal])),
            "caidas_mas_1": float(np.mean([p["resultado"]["cayo"] for p in cal])),
            "brier_caida": float(np.mean([p["resultado"]["brier_caida"] for p in cal]))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    diario = [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []
    try:
        barras = descargar()
        vix = pdx.vix_vivo()
    except ValueError:
        barras, vix = pd.DataFrame(), pd.Series(dtype=float)
    if not barras.empty:
        diario = actualizar(diario, barras, vix, calibracion())
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in diario), encoding="utf-8")
    ag = agregados(diario)
    RESUMEN.write_text("\n".join(["# Pronóstico a dos horas: diario de aciertos (agregados)", "",
                                  "Generado por `herramientas/intradia_vivo.py`. Solo agregados; los pronósticos viven en `salidas/`.", "",
                                  *[f"- {k}: {round(v, 4) if isinstance(v, float) else v}" for k, v in ag.items()], ""]),
                       encoding="utf-8")
    if "--ahora" in sys.argv and diario:
        ultimo = max(p["inicio"] for p in diario)
        for p in sorted((p for p in diario if p["inicio"] == ultimo), key=lambda q: q["activo"]):
            print(f"{p['activo']}: próximas 2 h entre {100 * p['p05']:+.2f} % y {100 * p['p95']:+.2f} %; "
                  f"P(caer > 1 %) {100 * p['p_caida']:.1f} %; tamaño máx. {100 * p['tamano']:.0f} %; "
                  f"{'entrar' if p['entrar'] else 'no entrar'}: {p['porque']}")
    print(ag)


if __name__ == "__main__":
    main()
