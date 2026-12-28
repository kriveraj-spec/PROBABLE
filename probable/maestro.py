"""El maestro: explica por qué falló cada competidor de la liga en vivo y dice si su acierto es habilidad o solo el mercado.

Parte el acierto en tres: lo que sacaría diciendo «sube» la misma cantidad de veces al azar, lo que suma elegir el día y lo que suma
elegir el activo y la hora dentro del día. Cuenta sesiones, no apuestas: las del mismo día se mueven juntas. Función pura; no opera.
Protocolo de las predicciones del maestro: investigacion/MAESTRO.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

MIN_SESIONES = 20  # antes de esto nada de aquí es una conclusión


def ventanas(t: pd.DataFrame) -> pd.DataFrame:
    """Añade a la tabla de la liga lo que hizo el mercado (promedio de los activos en esa ventana) y lo propio de cada activo."""
    t = t.loc[np.isfinite(t.r)].copy()
    t["mercado"] = t.groupby("inicio").r.transform("mean")
    t["propio"] = t.r - t.mercado
    return t


def _esperado(x: pd.DataFrame) -> float:
    """Acierto de repartir al azar los mismos «sube» y «baja» entre estas ventanas."""
    dice, sube = (x.dir > 0).mean(), (x.r > 0).mean()
    baja = (x.r < 0).mean()
    return float(dice * sube + (1 - dice) * baja)


def explicar(t: pd.DataFrame, d: pd.Series) -> dict | None:
    """Diagnóstico de un competidor. `t` sale de `ventanas`; `d` son sus votos (−1, 0, 1) con el mismo índice."""
    d = d.reindex(t.index).fillna(0)
    x = t.loc[d != 0].assign(dir=d[d != 0])
    if x.empty:
        return None
    x["bien"] = (x.dir * x.r > 0).astype(float)
    dias = x.groupby("fecha")
    esperado_dia = pd.Series({f: _esperado(g) for f, g in dias})
    x["azar_dia"] = x.fecha.map(esperado_dia)
    mal = x.loc[x.bien == 0]
    azar = _esperado(x)
    # Error del acierto sobre el azar, por sesiones: lo que falta para llamarlo habilidad.
    suma = (x.bien - azar).groupby(x.fecha).sum()
    n = len(suma)
    error = float(np.sqrt(n / (n - 1) * (suma**2).sum()) / len(x)) if n > 1 else None
    por_lado = {}
    for nombre, lado in (("sube", 1), ("baja", -1)):
        y = x.loc[x.dir == lado]
        base = float((np.sign(x.r) == lado).mean())
        por_lado[nombre] = {"apuestas": len(y), "acierto": float(y.bien.mean()) if len(y) else None, "frecuencia": base}
    return {"apuestas": len(x), "sesiones": n, "acierto": float(x.bien.mean()), "azar": azar,
            "elegir_dia": float(x.azar_dia.mean()) - azar, "elegir_activo": float(x.bien.mean() - x.azar_dia.mean()),
            "sobre_azar": float(x.bien.mean()) - azar, "error": error,
            "errores_del_mercado": float((mal.dir * mal.mercado < 0).mean()) if len(mal) else None, "lados": por_lado}


def leccion(nombre: str, e: dict) -> str:
    """Una frase para la memoria, sin prometer más de lo que dicen los datos."""
    s = f"{nombre}: acertó {100 * e['acierto']:.0f} % en {e['sesiones']} sesiones; al azar, con los mismos «sube», saldría {100 * e['azar']:.0f} %."
    if e["sesiones"] < MIN_SESIONES:
        return s + f" Faltan {MIN_SESIONES - e['sesiones']} sesiones para concluir."
    if e["error"] and abs(e["sobre_azar"]) > 2 * e["error"]:
        return s + (" Es más que suerte." if e["sobre_azar"] > 0 else " Lo hace peor que el azar.")
    return s + " No hay habilidad demostrada."


def examen(exp: dict[str, dict]) -> dict[str, bool | None]:
    """Las tres predicciones del maestro, juntando a todos; None mientras no haya sesiones suficientes."""
    listos = [e for e in exp.values() if e and e["sesiones"] >= MIN_SESIONES]
    if not listos:
        return {"mercado": None, "sin_habilidad": None, "baja": None}
    bajas = [(e["lados"]["baja"], e["apuestas"]) for e in listos if e["lados"]["baja"]["apuestas"]]
    peso = sum(b["apuestas"] for b, _ in bajas)
    ventaja = sum(b["apuestas"] * (b["acierto"] - b["frecuencia"]) for b, _ in bajas) / peso if peso else None
    con_error = [e["errores_del_mercado"] for e in listos if e["errores_del_mercado"] is not None]
    return {"mercado": bool(np.mean(con_error) > 0.6) if con_error else None,
            "sin_habilidad": all(not (e["sobre_azar"] > 2 * e["error"]) for e in listos),
            "baja": None if ventaja is None else bool(ventaja < 0.02)}
