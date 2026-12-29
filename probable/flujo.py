"""Seguir el hilo: de cada resultado, también de los que fallan, sale la siguiente pregunta. Funciones puras.

Rivera, 29-dic-2026: «que siga sin parar […] cada descubrimiento genera una nueva pregunta, cada respuesta abre nuevas posibilidades
y cada dificultad despierta el impulso de comprender».

El experimentador ya elegía ideas y cambiaba cualquier cosa de las que casi pasaban. Aquí mira POR QUÉ falló cada una y pregunta justo
eso: ¿era el activo?, ¿eran pocos casos?, ¿se lo comió el costo?, ¿solo sirve en un tipo de mercado?, ¿empezaba otro día?

Tres reglas para no engañarse:
- La pregunta sale solo de 2016–21. Lo que pasó en 2022–24 nunca decide qué preguntar: así el examen final sigue ciego.
- Cada pregunta gasta su lugar en la tanda y, si llega al examen, su prueba de LORD++. No se pide ninguna prueba de más.
- Un hilo termina a los `HONDO` pasos o cuando el resultado no da ninguna pista."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING

from probable import canastas

if TYPE_CHECKING:
    from probable.experimentador import Espec

VUELTAS = 5  # preguntas sobre las respuestas dentro de una misma corrida
PARTE = 0.3  # de la tanda de siempre, cuánto se guarda para seguir el hilo
HONDO = 5
COLA = 60


def _con(e: Espec, **cambia) -> Espec:
    return type(e)(**{**asdict(e), **cambia})


def _en_otros(e: Espec) -> list[Espec]:
    """La misma idea donde no la he mirado: activos hermanos y la canasta de empresas."""
    from probable import experimentador as ex
    if canastas.es(e.activo):
        grupo, rasgo = canastas.partes(e.activo)
        return [_con(e, activo=g + (f":{rasgo}" if rasgo else "")) for g in canastas.GRUPOS if g != grupo]
    out = [_con(e, activo=a) for g in ex.HERMANOS if e.activo in g for a in g if a != e.activo]
    if e.evento.startswith("*") and e.modo in canastas.MODOS:
        out += [_con(e, activo=g, filtro=e.filtro if e.filtro in canastas.FILTROS else "ninguno") for g in canastas.GRUPOS]
    return out


def preguntar(e: Espec, d: dict) -> tuple[str, float, list[Espec]] | None:
    """(pregunta, qué tan fuerte es la pista, ideas que la contestan en orden) o None si no hay de dónde tirar.
    `d` es lo medido en 2016–21: n, media_pb, p, mitades (pb) y costo_pb."""
    from probable import experimentador as ex
    n, neto, p, costo = d.get("n", 0), d.get("media_pb") or 0.0, d.get("p", 1.0), d.get("costo_pb", 0.0)
    mitades = d.get("mitades") or [neto, neto]
    if n < ex.N_MIN:
        if n >= 5 and neto > 0 and p < 0.10:
            sin = [_con(e, filtro="ninguno")] if e.filtro != "ninguno" else []
            return f"ganó, pero solo se dio {n} veces. ¿Sigue ganando con más casos?", 0.5, sin + _en_otros(e)
        return None
    if d.get("pasa"):
        return "funcionó. ¿Es verdad o es suerte de ese mercado? Tendría que verse también en uno parecido", 1.0, _en_otros(e)
    if p < 0.05 and neto <= 0 < neto + costo:
        largo = [_con(e, dias=h) for h in ex.DIAS if h > e.dias]
        return "acierta más que en un día cualquiera, pero el costo se lo lleva. ¿Y si espero más días por el mismo costo?", 0.7, largo
    if p < 0.05 and neto > 0 and min(mitades) <= 0:
        otros = ("spy_arriba", "spy_abajo") if canastas.es(e.activo) else ("vol_alta", "vol_baja", "spy_arriba", "spy_abajo")
        cuando = "la segunda mitad" if mitades[1] > mitades[0] else "la primera mitad"
        return f"solo ganó en {cuando} de los seis años. ¿Depende de cómo está el mercado?", 0.6, \
            [_con(e, filtro=f) for f in otros if f != e.filtro] if e.filtro == "ninguno" else _en_otros(e)
    if p < 0.05 and neto > 0:
        lista = ex.desfases(e.evento)
        i = lista.index(e.desfase) if e.desfase in lista else 0
        al_lado = [_con(e, desfase=lista[j]) for j in (i - 1, i + 1) if 0 <= j < len(lista)]
        return "casi. Si es real, entrar un día antes o después también debería ganar algo. ¿Pasa?", 0.8 - p, al_lado
    if p > 0.99 and e.modo in ("largo", "corto") and neto < -2 * costo:
        gira = _con(e, modo="corto" if e.modo == "largo" else "largo")
        return "salió justo al revés. ¿Será al revés de verdad? Lo pruebo donde todavía no miré", 0.4, _en_otros(gira)
    return None


def seguir(estado: dict, registros: list[dict], activos: list[str]) -> list[dict]:
    """Después de probar: contesta las preguntas que estaban abiertas y abre las nuevas. Devuelve las nuevas."""
    from probable import experimentador as ex
    f = estado.setdefault("flujo", {"cola": [], "hechas": 0, "pasan": 0, "libres": 0, "libres_pasan": 0, "examen": 0, "aguantan": 0, "hilos": []})
    hechos, nuevas = set(estado["probados"]) | {x["id"] for x in f["cola"]}, []
    for r in registros:
        d, viene = r.get("diseno") or {}, r.get("flujo")
        paso = bool(d.get("pasa"))
        f["hechas" if viene else "libres"] += 1
        f["pasan" if viene else "libres_pasan"] += paso
        if viene and r.get("verificacion"):  # solo se cuenta; nunca decide qué preguntar
            f["examen"] += 1
            f["aguantan"] += str(r.get("veredicto", "")).startswith(("PASA", "prometedora"))
        e = ex.Espec(**r["espec"])
        nivel, sale = (viene or {}).get("nivel", 0), preguntar(e, d)
        sigue = next((x for x in sale[2] if x.id not in hechos and ex.vale(x, activos)), None) if sale and nivel < HONDO else None
        if viene:
            r["flujo"] = {**viene, "respuesta": respuesta(d, str(r.get("veredicto", ""))), "sigue": bool(sigue)}
            f["hilos"] = [*f["hilos"], {"cuando": r["preregistrado"], "de": viene["de_que"], "pregunta": viene["pregunta"], "probe": r["descripcion"],
                                        "respuesta": respuesta(d, str(r.get("veredicto", ""))), "nivel": nivel, "sigue": bool(sigue)}][-30:]
        if sigue:
            hechos.add(sigue.id)
            fuerza = sale[1] + 0.1 * canastas.es(sigue.activo) + 0.1 * (sigue.evento in ex.EVENTOS)  # muchos casos o una fecha antes que otro precio
            nuevas.append({"id": sigue.id, "espec": asdict(sigue), "pregunta": sale[0], "de": r["id"], "de_que": r["descripcion"],
                           "raiz": (viene or {}).get("raiz", r["id"]), "nivel": nivel + 1, "fuerza": round(fuerza, 3)})
    f["cola"] = sorted([*f["cola"], *nuevas], key=lambda x: -x["fuerza"])[:COLA]
    return nuevas


def respuesta(d: dict, veredicto: str = "") -> str:
    """`veredicto` solo se cuenta aquí: no decide la pregunta siguiente."""
    if d.get("n", 0) < 18:
        return f"no alcanzan los casos ({d.get('n', 0)})"
    cifra = f"{d['media_pb']:+.0f} pb por operación, p {d['p']:.2f}"
    if d.get("pasa"):
        return f"sí en 2016–21 ({cifra}); con los años que no había mirado, {'aguantó' if veredicto.startswith(('PASA', 'prometedora')) else 'no aguantó'}"
    return f"{'algo, no lo suficiente' if d['p'] < 0.05 and d['media_pb'] > 0 else 'no'} ({cifra})"


def tomar(estado: dict, k: int, ahora: str, semilla: int) -> list[dict]:
    """Saca de la cola hasta `k` preguntas, las más fuertes, y las deja escritas como pre-registro. Una por hilo en cada vuelta."""
    from probable import experimentador as ex
    f, out, raices, quedan = estado.get("flujo", {}), [], set(), []
    hechos = set(estado["probados"])
    for x in f.get("cola", []):
        if x["id"] in hechos:
            continue
        if len(out) >= k or x["raiz"] in raices:
            quedan.append(x)
            continue
        raices.add(x["raiz"])
        e = ex.Espec(**x["espec"])
        out.append({"id": e.id, "preregistrado": ahora, "version": ex.VERSION, "semilla": semilla, "espec": x["espec"], "descripcion": e.describir(),
                    "curiosidad": x["fuerza"], "porque": f"«{x['de_que']}»: {x['pregunta']}",
                    "flujo": {k: x[k] for k in ("de", "de_que", "raiz", "nivel", "pregunta")}})
    if f:
        f["cola"] = quedan
    return out


def frase_marcador(f: dict) -> str:
    """¿Sirve seguir el hilo? Lo que pasa 2016–21 entre las preguntas y entre las ideas sueltas."""
    if f.get("hechas", 0) < 100:
        return f"Llevo {f.get('hechas', 0)} preguntas hechas así; con menos de 100 no sé si sirve más que probar ideas sueltas."
    a, b = 100 * f["pasan"] / f["hechas"], 100 * f["libres_pasan"] / max(f["libres"], 1)
    return (f"De {f['hechas']} preguntas, {a:.1f} % pasó la primera parte del examen; de las ideas sueltas, {b:.1f} %. Que sea más no prueba nada: con "
            "precios al azar también pasa (5,6 % contra 1,2 %), porque salen de lo que ya se veía bien en esos años. Lo que cuenta es el examen con años "
            f"que no miré: aguantaron {f['aguantan']} de {f['examen']}, y por suerte aguanta 1 de cada 20.")


def contar(f: dict, k: int = 3) -> list[str]:
    """En simple y en primera persona: el hilo que está siguiendo."""
    if not f:
        return []
    L = [f"Probé «{h['probe']}» porque «{h['de']}» {h['pregunta']} Respuesta: {h['respuesta']}." for h in f.get("hilos", [])[::-1][:k]]
    if f.get("cola"):
        x = f["cola"][0]
        L.append(f"Lo siguiente que quiero saber: «{x['de_que']}» {x['pregunta']}")
    return [*L, frase_marcador(f)] if L else []


def informe(f: dict, cuando: str) -> str:
    L = ["# El hilo de PROBABLE", "", (f"Escrito por ella el {cuando} (UTC). Cada resultado le deja una pregunta y la prueba sola. Reglas en `probable/flujo.py`. "
         "Simulación con historia: nada de esto opera."), "", frase_marcador(f), "", "## Lo último que se preguntó", ""]
    for h in f.get("hilos", [])[::-1][:15]:
        L += [f"- **Vio:** {h['de']}: {h['pregunta']}", f"  **Probó:** {h['probe']}. **Respuesta:** {h['respuesta']}.{'' if h['sigue'] else ' Fin de este hilo.'}"]
    L += ["", f"## Lo que quiere saber ahora ({len(f.get('cola', []))} en la cola)", ""]
    L += [f"- {x['de_que']}: {x['pregunta']}" for x in f.get("cola", [])[:10]]
    return "\n".join([*L, ""])
