"""LAB-79 · aprender CUÁNDO apostar (y cuándo abstenerse) para subir el acierto (protocolo en investigacion/LAB79.md).

Pedido de Rivera (22-dic-2026): «que PROBABLE tenga el objetivo de subir ese porcentaje de acierto». Un modelo
estima, con lo visto hasta el cierre de hoy, la probabilidad de que mañana el activo suba; solo se apuesta cuando
esa probabilidad se aleja de 50 % más que un umbral. Reentrena cada enero solo con años anteriores (ciego). El
umbral se elige con 2018–2021; 2022–2024 verifica una vez; 2025–2026 sellado.

Uso: uv run python -m herramientas.lab79 datos
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab65, lab76, lab78
from probable import dias
from probable import estrategias_diarias as ed

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB79_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab79_resumen.json"
UMBRALES = (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10)
MIN_COBERTURA = 0.02  # el umbral elegido debe apostar en ≥ 2 % de las oportunidades (≈ 3.000 apuestas al año)
ELEGIR = (2018, 2021)
VERIFICAR = (2022, 2024)
MIN_ENTRENO = 10000  # casos mínimos para entrenar un año


def matrices(barras: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str], list[date], list[str]]:
    """X[t, a, k] (rasgos de `probable.dias` + 24 estrategias + día de la semana), R[t, a] cierre→cierre, costo."""
    S, R, C, activos, fechas = lab78.panel(barras)
    x = dias.tabla(barras)
    x["fecha"] = pd.to_datetime(x.fecha).dt.date
    pos_f = {f: i for i, f in enumerate(fechas)}
    pos_a = {a: j for j, a in enumerate(activos)}
    F = np.full((len(fechas), len(activos), len(dias.RASGOS)), np.nan)
    ti = x.fecha.map(pos_f)
    aj = x.activo.map(pos_a)
    ok = ti.notna() & aj.notna()
    F[ti[ok].astype(int), aj[ok].astype(int), :] = x.loc[ok, dias.RASGOS].to_numpy(float)
    dow = np.array([f.weekday() for f in fechas], float)[:, None, None] * np.ones((1, len(activos), 1))
    X = np.concatenate([F, S.astype(float), dow], axis=2)
    nombres = [*dias.RASGOS, *ed.ESTRATEGIAS, "dia_semana"]
    return X, R, C, activos, fechas, nombres


def probabilidades(X: np.ndarray, R: np.ndarray, fechas: list[date]) -> np.ndarray:
    """P(sube mañana) para cada (t, a), con un modelo reentrenado cada año solo con años anteriores."""
    from sklearn.ensemble import HistGradientBoostingClassifier

    T, A, _K = X.shape
    P = np.full((T, A), np.nan)
    anios = np.array([f.year for f in fechas])
    vale = np.isfinite(R) & np.isfinite(X).all(axis=2) & (np.abs(X[:, :, len(dias.RASGOS):-1]).sum(axis=2) > 0)
    for y in range(ELEGIR[0], VERIFICAR[1] + 1):
        # Entrenar con años < y, dejando fuera el último día del año anterior (su resultado cae en y).
        tr = (anios < y)[:, None] & vale
        tr[np.nonzero(anios < y)[0][-1:], :] = False
        te = (anios == y)[:, None] & vale
        if tr.sum() < MIN_ENTRENO or not te.any():
            continue
        mod = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                             min_samples_leaf=min(2000, max(20, int(tr.sum()) // 50)), l2_regularization=1.0, random_state=20261222)
        mod.fit(X[tr], (R[tr] > 0).astype(int))
        P[te] = mod.predict_proba(X[te])[:, 1]
        print(f"{y}: entrenó con {int(tr.sum()):,} casos, predijo {int(te.sum()):,}", flush=True)
    return P


def apuestas(P: np.ndarray, u: float) -> np.ndarray:
    d = np.zeros(P.shape, dtype=np.int8)
    d[P > 0.5 + u] = 1
    d[P < 0.5 - u] = -1
    return d


def medir(d: np.ndarray, R: np.ndarray, C: np.ndarray, fechas: list[date], anios: tuple[int, int]) -> dict:
    """Acierto de las apuestas frente a la tasa base del mismo tramo (todas las oportunidades con predicción)."""
    m = np.array([anios[0] <= f.year <= anios[1] for f in fechas])[:, None] & np.isfinite(R)
    base_sube = float(np.mean(R[m] > 0)) if m.any() else np.nan
    v = m & (d != 0)
    if not v.any():
        return {"apuestas": 0, "base_sube_%": 100 * base_sube}
    t_idx, a_idx = np.nonzero(v)
    dd, rr = d[v].astype(float), R[v]
    acierto = (np.sign(rr) == dd).astype(float)
    esperado = np.where(dd > 0, base_sube, 1 - base_sube)  # lo que acertaría apostar ese lado sin elegir el día
    neto = dd * rr - C[a_idx]  # ida y vuelta cada día (conservador)
    f = [fechas[i] for i in t_idx]
    return {"apuestas": int(v.sum()), "cobertura_%": 100 * float(v.sum() / m.sum()),
            "acierto_%": 100 * float(acierto.mean()), "esperado_%": 100 * float(esperado.mean()),
            "base_sube_%": 100 * base_sube, "sube_%": 100 * float(np.mean(dd > 0)),
            "extra_acierto_pp": 100 * float((acierto - esperado).mean()),
            "p_acierto": lab76.permutacion(f, acierto - esperado),
            "bruto_pb": 1e4 * float(np.mean(dd * rr)), "neto_pb": 1e4 * float(neto.mean()),
            "sobre_deriva_pb": 1e4 * float(np.mean(dd * rr - rr)), "p_neto": lab76.permutacion(f, neto)}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    X, R, C, activos, fechas, nombres = matrices(lab65.barras(Path(carpeta)))
    print(f"{len(activos)} activos, {len(fechas)} sesiones, {len(nombres)} rasgos", flush=True)
    P = probabilidades(X, R, fechas)
    filas = []
    for u in UMBRALES:
        e = medir(apuestas(P, u), R, C, fechas, ELEGIR)
        filas.append({"umbral": u, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in e.items()}})
        print(f"umbral {u:.2f}: {e.get('apuestas', 0):,} apuestas, acierto {e.get('acierto_%', 0):.2f} % "
              f"(esperado {e.get('esperado_%', 0):.2f} %)", flush=True)
    validas = [f for f in filas if f.get("apuestas") and f["cobertura_%"] >= 100 * MIN_COBERTURA]
    elegido = max(validas, key=lambda f: f["extra_acierto_pp"])
    d = apuestas(P, elegido["umbral"])
    v = medir(d, R, C, fechas, VERIFICAR)
    h1 = v.get("apuestas", 0) > 0 and v["extra_acierto_pp"] > 0 and v["p_acierto"] < 0.05 and v["acierto_%"] > 50
    h2 = v.get("apuestas", 0) > 0 and v["neto_pb"] > 0 and v["p_neto"] < 0.05
    anual = {y: {k: round(x, 2) if isinstance(x, float) else x for k, x in medir(d, R, C, fechas, (y, y)).items()}
             for y in range(ELEGIR[0], VERIFICAR[1] + 1)}
    vr = {k: round(x, 4) if isinstance(x, float) else x for k, x in v.items()}
    resumen = {"umbral": elegido["umbral"], "elegir": elegido, "verificar": vr, "por_anio": anual,
               "pasa_acierto": bool(h1), "pasa_dinero": bool(h2)}
    RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    RESUMEN.write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# LAB-79 · resultados (aprender cuándo apostar)", "",
         (f"{len(activos)} activos, {len(nombres)} rasgos (17 de precio y volumen, 24 estrategias de gráficos, día de la "
         "semana). Modelo reentrenado cada enero solo con años anteriores."), "",
         (f"Umbral elegido con 2018–21: apostar si la probabilidad se aleja más de {elegido['umbral']:.0%} de 50 % "
          f"({elegido['apuestas']:,} apuestas, {elegido['cobertura_%']:.1f} % de los casos, acierto {elegido['acierto_%']:.2f} % "
          f"frente a {elegido['esperado_%']:.2f} % esperado)."), "",
         (f"**Verificación 2022–24 (una vez):** {vr.get('apuestas', 0):,} apuestas ({vr.get('cobertura_%', 0):.1f} % de los "
          f"casos), acierto **{vr.get('acierto_%', 0):.2f} %** frente a {vr.get('esperado_%', 0):.2f} % que daría apostar lo "
          f"mismo sin elegir el día ({vr.get('extra_acierto_pp', 0):+.2f} puntos, p {vr.get('p_acierto', 1):.3f}). Dijo sube "
          f"el {vr.get('sube_%', 0):.0f} %. Neto {vr.get('neto_pb', 0):+.2f} pb por apuesta (p {vr.get('p_neto', 1):.3f}). "
          f"H1 acierto: **{'PASA' if h1 else 'NO PASA'}**. H2 dinero: **{'PASA' if h2 else 'NO PASA'}**."), "",
         "| año | apuestas | cobertura % | acierto % | esperado % | extra pp | neto pb |", "|---|---|---|---|---|---|---|"]
    for y, a in anual.items():
        L.append(f"| {y} | {a.get('apuestas', 0):,} | {a.get('cobertura_%', 0):.1f} | {a.get('acierto_%', 0):.2f} | "
                 f"{a.get('esperado_%', 0):.2f} | {a.get('extra_acierto_pp', 0):+.2f} | {a.get('neto_pb', 0):+.2f} |")
    L += ["", "## Umbrales en 2018–21", "", "| umbral | apuestas | cobertura % | acierto % | esperado % | extra pp |",
          "|---|---|---|---|---|---|"]
    for f in filas:
        L.append(f"| {f['umbral']:.2f} | {f.get('apuestas', 0):,} | {f.get('cobertura_%', 0):.1f} | {f.get('acierto_%', 0):.2f} | "
                 f"{f.get('esperado_%', 0):.2f} | {f.get('extra_acierto_pp', 0):+.2f} |")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:8]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
