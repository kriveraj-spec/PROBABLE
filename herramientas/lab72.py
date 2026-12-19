"""LAB-72: gráficos a 1 minuto, operaciones de 1 a 15 minutos (protocolo en investigacion/LAB72.md).
Uso: uv run python -m herramientas.lab72 CARPETA_DATOS"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab39 import bootstrap
from herramientas.lab45 import holm
from probable import minutos as mn

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB72_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab72_resumen.json"
SIMBOLOS = ("SPY", "QQQ", "IWM", "NVDA", "AAPL", "MSFT", "TSLA", "AMD")
ENTRENA, CALIBRA, JUICIO = ("2016-01-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
DISENO = ("2016-01-01", "2022-01-01")
CUANTIL = 0.99
PASO = 5  # en el entrenamiento se usa 1 de cada 5 minutos (las ventanas se solapan)
MIN_OPERACIONES = 1000
SEMILLA = 72


def descargar(simbolo: str, carpeta: Path) -> pd.DataFrame:
    destino = carpeta / f"{simbolo.lower()}_1m_sip_2016_2024.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []
    for anio in range(2016, 2025):
        pedido = StockBarsRequest(symbol_or_symbols=simbolo, timeframe=TimeFrame.Minute,
                                  start=datetime(anio, 1, 1, tzinfo=UTC), end=datetime(anio + 1, 1, 1, tzinfo=UTC),
                                  feed=DataFeed.SIP, adjustment=Adjustment.ALL)
        df = cliente.get_stock_bars(pedido).df.reset_index()
        t = pd.to_datetime(df.timestamp, utc=True).dt.tz_convert("America/New_York")
        k = t.dt.hour * 60 + t.dt.minute
        partes.append(df.loc[(k >= 570) & (k < 960)])
    b = pd.concat(partes, ignore_index=True)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]  # 2025+ sellado
    carpeta.mkdir(parents=True, exist_ok=True)
    b.to_parquet(destino, index=False)
    print(f"{simbolo}: {len(b)} velas de 1 minuto", flush=True)
    return b


def _tramo(fechas: np.ndarray, rango: tuple[str, str]) -> np.ndarray:
    a, z = date.fromisoformat(rango[0]), date.fromisoformat(rango[1])
    return np.array([(a <= d < z) for d in fechas])


def preparar(simbolo: str, carpeta: Path) -> tuple[mn.Panel, dict, dict, np.ndarray]:
    p = mn.panel(descargar(simbolo, carpeta), simbolo)
    f = mn.rasgos(p)
    y = {h: mn.futuro(p, h) for h in mn.HORIZONTES}
    return p, f, y, mn.costo(p, simbolo)


def acumular(dic: dict, clave, fechas: np.ndarray, x: np.ndarray, mascara: np.ndarray) -> None:
    """Suma y cuenta de x por fecha (para promedios diarios de todas las operaciones de todos los activos)."""
    filas = np.nonzero(mascara)
    d = dic.setdefault(clave, {})
    s = pd.Series(x[mascara]).groupby(fechas[filas[0]]).agg(["sum", "count"])
    for f, (a, b) in s.iterrows():
        v = d.setdefault(f, [0.0, 0])
        v[0] += a
        v[1] += int(b)


def diaria(d: dict, rango: tuple[str, str]) -> pd.Series:
    a, z = date.fromisoformat(rango[0]), date.fromisoformat(rango[1])
    s = pd.Series({f: v[0] / v[1] for f, v in d.items() if a <= f < z and v[1] > 0}).sort_index()
    return s


def total(d: dict, rango: tuple[str, str]) -> tuple[float, int]:
    a, z = date.fromisoformat(rango[0]), date.fromisoformat(rango[1])
    s = sum(v[0] for f, v in d.items() if a <= f < z)
    n = sum(v[1] for f, v in d.items() if a <= f < z)
    return (s / n if n else float("nan")), n


def main(carpeta_txt: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from sklearn.ensemble import HistGradientBoostingRegressor

    carpeta = Path(carpeta_txt)
    val = mn.valido()
    netos, brutos = {}, {}
    X, Y = {h: [] for h in mn.HORIZONTES}, {h: [] for h in mn.HORIZONTES}
    # Pasada 1: reglas y datos de entrenamiento del modelo
    for s in SIMBOLOS:
        p, f, y, cst = preparar(s, carpeta)
        for nombre, sen in mn.reglas(f).items():
            for h in mn.HORIZONTES:
                m = (sen != 0) & val & ~np.isnan(y[h]) & ~np.isnan(sen)
                acumular(netos, (nombre, h), p.fechas, sen * y[h] - cst, m)
                acumular(brutos, (nombre, h), p.fechas, sen * y[h], m)
        ent = _tramo(p.fechas, ENTRENA)
        F = np.stack([f[k] for k in mn.RASGOS], -1)
        sub = np.zeros(mn.MINUTOS, bool)
        sub[mn.MIRADA::PASO] = True
        for h in mn.HORIZONTES:
            m = ent[:, None] & sub[None, :] & ~np.isnan(y[h]) & np.isfinite(f["sig"])
            X[h].append(F[m])
            Y[h].append(np.clip(y[h][m] / f["sig"][m], -10, 10))
        print(f"{s}: pasada 1 lista ({len(p.fechas)} días)", flush=True)
    modelos = {}
    for h in mn.HORIZONTES:
        mod = HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=500,
                                            l2_regularization=1.0, random_state=SEMILLA)
        modelos[h] = mod.fit(np.concatenate(X[h]), np.concatenate(Y[h]))
    del X, Y
    # Pasada 2: predicción 2020–2024
    pred_net, pred_bru, umbrales = {}, {}, {}
    guardado = []
    for s in SIMBOLOS:
        p, f, y, cst = preparar(s, carpeta)
        tr = _tramo(p.fechas, (CALIBRA[0], JUICIO[1]))
        F = np.stack([f[k] for k in mn.RASGOS], -1)
        for h in mn.HORIZONTES:
            pr = np.full(p.c.shape, np.nan)
            m = tr[:, None] & val[None, :] & ~np.isnan(y[h]) & np.isfinite(f["sig"])
            pr[m] = modelos[h].predict(F[m])
            guardado.append((s, h, p.fechas, pr.astype(np.float32), y[h].astype(np.float32), cst.astype(np.float32)))
        print(f"{s}: pasada 2 lista", flush=True)
    for h in mn.HORIZONTES:
        cal = np.concatenate([np.abs(pr[_tramo(fe, CALIBRA)]).ravel() for s, hh, fe, pr, _, _ in guardado if hh == h])
        umbrales[h] = float(np.nanquantile(cal, CUANTIL))
    for s, h, fe, pr, yy, cst in guardado:
        m = np.abs(pr) >= umbrales[h]
        acumular(pred_net, h, fe, np.sign(pr) * yy - cst, m & ~np.isnan(yy))
        acumular(pred_bru, h, fe, np.sign(pr) * yy, m & ~np.isnan(yy))
    # Elección en diseño / calibración y juicio único en 2022–2024
    tabla = []
    for k, d in netos.items():
        mdis, ndis = total(d, DISENO)
        mj, nj = total(d, JUICIO)
        tabla.append((k, mdis, ndis, total(brutos[k], DISENO)[0], mj, nj, total(brutos[k], JUICIO)[0]))
    elegibles = [t for t in tabla if t[2] >= MIN_OPERACIONES]
    mejor = max(elegibles, key=lambda t: t[1])
    h1 = bootstrap(diaria(netos[mejor[0]], JUICIO).to_numpy(), semilla=SEMILLA)
    h_mod = max(mn.HORIZONTES, key=lambda h: total(pred_net[h], CALIBRA)[0] if h in pred_net else -1)
    h2 = bootstrap(diaria(pred_net[h_mod], JUICIO).to_numpy(), semilla=SEMILLA) if h_mod in pred_net else None
    pasa1 = total(netos[mejor[0]], JUICIO)[1] >= 200
    ps = {"H1": h1["p"] if h1["media"] > 0 else 1.0, "H2": (h2["p"] if h2 and h2["media"] > 0 else 1.0)}
    pasa = holm(ps)  # Holm sobre H1 y H2 al 5 %
    pasa["H1"] = pasa["H1"] and pasa1
    if h2 is not None:
        pasa["H2"] = pasa["H2"] and total(pred_net[h_mod], JUICIO)[1] >= 200
    txt = ["# LAB-72 · resultados", "",
           "Generado por `herramientas/lab72.py` con el protocolo de `investigacion/LAB72.md` (fusionado antes de la corrida).",
           (f"Velas de 1 minuto SIP 2016–2024 de {', '.join(SIMBOLOS)}. Entrada en la apertura de la vela siguiente, salida al cierre "
           "de la vela k+h. Netos de spread y 1 pb de deslizamiento por lado. Media por operación en pb."), "",
           "## Veredicto", "",
           (f"- **H1 mejor regla (elegida en 2016–21): {mejor[0][0]} a {mejor[0][1]} min** → 2022–24 {1e4 * h1['media']:+.2f} pb/operación "
           f"(media diaria), p {h1['p']:.3f}, {mejor[5]} operaciones: **{'PASA' if pasa['H1'] else 'no pasa'}**")]
    if h2 is not None:
        txt.append(f"- **H2 modelo de gradiente (horizonte {h_mod} min, elegido en 2020–21; umbral |predicción| ≥ cuantil 99 %)** → "
                   f"2022–24 {1e4 * h2['media']:+.2f} pb/operación, p {h2['p']:.3f}, {total(pred_net[h_mod], JUICIO)[1]} operaciones: "
                   f"**{'PASA' if pasa['H2'] else 'no pasa'}**")
    txt += ["", "## Las 30 reglas × horizonte (descriptivo)", "",
            "| regla | min | 2016–21 neto | bruto | operaciones | 2022–24 neto | bruto | operaciones |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, mdis, ndis, bdis, mj, nj, bj in sorted(tabla, key=lambda t: -t[1]):
        txt.append(f"| {k[0]} | {k[1]} | {1e4 * mdis:+.2f} | {1e4 * bdis:+.2f} | {ndis} | {1e4 * mj:+.2f} | {1e4 * bj:+.2f} | {nj} |")
    txt += ["", "## Modelo por horizonte (descriptivo)", "", "| min | umbral (σ) | 2020–21 neto | bruto | 2022–24 neto | bruto | operaciones |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for h in mn.HORIZONTES:
        if h in pred_net:
            txt.append(f"| {h} | {umbrales[h]:.3f} | {1e4 * total(pred_net[h], CALIBRA)[0]:+.2f} | {1e4 * total(pred_bru[h], CALIBRA)[0]:+.2f} | "
                       f"{1e4 * total(pred_net[h], JUICIO)[0]:+.2f} | {1e4 * total(pred_bru[h], JUICIO)[0]:+.2f} | {total(pred_net[h], JUICIO)[1]} |")
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.parent.mkdir(exist_ok=True)
    RESUMEN.write_text(json.dumps({"mejor_regla": list(mejor[0]), "h1": h1, "h_modelo": h_mod, "h2": h2, "pasa": pasa,
                                   "umbrales": umbrales}, indent=1, default=str), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
