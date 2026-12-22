"""LAB-78 · replay ciego diario de 24 estrategias de gráficos en 79 activos (protocolo en investigacion/LAB78.md).

Revive 2016–2024 día por día sin mirar adelante: cada cierre cada estrategia dice sube/baja/nada en cada activo
(`probable.estrategias_diarias`) y un «jurado que aprende» apuesta solo con lo que ya se resolvió. La elección de la
configuración del jurado se hace con 2016–2021; 2022–2024 solo verifica, una vez. 2025–2026 sellado (`lab65.barras`).

Uso: uv run python -m herramientas.lab78 datos
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab65, lab76
from probable import estrategias_diarias as ed

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB78_resultados.md"
HISTORIA = RAIZ / "calibraciones" / "graficos_diario_historia.json"
APRENDER = ("2016-01-01", "2021-12-31")
VERIFICAR = ("2022-01-01", "2024-12-31")
VIDAS = (20, 60, 250)  # vida media (sesiones) de la memoria de aciertos de cada estrategia
MARGENES = (0.0, 0.005, 0.01, 0.02)  # cuánto sobre 50 % debe ir una estrategia para votar
ALCANCES = ("global", "activo")  # memoria común a todos los activos o una por activo
MIN_VOTOS = 30  # resultados vistos antes de que una estrategia pueda votar


def panel(barras: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str], list[date]]:
    """Señales S[t, a, k], rendimiento al día siguiente R[t, a] y costo C[a], alineados por fecha."""
    b = barras.copy()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)
    fechas = sorted(b.fecha.unique())
    activos = sorted(b.symbol.unique())
    est = list(ed.ESTRATEGIAS)
    S = np.zeros((len(fechas), len(activos), len(est)), dtype=np.int8)
    R = np.full((len(fechas), len(activos)), np.nan)
    pos = {f: i for i, f in enumerate(fechas)}
    for j, a in enumerate(activos):
        x = b.loc[b.symbol == a].set_index("fecha").sort_index()
        if len(x) < 260:
            continue
        s = ed.senales(x)[est]
        idx = [pos[f] for f in x.index]
        S[idx, j, :] = s.to_numpy(dtype=np.int8)
        R[idx, j] = (x.close.shift(-1) / x.close - 1).to_numpy()
    C = np.array([lab39.costo(a) for a in activos])
    return S, R, C, activos, [pd.Timestamp(f).date() for f in fechas]


def jurado(S: np.ndarray, R: np.ndarray, vida: int, margen: float, alcance: str) -> np.ndarray:
    """Apuesta del jurado en cada (t, a): +1/−1/0. En t solo usa resultados de días ≤ t−1 (el de t−1 se conoce en t)."""
    T, A, K = S.shape
    lam = 0.5 ** (1 / vida)
    forma = (A, K) if alcance == "activo" else (K,)
    ok, n = np.zeros(forma), np.zeros(forma)
    apuesta = np.zeros((T, A), dtype=np.int8)
    for t in range(T):
        if t >= 1:  # aprende del resultado de ayer (se conoce al cierre de hoy, antes de votar)
            s, r = S[t - 1].astype(float), R[t - 1]
            vale = (s != 0) & np.isfinite(r)[:, None]
            acierto = (np.sign(np.nan_to_num(r))[:, None] == s) & vale
            if alcance == "activo":
                ok, n = ok * lam + acierto, n * lam + vale
            else:
                ok, n = ok * lam + acierto.sum(0), n * lam + vale.sum(0)
        tasa = np.where(n > 0, ok / np.maximum(n, 1e-9), 0.5)
        peso = np.where((n >= MIN_VOTOS) & (tasa > 0.5 + margen), tasa - 0.5, 0.0)
        voto = (S[t] * (peso if alcance == "activo" else peso[None, :])).sum(1)
        apuesta[t] = np.sign(voto).astype(np.int8)
    return apuesta


def medir(ap: np.ndarray, R: np.ndarray, C: np.ndarray, fechas: list[date], tramo: tuple[str, str]) -> dict:
    """Acierto y pb netos de las apuestas del tramo; costo solo cuando cambia la posición en ese activo."""
    m = np.array([tramo[0] <= f.isoformat() <= tramo[1] for f in fechas])
    p = ap.astype(float)
    entra = np.abs(np.diff(np.vstack([np.zeros((1, p.shape[1])), p]), axis=0))  # 1 = abrir/cerrar, 2 = dar vuelta
    sale = np.vstack([p[1:] == 0, np.ones((1, p.shape[1]), bool)]) & (p != 0)  # el cierre se carga al último día
    neto = p * np.nan_to_num(R) - (entra + sale) * C[None, :] / 2
    vale = (ap != 0) & np.isfinite(R) & m[:, None]
    if not vale.any():
        return {"apuestas": 0}
    t_idx, _ = np.nonzero(vale)
    g = neto[vale]
    r = R[vale]
    return {"apuestas": int(vale.sum()), "acierto_%": float(100 * np.mean(np.sign(r) == ap[vale])),
            "siempre_sube_%": float(100 * np.mean(r > 0)), "neto_pb": float(1e4 * g.mean()),
            "deriva_pb": float(1e4 * r.mean()), "sobre_deriva_pb": float(1e4 * (g - r).mean()),
            "p_neto": lab76.permutacion([fechas[i] for i in t_idx], g),
            "p_sobre_deriva": lab76.permutacion([fechas[i] for i in t_idx], g - r),
            "_fechas": [fechas[i] for i in t_idx], "_g": g, "_r": r}


def por_estrategia(S: np.ndarray, R: np.ndarray, fechas: list[date]) -> list[dict]:
    filas = []
    for k, e in enumerate(ed.ESTRATEGIAS):
        for tramo, (ini, fin) in (("2016–21", APRENDER), ("2022–24", VERIFICAR)):
            m = np.array([ini <= f.isoformat() <= fin for f in fechas])
            s = S[m, :, k].astype(float)
            r = R[m]
            vale = (s != 0) & np.isfinite(r)
            if not vale.any():
                continue
            filas.append({"estrategia": e, "tramo": tramo, "senales": int(vale.sum()),
                          "acierto_%": round(float(100 * np.mean(np.sign(r[vale]) == s[vale])), 2),
                          "siempre_sube_%": round(float(100 * np.mean(r[vale] > 0)), 2),
                          "bruto_pb": round(float(1e4 * np.mean(s[vale] * r[vale])), 2)})
    return filas


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    S, R, C, activos, fechas = panel(lab65.barras(Path(carpeta)))
    print(f"{len(activos)} activos, {len(fechas)} sesiones, {int((S != 0).sum()):,} opiniones", flush=True)
    tabla = por_estrategia(S, R, fechas)
    configs = []
    for vida in VIDAS:
        for margen in MARGENES:
            for alcance in ALCANCES:
                ap = jurado(S, R, vida, margen, alcance)
                a = medir(ap, R, C, fechas, APRENDER)
                configs.append({"vida": vida, "margen": margen, "alcance": alcance, "ap": ap,
                                **{k: v for k, v in a.items() if not k.startswith("_")}})
                print(f"vida {vida} margen {margen} {alcance}: {a.get('apuestas', 0):,} apuestas, "
                      f"{a.get('acierto_%', 0):.2f} %, sobre deriva {a.get('sobre_deriva_pb', 0):+.2f} pb", flush=True)
    elegida = max((c for c in configs if c.get("apuestas", 0) >= 1000), key=lambda c: c["sobre_deriva_pb"])
    v = medir(elegida["ap"], R, C, fechas, VERIFICAR)
    h1 = v.get("apuestas", 0) > 0 and v["neto_pb"] > 0 and v["sobre_deriva_pb"] > 0 \
        and v["p_neto"] < 0.05 and v["p_sobre_deriva"] < 0.05
    anual = {}
    for y in range(2022, 2025):
        a = medir(elegida["ap"], R, C, fechas, (f"{y}-01-01", f"{y}-12-31"))
        anual[y] = {k: round(val, 2) for k, val in a.items() if not k.startswith("_") and isinstance(val, float)}
    ver = {k: (round(val, 4) if isinstance(val, float) else val) for k, val in v.items() if not k.startswith("_")}
    resumen = {"elegida": {k: elegida[k] for k in ("vida", "margen", "alcance")},
               "aprender": {k: elegida[k] for k in ("apuestas", "acierto_%", "neto_pb", "sobre_deriva_pb")},
               "verificar": ver, "por_anio": anual, "pasa": bool(h1), "estrategias": tabla}
    HISTORIA.parent.mkdir(parents=True, exist_ok=True)
    HISTORIA.write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# LAB-78 · resultados (replay ciego diario de gráficos)", "",
         f"{len(activos)} activos, sesiones {fechas[0]} a {fechas[-1]}, {int((S != 0).sum()):,} opiniones de 24 estrategias.",
         "", "## Jurado que aprende (elegido con 2016–21)", "",
         (f"Configuración elegida: vida {elegida['vida']} sesiones, margen {elegida['margen']:.1%}, memoria "
         f"{elegida['alcance']}. En 2016–21: {elegida['apuestas']:,} apuestas, {elegida['acierto_%']:.2f} % de acierto, "
         f"{elegida['sobre_deriva_pb']:+.2f} pb sobre «siempre sube»."), "",
         (f"**Verificación 2022–24 (una vez):** {ver.get('apuestas', 0):,} apuestas, acierto {ver.get('acierto_%', 0):.2f} % "
         f"(siempre sube en esos días {ver.get('siempre_sube_%', 0):.2f} %), neto {ver.get('neto_pb', 0):+.2f} pb "
         f"(p {ver.get('p_neto', 1):.3f}), sobre deriva {ver.get('sobre_deriva_pb', 0):+.2f} pb "
         f"(p {ver.get('p_sobre_deriva', 1):.3f}). **{'PASA' if h1 else 'NO PASA'}.**"), "",
         "| año | apuestas | acierto % | neto pb | sobre deriva pb |", "|---|---|---|---|---|"]
    for y, a in anual.items():
        L.append(f"| {y} | {a.get('apuestas', '')} | {a.get('acierto_%', 0):.2f} | {a.get('neto_pb', 0):+.2f} | "
                 f"{a.get('sobre_deriva_pb', 0):+.2f} |")
    L += ["", "## Las 24 configuraciones del jurado en 2016–21", "", "| vida | margen | memoria | apuestas | acierto % | sobre deriva pb |",
          "|---|---|---|---|---|---|"]
    for c in configs:
        L.append(f"| {c['vida']} | {c['margen']:.1%} | {c['alcance']} | {c.get('apuestas', 0):,} | {c.get('acierto_%', 0):.2f} | "
                 f"{c.get('sobre_deriva_pb', 0):+.2f} |")
    L += ["", "## Cada estrategia sola (descriptivo, 1 día, bruto)", "",
          "| estrategia | tramo | señales | acierto % | siempre sube % | bruto pb |", "|---|---|---|---|---|---|"]
    for f in tabla:
        L.append(f"| {f['estrategia']} | {f['tramo']} | {f['senales']:,} | {f['acierto_%']:.2f} | {f['siempre_sube_%']:.2f} | "
                 f"{f['bruto_pb']:+.2f} |")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
