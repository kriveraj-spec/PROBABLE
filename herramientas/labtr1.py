"""LAB-TR1: ¿todos los indicadores juntos saben cuál activo es mejor, aunque no sepan si sube? (investigacion/LAB_TR1.md).

Cada semana, 16 lecturas de gráfico de 49 industrias se ordenan entre sí y un modelo que solo vio el pasado elige las 5
mejores. Se comparan con tener las 49 por igual. Datos: Kenneth French, gratis. 2025+ sellado. No opera.
Uso: uv run python -m herramientas.labtr1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab76 import permutacion
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_TR1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labtr1_resumen.json"
DESDE = pd.Timestamp("1949-01-01")
PRUEBA, RECIENTE, FIN = date(1975, 1, 1), date(2010, 1, 1), date(2025, 1, 1)
CUANTAS = 5
COSTO = 0.0010  # ida y vuelta de la parte de la cartera que se cambia
MIN_ACTIVOS = 20


def _ema(x: pd.DataFrame, n: int) -> pd.DataFrame:
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def lecturas(c: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """16 lecturas clásicas con cierres hasta ese día. Mayor = más alcista en su versión de tendencia."""
    r, d = c.pct_change(fill_method=None), c.diff()
    vol = r.rolling(20, min_periods=20).std()
    f = {f"subida_{n}": c / c.shift(n) - 1 for n in (5, 20, 60, 120)}
    f["subida_12m_sin_ultimo_mes"] = c.shift(20) / c.shift(250) - 1
    f |= {f"sobre_media_{n}": c / c.rolling(n, min_periods=n).mean() - 1 for n in (10, 50, 200)}
    f["media_50_200"] = c.rolling(50, min_periods=50).mean() / c.rolling(200, min_periods=200).mean() - 1
    macd = _ema(c, 12) - _ema(c, 26)
    f["macd"] = (macd - _ema(macd, 9)) / c
    sube = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    baja = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    f["rsi_14"] = sube / (sube + baja)
    f["bollinger_20"] = (c - c.rolling(20, min_periods=20).mean()) / c.rolling(20, min_periods=20).std()
    for n in (20, 250):
        lo, hi = c.rolling(n, min_periods=n).min(), c.rolling(n, min_periods=n).max()
        f[f"lugar_en_rango_{n}"] = (c - lo) / (hi - lo)
    f["calma"] = -vol
    f["calma_nueva"] = -vol / r.rolling(250, min_periods=250).std()
    return f


def semanas(ses: pd.DatetimeIndex) -> np.ndarray:
    """Posición de la última sesión de cada semana (ahí se decide; se entra al cierre siguiente)."""
    lunes = (ses - pd.to_timedelta(ses.weekday, unit="D")).to_numpy()
    k = np.flatnonzero(lunes[1:] != lunes[:-1])
    return k[k + 1 < len(ses)]


def preparar(c: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str], pd.DatetimeIndex, pd.DatetimeIndex]:
    """X (semana × activo × lectura, ordenadas entre −0,5 y 0,5), rendimiento siguiente, qué activos valen y fechas."""
    k = semanas(c.index)
    ent = k + 1
    k, ent, sal = k[:-1], ent[:-1], ent[1:]
    f = lecturas(c)
    crudo = np.stack([x.to_numpy()[k] for x in f.values()], axis=2)
    p = c.to_numpy()
    y = p[sal] / p[ent] - 1
    vale = np.isfinite(crudo).all(axis=2)  # solo lo que se sabe al decidir
    X = np.zeros_like(crudo)
    for j in range(crudo.shape[2]):
        rk = pd.DataFrame(np.where(vale, crudo[:, :, j], np.nan)).rank(axis=1, pct=True).to_numpy()
        X[:, :, j] = np.where(vale, rk - np.nanmean(np.where(vale, rk, np.nan), axis=1, keepdims=True) if vale.any() else 0, 0)
    return X, np.nan_to_num(y), vale, list(f), c.index[ent], c.index[sal]


def aprender(X: np.ndarray, y: np.ndarray, vale: np.ndarray) -> np.ndarray:
    """Regresión con freno: lo que rinde cada lectura frente al promedio de la semana."""
    n = vale.sum(axis=1, keepdims=True).clip(min=1)
    e = np.where(vale, y - (y * vale).sum(axis=1, keepdims=True) / n, 0.0)
    a, b = X[vale], e[vale]
    return np.linalg.solve(a.T @ a + len(X) * np.eye(X.shape[2]), a.T @ b)


def elegir(nota: np.ndarray, vale: np.ndarray, cuantas: int = CUANTAS) -> np.ndarray:
    """Pesos: las mejores por igual."""
    orden = np.argsort(-np.where(vale, nota, -np.inf), axis=1, kind="stable")[:, :cuantas]
    w = np.zeros(nota.shape)
    np.put_along_axis(w, orden, 1 / cuantas, axis=1)
    return w * (vale.sum(axis=1) >= MIN_ACTIVOS)[:, None]


def cartera(w: np.ndarray, y: np.ndarray, vale: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Exceso semanal sobre tener todos por igual: neto del costo de lo que cambia, y bruto."""
    cambio = np.abs(np.diff(w, axis=0, prepend=0 * w[:1])).sum(axis=1) / 2
    bruto = (w * y).sum(axis=1) - (y * vale).sum(axis=1) / vale.sum(axis=1).clip(min=1)
    return bruto - COSTO * cambio, bruto


