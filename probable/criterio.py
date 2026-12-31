"""Cómo maneja PROBABLE una operación abierta: con criterio, no con un objetivo fijo (LAB-CR1). Funciones puras.

Rivera, 29-dic-2026: «no como tal poner objetivos inamovibles ni trabajar siempre con porcentajes si no con criterio y cierto
riesgo […] ver analizar tratar de ver el futuro por lo menos la tendencia […] siempre pendiente con criterio».

En cada vela cerrada se pregunta «con lo que veo ahora, ¿entraría hoy aquí?» y elige una de seis cosas, con su porqué. El plan de
la entrada es el punto de partida. Regla que no se negocia: el freno solo se acerca, nunca se aleja."""

from __future__ import annotations

import numpy as np
import pandas as pd

SENALES = ("el precio va sobre su media", "la media viene subiendo", "viene empujando hacia arriba", "hay más volumen al subir que al bajar",
           "cada bajada se queda más arriba", "el mercado en general acompaña")
EN_CONTRA = ("el precio cayó bajo su media", "la media ya no sube", "perdió empuje", "hay más volumen al bajar que al subir",
             "las bajadas llegan cada vez más abajo", "el mercado en general no acompaña")
FUERTE, DUDA, DEBIL = 5, 3, 2  # señales a favor de seis
CERCA = 2 / 3  # parte del camino al objetivo desde la que hay algo que cuidar
MEDIO = 0.5  # en movimientos normales: cuánto se corre el objetivo y a qué distancia lo sigue el freno


