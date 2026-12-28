"""Preguntas de persona a persona: lo que la mente contestaba con una búsqueda por palabras que no venía al caso.

En el examen del 25-dic-2026 (36 preguntas como las haría Rivera) la mente respondía otra cosa en casi la mitad: a
«¿qué tan bueno eres?» contestaba con una lección cualquiera y a «¿estás viva?», que no sabía. Aquí cada pregunta de ese
tipo se contesta con sus propios registros. Si no hay dato, lo dice. No da consejos de inversión con dinero real.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

from probable import cot, curiosidad, escuela, integracion, mente, mundo, trader
from probable.memoria_larga import APODOS

NOMBRES = {
    "NVDA": "nvidia", "TSLA": "tesla", "AAPL": "apple", "MSFT": "microsoft", "AMZN": "amazon", "GOOGL": "google|alphabet",
    "NFLX": "netflix", "GLD": "oro", "SLV": "plata metal", "USO": "petroleo", "CPER": "cobre", "FCX": "freeport",
    "SCCO": "southern copper|southern", "BTC/USD": "bitcoin|btc", "ETH/USD": "ethereum|eth", "PEPE/USD": "pepe",
    "SPY": "el sp|s&p|sp500|s p 500", "QQQ": "nasdaq", "TLT": "bonos largos", "JPM": "jp ?morgan", "DIS": "disney",
    "SBUX": "starbucks", "CVX": "chevron", "KO": "coca ?cola", "WMT": "walmart", "AMD": "amd", "INTC": "intel",
}
PARECEN_PALABRAS = ("CAT", "XOM", "VNQ", "DIA")  # en minúsculas no cuentan: «dia» casi siempre es el día
ACTIVOS = (*APODOS, "HYG", "LQD", "GLD", "SLV", "USO", "UNG", "CPER", "EEM", "EFA", "FXI", "EWZ")
PALABRAS = {
    "rebalanceo": ("Muchos fondos deben tener siempre la misma mezcla, por ejemplo 60 % acciones y 40 % bonos. Si en el mes "
                   "ganaron las acciones, al final del mes les sobran acciones: venden acciones y compran bonos. Como esa "
                   "fecha se conoce antes, se puede esperar ese empujón."),
    "subasta": ("El gobierno de Estados Unidos pide dinero prestado vendiendo bonos en fechas anunciadas. Antes de una venta "
                "grande los compradores suelen esperar un mejor precio, y los bonos pueden aflojar esos días."),
    "fed": ("La Fed es el banco central de Estados Unidos. Ocho veces al año anuncia la tasa de interés, y ese día casi todo "
            "el mercado se mueve."),
    "empleo": ("El primer viernes de cada mes, más o menos, Estados Unidos publica cuánta gente consiguió trabajo. Si la "
               "economía se ve fuerte, suelen subir las acciones y bajar los bonos."),
    "ipc": "El IPC es la medida oficial de cuánto subieron los precios en el mes, o sea la inflación.",
    "bono": ("Un bono es un préstamo que le haces a un gobierno o a una empresa. TLT es un fondo que junta bonos largos del "
             "gobierno de Estados Unidos; cuando suben las tasas de interés, TLT baja."),
    "spy": "SPY es un fondo que junta a las 500 empresas más grandes de Estados Unidos: comprarlo es comprar un poco de todas.",
    "stop": "Un stop es el precio al que decides salir para que una pérdida no crezca. Se fija antes de entrar.",
    "corto": ("Vender en corto es ganar si algo baja: vendes algo prestado y lo recompras después. Si sube, pierdes, y la "
              "pérdida no tiene tope."),
    "rsi": ("El RSI es un número de 0 a 100 que resume qué tan rápido subió o bajó un precio. Lo probé de muchas formas y solo "
            "no sirvió para adivinar la dirección."),
    "volatilidad": "Volatilidad es cuánto se mueve un precio, para arriba o para abajo. Dice cuánto riesgo hay, no hacia dónde va.",
    "punto basico|pb|puntos basicos": "Un punto básico (pb) es una centésima de 1 %. Cien pb son 1 %.",
    "costo": "Cada vez que entras y sales pagas un poquito. Si lo que esperas ganar es menor que ese costo, pierdes aunque aciertes.",
    "azar|suerte": ("Si pruebo miles de ideas, algunas salen bien por suerte. Por eso comparo cada una con días cualquiera y "
                    "le pido más mientras más ideas pruebo."),
}
EXPLICA = re.compile(r"(que (es|son|significa)|explica(me)?|como funciona)\b")


def _norm(t: str) -> str:
    return mente._norm(t)


def activo_de(pregunta: str) -> str | None:
    """El activo que nombra la pregunta (ticker en mayúsculas o nombre común), o None."""
    for a in ACTIVOS:
        if len(a) >= 2 and re.search(rf"\b{a}\b", pregunta):
            return a
    q = _norm(pregunta)
    for a in ACTIVOS:  # en minúsculas solo los de 3 letras o más que no son palabras del español
        if len(a) >= 3 and a not in PARECEN_PALABRAS and re.search(rf"\b{a.lower()}\b", q):
            return a
    return next((a for a, n in NOMBRES.items() if re.search(rf"\b({n})\b", q)), None)


def activos_en(pregunta: str) -> list[str]:
    """Todos los activos que nombra la pregunta, en el orden en que aparecen."""
    q, donde = _norm(pregunta), {}
    for a in ACTIVOS:
        m = re.search(rf"\b{a}\b", pregunta) or (
            re.search(rf"\b{a.lower()}\b", q) if len(a) >= 3 and a not in PARECEN_PALABRAS else None)
        if m and len(a) >= 2:
            donde[a] = m.start()
    for a, n in NOMBRES.items():
        if a not in donde and (m := re.search(rf"\b({n})\b", q)):
            donde[a] = m.start()
    return sorted(donde, key=donde.get)


def senales(s: mente.Saber) -> list[str]:
    """Las señales que hoy sostiene, de la más fuerte a la más débil, y cuánto les cree."""
    from probable import consejo as co
    out, w = [], co.pesos(s.piezas, s.consejo) if s.piezas else {}
    por = {p["id"]: p for p in s.piezas}
    votan = sorted((x for x in w.values() if x["vota"]), key=lambda x: -x["peso"])
    retos = {r["id"]: r for r in s.retos}
    if votan:
        out.append("Estas son las únicas señales a las que hoy les hago caso para decir si algo sube o baja:")
        for x in votan:
            r = retos.get(x["id"])
            out.append(f"- {por[x['id']]['nombre']}: mi cuenta da {co._pct(x['prob'])} de que de verdad sirva; espero unos "
                       f"{x['espero_pb']:.1f} pb por vez (100 pb = 1 %)."
                       + (f" Intenté romperla y aguantó {r['resistencia']} de {len(r['ataques'])} ataques." if r else ""))
    if cerca := mente.casi(s.piezas, w) if w else []:
        out.append("Estas pasaron su prueba, pero mi certeza no llega al 80 %: las sigo sin apostar. " + "; ".join(cerca) + ".")
    if votan:
        out += [f] if (f := mente.frase_certeza(s)) else []
    temas = mente.confirmadas_por_tema(s)
    out += [f"- Encontrada por mí, en observación: {que[:1].lower() + que[1:]}." for que in temas]
    for k, p in mente.superadas(s).items():
        out.append(f"Ya no creo en {p['nombre']} ({k}): al probarla mejor no pasó.")
    vivas = sum(1 for r in s.consejo if r.get("tipo") == "calificada")
    out.append(f"Ninguna es segura: en vivo llevo {vivas} decisiones calificadas, y con menos de 20 no puedo presumir de nada."
               if vivas < 20 else f"En vivo llevo {vivas} decisiones calificadas.")
    return out if votan or temas else ["Todavía no tengo una señal que pase mis reglas."]


def equivocaciones(s: mente.Saber) -> list[str]:
    out = []
    for k, p in mente.superadas(s).items():
        out.append(f"Creí en {p['nombre']} ({k}). Lo probé de nuevo, exigiendo que la fecha ya fuera pública al entrar, y no pasó.")
    ecos = [x for x in s.larga.values() if x.get("veredicto") == "eco"]
    viejas = sum(x.get("veredicto") == "regla vieja" for x in s.larga.values())
    if viejas:
        out.append(f"Mi historia miraba el cierre del mismo momento en que entraba, algo que en vivo no se conoce. Al "
                   f"corregirlo, {viejas} ideas dejaron de pasar.")
    caen = [x for x in s.larga.values() if x.get("veredicto") == "se cae"]
    if ecos:
        out.append(f"Tomé por señal nueva algo que era otra disfrazada: «{ecos[0]['descripcion']}» caía muchas veces el día "
                   "del informe de empleo.")
    if caen:
        out.append(f"{len(caen)} ideas que me gustaban en 2016–21 no funcionaron en 1994–2015: la mejor de ellas era "
                   f"«{min(caen, key=lambda x: x['p_conjunta'])['descripcion']}».")
    causas = s.errores.get("causas", {})
    raiz = mente.causas_raiz(s)
    if raiz:
        out.append("Lo que más me hace fallar: " + "; ".join(f"{causas.get(c, c).rstrip('.').lower()} ({n} veces)"
                                                          for c, n in raiz[:3]) + ".")
    if s.libro.get("cerradas"):
        out.append(f"En mi libro ficticio cerré {s.libro['cerradas']} órdenes y acerté {s.libro['aciertos']}.")
    return out or ["Todavía no tengo errores escritos en esta copia de mi memoria."]


def que_tan_buena(s: mente.Saber) -> list[str]:
    m = mente.marcador_acierto(s)
    out = ["Para adivinar si algo sube o baja un día cualquiera, no soy buena: queda casi igual que una moneda."]
    if m["liga_claude_%"] is not None and m["siempre_sube_%"] is not None:
        out.append(f"En vivo, las apuestas de Claude aciertan {m['liga_claude_%']:.0f} % en {m['liga_apuestas']} intentos; "
                   f"decir siempre «sube» acierta {m['siempre_sube_%']:.0f} %. Para ganarle a los costos hace falta cerca de 56 %.")
    out.append("Donde sí soy confiable es en decir hasta dónde puede moverse un precio: acierto ese rango cerca de 9 de cada "
               "10 veces (L20, L24).")
    n = len(mente.vigentes(s))
    out.append(f"Y tengo {n} señales de fecha fija que pasaron pruebas con datos que no había visto. Funcionan pocos días al mes.")
    return out


def me_falta(s: mente.Saber) -> list[str]:
    viv = sum(1 for r in s.consejo if r.get("tipo") == "calificada")
    fal = [f"Tiempo en vivo: llevo {viv} decisiones calificadas del consejo y necesito al menos 20 para saber si pesar así sirve.",
           "Datos que no estén ya en el precio. Con precios y gráficos solos casi todo me sale como una moneda.",
           "Más fechas en las que alguien esté obligado a comprar o vender: es lo único que me ha funcionado."]
    if s.faltan:
        fal.append("En esta copia no pude leer: " + ", ".join(s.faltan) + ".")
    return ["Lo que me falta para ser mejor:", *[f"- {x}" for x in fal],
            "De ti me sirve que me corrijas cuando me equivoque y que me digas si conoces una fecha así. Dinero no necesito."]


def dinero_real(s: mente.Saber, ahora: datetime) -> list[str]:
    from probable import consejo as co
    return ["No opero con dinero real: no está autorizado y todavía no demostré que lo merezca.",
            "Con dinero de verdad, hoy mi respuesta es esperar. " + co.frase_marcador(s.consejo),
            ("Con montos chicos además pesa el costo: si entrar y salir cuesta más de lo que la señal espera ganar, se pierde "
             "aunque se acierte."),
            "Lo que sí hago es practicar con dinero ficticio y anotar cada decisión antes de que pase."]


def sobre_activo(s: mente.Saber, a: str, ahora: datetime) -> list[str]:
    """Qué sabe de un activo: no la dirección, pero sí el rango, sus señales con fecha y lo que ya probó con él."""
    out = [f"No sé si {a} va a subir o bajar: lo he intentado de muchas formas y sale casi como una moneda."]
    r = s.rangos.get(a, {}).get(min(s.rangos.get(a, {}), default=0))
    if r:
        n = r["h"]
        out.append(f"Lo que sí puedo decir es hasta dónde podría moverse: desde su cierre del {r['fecha']} ({r['cierre']:,.2f}), "
                   f"en {n} {'sesión' if n == 1 else 'sesiones'} lo más probable es que quede entre "
                   f"{r['cierre'] * (1 + r['p05']):,.2f} y {r['cierre'] * (1 + r['p95']):,.2f} (9 de cada 10 veces).")
    hoy = ahora.astimezone(mente.NY).date()
    votos = [v for v in mente.voces_proximas(s, hoy) if f'"{a}"' in json.dumps(v["regla"])] if s.piezas else []
    from probable import consejo as co
    w = co.pesos(s.piezas, s.consejo) if s.piezas else {}
    votos = [v for v in votos if w[v["pieza"]]["vota"]]
    if votos:
        out.append(f"Lo próximo con evidencia que lo toca: {votos[0]['nombre']}, el {votos[0]['entrada']}.")
    else:
        out.append("No tengo ninguna señal con evidencia sobre él en los próximos 14 días: para mí toca esperar.")
    mias = [x for x in s.experimentos if (x.get("espec") or {}).get("activo") == a and x.get("diseno")]
    if mias:
        prom = [x for x in mias if str(x.get("veredicto", "")).startswith(("PASA", "prometedora"))
                and s.larga.get(x["id"], {}).get("veredicto") not in ("se cae", "eco", "regla vieja")]
        out.append(f"Le hice {len(mias)} experimentos propios; "
                   + (f"sigo uno: {prom[0]['descripcion']}." if prom else "ninguno me convenció."))
    out.append("Esto no es una recomendación de compra: solo opero con dinero ficticio.")
    return out


def proximas_fechas(s: mente.Saber, pregunta: str, ahora: datetime, raiz: Path = mente.RAIZ) -> list[str]:
    hoy = ahora.astimezone(mente.NY).date()
    macro = mente._leer_json(raiz / "calibraciones" / "macro_proximas.json", {})
    cal = {"fed": ("anuncio de la Fed (2:00 p. m. de Nueva York)", s.fomc),
           "empleo": ("informe de empleo (8:30 a. m. de Nueva York)", [date.fromisoformat(x) for x in macro.get("empleo", [])]),
           "ipc": ("dato de inflación, IPC (8:30 a. m. de Nueva York)", [date.fromisoformat(x) for x in macro.get("ipc", [])]),
           "subasta": ("subasta larga del Tesoro ya anunciada", s.subastas)}
    q = _norm(pregunta)
    pide = [k for k in cal if k in q] + (["ipc"] if "inflacion" in q else [])
    out = []
    for k in pide or cal:
        prox = [d for d in cal[k][1] if d >= hoy]
        if prox:
            dias = (prox[0] - hoy).days
            out.append(f"- {cal[k][0]}: {prox[0].strftime('%d/%m/%Y')}, {'hoy' if not dias else f'en {dias} día(s)'}.")
        elif pide:
            out.append(f"- {cal[k][0]}: no tengo una fecha futura publicada.")
    return ["Lo que viene:", *out] if out else ["No tengo fechas futuras publicadas en esta copia."]


def explicar(pregunta: str) -> list[str] | None:
    q = _norm(pregunta)
    if not EXPLICA.search(q):
        return None
    return next(([t] for k, t in PALABRAS.items() if re.search(rf"\b({k})", q)), None)


INTENCIONES = (
    ("gracias", r"^\W*(muchas )?gracias\b|^\W*(ok|okey|bien|genial|perfecto|bacan|chevere)\W*$"),
    ("dinero_real", r"dinero real|plata real|dinero de verdad|plata de verdad|con \d+ ?(dolares|soles|usd)|(debo|deberia) invertir|invierto"),
    ("mundo", (r"noticia|novedad|\binternet\b|que (ha )?(paso|pasado|pasa|cambio|hay|salio)( hoy| ayer)?( (de )?nuevo)?( hoy| ayer)?(\W*$| afuera| alla| en el (mundo|mercado)| en la bolsa| con el mercado)|"
               r"te enteraste|que (se public|publicar)")),
    ("equivocada", r"te equivocaste|te equivocas|(tu )?peor error|estas? equivocad|que (mal|mala) hiciste|cambiaste de opinion"),
    ("me_falta", r"te falta|que necesitas|como te ayudo|puedo ayudarte|para ser mejor"),
    ("que_tan_buena", r"que tan (buen|segur\w+ eres|precis|confiable)|cuanto aciertas|tu acierto|porcentaje de acierto|aciertas"),
    ("senales", r"(que|cuales|cual|tus) .*senal|en que (crees|confias)|tan segur\w+ estas|confias en|que sabes hacer|tu certeza|exageras|(cuanto|que tanto) te (creo|puedo creer)"),
    ("quien", r"(estas|eres) viv[ao]|eres (como|un|una) |eres ultron|quien te (creo|hizo|programo)|de quien eres|cual es tu (objetivo|meta|mision)|para que (sirves|existes)|tienes limites"),
    ("libro", r"cuanto dinero|cuanta plata|cuanto (tienes|has ganado|has perdido|perdiste)|por que perdiste|vas ganando|vas perdiendo"),
)
_FECHA = re.compile(r"cuando (es|son|sale|toca|hay|sera|viene)|que fechas|proxim[ao]s? (fed|subasta|empleo|ipc|inflacion|fecha)")
_SOBRE = re.compile(r"\b(sabes|sub\w+|baj\w+|compr\w+|vend\w+|opinas|piensas|crees|ves|va a|como (va|esta)|entro|sirve)\b")

_COT = re.compile(r"\b(cot|smart money|dinero inteligente|cftc)\b")

_CLASE = re.compile(r"que (mas )?sabes (de|del|sobre|acerca)\b|ensename|(cuentame|hablame|dime) (de|del|sobre|lo que sabes)\b|"
                    r"que (aprendiste|has aprendido|aprendimos|estudiaste|hemos (probado|hecho)) (de|del|sobre|con|en)\b|"
                    r"(clase|leccion|resumen) (de|del|sobre)\b|repasa")
_CONECTADO = re.compile(r"que (tienes|esta|hay) (conectad|integrad|suelt)|(todo|algo) (conectad|integrad|suelt)|que te falta (conectar|integrar)")
_TODO = re.compile(r"todo lo que (sabes|has aprendido|aprendiste|hemos)|que has aprendido\W*$|que temas (sabes|conoces|estudi)|"
                   r"que sabes\W*$|que hemos (desarrollado|hecho)|que tanto sabes")


def intencion(pregunta: str) -> str | None:
    """Tipo de pregunta de persona a persona, o None si no es una de estas."""
    q = _norm(pregunta)
    if _COT.search(q):
        return "cot"
    if explicar(pregunta):
        return "explicar"
    if curiosidad.PREGUNTAN.search(q):
        return "curiosidad"
    if curiosidad.POR_QUE.search(q) and activo_de(pregunta):
        return "por_que"
    if _CONECTADO.search(q):
        return "conectado"
    if _CLASE.search(q) and escuela.temas_de(pregunta):
        return "clase"
    if _TODO.search(q):
        return "todo"
    if _FECHA.search(q):
        return "fechas"
    for nombre, patron in INTENCIONES:
        if re.search(patron, q):
            return nombre
    if activo_de(pregunta) and _SOBRE.search(q):
        return "activo"
    if not activo_de(pregunta) and curiosidad.termino(pregunta):
        return "que_es"
    return None


_CURIOSA = ["salidas/curiosidad.json (rama novedades)"]
_FUENTES = ["calibraciones/piezas", "salidas/ojos_resumen.json (rama observador)", "salidas/graficos_diario.jsonl",
            "salidas/indicadores_tv.json (rama indicadores)", "salidas/cot.json (rama indicadores)", "salidas/footprint_resumen.json (rama footprint)",
            "salidas/pronosticos.jsonl", "salidas/titulares.jsonl", "LAB-61", "LAB-78", "LAB-85"]


def contestar(s: mente.Saber, tipo: str, pregunta: str, ahora: datetime, de: str | None = None) -> tuple[list[str], list[str], str] | None:
    """(líneas, evidencia, confianza) o None si ese tipo lo contesta la mente misma."""
    if tipo == "gracias":
        return ["A ti. Sigo trabajando: en unas horas elijo y pruebo otra tanda de ideas."], [], "alta"
    if tipo == "cot":
        a, hoy = activo_de(pregunta), ahora.astimezone(mente.NY).date()
        una = cot.contar(s.cot, a, hoy) if a else None
        return [una] if una else cot.extremos(s.cot, hoy), ["salidas/cot.json (rama indicadores)", "LAB-COT1"], (
            "alta en lo que dice el informe; ninguna en que anticipe el precio")
    if tipo == "clase":
        lineas, evidencia = escuela.clase(s, pregunta)
        return lineas, evidencia, "alta: cuento mis propias pruebas y lo que dejaron"
    if tipo == "conectado":
        return integracion.contar(s, mente.RAIZ), ["calibraciones/piezas", "coordinacion/registro_hipotesis.json"], "alta: reviso mis propios archivos"
    if tipo == "todo":
        return escuela.programa(s), ["coordinacion/registro_hipotesis.json", "coordinacion/contexto/errores.json",
                                     "coordinacion/contexto/lecciones.md"], "alta: es el índice de mi memoria"
    if tipo == "explicar":
        return explicar(pregunta), [], "alta: es una definición"
    if tipo == "fechas":
        return proximas_fechas(s, pregunta, ahora), ["calibraciones/fomc_proximas.json", "calibraciones/macro_proximas.json"], "alta: calendarios oficiales"
    if tipo == "mundo":
        return mundo.contar(s, ahora, de, activo_de(pregunta)), ["salidas/novedades_resumen.json (rama novedades)", "LAB-NV1"], "alta en lo publicado; ninguna en hacia dónde va el precio"
    if tipo == "curiosidad":
        return curiosidad.contar(s, ahora), _CURIOSA, "alta en lo que busqué; que algo coincida no prueba que sea la causa"
    if tipo == "por_que":
        return curiosidad.por_que(s, activo_de(pregunta), ahora), _CURIOSA, "media: digo con qué coincide, no la causa"
    if tipo == "que_es":
        return curiosidad.que_es(s, pregunta), _CURIOSA, "media: es lo que dice la fuente que cito"
    if tipo == "senales":
        return senales(s), ["calibraciones/piezas", "calibraciones/labrt1.json", "LAB-ML1"], "media: pasaron pruebas históricas; falta verlas en vivo"
    if tipo == "equivocada":
        return equivocaciones(s), ["coordinacion/contexto/errores.json", "LAB-ML1"], "alta: son mis propios registros"
    if tipo == "que_tan_buena":
        return que_tan_buena(s), ["salidas/liga_direccion.json", "L20", "L24"], "alta: es mi propio marcador"
    if tipo == "me_falta":
        return me_falta(s), ["salidas/consejo.jsonl"], "alta"
    if tipo == "dinero_real":
        return dinero_real(s, ahora), ["CLAUDE.md"], "alta: es una regla"
    if tipo == "oportunidad":
        return trader.oportunidades(s, ahora), _FUENTES, "alta en que hoy hay o no una señal; ninguna en la lista para mirar"
    if tipo == "activo":
        a = activo_de(pregunta) or next(iter(activos_en(pregunta)))
        if trader.voces(s, a, ahora) or trader.decidir(s, a, ahora).accion != "ESPERAR":
            return trader.contar(s, a, ahora), _FUENTES, "alta en el riesgo y en si hay señal; ninguna en la inclinación"
        return sobre_activo(s, activo_de(pregunta), ahora), ["salidas/experimentos_mente.jsonl", "calibraciones/piezas"], "alta en lo que no sé; media en lo demás"
    return None
