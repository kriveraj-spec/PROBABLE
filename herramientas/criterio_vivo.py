"""El criterio opina en sombra sobre cada operación de la cuenta de todos los mercados (.github/workflows/criterio.yml).

Lee las operaciones de la rama `mercados` y velas; no manda órdenes ni toca esa rama. Uso: uv run python -m herramientas.criterio_vivo OPERACIONES.json"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import mercados as hm
from probable import criterio as cr
from probable import mercados as mk
from probable import momento as mo
from probable import opciones as op
from probable import volver as vo

RAIZ = Path(__file__).resolve().parents[1]
CASOS = RAIZ / "calibraciones" / "casos.json"  # qué suele pasar desde cada momento
SALIDA, INFORME = RAIZ / "salidas" / "criterio.json", RAIZ / "coordinacion" / "Criterio.md"
HISTORIA = timedelta(days=75)  # velas para que las medias largas existan desde la entrada
A_TIEMPO = timedelta(hours=3)  # si la salida se anota más tarde que esto, no cuenta en el marcador


def opinar(ops: list[dict], vs: dict[str, pd.DataFrame], antes: dict, medido: dict, ahora: datetime) -> dict:
    """Una fila por operación con plazo. Las que ya terminaron en los dos lados quedan como estaban."""
    viejas, filas, listo = {f["id"]: f for f in antes.get("ops", [])}, [], {}
    for o in ops:
        if not o.get("plazo") or o.get("control") or o.get("anulada") or o.get("maneja"):  # esas ya no siguen un plan fijo
            continue
        f = viejas.get(o["id"], {"id": o["id"], "simbolo": o["simbolo"], "lectura": o["lectura"], "plazo": o["plazo"], "abierta": o["abierta"]})
        s = o["simbolo"]
        lado = f.setdefault("lado", mk.costo(s, o["grupo"], medido))  # el mismo costo siempre, aunque después se mida otro
        f["sigue_abierta"] = o.get("cerrada") is None
        if o.get("cerrada") and o.get("precio_salida"):
            f["real_pb"] = round(1e4 * (o["precio_salida"] / o["precio"] * (1 - lado) / (1 + lado) - 1), 1)
        guia = "BTC/USD" if mk.es_cripto(s) else "SPY"
        if f.get("neto_pb") is None and s in vs and guia in vs:
            v, n = vs[s], mk.PLAZOS[o["plazo"]]
            if (s, n) not in listo:
                c, h = v.close.to_numpy(float), v.high.to_numpy(float)
                g = pd.Series(cr.va_arriba(vs[guia].close.to_numpy(float), n), index=vs[guia].timestamp)
                S = cr.senales(h, v.low.to_numpy(float), c, v.volume.to_numpy(float), n, g.reindex(v.timestamp, method="ffill").fillna(False).to_numpy(bool))
                listo[s, n] = mk.leer(h, c, n)["sale"], S
            sale, S = listo[s, n]
            f |= cr.seguir(o, v, np.asarray(sale[o["lectura"]], bool), S, lado, mk.es_cripto(s))
            if f["pasos"] and f["pasos"][-1]["que"] == "salir" and "visto" not in f:
                f["visto"] = ahora.isoformat(timespec="seconds")
                f["a_tiempo"] = ahora - datetime.fromisoformat(f["pasos"][-1]["vela"]) <= A_TIEMPO
        filas.append(f)
    return {"cuando": ahora.isoformat(timespec="seconds"), "marcador": cr.marcador(filas), "ops": filas}


def momentos(ops: list[dict], vs: dict[str, pd.DataFrame], ahora: datetime) -> list[dict]:
    """En qué momento está cada operación abierta con plazo, también las que maneja probable/opciones.py. No decide nada."""
    out, listo = [], {}
    for o in ops:
        s, guia = o["simbolo"], "BTC/USD" if mk.es_cripto(o["simbolo"]) else "SPY"
        if not o.get("plazo") or o.get("control") or o.get("anulada") or o.get("cerrada") or s not in vs or guia not in vs:
            continue
        v, n = vs[s], mk.PLAZOS[o["plazo"]]
        if (s, n) not in listo:
            g = pd.Series(cr.va_arriba(vs[guia].close.to_numpy(float), n), index=vs[guia].timestamp).reindex(v.timestamp, method="ffill").fillna(False)
            listo[s, n] = int(cr.senales(*(v[k].to_numpy(float) for k in ("high", "low", "close", "volume")), n, g.to_numpy(bool))[-1].sum())
        velas, p = int((v.timestamp > pd.Timestamp(o["vela"])).sum()), float(v.close.iloc[-1])
        k = float(mo.camino(p, o["precio"], o["objetivo"], o["freno"]))
        out.append({x: o[x] for x in ("id", "simbolo", "lectura", "plazo", "vence")} | {
            "momento": mo.momento(k, listo[s, n], velas / o["vence"]), "camino": round(k, 2), "fuerza": listo[s, n], "velas": velas, "paso": mo.paso(o, p, velas),
            "al_objetivo_pct": round(100 * (o["objetivo"] / p - 1), 2), "al_freno_pct": round(100 * (o["freno"] / p - 1), 2)})
    return out


def informe(d: dict) -> str:
    L = ["# Criterio sobre las operaciones abiertas · en sombra", "", f"Mirado {d['cuando']} (UTC). No manda órdenes. Reglas en `probable/criterio.py`.", ""]
    L += [f"- {x}" for x in cr.contar(d, 0)] + ["", "| activo | lectura | avance al objetivo | qué haría | por qué |", "|---|---|---:|---|---|"]
    for f in sorted((f for f in d["ops"] if f["sigue_abierta"] and f.get("pasos")), key=lambda f: f["avance"]):
        p = f["pasos"][-1]
        L.append(f"| {f['simbolo']} | {f['lectura']} {f['plazo']} | {100 * f['avance']:+.0f} % | {p['que']} | {p['por']} |")
    return "\n".join([*L, ""])


def main(ruta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ops, ahora = json.loads(Path(ruta).read_text(encoding="utf-8"))["ops"], datetime.now(UTC)
    antes = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
    hechas = {f["id"] for f in antes.get("ops", []) if f.get("neto_pb") is not None}
    pide = {o["simbolo"] for o in ops if o.get("plazo") and not o.get("control") and (o["id"] not in hechas or not o.get("cerrada"))}
    vs = hm.velas(sorted(pide | {"SPY", "BTC/USD"}), ahora - HISTORIA, ahora - timedelta(minutes=16)) if pide else {}
    medido = json.loads(hm.MEDIDO.read_text(encoding="utf-8"))["activos"] if hm.MEDIDO.exists() else {}
    d = opinar(ops, vs, antes, medido, ahora) | {"opciones": op.contar(ops) + vo.contar(ops)}
    tabla = json.loads(CASOS.read_text(encoding="utf-8"))["casos"] if CASOS.exists() else {}
    d["abiertas"] = momentos(ops, vs, ahora)
    d["momentos"] = mo.contar(d["abiertas"], tabla)
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(informe(d), encoding="utf-8")
    print("\n".join(cr.contar(d)))


if __name__ == "__main__":
    main(sys.argv[1])