def senales(alto: np.ndarray, bajo: np.ndarray, cierre: np.ndarray, volumen: np.ndarray, n: int, guia: np.ndarray | None = None) -> np.ndarray:
    """Seis síes o noes por vela cerrada. La fila t no usa nada posterior a t. `guia`: si el mercado general va hacia arriba."""
    c, v = pd.Series(cierre), pd.Series(volumen).fillna(0)
    k, q = max(n // 2, 3), max(n // 4, 3)
    rapida, lenta, r = c.rolling(k).mean(), c.rolling(n).mean(), c.diff()
    piso = pd.Series(bajo).rolling(q).min()
    s = [c > rapida, lenta > lenta.shift(q), c > c.shift(q), v.where(r > 0, 0).rolling(k).sum() > v.where(r < 0, 0).rolling(k).sum(),
         piso > piso.shift(q), pd.Series(np.ones(len(c), bool) if guia is None else guia)]
    return np.column_stack([x.to_numpy(bool) for x in s])


def va_arriba(cierre: np.ndarray, n: int) -> np.ndarray:
    return (cierre > pd.Series(cierre).rolling(n).mean()).to_numpy()


def avance(op: dict, precio: float) -> float:
    """Parte del camino entre la entrada y el objetivo del plan: 1 es llegar, negativo es ir perdiendo."""
    return float(np.log(precio / op["precio"]) / np.log(op["plan"] / op["precio"]))


def nueva(precio: float, objetivo: float, freno: float, vence: int, normal: float) -> dict:
    return {"precio": precio, "plan": objetivo, "objetivo": objetivo, "freno": freno, "vence": vence, "normal": normal, "pico": 0.0,
            "mitad": False, "mas_tiempo": False}


def lista(s: np.ndarray, si: bool) -> str:
    x = [(SENALES if si else EN_CONTRA)[i] for i in range(len(SENALES)) if bool(s[i]) is si]
    return ", ".join(x[:-1]) + " y " + x[-1] if len(x) > 1 else "".join(x)


def revisar(op: dict, precio: float, velas: int, s: np.ndarray, lado: float) -> tuple[str, str]:
    """(qué hacer, por qué) con la vela recién cerrada. Cambia en `op` el objetivo, el freno o el plazo cuando toca.
    Qué hacer: mantener, subir objetivo, asegurar, dar tiempo o salir."""
    f, a = int(s.sum()), avance(op, precio)
    op["pico"] = max(op["pico"], a)
    if precio <= op["freno"]:
        return "salir", "tocó su freno"
    if precio >= op["objetivo"]:
        if f < FUERTE:
            return "salir", f"llegó a su objetivo y ya no veo fuerza para pedirle más: {lista(s, False)}"
        op["freno"] = max(op["freno"], precio * float(np.exp(-MEDIO * op["normal"])))
        op["objetivo"] = precio * float(np.exp(MEDIO * op["normal"]))
        return "subir objetivo", f"llegó a su objetivo con fuerza, así que lo dejo correr y acerco el freno: {lista(s, True)}"
    if op["pico"] >= CERCA and f <= DEBIL:
        return "salir", f"estuvo cerca del objetivo y se está dando la vuelta: {lista(s, False)}"
    if op["pico"] >= CERCA and f == DUDA and not op["mitad"]:
        op["mitad"] = True
        sin_perder = op["precio"] * (1 + lado) / (1 - lado)
        if precio > sin_perder:
            op["freno"] = max(op["freno"], sin_perder)
        return "asegurar", f"va bien pero dudo, vendo la mitad y cuido el resto: {lista(s, False)}"
    if a < 0 and f <= 1:
        return "salir", f"hoy no entraría aquí: {lista(s, False)}"
    if velas >= op["vence"] / 2 and a < 1 / 3 and f <= DEBIL:
        return "salir", f"gastó la mitad de su tiempo, casi no avanzó y no veo que vaya a hacerlo: {lista(s, False)}"
    if velas >= op["vence"]:
        if a > 0 and f >= FUERTE and not op["mas_tiempo"]:
            op["mas_tiempo"], op["vence"] = True, op["vence"] + op["vence"] // 2
            return "dar tiempo", f"se le acabó el plazo, pero va ganando y sigue con fuerza: {lista(s, True)}"
        return "salir", "se le acabó el plazo"
    return "mantener", f"tengo {f} de 6 señales a favor" + (f": {lista(s, True)}" if f else "")


# ---------------------------------------------------------------- en sombra: qué haría con cada operación de verdad
def seguir(o: dict, v: pd.DataFrame, rota: np.ndarray, S: np.ndarray, lado: float, sigue_vela: bool) -> dict:
    """Vuelve a vivir la operación `o` de la cuenta de todos los mercados, vela por vela, hasta que el criterio saldría o hasta hoy.
    Se vende en la vela siguiente a la decisión: a su apertura si `sigue_vela` (cripto) o a su cierre (bolsa), como en LAB-CR1."""
    c, vende = v.close.to_numpy(float), (v.open if sigue_vela else v.close).to_numpy(float)
    t0 = int(np.searchsorted(v.timestamp, pd.Timestamp(o["vela"])))
    op = nueva(o["precio"], o["objetivo"], o["freno"], o["vence"], float(np.log(o["objetivo"] / o["freno"]) / 2.5))
    pasos, parte, vuelve = [], 1.0, 0.0
    for t in range(t0 + 1, len(c)):
        que, por = revisar(op, c[t], t - t0, S[t], lado)
        if que != "salir" and rota[t]:
            que, por = "salir", "el gráfico dejó de darle la razón"
        paso = {"vela": v.timestamp.iloc[t].isoformat(), "que": que, "por": por}
        if not pasos or que != "mantener" or pasos[-1]["que"] != "mantener":
            pasos.append(paso)
        else:
            pasos[-1] = paso
        if que in ("salir", "asegurar"):
            if t + 1 == len(c):
                return {"pasos": pasos, "avance": avance(op, c[-1]), "neto_pb": None}
            if que == "salir":
                neto = (vuelve + parte * vende[t + 1]) / o["precio"] * (1 - lado) / (1 + lado) - 1
                return {"pasos": pasos, "avance": avance(op, c[t]), "neto_pb": round(1e4 * float(neto), 1)}
            vuelve, parte = 0.5 * vende[t + 1], 0.5
    return {"pasos": pasos, "avance": avance(op, c[-1]) if t0 + 1 < len(c) else 0.0, "neto_pb": None}


def marcador(filas: list[dict]) -> dict:
    """Con las que ya cerraron las dos: cuánto dejó el criterio y cuánto el plan fijo, a los mismos precios de entrada y costos."""
    x = [f for f in filas if f.get("neto_pb") is not None and f.get("real_pb") is not None and f.get("a_tiempo")]
    if not x:
        return {"casos": 0}
    d = [float(f["neto_pb"] - f["real_pb"]) for f in x]
    return {"casos": len(x), "dias": len({f["abierta"][:10] for f in x}), "criterio_pb": round(float(np.mean([f["neto_pb"] for f in x])), 1),
            "plan_pb": round(float(np.mean([f["real_pb"] for f in x])), 1), "diferencia_pb": round(float(np.mean(d)), 1),
            "mejor": sum(y > 0 for y in d), "igual": sum(y == 0 for y in d)}


def frase_marcador(m: dict) -> str:
    if not m.get("casos"):
        return "Todavía no cerró ninguna operación en la que comparar mi criterio con el plan fijo."
    cola = " Es muy poco para creerle." if m["dias"] < 60 else ""
    return (f"En {m['casos']} operaciones ya cerradas, manejarlas con criterio habría dejado {m['criterio_pb']:+.0f} pb cada una y el plan fijo dejó "
            f"{m['plan_pb']:+.0f}. El criterio fue mejor en {m['mejor']} e igual en {m['igual']}.{cola}")


def contar(d: dict, k: int = 6) -> list[str]:
    """En simple, para el chat: qué haría con lo abierto y por qué. `d` es salidas/criterio.json."""
    x = [f for f in d.get("ops", []) if f.get("sigue_abierta") and f.get("pasos")]
    if not x:
        return [*d.get("momentos", []), *d.get("opciones", []), "No tengo operaciones abiertas que revisar con criterio."]
    ya = sorted((f for f in x if f["pasos"][-1]["que"] == "salir"), key=lambda f: f["avance"])
    otras = [f for f in x if f["pasos"][-1]["que"] in ("asegurar", "subir objetivo", "dar tiempo")]
    L = [f"Miré {len(x)} operaciones abiertas y me pregunté si hoy entraría en cada una. Seguiría en {len(x) - len(ya)} y ya habría salido de {len(ya)}."]
    L += [f"{f['simbolo']} ({f['lectura']} {f['plazo']}): {f['pasos'][-1]['que']}. {f['pasos'][-1]['por'][0].upper()}{f['pasos'][-1]['por'][1:]}." for f in (ya + otras)[:0 if d.get("momentos") else k]]
    return [*d.get("momentos", []), *d.get("opciones", []), *L, frase_marcador(d.get("marcador", {})), ("En la historia de 2018 a 2021, hacerme caso dejaba menos que "
            "el plan fijo, porque salgo de más. Por eso opino en sombra: esas operaciones siguen con su plan y no mando nada.")]
