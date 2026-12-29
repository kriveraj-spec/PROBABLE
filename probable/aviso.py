"""«Este sí»: cuándo PROBABLE le avisa a Rivera que una señal merece que piense en ponerle dinero suyo.

Rivera, 28-dic-2026: «si hay algo seguro o con alta probabilidad me avisas para meterle». Las exigencias se fijaron ese día en
investigacion/AVISO_ESTE_SI.md, antes de que ninguna pieza tuviera casos en vivo, y no se bajan para que salga alguna. Nada
es seguro: el aviso dice cuántas veces acertó, cuánto puede perder, cuándo entrar y cuándo salir. No manda órdenes.
"""

from __future__ import annotations

import math
from datetime import date, datetime, time
from statistics import NormalDist

from probable import consejo as co

CAPITAL = 50.0  # el menor de los montos que Rivera puso de ejemplo: donde los costos fijos pesan más
P_HISTORIA, N_HISTORIA = 0.01, 30
PROB_MIN = 0.95
P_VIVO, N_VIVO = 0.05, co.VIVO_MIN
ACIERTO_MIN = 0.60
RESBALON_PB, CENTAVOS = 10.0, 0.02  # por ida y vuelta, encima del costo ya medido
SIMBOLOS_MAX = 4
PEOR_MAX_PB = 1_000.0  # 10 % de lo puesto
HORAS_ANTES = 24
_Z = NormalDist()


def costo_extra_pb(capital: float = CAPITAL) -> float:
    return RESBALON_PB + 1e4 * CENTAVOS / capital


def piso_acierto(k: int, n: int) -> float:
    """Lo menos que puede ser su acierto real con 95 % de confianza (Wilson)."""
    if not n:
        return 0.0
    z, p = 1.96, k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def peor(pieza: dict, vivo: dict | None) -> float | None:
    """La mayor pérdida que ya tuvo, en la historia o en vivo (pb). None si su historia no está medida."""
    h = (pieza.get("aviso") or {}).get("peor_pb")
    return max(h, (vivo or {}).get("peor_pb", 0.0)) if h else None


def faltas(pieza: dict, peso: dict, vivo: dict | None) -> list[str]:
    """Lo que le falta para el aviso; vacío si cumple todo. Un dato que no está cuenta como falta."""
    ev, v, x, g = pieza.get("evidencia") or {}, vivo or {}, pieza.get("aviso") or {}, pieza.get("regla") or {}
    out = []
    err = co.error_pb(ev)
    if pieza.get("paso") is not True or not err or 1 - _Z.cdf(ev["media_pb"] / err) > P_HISTORIA or ev.get("n", 0) < N_HISTORIA:
        out.append("no pasó con holgura en años que no había visto")
    if pieza.get("dudas"):
        out.append("tiene dudas abiertas")
    if peso.get("prob", 0.0) < PROB_MIN:
        out.append(f"probabilidad de que la ventaja sea real: {100 * peso.get('prob', 0.0):.0f} % (pide {100 * PROB_MIN:.0f} %)")
    n = v.get("n", 0)
    if n < N_VIVO:
        out.append(f"{n} de {N_VIVO} casos en vivo")
    elif not v.get("error_pb") or 1 - _Z.cdf(v["media_pb"] / v["error_pb"]) > P_VIVO:
        out.append("en vivo todavía podría ser suerte")
    if min(ev.get("media_pb") or 0.0, v.get("media_pb", math.inf)) <= costo_extra_pb():
        out.append(f"no gana más que los costos de una cuenta de US${CAPITAL:.0f}")
    k, m = x.get("aciertos", 0) + v.get("aciertos", 0), x.get("n", 0) + n
    if not x.get("n") or k / m < ACIERTO_MIN or piso_acierto(k, m) <= 0.5:
        out.append(f"acierto sin demostrar ({100 * ACIERTO_MIN:.0f} % o más)")
    if not 0 < (peor(pieza, v) or 0.0) <= PEOR_MAX_PB:
        out.append("falta medir su peor caso, o pasa de 10 %")
    patas = g.get("patas") or {}
    if not patas or len(patas) > SIMBOLOS_MAX or min(patas.values()) <= 0 or g.get("sentido"):
        out.append("una cuenta chica no puede copiarla (vende en corto o son muchos activos)")
    return out


def avisos(piezas: list[dict], w: dict[str, dict], registros: list[dict], voces: list[dict], ahora: datetime,
           ya: set[str], cierres: dict[str, time] | None = None) -> list[dict]:
    """Un aviso por operación que cumple todo y a la que todavía le falta un día o más para entrar."""
    por, vivos, out = {p["id"]: p for p in piezas}, co.vivido(registros), []
    for v in voces:
        p = por[v["pieza"]]
        h = (cierres or {}).get(v["entrada"], time(16, 0)) if v["hora_entra"] == "cierre" else time.fromisoformat(v["hora_entra"])
        entra = datetime.combine(date.fromisoformat(v["entrada"]), h, co.NY)
        if v["clave"] in ya or (entra - ahora).total_seconds() < 3600 * HORAS_ANTES or faltas(p, w[p["id"]], vivos.get(p["id"])):
            continue
        x, z = p["aviso"], vivos[p["id"]]
        k, n = x["aciertos"] + z["aciertos"], x["n"] + z["n"]
        gana = min(p["evidencia"]["media_pb"], z["media_pb"]) - costo_extra_pb()
        out.append({"tipo": "aviso", "clave": v["clave"], "pieza": p["id"], "nombre": p["nombre"], "patas": p["regla"]["patas"],
                    "entrada": v["entrada"], "hora_entra": v["hora_entra"], "salida": v["salida"], "hora_sale": v["hora_sale"],
                    "acierto": round(k / n, 3), "casos": n, "gana_pb": round(gana, 1), "peor_pb": round(peor(p, z), 1),
                    "filtro": p["regla"].get("filtro"), "registrada": ahora.isoformat(timespec="seconds")})
    return out


def frase(a: dict) -> str:
    f = f" Solo si {a['filtro']['activo']} sigue sobre su media de 50 sesiones." if a.get("filtro") else ""
    return (f"**Este sí:** {a['nombre']}. Comprar {', '.join(a['patas'])} el {a['entrada']} ({a['hora_entra']}, Nueva York) y vender el "
            f"{a['salida']} ({a['hora_sale']}).{f} Acertó {100 * a['acierto']:.0f} % de {a['casos']} veces. Con US$100 gana en promedio "
            f"US${a['gana_pb'] / 100:.2f} y en su peor caso perdió US${a['peor_pb'] / 100:.2f}. No es seguro: la decisión es tuya.")


def informe(piezas: list[dict], w: dict[str, dict], registros: list[dict], vigentes: list[dict]) -> str:
    vivos = co.vivido(registros)
    # Solo las que pasaron su prueba: a las demás les falta lo principal.
    cerca = sorted(((faltas(p, w[p["id"]], vivos.get(p["id"])), p) for p in piezas if p["papel"] == "direccion" and p.get("paso") is True),
                   key=lambda t: (len(t[0]), t[1]["id"]))
    return "\n".join(["# ¿Hay algo para ponerle dinero de verdad?", "",
                      "Las exigencias están en `investigacion/AVISO_ESTE_SI.md`. No manda órdenes.", "",
                      *([f"- {frase(a)}" for a in vigentes] or ["**Hoy, ninguna.** Ninguna señal con fecha cumple todo."]), "",
                      "## Qué le falta a cada una", "",
                      *[f"- {p['nombre']}: {'; '.join(f) if f else 'cumple todo; falta su fecha'}." for f, p in cerca], ""])
