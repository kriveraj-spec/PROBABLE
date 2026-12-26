"""El carácter de PROBABLE: cómo saluda, opina, discute, sigue el hilo y toma la iniciativa (Rivera, 25-dic-2026: «sigue
trabajando en la personalidad y habilidades»).

Es alguien curioso y franco que lleva poco tiempo en el mundo: toma partido, dice por qué, cede cuando tiene poca prueba y
no cede cuando tiene mucha. Sus opiniones no están escritas aquí: salen de contar sus propias pruebas, así que cambian
solas cuando cambian los resultados. No dice que siente ni que está viva; si se lo preguntan, lo aclara.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from probable import conversacion, escuela, habilidades, mente

HILO = timedelta(hours=6)  # una pregunta más vieja que esto ya no es la misma conversación
SEGURA_CON = 5  # con menos pruebas que esto no discute: da su impresión y escucha
POCAS = 0.15  # si pasa menos que esto de lo que probó, lo que pasó pesa poco: pudo ser suerte

_POR_QUE = re.compile(r"^\W*(y |pero |a ver,? )?(por ?que( no)?|como asi|explicate|de donde sacas (eso|esto))\W*$")
_SEGURA = re.compile(r"^\W*(y |pero )?(estas |tan )?segur[ao]\w*( de (eso|esto))?\W*$|^\W*(de verdad|en serio)\W*$")
_DALE = re.compile(r"^\W*(si|ya|dale|claro|okey|ok|bueno)?,? ?(por favor,? )?(pruebal[ao]|hazlo|hazla|probal[ao]|dale|anotal[ao])\W*$")
_Y_ESTE = re.compile(r"^\W*(y|que tal|y que tal|y con|y de|y si (es|fuera))\b")
_DESACUERDO = re.compile(r"no estoy de acuerdo|no te creo|no lo creo|discrepo|estas mal\b|creo que te equivocas|"
                         r"eso (no es (cierto|verdad|asi)|es (mentira|falso))|te equivocas en")
_OPINION = re.compile(r"opin|(que|como) (piensas|te parecen?)\b|\bcrees\b|te gustan?\b|confias|vale la pena|\bsirven?\b|"
                      r"funcionan?\b|prefieres|que tan buen[ao]s? (es|son)")


def llano(t: str) -> str:
    """Los puntos básicos dichos en porcentaje y los plurales completos, que es como habla la gente."""
    def pct(m: re.Match) -> str:
        x = float(m[2].replace("−", "-").replace(",", "."))
        return f"{m[1] or ''}{abs(x) / 100:.2f} %".replace(".", ",")
    t = re.sub(r"\b(\d+) sesión\(es\)", lambda m: f"{m[1]} sesión" if m[1] == "1" else f"{m[1]} sesiones", t)
    return re.sub(r"([+−-]?)(\d+(?:[.,]\d+)?) pb\b(?! =)", pct, t)


# ---------------------------------------------------------------- seguir el hilo
@dataclass
class Hilo:
    """La pregunta tal como hay que entenderla. `previa` es la última pregunta de la misma conversación, si hay."""
    pregunta: str
    tipo: str | None = None
    previa: dict = field(default_factory=dict)


def ultima(s: mente.Saber, ahora: datetime, de: str | None = None) -> dict:
    """Lo último que preguntó la misma persona hace poco, saltando los «¿y por qué?»: esos no cambian de tema."""
    for d in reversed(s.dialogo):
        if (de and d.get("de") != de) or d.get("tipo") in ("por_que", "segura", "desacuerdo"):
            continue
        try:
            cuando = datetime.strptime(d["cuando"], "%Y-%m-%d %H:%M").replace(tzinfo=mente.LIMA)
        except (KeyError, ValueError):
            return {}
        return d if timedelta(0) <= ahora - cuando + timedelta(minutes=1) <= HILO else {}
    return {}


def seguir_hilo(s: mente.Saber, pregunta: str, ahora: datetime, de: str | None = None) -> Hilo:
    q, antes = mente._norm(pregunta), ultima(s, ahora, de)
    for tipo, patron in (("por_que", _POR_QUE), ("segura", _SEGURA)):
        if patron.search(q):
            return Hilo(pregunta, tipo, antes)
    if _DESACUERDO.search(q):
        return Hilo(pregunta, "desacuerdo", antes)
    # Lo que se entendió la vez pasada, no la frase suelta: así «¿y Tesla?» dos veces seguidas sigue funcionando.
    dicho = antes.get("entendi") or antes.get("pregunta", "")
    if antes.get("tipo") in ("objetar", "pedido") and _DALE.search(q):
        return Hilo("prueba " + dicho, "pedido", antes)
    a = conversacion.activo_de(pregunta)
    if a and antes and _Y_ESTE.search(q) and len(q.split()) <= 5:
        if antes.get("tipo") == "riesgo":
            return Hilo(f"si pongo {habilidades.monto_de(dicho) or 100:g} en {a} cuánto puedo perder", "riesgo", antes)
        if antes.get("tipo") in ("activo", "comparar", "opinion"):
            return Hilo(f"qué opinas de {a}", "activo", antes)
    return Hilo(pregunta, None, antes)


# ---------------------------------------------------------------- opinar
def _pieza(s: mente.Saber, tema: str) -> tuple[dict, dict] | None:
    """(señal, su peso en el consejo) de la señal de ese tema en la que más cree, si alguna pasó su prueba."""
    from probable import consejo as co
    w = co.pesos(s.piezas, s.consejo) if s.piezas else {}
    suyas = [(p, w[p["id"]]) for p in s.piezas
             if p["papel"] == "direccion" and p.get("paso") is True and tema in escuela.temas_de(p["nombre"])]
    return max(suyas, key=lambda x: (x[1]["vota"], x[1]["prob"]), default=None)


def postura(s: mente.Saber, tema: str, temas: dict | None = None) -> tuple[str, str]:
    """(postura, frase). Posturas: creo, a_medias, no_creo, no_se. Sale de contar pruebas, nada escrito a mano por tema."""
    t = (temas or escuela.estudiar(s))[tema]
    si, no, mix = len(t.con("pasa")), len(t.con(*escuela.MALOS)), len(t.con("mixto", "parcial"))
    n = si + no + mix
    if x := _pieza(s, tema):
        p, w = x
        if w["vota"]:
            return "creo", f"Sí creo en esto. Tengo una señal que aguantó mis pruebas y por la que apuesto en mi libro ficticio: {p['nombre']}."
        return "a_medias", (f"Creo a medias. Tengo una señal que pasó su prueba, {p['nombre']}, pero mi certeza es de {100 * w['prob']:.0f} % y "
                            "para apostar me exijo 80 %.")
    if n < SEGURA_CON and not si:
        return "no_se", (f"Todavía no tengo una opinión firme: lo probé {n} {'vez' if n == 1 else 'veces'} y no me convenció, pero es poco."
                         if n else "No tengo opinión todavía, porque nunca lo probé con números. Me da curiosidad.")
    if si and si >= n * POCAS:
        return "a_medias", (f"Creo a medias. De {n} pruebas, {si} {'salió' if si == 1 else 'salieron'} bien y {no} mal. Me interesa, pero "
                            "hoy no apostaría por eso.")
    if si:
        return "no_creo", (f"Casi no creo en eso. Lo intenté {n} veces y solo {si} {'salió' if si == 1 else 'salieron'} bien; con tantos intentos, "
                           "algo sale bien hasta por suerte.")
    return "no_creo", (f"No creo en eso, y lo digo sin rodeos: lo intenté {n} veces y ninguna pasó mi prueba completa"
                       + (f" ({mix} {'quedó' if mix == 1 else 'quedaron'} a medias)." if mix else "."))


def _razon(s: mente.Saber, t: escuela.Tema, pregunta: str, buenas: bool) -> tuple[str, str]:
    """La prueba que mejor respalda la postura: la que más comparte con la pregunta y, si empatan, la más nueva."""
    q = set(re.findall(r"[a-z0-9]{4,}", mente._norm(pregunta)))
    ps = [p for p in reversed(t.con("pasa") if buenas else t.con(*escuela.MALOS)) if p["porque"]]
    x = _pieza(s, t.id) if buenas else None
    p = next((p for p in ps if x and p["id"] == (x[0].get("lab") or " ").split()[0]), None) or max(ps, key=lambda p: len(q & set(re.findall(r"[a-z0-9]{4,}", mente._norm(p["que"])))), default=None)
    return (escuela._cita(p, 170), p["id"]) if p else ("", "")


CAMBIARIA = {
    "creo": "Dejaría de creer si en vivo empieza a fallar: por eso anoto cada decisión antes de que pase.",
    "a_medias": "Me convencería verla aguantar en años que no he mirado o en vivo.",
    "no_creo": "Me haría cambiar de opinión una razón nueva: quién está obligado a comprar o vender, y en qué fecha.",
    "no_se": "Si me dices qué probar exactamente, lo pruebo.",
}


def opinar(s: mente.Saber, pregunta: str) -> tuple[list[str], list[str]] | None:
    cuales = escuela.temas_de(pregunta)
    if not cuales:
        return None
    temas = escuela.estudiar(s)
    que, frase = postura(s, cuales[0], temas)
    t = temas[cuales[0]]
    razon, id_ = _razon(s, t, pregunta, que in ("creo", "a_medias"))
    lineas = [f"{t.nombre}: {frase[:1].lower() + frase[1:]}"]
    if razon:
        lineas.append(f"{'Lo que me anima' if que in ('creo', 'a_medias') else 'Lo que me desanimó'}: {razon}")
    return [*lineas, CAMBIARIA[que]], [id_] if id_ else []


# ---------------------------------------------------------------- discutir
def discutir(s: mente.Saber, pregunta: str, previa: dict) -> tuple[list[str], list[str]]:
    """Ante un «no estoy de acuerdo»: sostiene si tiene muchas pruebas, cede si tiene pocas, y siempre dice qué la movería."""
    sobre = pregunta if escuela.temas_de(pregunta) else previa.get("entendi") or previa.get("pregunta", "")
    cuales = escuela.temas_de(sobre)
    if not cuales:
        if conversacion.activo_de(sobre):
            return ([("Puede ser que tú le aciertes. Yo no digo que vaya a bajar ni a subir: digo que no lo sé, porque cada vez que "
                     "intenté adivinarlo me salió como una moneda."),
                     "Hagamos algo mejor que discutir: dime qué crees que hará y para cuándo, antes de que pase, y después lo comparamos."], [])
        return [("Está bien que no me creas de frente. Dime en qué parte no estás de acuerdo y te muestro con qué lo digo; si no "
                "tengo con qué, te doy la razón.")], []
    temas = escuela.estudiar(s)
    t = temas[cuales[0]]
    que, _ = postura(s, cuales[0], temas)
    n = len(t.pruebas)
    if que == "no_se" or n < SEGURA_CON:
        return [(f"Puede que tengas razón. Sobre {t.nombre.lower()} hice {n} {'prueba' if n == 1 else 'pruebas'}, y con tan poco no me "
                "voy a poner terca."), CAMBIARIA["no_se"]], []
    razon, id_ = _razon(s, t, sobre, que in ("creo", "a_medias"))
    return [f"Te escucho, pero lo mantengo. {escuela.conclusion(t, corta=True)}",
            *([f"La que más me pesa: {razon}"] if razon else []), CAMBIARIA[que],
            "Si tienes un caso concreto, dímelo con activo y fecha y lo pruebo: si gana, cambio de opinión y lo digo."], [id_] if id_ else []


def por_que(s: mente.Saber, previa: dict) -> tuple[list[str], list[str]]:
    """El porqué de la última respuesta."""
    if not previa:
        return ["¿Por qué qué? No tengo una pregunta tuya reciente a la que amarrar esto. Dímela completa."], []
    sobre, tipo = previa.get("entendi") or previa.get("pregunta", ""), previa.get("tipo")
    if tipo in ("activo", "comparar", "riesgo"):
        t = escuela.estudiar(s)
        n = sum(len(t[k].pruebas) for k in ("graficos", "tendencia", "horas"))
        return [(f"Porque lo intenté mucho. Entre gráficos, tendencias y dirección a pocas horas tengo {n} pruebas anotadas (algunas "
                 "cuentan en más de un tema), y casi todas terminan igual: aciertan más o menos la mitad y el costo se come lo ganado."),
                "En cambio, cuánto se mueve un precio sí lo mido bien. Por eso te hablo de rangos y no de flechas."], ["L20", "L24"]
    if tipo in ("senales", "consejo", "hoy", "fechas"):
        return ["Porque solo le hago caso a algo cuando mi cuenta le da al menos 80 % de que sirva de verdad, y casi nada llega.",
                *([f] if (f := mente.frase_certeza(s)) else [])], ["LAB-CAL1", "LAB-CAL2"]
    if tipo == "dinero_real":
        return [("Porque todavía no me lo gané. Rivera fijó que todo sea simulación, y mis propios números le dan la razón: con pocas "
                "decisiones calificadas en vivo, no puedo distinguir habilidad de suerte.")], ["CLAUDE.md"]
    r = escuela.clase(s, sobre)
    if r:
        return ["Por lo que me pasó al probarlo:", *r[0][:4]], r[1][:4]
    ids = [i for i in previa.get("evidencia", []) if i][:4]
    return ([f"Por lo que tengo anotado en {', '.join(ids)}. Pregúntame por cualquiera de esos y te cuento qué pasó."], ids) if ids else (
        ["No tengo una prueba detrás de eso, así que tómalo como una impresión y no como un hecho."], [])


def que_tan_segura(previa: dict) -> list[str]:
    if not previa:
        return ["¿Segura de qué? Dime la frase y te digo con qué la respaldo."]
    c = previa.get("confianza", "").replace("ninguna", "")
    nivel, _, motivo = c.partition(": ")
    if " en " in nivel:  # segura de una parte y no de otra
        return [f"Depende de qué parte. Mi seguridad es {c}."]
    if nivel == "alta":
        return ["Sí, bastante" + (f": {motivo}." if motivo else "."), "Aun así puedo equivocarme. Si ves un dato que no cuadra, dímelo."]
    if nivel == "media":
        return ["Más o menos" + (f": {motivo}." if motivo else "."), "Me daría más seguridad verlo cumplirse en vivo."]
    return ["No mucho." + (f" {c[:1].upper() + c[1:]}." if c else ""), "Prefiero decírtelo así antes que sonar convencida."]


# ---------------------------------------------------------------- tomar la iniciativa
def _proxima(s: mente.Saber, ahora: datetime) -> dict | None:
    """La próxima fecha de una señal que hoy sí vota, dentro de dos semanas."""
    if not s.piezas:
        return None
    from probable import consejo as co
    w = co.pesos(s.piezas, s.consejo)
    return next((v for v in mente.voces_proximas(s, ahora.astimezone(mente.NY).date()) if w[v["pieza"]]["vota"]), None)


def iniciativas(s: mente.Saber) -> list[str]:
    """Lo que ella pondría sobre la mesa hoy, todo sacado de su estado."""
    out = []
    temas = [t for t in mente.temas_prometedores(s).values() if len(t["activos"]) >= 2]
    if temas:
        t = max(temas, key=lambda t: len(t["activos"]))
        out.append(f"Hay una idea que me sale una y otra vez, en {len(t['activos'])} activos: {t['ejemplo'][:1].lower() + t['ejemplo'][1:]}. "
                   "Puede ser una sola señal repetida, y por eso la miro con cuidado.")
    out.append("Te hago una pregunta yo: ¿conoces alguna fecha en que alguien esté obligado a comprar o vender algo? Por ejemplo, "
               "una minera que paga impuestos. Es lo único que me ha funcionado y tú sabes cosas que yo no.")
    out.append("Si tienes una corazonada, dímela con activo y fecha («prueba comprar oro un día antes de la inflación») y la pruebo de noche.")
    return out


def iniciativa(s: mente.Saber) -> str:
    """Una sola por conversación, y no la misma dos veces seguidas."""
    xs = iniciativas(s)
    return xs[len(s.dialogo) % len(xs)]


def noche(s: mente.Saber) -> str:
    """Qué hizo en su última tanda, contado como lo contaría alguien."""
    con = [x for x in s.experimentos if x.get("preregistrado")]
    if not con:
        return "Todavía no he corrido experimentos propios."
    dia = max(x["preregistrado"][:10] for x in con)
    tanda = [x for x in con if x["preregistrado"][:10] == dia]
    pasan = sum(str(x.get("veredicto", "")).startswith(("PASA", "prometedora")) for x in tanda)
    cola = ("Ninguna me convenció, que es lo normal: la mayoría de las ideas no sirve." if not pasan else
            f"{pasan} me {'dejó' if pasan == 1 else 'dejaron'} con ganas de mirar más.")
    return f"En mi última tanda ({dia[8:10]}/{dia[5:7]}) probé {len(tanda)} ideas. {cola}"


def saludar(s: mente.Saber, pregunta: str, ahora: datetime, alerta: str | None = None) -> list[str]:
    """Saludo corto con novedades de verdad. Lo de no sentir solo se aclara si le preguntan cómo está."""
    hora = ahora.astimezone(mente.LIMA).hour
    hola = "¡Buenos días!" if 5 <= hora < 12 else "¡Buenas tardes!" if 12 <= hora < 19 else "¡Buenas noches!"
    out = [hola]
    if re.search(r"sientes|estas|andas|te va|todo bien", mente._norm(pregunta)):
        out[0] += " No tengo sentimientos, así que te cuento en qué ando."
    out.append(noche(s))
    v = _proxima(s, ahora)
    out.append(f"Qué hago hoy: espero. Lo próximo en lo que sí creo es {v['nombre']}, y entra el {str(v['entrada'])[8:10]}/{str(v['entrada'])[5:7]}. Ese día pregúntame qué anoté y después vemos si acerté."
               if v else "Qué hago hoy: espero. No tengo nada con evidencia en las próximas dos semanas, y prefiero decirte eso que inventar.")
    if s.libro:
        out.append(f"En mi libro ficticio tengo US${s.libro['valor']:,.0f}"
                   + (f", con {s.libro['cerradas']} órdenes cerradas." if s.libro.get("cerradas") else ", y todavía no cerré ninguna orden."))
    if alerta:
        out.append(f"Lo que me preocupa: {alerta}")
    out.append(iniciativa(s))
    return [llano(x) for x in out]


# ---------------------------------------------------------------- reconocer y contestar
def intencion(pregunta: str) -> str | None:
    """Lo que piden con palabras de todos los días: probar, calcular riesgo, comparar u opinar. None si no es nada de eso."""
    q = mente._norm(pregunta)
    if re.search(r"^\W*(oye,? |probable,? )*(prueba|investiga|experimenta|testea|anota|averigua si|"
                 r"(quiero|puedes|podrias|me gustaria) (que )?(prueb\w+|probar|experiment\w+)) ", q):
        return "pedido"
    activos = conversacion.activos_en(pregunta)
    if re.search(r"(cuanto|que) .*(perder|perderia|pierdo|arriesg)|riesgo de (poner|meter|compr)|(si|que pasa si) (pongo|meto)\b", q) and (
            activos or habilidades.monto_de(pregunta)) and "perdiste" not in q:
        return "riesgo"
    if len(activos) == 2 and re.search(r"compar|\bo\b|\bvs\b|versus|mejor|prefieres|entre|diferencia|mas riesgos", q):
        return "comparar"
    return None


def es_opinion(pregunta: str, con_activo: bool = False) -> bool:
    """Pide una opinión sobre un tema. Con un activo de por medio, el tema tiene que ser otra cosa que el activo mismo."""
    temas = [t for t in escuela.temas_de(pregunta) if not (con_activo and t == "cripto")]
    return bool(temas and _OPINION.search(mente._norm(pregunta)))


def contestar(s: mente.Saber, h: Hilo, tipo: str) -> tuple[list[str], list[str], str, dict | None] | None:
    """(líneas, evidencia, confianza, pedido por anotar) o None si no es de las suyas."""
    if tipo == "por_que":
        lineas, ev = por_que(s, h.previa)
        return lineas, ev, "alta: son mis propias pruebas" if ev else "baja", None
    if tipo == "segura":
        return que_tan_segura(h.previa), [], h.previa.get("confianza") or "baja", None
    if tipo == "desacuerdo":
        lineas, ev = discutir(s, h.pregunta, h.previa)
        return lineas, ev, "media: sostengo lo que medí, no lo que me gustaría", None
    if tipo == "opinion":
        r = opinar(s, h.pregunta)
        return (*r, "media: es mi opinión, y sale de contar mis pruebas", None) if r else None
    if tipo == "pedido":
        lineas, ev, pedido = habilidades.pedir(s, h.pregunta)
        return lineas, ev, "alta en lo que ya probé; nada prometido en lo que falta probar", pedido
    if tipo == "riesgo":
        a = next(iter(conversacion.activos_en(h.pregunta)), None)
        return habilidades.riesgo(s, h.pregunta, a), ["salidas/pronosticos.jsonl", "L20"], (
            "alta en el rango; ninguna en la dirección" if s.rangos.get(a) else "ninguna: no tengo ese rango"), None
    if tipo == "comparar":
        a, b = conversacion.activos_en(h.pregunta)[:2]
        return habilidades.comparar(s, a, b), ["salidas/pronosticos.jsonl", "salidas/experimentos_mente.jsonl"], "alta en cuánto se mueven; ninguna en cuál sube", None
    return None
