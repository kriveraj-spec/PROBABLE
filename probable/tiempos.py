"""Cuánto tarda una operación en llegar a su objetivo o a su freno, y con qué probabilidad (LAB-TT1). Funciones puras.

Rivera, 29-dic-2026: «probable debe considerar masomentos tmb el tiempo estimado para lelgar a los estiamdos». La respuesta sale
de operaciones iguales ya cerradas: misma lectura y plazo, con el activo igual de agitado frente a lo suyo, y en el mismo
mercado si hay bastantes. Se usa el grupo más parecido que junte `DIAS_MIN` días distintos: las de un mismo día se parecen."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import mercados as mk

FINALES = ("objetivo", "freno", "plazo", "grafico")
MOTIVO = {"llegó a su objetivo": "objetivo", "tocó su freno": "freno", "se le acabó el plazo": "plazo", "el gráfico dejó de darle la razón": "grafico"}
LARGO, AGITADO = 1300, (0.8, 1.2)  # velas para saber lo suyo / cortes de «más tranquilo» y «más agitado» que lo suyo
DIAS_MIN = 120
NIVELES = (["lectura", "plazo"], ["lectura", "plazo", "animo"], ["lectura", "plazo", "animo", "grupo"])


def animo(normal: np.ndarray) -> np.ndarray:
    """0 más tranquilo que lo suyo, 1 normal, 2 más agitado. No mira hacia adelante."""
    r = normal / pd.Series(normal).rolling(LARGO, min_periods=LARGO // 4).median().to_numpy()
    return np.where(np.isfinite(r), np.digitize(np.nan_to_num(r, nan=1.0), AGITADO), 1)


def cerradas(s: str, grupo: str, v: pd.DataFrame, lado: float) -> pd.DataFrame:
    """Las operaciones que habría hecho la cuenta, con cómo terminó cada una. `bruto` en movimientos normales, sin costos."""
    c, h, o = (v[k].to_numpy(float) for k in ("close", "high", "open"))
    ejecuta = np.append((o if mk.es_cripto(s) else c)[1:], np.nan)
    fechas, filas = v.timestamp.dt.date.to_numpy(), []
    for plazo, n in mk.PLAZOS.items():
        x = mk.leer(h, c, n)
        an = animo(x["normal"])
        for lectura in mk.LECTURAS:
            rota = x["sale"][lectura]
            for t0, t1, neto in mk.simular(x["entra"][lectura], rota, x["normal"], c, ejecuta, n, lado):
                obj, fre = mk.niveles(ejecuta[t0], x["normal"][t0])
                que = mk.salida({"objetivo": obj, "freno": fre, "vence": mk.VENCE * n}, c[t1], t1 - t0, bool(rota[t1]))
                if que:  # las que cortó el final de los datos no dicen cuánto tardan
                    filas.append((s, grupo, lectura, plazo, int(an[t0]), t0, fechas[t0], fechas[t1], t1 - t0, MOTIVO[que],
                                  (ejecuta[t1] / ejecuta[t0] - 1) / x["normal"][t0], x["normal"][t0], lado, neto))
    return pd.DataFrame(filas, columns=["simbolo", "grupo", "lectura", "plazo", "animo", "t0", "fecha", "sale", "velas", "final",
                                        "bruto", "normal", "lado", "neto"])


def aprender(ops: pd.DataFrame) -> dict[str, dict]:
    """Qué pasó con las operaciones de cada clase. Una clase con menos de `DIAS_MIN` días distintos no se guarda."""
    out = {}
    for campos in NIVELES:
        for k, g in ops.groupby(campos):
            if (dias := g.fecha.nunique()) < DIAS_MIN:
                continue
            q = lambda x: [int(i) for i in x.quantile([0.25, 0.5, 0.75])] if len(x) else None
            por_dia = g.groupby("fecha").bruto.mean()  # un día pesa uno, tenga las operaciones que tenga
            out["|".join(map(str, k))] = {"n": len(g), "dias": dias, "p": {f: round(float((g.final == f).mean()), 4) for f in FINALES},
                                          "velas": q(g.velas), "velas_objetivo": q(g.velas[g.final == "objetivo"]),
                                          "velas_freno": q(g.velas[g.final == "freno"]), "bruto": round(float(por_dia.mean()), 4)}
    return out


def estimar(tabla: dict[str, dict], lectura: str, plazo: str, an: int, grupo: str) -> dict | None:
    """Lo aprendido de la clase más parecida que exista."""
    ks = [f"{lectura}|{plazo}|{an}|{grupo}", f"{lectura}|{plazo}|{an}", f"{lectura}|{plazo}"]
    return next((tabla[k] for k in ks if k in tabla), None)


def plan(tabla: dict[str, dict] | None, lectura: str, plazo: str, an: int, grupo: str) -> dict:
    """Lo que se anota en la operación al abrirla: `tarda`, en velas, es el tiempo ideal. Es información: no cambia cuándo se sale."""
    e = estimar(tabla or {}, lectura, plazo, an, grupo)
    if not e:
        return {}
    return {"p_objetivo": e["p"]["objetivo"], "p_freno": e["p"]["freno"], **({"tarda": e["velas_objetivo"][1]} if e["velas_objetivo"] else {})}


def ganancia_esperada(e: dict, normal: float, lado: float) -> float:
    """En fracción, después de costos."""
    return e["bruto"] * normal - 2 * lado


def contar(e: dict, cripto: bool) -> str:
    """En simple: probabilidades y tiempo. En bolsa, 13 velas son un día de mercado."""
    def dura(v: int) -> str:
        if cripto or v < 13:
            h = v / 2
            return f"{h:.0f} horas" if h >= 2 else "una hora" if h == 1 else f"{30 * v} minutos"
        d = round(v / 13, 1)
        return "un día de mercado" if d == 1 else f"{d:g} días de mercado".replace(".", ",")
    p = {k: round(100 * x) for k, x in e["p"].items()}
    t = f"De cada 100 iguales, {p['objetivo']} llegaron a su objetivo, {p['freno']} tocaron su freno y {100 - p['objetivo'] - p['freno']} salieron antes por el gráfico o el plazo."
    if e["velas_objetivo"]:
        t += f" Las que llegaron tardaron la mitad de las veces {dura(e['velas_objetivo'][1])} o menos."
    return t
