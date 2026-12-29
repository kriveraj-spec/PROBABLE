"""El consejo: un solo cerebro que junta todas las piezas de PROBABLE y decide cuánto caso le hace a cada una.

Rivera, 23-dic-2026: que todo lo pedido (ojos, cuentas simuladas, indicadores, noticias, señales con fecha) termine
dentro de PROBABLE, «decidas el camino mejor hecho». La regla de fondo: **una pieza pesa por lo que demostró con datos
que no había visto, no por ser nueva ni por sonar bien.**

Cada pieza es un archivo en `calibraciones/piezas/ID.json` (así dos hilos pueden sumar piezas sin pisarse) con su
evidencia, sus dudas abiertas y, si tiene fecha conocida, su regla. Papeles:

- `direccion`: puede votar SUBE/BAJA, solo si pasó su prueba pre-registrada (o si se lo gana en vivo).
- `extremos`, `riesgo`: nunca votan dirección; dicen hasta dónde puede llegar y cuándo no perseguir.
- `memoria`: cuentas que aprenden; sirven para contrastar.

Cómo pesa (fijado el 23-dic-2026, antes de la primera decisión):

1. Lo esperado se encoge con una previa escéptica N(0, 2,5 pb): con mucho error, casi nada queda. Hasta el 25-dic-2026 era
   de 20 pb y la certeza exageraba (LAB-CAL1); la eligieron años viejos, no el marcador (LAB-CAL2). La evidencia de
   1994–2015 (`evidencia_vieja`) se suma como otra muestra.
2. Lo vivido en sombra se suma como más evidencia, con su propio error.
3. Cada duda abierta de una auditoría corta el peso a la mitad.
4. Vota si la probabilidad de que su ventaja media sea mayor que cero es ≥ 80 % (no es su porcentaje de aciertos). Una pieza que no pasó su prueba vale 0 hasta que en vivo junte 20
   casos con p < 0,05 dividido por el número de piezas que lo intentan.
5. Del mismo grupo (misma causa) solo manda la más fuerte: dos versiones del rebalanceo no son dos razones.

Cada decisión se anota ANTES de la entrada en `salidas/consejo.jsonl` (solo agregar) y se califica con precios reales
y costos, también las que solo escucha con peso 0. Se compara contra hacerles caso a todas por igual, que es la vara:
si pesar no gana, pesar no sirve. Es simulación: no manda órdenes ni cambia ningún libro.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from datetime import date, datetime, time
from pathlib import Path
from statistics import NormalDist
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parents[1]
NY = ZoneInfo("America/New_York")
VERSION = 3  # 28-dic-2026: lo vivido puede desmentir la historia (`desmentida`)
TAU = 2.5  # pb: cuánto creemos, antes de ver nada, que puede dar una señal pública (LAB-CAL1 y LAB-CAL2)
TAU_INICIAL = 20.0  # la del 23 al 25-dic-2026
PRIMERA = {"tau": TAU_INICIAL, "con_vieja": False, "desmiente": False}  # la cuenta de la versión 1, para repetir los laboratorios hechos con ella
VOTA_DESDE = 0.80
VIVO_MIN = 20
ALFA = 0.05
TAMANO_MAX = 0.25  # del libro simulado del consejo, para una pieza sin dudas y con certeza total
MULTIPLO = 4  # Rivera, 24-dic-2026: apostar 4 veces más por señal, solo en el libro ficticio (propuesta de LAB-EX4)
MARGEN_MIN = 30  # minutos antes de la entrada
PAPELES = ("direccion", "extremos", "riesgo", "memoria")
_Z = NormalDist()


# ---------------------------------------------------------------- piezas y pesos
def leer_piezas(raiz: Path = RAIZ) -> list[dict]:
    out = []
    for f in sorted((raiz / "calibraciones" / "piezas").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("papel") not in PAPELES:
            raise ValueError(f"{f.name}: papel desconocido {p.get('papel')!r}")
        out.append(p)
    return out


def error_pb(ev: dict) -> float | None:
    """Error típico de la media: el declarado o el que implica su p de una cola."""
    if ev.get("error_pb"):
        return float(ev["error_pb"])
    m, p = ev.get("media_pb"), ev.get("p")
    if m is None or p is None or not 0 < p < 0.5 or m <= 0:
        return None
    return m / _Z.inv_cdf(1 - p)


def vivido(registros: list[dict]) -> dict[str, dict]:
    """Por pieza, lo que dio en vivo lo anotado antes: n, media y error (pb netos)."""
    por: dict[str, list[float]] = {}
    for r in registros:
        if r.get("tipo") == "calificada" and isinstance(r.get("neto_pb"), (int, float)):
            por.setdefault(r["pieza"], []).append(float(r["neto_pb"]))
    out = {}
    for k, x in por.items():
        n, m = len(x), sum(x) / len(x)
        sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n > 1 else None
        out[k] = {"n": n, "media_pb": m, "error_pb": sd / math.sqrt(n) if sd else None,
                  "aciertos": sum(v > 0 for v in x), "peor_pb": max(0.0, -min(x))}
    return out


def _pct(p: float) -> str:
    return "más de 99 %" if p > 0.99 else f"{100 * p:.0f} %"


def desmentida(pieza: dict, vivo: dict | None) -> bool:
    """¿Lo vivido contradice su historia? Con 20 casos o más, no gana nada y queda claramente por debajo de lo prometido
    (una cola, 5 % por mirada; mirando 12 años se calla en falso cerca de 14 de 100 veces). Solo puede quitar un voto, nunca darlo. Fijado el 28-dic-2026, sin casos en vivo."""
    ev, vivo = pieza.get("evidencia") or {}, vivo or {}
    e = error_pb(ev)
    if vivo.get("n", 0) < VIVO_MIN or not vivo.get("error_pb") or not e or vivo["media_pb"] > 0:
        return False
    return (ev["media_pb"] - vivo["media_pb"]) / math.hypot(e, vivo["error_pb"]) > _Z.inv_cdf(1 - ALFA)


def pesar(pieza: dict, vivo: dict | None = None, intentan: int = 1, tau: float = TAU, con_vieja: bool = True,
          desmiente: bool = True) -> dict:
    """Peso de una pieza: pb esperados tras encoger, probabilidad de que la ventaja sea real, si vota y por qué."""
    r = {"id": pieza["id"], "espero_pb": 0.0, "prob": 0.5, "peso": 0.0, "vota": False, "credito": 0.5 ** len(pieza.get("dudas") or [])}
    if pieza["papel"] != "direccion":
        return {**r, "motivo": "no vota dirección: " + ("me sirve para saber hasta dónde puede llegar el precio"
                                                         if pieza["papel"] != "memoria" else "la uso para contrastar")}
    ev, vivo = pieza.get("evidencia") or {}, vivo or {}
    # Con pocos casos vivos el desvío propio no es fiable: solo cuentan desde 5.
    vive = vivo.get("n", 0) >= 5 and vivo.get("error_pb")
    paso = pieza.get("paso") is True
    if not paso:
        z = vivo["media_pb"] / vivo["error_pb"] if vive else 0.0
        if vivo.get("n", 0) < VIVO_MIN or not vive or 1 - _Z.cdf(z) >= ALFA / max(1, intentan):
            por = ("todavía no tiene una prueba terminada" if pieza.get("paso") is None
                   else f"no pasó su prueba ({pieza['lab']})")
            return {**r, "motivo": f"{por}; la escucho sin hacerle caso hasta que lo demuestre en vivo "
                                   f"({vivo.get('n', 0)} de {VIVO_MIN} casos)"}
    partes = []
    if paso and error_pb(ev):
        partes.append((ev["media_pb"], error_pb(ev)))
        if con_vieja and (antes := pieza.get("evidencia_vieja")):
            partes.append((antes["media_pb"], antes["error_pb"]))
    if vive:
        partes.append((vivo["media_pb"], vivo["error_pb"]))
    precision = 1 / tau**2 + sum(1 / e**2 for _, e in partes)
    media = sum(m / e**2 for m, e in partes) / precision
    prob = _Z.cdf(media * math.sqrt(precision))
    dudas = pieza.get("dudas") or []
    peso = max(0.0, media) * 0.5 ** len(dudas)
    vota = prob >= VOTA_DESDE and peso > 0
    if vota and desmiente and desmentida(pieza, vivo):
        return {**r, "espero_pb": round(media, 1), "prob": round(prob, 3),
                "motivo": f"en vivo da {vivo['media_pb']:+.0f} pb por caso en {vivo['n']} casos y su historia prometía "
                          f"{ev['media_pb']:+.0f}; es difícil que sea solo mala suerte, así que dejo de hacerle caso"}
    motivo = f"espero {media:+.1f} pb tras encoger ({_pct(prob)} de que la ventaja sea real)"
    if dudas:
        motivo += f"; pesa {'la mitad' if len(dudas) == 1 else 'un cuarto' if len(dudas) == 2 else 'menos'} por: " + "; ".join(dudas)
    if vivo.get("n"):
        motivo += f"; en vivo lleva {vivo['aciertos']} de {vivo['n']}"
    return {**r, "espero_pb": round(media, 1), "prob": round(prob, 3), "peso": round(peso if vota else 0.0, 1),
            "vota": vota, "motivo": motivo if vota else motivo + "; no alcanza para votar"}


def pesos(piezas: list[dict], registros: list[dict], **cuenta) -> dict[str, dict]:
    v = vivido(registros)
    intentan = sum(p["papel"] == "direccion" and p.get("paso") is not True for p in piezas)
    return {p["id"]: pesar(p, v.get(p["id"]), intentan, **cuenta) for p in piezas}


# ---------------------------------------------------------------- qué viene y qué decide
POR_ANO = {"fomc": 8, "empleo": 8, "fin_mes": 12, "fin_anio": 1}  # entradas al año; empleo, solo con el mercado al alza
MAX_CASOS = 400


def cambiaria(pieza: dict, vivo: dict | None = None) -> dict | None:
    """Cuántos casos nuevos harían falta para cambiar el voto de una pieza que pasó su prueba: si vota, ganando cero en
    promedio; si no vota, ganando lo mismo que en su historia. Usa la misma cuenta que `pesar`; no cambia ningún voto."""
    ev, vivo = pieza.get("evidencia") or {}, vivo or {}
    e = error_pb(ev)
    if pieza["papel"] != "direccion" or pieza.get("paso") is not True or not e or not ev.get("n"):
        return None
    vota = pesar(pieza, vivo)["vota"]
    n0, m0, sd = vivo.get("n", 0), vivo.get("media_pb") or 0.0, e * math.sqrt(ev["n"])
    media = 0.0 if vota else float(ev["media_pb"])
    casos = None
    for k in range(1, MAX_CASOS + 1):
        n = n0 + k
        x = {"n": n, "media_pb": (n0 * m0 + k * media) / n, "error_pb": sd / math.sqrt(n), "aciertos": 0}
        if pesar(pieza, x)["vota"] != vota:
            casos = k
            break
    por = POR_ANO.get((pieza.get("regla") or {}).get("evento"))
    return {"pieza": pieza["id"], "vota": vota, "media_pb": media, "casos": casos, "anos": round(casos / por, 1) if casos and por else None}


def frase_cambiaria(nombre: str, c: dict) -> str:
    si = "dejaría de hacerle caso" if c["vota"] else "le haría caso"
    como = "sin ganar nada en promedio" if c["vota"] else f"ganando {c['media_pb']:+.0f} pb en promedio, como en su historia"
    if c["casos"] is None:
        return f"{nombre}: {si} con más de {MAX_CASOS} casos nuevos {como}; solo con casos en vivo no va a cambiar pronto."
    tiempo = "" if c["anos"] is None else f", unos {c['anos']:.0f} años" if c["anos"] >= 1.5 else ", alrededor de un año"
    return f"{nombre}: {si} tras {c['casos']} casos nuevos {como}{tiempo}."


def cambios(piezas: list[dict], registros: list[dict]) -> list[str]:
    """Lo que la haría cambiar de idea, de lo más cercano a lo más lejano."""
    vivo = vivido(registros)
    c = [(p["nombre"], x) for p in piezas if (x := cambiaria(p, vivo.get(p["id"])))]
    return [frase_cambiaria(n, x) for n, x in sorted(c, key=lambda y: (y[1]["casos"] is None, y[1]["anos"] or 0, y[1]["casos"] or 0))]


def agenda(piezas: list[dict], ses: list[date], eventos: dict[str, list[date]], hoy: date, hasta: date) -> list[dict]:
    """Entradas con fecha conocida entre `hoy` y `hasta`. `ses` son sesiones reales; `eventos`, calendarios ya
    publicados. No se adivina ninguna fecha."""
    pos = {d: i for i, d in enumerate(ses)}
    out = []
    for p in piezas:
        g = p.get("regla")
        for d in eventos.get(g["evento"], []) if g else []:
            i = pos.get(d)
            if i is None or g.get("solo", d.isoformat()) != d.isoformat():  # `solo`: la lista de acciones vale para ese año
                continue
            a, b = i + g["entra"], i + g["sale"]
            if 0 <= a < b < len(ses) and hoy <= ses[a] <= hasta:
                out.append({"pieza": p["id"], "nombre": p["nombre"], "grupo": p["grupo"], "evento": d.isoformat(),
                            "entrada": ses[a].isoformat(), "salida": ses[b].isoformat(),
                            "hora_entra": g.get("hora_entra", "cierre"), "hora_sale": g.get("hora_sale", "cierre"),
                            "regla": g, "clave": f"{p['id']}@{d.isoformat()}"})
    return sorted(out, key=lambda x: (x["entrada"], x["pieza"]))


def a_tiempo(entrada: str, hora: str, ahora: datetime, cierre: time = time(16, 0)) -> bool:
    """¿Falta al menos MARGEN_MIN para la entrada? (`cierre`: 13:00 en los días cortos)"""
    h = cierre if hora == "cierre" else time.fromisoformat(hora)
    t = datetime.combine(date.fromisoformat(entrada), h, NY)
    return (t - ahora).total_seconds() >= 60 * MARGEN_MIN


def mandan(voces: list[dict], w: dict[str, dict]) -> dict[tuple[str, str], str]:
    """De cada causa y evento, la única pieza que cuenta: la que más pesa entre las que votan."""
    mejor: dict[tuple[str, str], str] = {}
    for v in sorted(voces, key=lambda x: -w[x["pieza"]]["peso"]):
        if w[v["pieza"]]["vota"]:
            mejor.setdefault((v["grupo"], v["evento"]), v["pieza"])
    return mejor


def decidir(voces: list[dict], w: dict[str, dict], ahora: datetime, ya: set[str],
            cierres: dict[str, time] | None = None) -> list[dict]:
    """Decisión por voz, anotada antes de la entrada: APOSTAR (con tamaño) la más fuerte de cada grupo; ESCUCHAR las
    demás con peso 0, para que junten evidencia."""
    out = []
    mejor = mandan(voces, w)
    for v in voces:
        if v["clave"] in ya or not a_tiempo(v["entrada"], v["hora_entra"], ahora, (cierres or {}).get(v["entrada"], time(16, 0))):
            continue
        x = w[v["pieza"]]
        manda = mejor.get((v["grupo"], v["evento"]))
        apuesta = x["vota"] and manda == v["pieza"]
        # Proporcional a lo que queda del peso tras las dudas y a cuánto supera la moneda.
        tam = MULTIPLO * TAMANO_MAX * x["credito"] * (2 * x["prob"] - 1) if apuesta else 0.0
        motivo = x["motivo"] if apuesta or not x["vota"] else f"misma causa que «{manda}», que pesa más: no la cuento dos veces"
        out.append({"tipo": "decision", "version": VERSION, **v, "accion": "APOSTAR" if apuesta else "ESCUCHAR",
                    "tamano": round(tam, 4), "prob": x["prob"], "peso": x["peso"], "motivo": motivo,
                    "registrada": ahora.isoformat(timespec="seconds")})
        ya.add(v["clave"])
    return out


# ---------------------------------------------------------------- mirar todos los plazos antes de operar
def patas(regla: dict, sentido: Callable[[str, str], int]) -> list[tuple[str, int]]:
    """Activo y lado (1 compra, −1 vende) de cada pata. En «contra_mes», `sentido(a, b)` da el lado de `a`."""
    if "pares" in regla:
        cestas = [tuple(p) for p in regla["pares"]]
    elif regla.get("sentido") == "contra_mes":
        cestas = [tuple(regla["patas"])]
    else:
        return [(a, 1 if x > 0 else -1) for a, x in regla["patas"].items()]
    return [par for a, b in cestas for s in [sentido(a, b)] for par in ((a, s), (b, -s))]


def mirar_plazos(lados: list[tuple[str, int]], diarias: dict, momento: datetime) -> dict:
    """Día, semana y mes de cada activo que se compra o vende, solo con velas cerradas en `momento`. Cuenta cuántas
    lecturas van en contra y cuántas compran pegadas al máximo (o venden pegadas al mínimo). LAB-EX2: `en_extremo`
    frena la entrada (pasó su prueba); ir contra la tendencia no (frenar por eso quita ganancia)."""
    from probable.temporalidades import BORDE, analizar
    favor = contra = pegadas = con_extremo = n = 0
    detalle: dict[str, dict] = {}
    for a, s in lados:
        if a not in diarias:
            continue
        r = analizar(diarias[a], momento, s)
        detalle.setdefault(a, {"lado": "compra" if s > 0 else "vende", "plazos": {
            k: {c: None if x[c] is None or math.isnan(x[c]) else round(x[c], 2)
                for c in ("tendencia", "maximo", "minimo", "a_maximo_pct", "a_minimo_pct")} for k, x in r["plazos"].items()}})
        favor, contra = favor + len(r["a_favor"]), contra + len(r["en_contra"])
        n += len(r["plazos"]) - len(r["sin_datos"])
        for x in r["plazos"].values():
            q = x["posicion"]
            if not math.isnan(q):
                con_extremo += 1
                pegadas += q >= 1 - BORDE if s > 0 else q <= BORDE
    return {"lecturas": n, "a_favor": favor, "en_contra": contra, "con_extremo": con_extremo, "pegadas": int(pegadas),
            "contra_tendencia": n > 0 and contra > n / 2, "en_extremo": con_extremo > 0 and pegadas > con_extremo / 2,
            "detalle": detalle}


def _sentido(diarias: dict, entrada: date, hoy: date) -> Callable[[str, str], int]:
    """Contra lo que hizo el mes hasta la entrada. Antes de entrar usa los cierres de hasta ayer (el definitivo se fija
    con el cierre de entrada)."""
    def lado(a: str, b: str) -> int:
        m = []
        for x in (a, b):
            c = diarias[x].loc[[f <= entrada and f < hoy for f in diarias[x].fecha]]
            previo = c.loc[[(f.year, f.month) != (entrada.year, entrada.month) for f in c.fecha]]
            m.append(c.close.iloc[-1] / previo.close.iloc[-1])
        return -1 if m[0] > m[1] else 1
    return lado


def _va_pb(lados: list[tuple[str, int]], diarias: dict, entrada: date, cestas: int, partes: dict | None = None) -> float | None:
    """Cómo va, sin costos y con cierres, desde el cierre de entrada."""
    r = 0.0
    for a, s in lados:
        x = diarias[a].set_index("fecha").close
        if entrada not in x.index:
            return None
        r += s * abs((partes or {}).get(a, 1)) * (x.iloc[-1] / x[entrada] - 1)
    return round(1e4 * r / cestas, 1)


def lados_definitivos(clave: str, registros: list[dict]) -> list[tuple[str, int]] | None:
    """Las patas que quedaron fijadas con el cierre de entrada, si ya se anotaron. Desde ahí se habla, se sigue y se
    califica siempre esa misma apuesta: un ajuste posterior de los precios no la da vuelta."""
    return next(([(a, s) for a, s in r["lados"]] for r in registros
                 if r.get("tipo") == "revision" and r.get("clave") == clave and r.get("definitivo") and r.get("lados")), None)


def cumple_filtro(regla: dict, diarias: dict, entrada: date) -> bool | None:
    """¿Se cumple la condición de la señal con los cierres de hasta la sesión anterior a la entrada? None: no se pudo mirar.
    Es la misma cuenta con que se califica."""
    f = regla.get("filtro")
    if not f:
        return True
    if f["activo"] not in diarias:
        return None
    x = diarias[f["activo"]]
    c = x.loc[[d < entrada for d in x.fecha]].close.tail(50)
    return bool(c.iloc[-1] > c.mean()) if len(c) == 50 and c.notna().all() else None


def detenidas(registros: list[dict]) -> dict[str, str]:
    """Entradas que la mirada previa mandó no hacer, con su motivo."""
    out = {}
    for r in registros:
        if r.get("tipo") == "revision" and r.get("frena"):
            out[r["clave"]] = "sería perseguir el precio en su extremo"
        elif r.get("tipo") == "revision" and r.get("condicion") is False:
            out[r["clave"]] = "no se cumple su condición de tendencia"
    return out


def revisar(decisiones: list[dict], registros: list[dict], diarias: dict, ahora: datetime,
            cierres: dict[str, time] | None = None) -> list[dict]:
    """La mirada a los plazos: el día de la entrada, antes de operar, y cada sesión mientras la operación sigue abierta.
    Una por decisión y día."""
    hoy = ahora.astimezone(NY).date()
    ya = {(r["clave"], r["dia"]) for r in registros if r.get("tipo") == "revision"}
    out = []
    for d in decisiones:
        entra = date.fromisoformat(d["entrada"])
        if not d["entrada"] <= hoy.isoformat() <= d["salida"] or (d["clave"], hoy.isoformat()) in ya:
            continue
        abierta = entra < hoy
        if not abierta and not a_tiempo(d["entrada"], d["hora_entra"], ahora, (cierres or {}).get(d["entrada"], time(16, 0))):
            continue
        try:
            lados = lados_definitivos(d["clave"], registros) or patas(d["regla"], _sentido(diarias, entra, hoy))
            x = mirar_plazos(lados, diarias, ahora)
            if abierta and d["hora_entra"] == "cierre":
                x["va_pb"] = _va_pb(lados, diarias, entra, len(d["regla"].get("pares", [1])), d["regla"].get("patas"))
            if len(lados) > 20:  # una canasta de cien acciones: el resumen basta, el detalle llenaría el archivo
                x["detalle"] = {}
            x["lados"], x["definitivo"] = [list(p) for p in lados], abierta
            previa = next((z["lados"] for z in registros if z.get("tipo") == "revision" and z["clave"] == d["clave"]
                           and z.get("lados") and not z.get("definitivo")), None)
            if abierta and previa and [list(p) for p in previa] != x["lados"]:
                x["cambio_de_lado"] = True
        except (KeyError, IndexError, ValueError):
            x = {"lecturas": 0}
        if d["regla"].get("filtro"):
            x["condicion"] = cumple_filtro(d["regla"], diarias, entra)
        out.append({"tipo": "revision", "momento": "seguimiento" if abierta else "entrada", "clave": d["clave"],
                    "pieza": d["pieza"], "accion": d["accion"], "entrada": d["entrada"], "salida": d["salida"],
                    "dia": hoy.isoformat(), **x, "frena": not abierta and bool(x.get("en_extremo")), "registrada": ahora.isoformat(timespec="seconds")})
    return out


def frase_plazos(r: dict) -> str:
    sigue = r.get("momento") == "seguimiento"
    cuando = f"Con la operación abierta (sale el {r['salida']})" if sigue else "Antes de operar"
    if not r.get("lecturas"):
        return f"{cuando} no pude mirar los plazos de {r['pieza']}: faltaban datos."
    t = f"{cuando} miré día, semana y mes: {r['a_favor']} de {r['lecturas']} lecturas a favor y {r['en_contra']} en contra"
    if r["pegadas"]:
        t += f"; {r['pegadas']} pegadas a un máximo o mínimo"
    if r.get("cambio_de_lado"):
        t += "; el cierre de entrada dio vuelta al mes, así que el lado no es el que miré antes de entrar"
    if r.get("va_pb") is not None:
        t += f"; va {r['va_pb']:+.0f} pb sin contar costos"
    if r.get("condicion") is False:
        return t + ". No aplica: no se cumplía su condición de tendencia."
    if r.get("frena"):
        return t + ". No entro: sería perseguir el precio en su extremo. Igual la califico, para saber si frenar ayudó."
    return t + ("." if sigue else ". No está pegado al extremo: puedo entrar.")


def aplicar_freno(d: dict, registros: list[dict]) -> dict:
    """La decisión como quedó al entrar: si la mirada de los plazos la frenó, no se apostó nada."""
    if d["accion"] == "APOSTAR" and any(r.get("tipo") == "revision" and r["clave"] == d["clave"] and r.get("frena") for r in registros):
        return {**d, "accion": "FRENADA", "tamano": 0.0}
    return d


# ---------------------------------------------------------------- calificar
def _suma_diaria(g: dict, dias: list[date], precio: Callable[[str, date, str], float | None]) -> float | None:
    """La cuenta del rebote de enero (ENERO_VIVO.md): suma de los cambios diarios de la canasta menos la parte de lo vendido. Una
    acción sin precio sale del promedio de ese día; si faltan más de `faltan_max` o lo vendido, no se califica."""
    c = {a: [precio(a, d, "cierre") for d in dias] for a in g["patas"]}
    total = 0.0
    for k in range(1, len(dias)):
        r = {a: x[k] / x[k - 1] - 1 for a, x in c.items() if x[k] and x[k - 1]}
        faltan = [a for a in c if a not in r]
        if len(faltan) > g["faltan_max"] or any(g["patas"][a] < 0 for a in faltan):
            return None
        largas = [a for a in r if g["patas"][a] > 0]
        total += sum(r[a] for a in largas) / len(largas) + sum(g["patas"][a] * r[a] for a in r if g["patas"][a] < 0)
    return total


def calificar(d: dict, ses: list[date], precio: Callable[[str, date, str], float | None],
              costo: Callable[[str], float]) -> dict:
    """Resultado neto (pb) de una decisión con precios reales. `precio(activo, sesión, hora)` devuelve None si falta.
    El filtro usa la sesión anterior a la entrada. El rebalanceo fija su sentido con el cierre de entrada, como en
    su laboratorio; si ese lado ya quedó anotado (`d["lados"]`), se califica ese."""
    base = {"tipo": "calificada", "clave": d["clave"], "pieza": d["pieza"], "accion": d["accion"], "tamano": d["tamano"]}
    g, ent, sal = d["regla"], date.fromisoformat(d["entrada"]), date.fromisoformat(d["salida"])
    if ent not in ses or sal not in ses:
        return {**base, "resultado": "sin datos"}
    i = ses.index(ent)
    f = g.get("filtro")
    if f:
        c = [precio(f["activo"], x, "cierre") for x in ses[max(0, i - 50):i]]
        if len(c) < 50 or None in c:
            return {**base, "resultado": "sin datos"}
        if not c[-1] > sum(c) / 50:
            return {**base, "resultado": "no aplica (el filtro no se cumplía al decidir)"}
    if g.get("cuenta") == "diaria":
        bruto = _suma_diaria(g, ses[i:ses.index(sal) + 1], precio)
        if bruto is None:
            return {**base, "resultado": "sin datos"}
        neto = 1e4 * bruto - g["costo_pb"]
        return {**base, "resultado": "acierto" if neto > 0 else "fallo", "neto_pb": round(neto, 1)}
    cestas = [{a: 1, b: -1} for a, b in g["pares"]] if "pares" in g else [g["patas"]]
    netos, anotados = [], d.get("lados")
    for k, patas in enumerate(cestas):
        r = mes = 0.0
        for a, s in patas.items():
            p0, p1 = precio(a, ent, d["hora_entra"]), precio(a, sal, d["hora_sale"])
            if not p0 or not p1:
                return {**base, "resultado": "sin datos"}
            r += s * (p1 / p0 - 1)
            if g.get("sentido") == "contra_mes" and not anotados:
                previo = [x for x in ses[:i] if (x.year, x.month) != (ent.year, ent.month)]
                pm = precio(a, previo[-1], "cierre") if previo else None
                if not pm:
                    return {**base, "resultado": "sin datos"}
                mes += s * (p0 / pm - 1)
        if g.get("sentido") == "contra_mes":
            r *= anotados[2 * k][1] if anotados else -1 if mes > 0 else 1
        netos.append(r - sum(abs(s) * costo(a) for a, s in patas.items()))
    # `base_pb`: lo que el índice da en un día cualquiera; la pieza solo se lleva lo que agrega.
    neto = 1e4 * sum(netos) / len(netos) - g.get("base_pb", 0.0)
    return {**base, "resultado": "acierto" if neto > 0 else "fallo", "neto_pb": round(neto, 1)}


def marcador(registros: list[dict]) -> dict:
    """¿Sirve pesar? Pb por señal de lo que apostó, contra hacerles caso a todas por igual."""
    c = [r for r in registros if r.get("tipo") == "calificada" and isinstance(r.get("neto_pb"), (int, float))]
    a = [r for r in c if r["accion"] == "APOSTAR"]
    f = [r for r in c if r["accion"] == "FRENADA"]
    return {"frenadas": len(f), "pb_frenadas": sum(r["neto_pb"] for r in f) / len(f) if f else None,
            "calificadas": len(c), "apostadas": len(a), "aciertos": sum(r["neto_pb"] > 0 for r in a),
            "pb_apostadas": sum(r["neto_pb"] for r in a) / len(a) if a else None,
            "pb_todas": sum(r["neto_pb"] for r in c) / len(c) if c else None,
            "libro_pb": sum(r["tamano"] * r["neto_pb"] for r in a)}


# ---------------------------------------------------------------- contarlo
def frase_marcador(registros: list[dict]) -> str:
    k = marcador(registros)
    if not k["calificadas"]:
        return "Todavía no hay decisiones calificadas: aún no sé si pesar así sirve."
    freno = (f" Frené {k['frenadas']} por estar pegadas al extremo; habrían dado {k['pb_frenadas']:+.0f} pb cada una."
             if k["frenadas"] else "")
    if not k["apostadas"]:
        return f"Llevo {k['calificadas']} señales calificadas, ninguna con apuesta: aún no sé si pesar así sirve.{freno}"
    return (f"Acerté {k['aciertos']} de {k['apostadas']} apuestas simuladas ({k['pb_apostadas']:+.0f} pb por señal); "
            f"haciéndoles caso a todas por igual serían {k['pb_todas']:+.0f} pb.{freno}")


def frases(voces: list[dict], w: dict[str, dict]) -> list[str]:
    jefes = mandan(voces, w)
    return [frase_voz(v, w[v["pieza"]], jefes.get((v["grupo"], v["evento"]), v["pieza"]) == v["pieza"]) for v in voces]


def frase_voz(v: dict, x: dict, manda: bool = True) -> str:
    cuando = v["entrada"] + (f" a las {v['hora_entra']} de Nueva York" if v["hora_entra"] != "cierre" else " al cierre")
    return (f"{cuando}: {v['nombre']}, hasta el {v['salida']}. "
            + ("Es la misma causa que otra que pesa más: no la cuento dos veces." if x["vota"] and not manda
               else f"Le hago caso: {x['motivo']}." if x["vota"] else f"Solo la escucho: {x['motivo']}."))


def informe(piezas: list[dict], w: dict[str, dict], voces: list[dict], registros: list[dict], ahora: datetime) -> str:
    por = {p["id"]: p for p in piezas}
    L = ["# El consejo de PROBABLE", "",
         (f"Actualizado {ahora.astimezone(ZoneInfo('America/Lima')):%Y-%m-%d %H:%M} (Lima). Simulación: no manda órdenes ni "
         "cambia ningún libro."), "", "Cada pieza pesa por lo que demostró con datos que no había visto.", "",
         "| pieza | ¿vota? | peso (pb) | por qué |", "|---|---|---:|---|"]
    for k, x in sorted(w.items(), key=lambda kv: (-kv[1]["peso"], kv[0])):
        L.append(f"| {por[k]['nombre']} | {'sí' if x['vota'] else 'no'} | {x['peso']:.1f} | {x['motivo']} |")
    L += ["", "## Lo que viene", ""] + ([f"- {f}" for f in frases(voces, w)] or
                                        ["- Nada con fecha en las próximas dos semanas: esperar."])
    miradas = [r for r in registros if r.get("tipo") == "revision"][-5:]
    if miradas:
        L += ["", "## Los plazos antes y durante cada operación", ""] + [f"- {r['dia']}, {por[r['pieza']]['nombre']}: {frase_plazos(r)}"
                                                                  for r in reversed(miradas)]
    if giros := cambios(piezas, registros):
        L += ["", "## Qué me haría cambiar de idea", ""] + [f"- {f}" for f in giros]
    L += ["", "## ¿Sirve pesar así?", "", frase_marcador(registros), ""]
    return "\n".join(L)
