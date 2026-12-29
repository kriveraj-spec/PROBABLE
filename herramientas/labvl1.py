"""LAB-VL1: buscar en 22 años y comprobar en 9, ¿ve ganancias más chicas sin dar falsas alarmas? (investigacion/LAB_VL1.md)

Uso: uv run python -m herramientas.labvl1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import stats

from herramientas import labpo1
from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml
from probable.dias import UNIVERSO

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labvl1.json"
INFORME = RAIZ / "investigacion" / "LAB_VL1_resultados.md"
ANTES, AHORA = (date(2022, 1, 1), date(2025, 1, 1)), ml.RECIENTE
MENOS_RUIDO = 0.65


def _en(tramo: tuple[date, date], f, *a):
    antes = labpo1.TRAMO
    labpo1.TRAMO = tramo
    try:
        return f(*a)
    finally:
        labpo1.TRAMO = antes


def _error_canasta(m: ex.Mercado, e: ex.Espec) -> tuple[float, int]:
    d, ent = labpo1._canasta(m, e, 0)
    return (1e4 * canastas.p_media(d, ent, e.dias)[1] if len(d) >= ex.N_MIN else float("nan")), len(d)


def comparar(m: ex.Mercado, antes: tuple[date, date], ahora: tuple[date, date], ideas: int, corridas: int, semilla: int) -> dict:
    """Las mismas ideas en los dos tramos: solo entran las que tienen casos suficientes en ambos (adenda 1)."""
    rng = np.random.default_rng(semilla)
    z = float(stats.norm.isf(labpo1.NIVEL))
    solas, cestas, casos, p = [], [], [], []
    for e in ex.sortear([a for a in UNIVERSO if a in m.cierres], rng, set(), 12 * ideas):
        par = [1e4 * _en(t, labpo1._g_sola, m, e)[1] for t in (antes, ahora)]
        if np.isfinite(par).all():
            solas.append(par)
        if len(solas) >= ideas:
            break
    for e in canastas.sortear(rng, set(), 12 * ideas):
        par = [_en(t, _error_canasta, m, e) for t in (antes, ahora)]
        if not np.isfinite([x[0] for x in par]).all():
            continue
        cestas.append([x[0] for x in par])
        casos.append([x[1] for x in par])
        for c in rng.integers(60, 700, corridas):
            x, en = _en(ahora, labpo1._canasta, m, e, int(c))
            if len(x) >= ex.N_MIN:
                p.append(canastas.p_media(x, en, e.dias)[0])
        if len(cestas) >= ideas:
            break
    solas, cestas, p = np.array(solas), np.array(cestas), np.array(p)
    out = {}
    for k, nombre in enumerate(("antes", "ahora")):
        a, b = solas[:, k], cestas[:, k]
        out[nombre] = {"error_sola_pb": round(float(np.median(a)), 1), "error_canasta_pb": round(float(np.median(b)), 1),
                       "necesita_sola_pb": round(float(np.median(a)) * z, 1), "necesita_canasta_pb": round(float(np.median(b)) * z, 1),
                       "casos_canasta": int(np.median(np.array(casos)[:, k])),
                       "detecta": {str(x): {"sola": round(float(np.mean(stats.norm.sf(z - x / a))), 3),
                                            "canasta": round(float(np.mean(stats.norm.sf(z - x / b))), 3)} for x in labpo1.PLANTADAS}}
    f = {str(k): round(float((p < k).mean()), 5) for k in (0.05, 0.01, 0.001, 0.0001)}
    out["ahora"] |= {"falsas": f, "pruebas_al_azar": len(p), "honrada": all(f[str(k)] <= v for k, v in labpo1.EXIGE.items())}
    return {**out, "ideas_solas": len(solas), "ideas_canasta": len(cestas),
            "razon_sola": round(out["ahora"]["error_sola_pb"] / out["antes"]["error_sola_pb"], 3),
            "razon_canasta": round(out["ahora"]["error_canasta_pb"] / out["antes"]["error_canasta_pb"], 3)}


def estudio(m: ex.Mercado, ideas: int = labpo1.IDEAS, corridas: int = labpo1.CORRIDAS) -> dict:
    r = comparar(m, ANTES, AHORA, ideas, corridas, labpo1.SEMILLA)
    r["adopta"] = bool(r["ahora"]["honrada"] and max(r["razon_sola"], r["razon_canasta"]) <= MENOS_RUIDO)
    return r


def texto(r: dict) -> str:
    a, b = r["antes"], r["ahora"]
    f = b["falsas"]
    filas = [f"| {n} | {a[k]} | {b[k]} |" for n, k in (("Error típico, un activo (pb)", "error_sola_pb"), ("Error típico, canasta (pb)", "error_canasta_pb"),
             ("Tendría que ganar, un activo (pb)", "necesita_sola_pb"), ("Tendría que ganar, canasta (pb)", "necesita_canasta_pb"))]
    filas += [f"| Detecta {k} pb con {n} | {100 * a['detecta'][k][c]:.0f} % | {100 * b['detecta'][k][c]:.0f} % |"
              for k in ("40", "80") for n, c in (("un activo", "sola"), ("canasta", "canasta"))]
    return "\n".join([
        "# LAB-VL1 · resultados", "", "Generado por `herramientas/labvl1.py`. No mira qué idea gana.", "",
        "| | Comprobar en 2022–24 | Comprobar en 2016–24 |", "|---|---:|---:|", *filas, "",
        (f"**Falsas alarmas** en {b['pruebas_al_azar']} pruebas donde no puede haber nada: {100 * f['0.05']:.1f} % bajo 0,05; "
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