def estudio(c: pd.DataFrame, prueba: date = PRUEBA) -> dict:
    X, y, vale, nombres, ent, sal = preparar(c)
    nota, pesos = np.zeros(y.shape), {}
    for a in range(prueba.year, c.index[-1].year + 1):
        sabe = np.asarray(sal < pd.Timestamp(a, 1, 1)) & (vale.sum(axis=1) >= MIN_ACTIVOS)
        b = aprender(X[sabe], y[sabe], vale[sabe])
        este = np.asarray(ent.year == a)
        nota[este], pesos[a] = X[este] @ b, b
    va = np.asarray((ent >= pd.Timestamp(prueba)) & (ent < pd.Timestamp(FIN)))
    fechas = np.array([d.date() for d in ent])
    impulso = X[:, :, nombres.index("subida_12m_sin_ultimo_mes")]
    series = {n: cartera(elegir(z[va], vale[va]), y[va], vale[va]) for n, z in (("todo_junto", nota), ("solo_12_meses", impulso))}
    fv = fechas[va]

    def medir(g: np.ndarray, cual: np.ndarray) -> dict:
        x = g[cual]
        return {"semanas": len(x), "pb": round(1e4 * float(x.mean()), 2), "error_pb": round(1e4 * float(x.std(ddof=1)) / len(x) ** 0.5, 2),
                "gana_%": round(100 * float((x > 0).mean()), 1), "p": round(permutacion(list(fv[cual]), x), 5)}
    tramos = {"1975–2024": fv >= prueba, "1975–1999": fv < date(2000, 1, 1),
              "2000–2009": (fv >= date(2000, 1, 1)) & (fv < RECIENTE), "2010–2024": fv >= RECIENTE}
    out = {n: {"neto": {t: medir(s[0], m) for t, m in tramos.items() if m.sum() > 50},
               "bruto": {t: medir(s[1], m) for t, m in tramos.items() if m.sum() > 50}} for n, s in series.items()}
    out["ventaja_sobre_12_meses"] = {t: medir(series["todo_junto"][0] - series["solo_12_meses"][0], m) for t, m in tramos.items() if m.sum() > 50}
    out["pesos_ultimo"] = {n: round(1e4 * float(b), 2) for n, b in zip(nombres, pesos[max(pesos)], strict=True)}
    t = out["todo_junto"]["neto"]
    out["pasa"] = bool(all(x in t and t[x]["pb"] > 0 and t[x]["p"] < 0.05 for x in ("1975–2024", "2010–2024")))
    return out


def informe(r: dict) -> str:
    t = ["# LAB-TR1 · resultados: ¿los indicadores saben cuál activo es mejor?", "",
         "Protocolo: `investigacion/LAB_TR1.md`. Generado por `herramientas/labtr1.py`.", "",
         f"**{'PASA' if r['pasa'] else 'NO PASA'}.** Exceso semanal de las 5 industrias elegidas sobre tener las 49 por igual.", "",
         "| regla | tramo | semanas | sin costo, pb | con costo, pb | error | semanas ganadas | p |", "|---|---|---|---|---|---|---|---|"]
    for n, q in (("todo_junto", "16 lecturas juntas"), ("solo_12_meses", "solo la subida de 12 meses")):
        for k, x in r[n]["neto"].items():
            t.append(f"| {q} | {k} | {x['semanas']:,} | {r[n]['bruto'][k]['pb']:+.2f} | {x['pb']:+.2f} | {x['error_pb']:.2f} | {x['gana_%']} % | {x['p']} |")
    t += ["", "## ¿Juntar todo le gana a la lectura más simple? (con costo)", ""]
    t += [f"- {k}: {x['pb']:+.2f} pb por semana, error {x['error_pb']:.2f}, p {x['p']}." for k, x in r["ventaja_sobre_12_meses"].items()]
    t += ["", "## Cuánto pesa cada lectura al final (pb por semana entre la peor y la mejor industria)", ""]
    t += [f"- {n}: {b:+.1f}" for n, b in sorted(r["pesos_ultimo"].items(), key=lambda z: -abs(z[1]))]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    d = ml._french(datos / "memoria_larga", "I49", DESDE)
    # Una industria sin dato no tiene precio: queda fuera hasta volver a juntar su historia.
    c = (1 + d.fillna(0)).cumprod().where(d.notna())
    r = estudio(c)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
