"""LAB-RG1: rango medido para los 79 activos (protocolo en investigacion/LAB_RG1.md). 2025+ sellado. No opera.
Uso: uv run python -m herramientas.labrg1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab76 import permutacion
from probable import rangos as rg

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_RG1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "rangos_79.json"
DISENO, PRUEBA = (date(2017, 7, 1), date(2022, 1, 1)), (date(2022, 1, 1), date(2025, 1, 1))
GLOBAL, MIN_DENTRO, MAX_COLA = (0.88, 0.92), 0.87, 0.08


def _tramo(x: pd.DataFrame, t: tuple[date, date]) -> pd.DataFrame:
    return x.loc[[t[0] <= d < t[1] for d in x.index]]


def estudio(c: pd.DataFrame) -> dict:
    s = {h: rg.escala(c, 20) for h in rg.PLAZOS}  # solo para poner los puntajes de todos en la misma unidad
    r = {h: rg.resultado(c, h) for h in rg.PLAZOS}

    def puntos(b: dict, h: int, t: tuple[date, date]) -> pd.Series:
        """Puntaje medio por día entre activos, en desviaciones del activo."""
        return _tramo(rg.perdida(r[h], b) / s[h], t).mean(axis=1).dropna()
    notas = {n: float(np.mean([puntos(rg.bandas(c, h, *v), h, DISENO).mean() / h**0.5 for h in rg.PLAZOS])) for n, v in rg.VERSIONES.items()}
    mejor = min(notas, key=notas.get)
    out = {"version": mejor, "diseno": {n: round(x, 5) for n, x in notas.items()}, "plazos": {}, "sirven": {}, "activos": {}}
    for h in rg.PLAZOS:
        b, fija = rg.bandas(c, h, *rg.VERSIONES[mejor]), rg.bandas_fijas(c, h)
        k, kf = ({n: _tramo(x, PRUEBA) for n, x in rg.cubre(r[h], y).items()} for y in (b, fija))
        d = (puntos(fija, h, PRUEBA) - puntos(b, h, PRUEBA)).dropna()
        dentro = float(np.nanmean(k["dentro"].to_numpy()))
        out["plazos"][str(h)] = {
            "dentro": round(dentro, 4), "bajo": round(float(np.nanmean(k["bajo"].to_numpy())), 4),
            "alto": round(float(np.nanmean(k["alto"].to_numpy())), 4), "dentro_vara": round(float(np.nanmean(kf["dentro"].to_numpy())), 4),
            "mejora_%": round(100 * float(d.mean() / puntos(fija, h, PRUEBA).mean()), 2), "p": round(permutacion(list(d.index), d.to_numpy()), 5),
            "por_anio": {str(a): round(float(np.nanmean(k["dentro"].loc[[x.year == a for x in k["dentro"].index]].to_numpy())), 4) for a in (2022, 2023, 2024)}}
        for a in c.columns:
            x = {n: float(k[n][a].mean()) for n in k}
            out["activos"].setdefault(a, {})[str(h)] = {n: round(v, 4) for n, v in x.items()}
            if x["dentro"] >= MIN_DENTRO and max(x["bajo"], x["alto"]) <= MAX_COLA:
                out["sirven"].setdefault(a, []).append(h)
    for x in out["plazos"].values():
        x["pasa"] = GLOBAL[0] <= x["dentro"] <= GLOBAL[1] and x["mejora_%"] > 0 and x["p"] < 0.05
    buenos = {int(h) for h, x in out["plazos"].items() if x["pasa"]}
    out["sirven"] = {a: v for a, hs in out["sirven"].items() if (v := [h for h in hs if h in buenos])}
    return out


def informe(r: dict) -> str:
    t = ["# LAB-RG1 · resultados: cuánto se puede mover cada activo", "",
         "Protocolo: `investigacion/LAB_RG1.md`. Generado por `herramientas/labrg1.py`. Prueba: 2022–2024.", "",
         f"Versión elegida con 2017–2021: **{r['version']}**.", "",
         "| sesiones | dentro (se prometió 90 %) | se pasó por abajo | por arriba | vara fija | mejora del puntaje | p | 2022 / 2023 / 2024 | ¿pasa? |",
         "|---|---|---|---|---|---|---|---|---|"]
    for h, x in r["plazos"].items():
        t.append(f"| {h} | {100 * x['dentro']:.1f} % | {100 * x['bajo']:.1f} % | {100 * x['alto']:.1f} % | {100 * x['dentro_vara']:.1f} % | "
                 f"{x['mejora_%']:+.1f} % | {x['p']} | {' / '.join(f'{100 * v:.1f}' for v in x['por_anio'].values())} | {'sí' if x['pasa'] else 'no'} |")
    n = len(r["activos"])
    t += ["", f"Activos que se pueden usar: {', '.join(f'{sum(h in v for v in r["sirven"].values())} de {n} a {h}' for h in rg.PLAZOS)} sesiones.", ""]
    for h in rg.PLAZOS:
        fuera = [f"{a} ({100 * x[str(h)]['dentro']:.0f} %)" for a, x in r["activos"].items() if h not in r["sirven"].get(a, [])]
        t.append(f"- Sin rango a {h}: {', '.join(fuera) or 'ninguno'}.")
    return "\n".join(t) + "\n"


def cierres(barras: pd.DataFrame) -> pd.DataFrame:
    f = pd.to_datetime(barras.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    return barras.assign(fecha=f).pivot_table(index="fecha", columns="symbol", values="close").sort_index()


def main() -> None:
    from herramientas import lab65
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(cierres(lab65.barras(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))))
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
