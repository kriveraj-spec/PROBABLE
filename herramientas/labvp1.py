"""LAB-VP1: que cada caso pese menos cuando el mercado está revuelto, ¿deja ver mejor las ganancias? (investigacion/LAB_VP1.md)

Uso: uv run python -m herramientas.labvp1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

from herramientas import labpo1
from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labvp1.json"
INFORME = RAIZ / "investigacion" / "LAB_VP1_resultados.md"
SEMILLA = 20261230
VENTANA, NORMAL, TOPE = 20, 756, 3.0
TRAMOS = {"2004–09": (date(2004, 1, 1), date(2010, 1, 1)), "2010–12": (date(2010, 1, 1), date(2013, 1, 1)),
          "2016–21": (date(2016, 1, 1), date(2022, 1, 1)), "2022–24": (date(2022, 1, 1), date(2025, 1, 1))}
CON_CRISIS = ("2004–09", "2016–21")
GANA_CRISIS, PIERDE_CALMA = 1.10, 0.98


def revuelto(m: ex.Mercado, activo: str) -> np.ndarray:
    """Por sesión: cuánto se separan entre sí los miembros en las últimas 20, contra lo normal de los tres años anteriores."""
    r = m.cierres[canastas.miembros(m, activo)].pct_change(fill_method=None)
    x = np.sqrt((r.std(axis=1) ** 2).rolling(VENTANA).mean())
    return (x / x.rolling(NORMAL, min_periods=250).median().shift(1)).to_numpy()


def pesos(m: ex.Mercado, activo: str, ent: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(peso, lo revuelto) de cada caso, con lo sabido la sesión anterior a la entrada."""
    s = revuelto(m, activo)[np.maximum(ent - 1, 0)]
    s = np.where(np.isfinite(s) & (s > 0), s, 1.0)
    return np.clip(1 / s, 1 / TOPE, TOPE), s


def _casos(m: ex.Mercado, e: ex.Espec, tramo, corrida: int = 0) -> tuple[np.ndarray, np.ndarray]:
    antes, labpo1.TRAMO = labpo1.TRAMO, tramo
    try:
        return labpo1._canasta(m, e, corrida)
    finally:
        labpo1.TRAMO = antes


def fuerza(m: ex.Mercado, e: ex.Espec, x: np.ndarray, ent: np.ndarray) -> tuple[float, float]:
    """Cuánto sube lo que se ve de una ganancia al pesar: si gana igual siempre, y si gana más cuando está revuelto."""
    w, s = pesos(m, e.activo, ent)
    sin, con = (canastas.p_media(v, ent, e.dias)[1] for v in (x, w * x))
    return (w.mean() / con) * sin, ((w * s).mean() / con) / (s.mean() / sin)


def estudio(m: ex.Mercado, ideas: int = labpo1.IDEAS, corridas: int = 5) -> dict:
    rng = np.random.default_rng(SEMILLA)
    r = {k: {"igual": [], "revuelto": []} for k in TRAMOS}
    p, hechas = {k: [] for k in TRAMOS}, 0
    for e in canastas.sortear(rng, set(), 12 * ideas):
        todos = {k: _casos(m, e, t) for k, t in TRAMOS.items()}
        if min(len(x) for x, _ in todos.values()) < ex.N_MIN:
            continue
        for k, (x, ent) in todos.items():
            a, b = fuerza(m, e, x, ent)
            r[k]["igual"].append(a)
            r[k]["revuelto"].append(b)
            for c in rng.integers(60, 700, corridas):
                y, en = _casos(m, e, TRAMOS[k], int(c))
                if len(y) >= ex.N_MIN:
                    p[k].append(canastas.p_media(pesos(m, e.activo, en)[0] * y, en, e.dias)[0])
        hechas += 1
        if hechas >= ideas:
            break
    out = {k: {n: round(float(np.median(v)), 3) for n, v in x.items()} for k, x in r.items()}
    for k, x in out.items():
        x["cumple"] = min(x["igual"], x["revuelto"]) >= (GANA_CRISIS if k in CON_CRISIS else PIERDE_CALMA)
    junto = np.concatenate([np.array(x) for x in p.values()])
    falsas = {str(k): round(float((junto < k).mean()), 5) for k in (0.05, 0.01, 0.001)}
    honrada = all(falsas[str(k)] <= v for k, v in labpo1.EXIGE.items())
    return {"ideas": hechas, "tramos": out, "falsas": falsas, "pruebas_al_azar": len(junto), "honrada": honrada,
            "adopta": bool(honrada and all(x["cumple"] for x in out.values()))}


def texto(r: dict) -> str:
    f = r["falsas"]
    return "\n".join([
        "# LAB-VP1 · resultados", "", f"Generado por `herramientas/labvp1.py`. {r['ideas']} canastas, las mismas en los cuatro tramos. No mira qué idea gana.", "",
        "1,00 es como hoy; 1,10 quiere decir que la misma ganancia se ve 10 % más clara.", "",
        "| Años | Si gana igual siempre | Si gana más cuando está revuelto | ¿Cumple? |", "|---|---:|---:|---|",
        *[f"| {k} | {x['igual']:.2f} | {x['revuelto']:.2f} | {'sí' if x['cumple'] else 'no'} |" for k, x in r["tramos"].items()], "",
        (f"**Falsas alarmas** en {r['pruebas_al_azar']} pruebas donde no puede haber nada: {100 * f['0.05']:.1f} % bajo 0,05; "
         f"{100 * f['0.01']:.2f} % bajo 0,01; {100 * f['0.001']:.3f} % bajo 0,001."), "",
        f"**{'Se adopta' if r['adopta'] else 'No se adopta'}.**", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(ml.mercado(Path(carpeta) / "memoria_larga"))
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
