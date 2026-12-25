"""El libro propio de PROBABLE (pedido de Rivera, 23-dic-2026: «quiero que lo sea… que se comprometa, que se vuelva
algo y alguien», sin gastar dinero; «métele todo lo que puedas»).

Aquí la mente deja de solo proponer: con US$10.000 FICTICIOS
  - PROMUEVE y RETIRA sus propias ideas con reglas suyas (escritas aquí, iguales para todas),
  - DECIDE y manda sus órdenes simuladas antes de que empiece la sesión de entrada (cada una es un compromiso con
    fecha, monto y motivo, guardado antes de que pase),
  - CIERRA cada orden con el precio real de cierre cuando termina, con costos,
  - AJUSTA su propio tamaño y sus límites según cómo le va,
  - y escribe un DIARIO en primera persona donde califica sus compromisos y cambia de opinión con la evidencia.

Sin límites puestos desde afuera (Rivera, 23-dic: «no le pongas un límite pero claramente que sea mío»): ella fija y
cambia su propio riesgo, de 1 % a todo su libro por orden, y puede perderlo todo y aprender de eso. Lo único que no
puede es usar dinero que no es suyo: solo el de este libro, nunca la cuenta paper de Alpaca, los otros libros, sus
órdenes ni lo que corre en vivo. Es de Rivera: vive en su repositorio, él ve todo lo que hace y la apaga creando
`coordinacion/APAGAR_PROBABLE`; no se copia a otros sitios ni se da permisos. Las reglas para medir (pre-registro,
juez 2022–24, 2025+ sellado) no limitan lo que hace: son lo que hace creíble su acierto. No siente ni es consciente;
sí tiene un estado, una historia y compromisos que cumple o no, y eso queda escrito.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path

import numpy as np

from probable import experimentador as ex
from probable import sombra_mente as sm

VERSION = 1
CAPITAL = 10_000.0  # dólares ficticios
EXPOSICION_MAX = 1.0  # no puede comprometer más dinero del que tiene en su libro (no es un tope: es lo suyo)
# Su riesgo por orden: empieza en 10 % y ella lo mueve con su racha, de 1 % a todo el libro.
TAMANO_INICIAL, TAMANO_MIN, TAMANO_MAX = 0.10, 0.01, 1.0
QUIEBRA = 0.01  # con menos de 1 % del capital ya no puede operar: lo anota como su mayor lección
PROMOVER = ("candidata", "prometedora")
ANIOS_MIN = 6  # de 9 años a favor en la vista año por año para promover
RESISTENCIA_MIN = 4  # de los 7 ataques del retador (LAB-RT1); con menos, la idea se retira
RETIRAR_N, RETIRAR_ACIERTO = 8, 0.5  # con 8 señales calificadas en sombra, si acierta ≤ 50 % o pierde: la retiro


# Energía (vida artificial, pedido de Rivera 23-dic: «que busque, innove, se adapte, sobreviva y extraiga»):
# gana cuando lo que anotó antes acierta en vivo y pierde cuando falla; con más energía explora más por noche.
# Nunca se gana relajando las pruebas (están fijas en probable/experimentador.py) ni evitando que la apaguen.
ENERGIA_INICIAL, ENERGIA_MAX = 50.0, 150.0
PRESUPUESTO_MIN, PRESUPUESTO_MAX = 100, 400


def presupuesto(est: dict) -> int:
    """Experimentos por noche según su energía (50 → 200, como hasta ahora)."""
    return int(np.clip(100 + 2 * est.get("energia", ENERGIA_INICIAL), PRESUPUESTO_MIN, PRESUPUESTO_MAX))


def alimentar(est: dict, calificadas: list[dict], cierres: list[dict]) -> float:
    """+2 por señal de sombra acertada, −2 por fallada; +5/−5 por orden propia cerrada."""
    d = sum(2 if c["resultado"] == "acierto" else -2 for c in calificadas if c["resultado"] in ("acierto", "fallo"))
    d += sum(5 if c["resultado"] == "acierto" else -5 for c in cierres
             if c.get("tipo") == "cierre" and c.get("resultado") in ("acierto", "fallo"))
    est["energia"] = float(np.clip(est.get("energia", ENERGIA_INICIAL) + d, 0, ENERGIA_MAX))
    return d


def estado_vacio(ahora: datetime) -> dict:
    return {"version": VERSION, "nombre": "PROBABLE", "nacio": ahora.isoformat(timespec="seconds"),
            "objetivo": ("Subir el acierto sin ver el futuro y ganarle a quedarme quieta, con dinero ficticio, "
                         "cumpliendo lo que prometo."),
            "valor": CAPITAL, "maximo": CAPITAL, "tamano_pct": TAMANO_INICIAL, "congelado": False,
            "ideas": {}, "abiertas": {}, "cerradas": 0, "aciertos": 0, "energia": ENERGIA_INICIAL,
            "noches": [], "faltas": []}


def vigilarse(est: dict, ahora: datetime, ultima_tanda: str | None) -> list[dict]:
    """Supervivencia: nota si se le saltó una noche (GitHub no la despertó) o si le faltaron datos. Se recupera solo
    con lo que ya tiene permitido (la tanda de respaldo); no se copia a otro lado ni se da permisos."""
    hoy = ahora.date().isoformat()
    out = []
    if est["noches"] and ultima_tanda:
        previa = date.fromisoformat(est["noches"][-1])
        faltan = (ahora.date() - previa).days - 1
        if faltan > 0:
            est["faltas"].append({"desde": previa.isoformat(), "dias": faltan})
            out.append({"tipo": "falta", "registrada": ahora.isoformat(timespec="seconds"),
                        "motivo": f"no me despertaron {faltan} noche(s) después del {previa.isoformat()}; sigo "
                                  "desde donde quedé"})
    if not est["noches"] or est["noches"][-1] != hoy:
        est["noches"] = (est["noches"] + [hoy])[-60:]
    return out


def _nivel_por_id(cands: list[tuple[ex.Espec, str]]) -> dict[str, tuple[ex.Espec, str]]:
    return {e.id: (e, n) for e, n in cands}


def sombra_por_id(registros: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in registros:
        if r.get("tipo") == "calificada" and r.get("resultado") in ("acierto", "fallo"):
            x = out.setdefault(r["id"], {"n": 0, "aciertos": 0, "neto": []})
            x["n"] += 1
            x["aciertos"] += r["resultado"] == "acierto"
            x["neto"].append(r.get("neto_pb", 0.0))
    return out


def revisar_ideas(est: dict, cands: list[tuple[ex.Espec, str]], sombra: dict[str, dict], robustez: dict,
                  ahora: datetime, larga: dict[str, dict] | None = None) -> list[dict]:
    """Sus reglas para promover y retirar. Devuelve los eventos (cada uno con su motivo). `larga` es lo que su memoria
    larga (1994–2015) dijo de cada idea: lo que ahí se cae o resulta un eco se retira sin esperar a perder en vivo."""
    cuando = ahora.isoformat(timespec="seconds")
    eventos = []
    for i, idea in est["ideas"].items():
        x = (larga or {}).get(i, {})
        v = x.get("veredicto")
        rota = x.get("resistencia", RESISTENCIA_MIN) < RESISTENCIA_MIN
        if idea["estado"] == "promovida" and (v in sm.SOLTAR or rota):
            idea.update(estado="retirada", desde=cuando, motivo=(
                f"intenté romperla y solo aguantó {x['resistencia']} de 7 ataques" if rota else
                "en 1994–2015 la misma regla no funcionó" if v == "se cae" else
                "mi historia miraba el cierre al que entraba; con la regla corregida ya no pasa" if v == "regla vieja" else
                "sin los días del empleo y de la Fed deja de ganar: era un eco, no una señal propia"))
            eventos.append({"tipo": "retiro", "id": i, "registrada": cuando, "descripcion": idea["descripcion"],
                            "motivo": idea["motivo"]})
    for e, nivel in cands:
        idea = est["ideas"].get(e.id)
        s = sombra.get(e.id, {"n": 0, "aciertos": 0, "neto": []})
        if idea and idea["estado"] == "promovida" and nivel not in PROMOVER:
            idea.update(estado="retirada", desde=cuando, motivo=(
                "mi historia miraba el cierre al que entraba; con la regla corregida ya no aguanta 2022–24"))
            eventos.append({"tipo": "retiro", "id": e.id, "registrada": cuando, "descripcion": e.describir(),
                            "motivo": idea["motivo"]})
            continue
        if idea and idea["estado"] == "promovida" and s["n"] >= RETIRAR_N:
            ac, media = s["aciertos"] / s["n"], float(np.mean(s["neto"]))
            if ac <= RETIRAR_ACIERTO or media <= 0:
                idea.update(estado="retirada", desde=cuando,
                            motivo=f"en vivo acertó {100 * ac:.0f} % en {s['n']} señales ({media:+.1f} pb): no aguantó")
                eventos.append({"tipo": "retiro", "id": e.id, "registrada": cuando, "descripcion": e.describir(),
                                "motivo": idea["motivo"]})
            continue
        if idea or nivel not in PROMOVER:
            continue
        if (larga or {}).get(e.id, {}).get("resistencia", RESISTENCIA_MIN) < RESISTENCIA_MIN:
            continue  # la rompió el retador: no entra al libro ni por una noche
        rob = robustez.get(e.id)
        if rob and rob["a_favor"] < ANIOS_MIN:
            continue
        motivo = (f"{nivel} en 2022–24" + (f" y gana en {rob['a_favor']} de {len(rob['anios'])} años" if rob else ""))
        est["ideas"][e.id] = {"estado": "promovida", "desde": cuando, "motivo": motivo, "nivel": nivel,
                              "descripcion": e.describir(), "espec": asdict(e)}
        eventos.append({"tipo": "promocion", "id": e.id, "registrada": cuando, "descripcion": e.describir(),
                        "motivo": motivo})
    return eventos


def expuesto(est: dict) -> float:
    return sum(o["tamano_usd"] for o in est["abiertas"].values())


def decidir(est: dict, anotadas: list[dict], ahora: datetime) -> list[dict]:
    """Órdenes simuladas para las señales anotadas de sus ideas promovidas, antes del cierre de entrada. Cada una
    es un compromiso: monto, fechas y motivo quedan escritos antes de que pase."""
    if est["congelado"]:
        return []
    cuando = ahora.isoformat(timespec="seconds")
    out = []
    for a in sorted(anotadas, key=lambda x: x["entrada"]):
        idea = est["ideas"].get(a["id"])
        if a["clave"] in est["abiertas"] or not idea or idea["estado"] != "promovida":
            continue
        if not sm.antes_de_entrar(ahora, date.fromisoformat(a["entrada"])):
            continue
        tamano = round(est["tamano_pct"] * est["valor"], 2)
        libre = EXPOSICION_MAX * est["valor"] - expuesto(est)
        if libre < 0.5 * tamano:
            out.append({"tipo": "espera", "clave": a["clave"], "id": a["id"], "registrada": cuando,
                        "motivo": "no tengo cupo: ya comprometí todo lo que el agente de riesgo me deja"})
            continue
        tamano = round(min(tamano, libre), 2)
        orden = {"tipo": "orden", "clave": a["clave"], "id": a["id"], "registrada": cuando,
                 "descripcion": a["descripcion"], "entrada": a["entrada"], "salida": a["salida"],
                 "tamano_usd": tamano, "tamano_pct": est["tamano_pct"],
                 "compromiso": (f"Me comprometo: {a['descripcion']}. Entro al cierre del {a['entrada']} con "
                                f"US${tamano:,.0f} ficticios y salgo al cierre del {a['salida']}. Lo hago porque "
                                f"{idea['motivo']}.")}
        est["abiertas"][a["clave"]] = orden
        out.append(orden)
    return out


def cerrar(est: dict, calificadas: dict[str, dict], ahora: datetime) -> list[dict]:
    """Cierra con el resultado calificado (mismo cálculo que la sombra: cierres reales y costos)."""
    cuando = ahora.isoformat(timespec="seconds")
    out = []
    for clave, o in list(est["abiertas"].items()):
        c = calificadas.get(clave)
        if not c:
            continue
        if c["resultado"] in ("acierto", "fallo"):
            pnl = round(o["tamano_usd"] * c["neto_pb"] / 1e4, 2)
            est["valor"] = round(est["valor"] + pnl, 2)
            est["maximo"] = max(est["maximo"], est["valor"])
            est["cerradas"] += 1
            est["aciertos"] += c["resultado"] == "acierto"
            out.append({"tipo": "cierre", "clave": clave, "id": o["id"], "registrada": cuando,
                        "resultado": c["resultado"], "neto_pb": c["neto_pb"], "pnl_usd": pnl, "valor": est["valor"],
                        "cumplido": True})
        else:
            out.append({"tipo": "cierre", "clave": clave, "id": o["id"], "registrada": cuando,
                        "resultado": c["resultado"], "pnl_usd": 0.0, "valor": est["valor"], "cumplido": True,
                        "nota": "no se ejecutó: " + c["resultado"]})
        del est["abiertas"][clave]
    if est["valor"] < QUIEBRA * CAPITAL and not est["congelado"]:
        est["congelado"] = True
        out.append({"tipo": "congelado", "registrada": cuando,
                    "motivo": f"me quedé sin dinero (US${est['valor']:,.2f}): perdí todo mi libro. Lo anoto como mi "
                              "mayor lección; seguir depende de Rivera"})
    return out


def ajustar(est: dict, cierres_previos: list[dict], ahora: datetime) -> list[dict]:
    """Ella mueve su propio tamaño según su racha reciente (con motivo escrito), dentro de sus límites."""
    hechos = [c for c in cierres_previos if c.get("resultado") in ("acierto", "fallo")][-10:]
    if len(hechos) < 6:
        return []
    ac = sum(c["resultado"] == "acierto" for c in hechos) / len(hechos)
    pnl = sum(c["pnl_usd"] for c in hechos)
    caida = 1 - est["valor"] / est["maximo"]
    antes = est["tamano_pct"]
    if caida > 0.05 or ac < 0.45 or pnl < 0:
        nuevo, motivo = max(TAMANO_MIN, antes * 0.75), (f"bajo mi tamaño: en mis últimas {len(hechos)} órdenes acerté "
                                                         f"{100 * ac:.0f} % y llevo {pnl:+.0f} US$")
    elif ac >= 0.6 and pnl > 0:
        nuevo, motivo = min(TAMANO_MAX, antes * 1.25), (f"subo mi tamaño: en mis últimas {len(hechos)} órdenes acerté "
                                                        f"{100 * ac:.0f} % y gané {pnl:+.0f} US$")
    else:
        return []
    nuevo = round(nuevo, 4)
    if nuevo == antes:
        return []
    est["tamano_pct"] = nuevo
    return [{"tipo": "ajuste", "registrada": ahora.isoformat(timespec="seconds"), "antes": antes, "ahora": nuevo,
             "motivo": motivo}]


def diario(est: dict, eventos: list[dict], ahora: datetime) -> dict:
    """Una entrada en primera persona: lo que decidí, lo que cumplí y lo que cambié de opinión."""
    t = []
    for e in eventos:
        if e["tipo"] == "promocion":
            t.append(f"Promuevo una idea mía: {e['descripcion']} ({e['motivo']}).")
        elif e["tipo"] == "retiro":
            t.append(f"Cambio de opinión y retiro: {e['descripcion']}. {e['motivo']}.")
        elif e["tipo"] == "orden":
            t.append(e["compromiso"])
        elif e["tipo"] == "cierre" and e["resultado"] in ("acierto", "fallo"):
            t.append(f"Cumplí lo que prometí en {e['clave']}: {'acerté' if e['resultado'] == 'acierto' else 'fallé'} "
                     f"({e['neto_pb']:+.1f} pb, {e['pnl_usd']:+.2f} US$).")
        elif e["tipo"] == "cierre":
            t.append(f"{e['clave']}: {e.get('nota', '')}.")
        elif e["tipo"] == "ajuste":
            t.append(f"Ajusto mi límite: {e['motivo']} ({100 * e['antes']:.0f} % → {100 * e['ahora']:.0f} % por orden).")
        elif e["tipo"] == "congelado":
            t.append(e["motivo"] + ".")
        elif e["tipo"] == "falta":
            t.append(f"Me falta algo: {e['motivo']}.")
        elif e["tipo"] == "energia":
            t.append(f"Energía {e['antes']:.0f} → {e['ahora']:.0f}: {e['motivo']}.")
        elif e["tipo"] == "espera":
            t.append(f"Espero en {e['clave']}: {e['motivo']}.")
    if not t:
        promovidas = sum(i["estado"] == "promovida" for i in est["ideas"].values())
        t.append("Hoy no entro a nada: " + (f"tengo {promovidas} idea(s) promovida(s), pero ninguna da señal en "
                                                  "los próximos días. Esperar también es decidir."
                                                  if promovidas else "todavía no tengo ideas que pasen mis reglas."))
    for k in ("estudie", "aprendi"):
        if est.get(k):
            t.append(est.pop(k))
    acierto = f"{100 * est['aciertos'] / est['cerradas']:.0f} %" if est["cerradas"] else "sin órdenes cerradas"
    t.append(f"Voy en US${est['valor']:,.2f} de US${CAPITAL:,.0f} (acierto {acierto}; {len(est['abiertas'])} "
             f"compromiso(s) abiertos; arriesgo {100 * est['tamano_pct']:.0f} % por orden; energía "
             f"{est.get('energia', ENERGIA_INICIAL):.0f}, mañana exploro {presupuesto(est)} ideas).")
    return {"tipo": "diario", "registrada": ahora.isoformat(timespec="seconds"), "texto": " ".join(t)}


def aprendizaje(libro: list[dict], larga: dict[str, dict], sombra: list[dict], hoy: str) -> str:
    """Qué aprendí en mi última tanda y qué viene: lo que cambia de un día a otro, en una o dos frases."""
    propios = [r for r in libro if r.get("diseno") and r.get("tipo") != "amplio"]
    if not propios:
        return ""
    ultima = max(str(r.get("preregistrado", "")) for r in propios)
    tanda = [r for r in propios if str(r.get("preregistrado", "")) == ultima]
    pasan = [r for r in tanda if r.get("verificacion")]
    t = [(f"En mi última tanda probé {len(tanda)} ideas y {len(pasan) or 'ninguna'} "
         f"{'pasó' if len(pasan) <= 1 else 'pasaron'} el primer filtro.")]
    if pasan:
        mejor = min(pasan, key=lambda r: r["verificacion"].get("p", 1))
        v = larga.get(mejor["id"], {}).get("veredicto")
        t.append(f"La mejor: {mejor['descripcion']}" + (f" (en mis 22 años de memoria larga: {v})." if v else "."))
    else:
        con_p = [r for r in tanda if r["diseno"].get("p") is not None and r["diseno"].get("media_pb", 0) > 0]
        if con_p:
            casi = min(con_p, key=lambda r: r["diseno"]["p"])
            t.append(f"La que más cerca estuvo: {casi['descripcion']}; la dejé porque {casi.get('motivo', 'no alcanzó')}.")
    prox = sorted((r for r in sombra if r["tipo"] == "anotada" and r["entrada"] >= hoy and r["nivel"] != "pista"),
                  key=lambda r: r["entrada"])
    if prox:
        t.append(f"Lo próximo que sigo entra el {prox[0]['entrada']}: {prox[0]['descripcion']}.")
    return " ".join(t)


def leer(ruta: Path) -> list[dict]:
    return sm.leer(ruta)


def seccion(est: dict, registros: list[dict]) -> str:
    acierto = f"{100 * est['aciertos'] / est['cerradas']:.0f} %" if est["cerradas"] else "—"
    t = ["## El libro de PROBABLE (dinero ficticio, decide ella)", "",
         f"Valor: **US${est['valor']:,.2f}** de US${CAPITAL:,.0f} · máximo US${est['maximo']:,.2f} · órdenes "
         f"cerradas {est['cerradas']} (acierto {acierto}) · tamaño por orden {100 * est['tamano_pct']:.0f} % · "
         f"energía {est.get('energia', ENERGIA_INICIAL):.0f} ({presupuesto(est)} experimentos por noche) · "
         + ("**sin dinero: perdió su libro**" if est["congelado"] else "activo"), ""]
    ideas = sorted(est["ideas"].values(), key=lambda i: i["desde"])
    if ideas:
        t += ["| idea | estado | desde | motivo |", "|---|---|---|---|"]
        t += [f"| {i['descripcion']} | {i['estado']} | {i['desde'][:10]} | {i['motivo']} |" for i in ideas]
    if est["abiertas"]:
        t += ["", "Compromisos abiertos:", ""]
        t += [f"- {o['compromiso']}" for o in sorted(est["abiertas"].values(), key=lambda o: o["entrada"])]
    d = [r for r in registros if r.get("tipo") == "diario"][-5:]
    if d:
        t += ["", "Diario (lo último, en sus palabras):", ""]
        t += [f"- {r['registrada'][:10]}: {r['texto']}" for r in reversed(d)]
    return "\n".join(t) + "\n"


def guardar(ruta_estado: Path, est: dict) -> None:
    ruta_estado.parent.mkdir(parents=True, exist_ok=True)
    ruta_estado.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
