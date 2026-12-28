"""PROBABLE decide como un trader: mira todo lo que tiene de un activo y termina en COMPRAR, VENDER, MANTENER o ESPERAR.

Pedido de Rivera (26-dic-2026): «que use todos los indicadores posibles para tomar decisiones o por lo menos los
necesarios, y con toda la información como un trader experto busque lo mejor».

- Lee gráfico por plazos, 24 estrategias diarias, 6 indicadores de TradingView, footprint, titulares, fechas y rango.
- Cada familia tiene una sola voz: 24 indicadores del mismo precio no son 24 opiniones.
- Solo abre una operación una señal que ganó su voto en el consejo. Lo demás explica, avisa del riesgo y da una
  inclinación, que se anota antes de la sesión siguiente y se califica (`herramientas.trader`), sin apostar.
- Primero lo abierto, después lo nuevo. Con datos vencidos no entra. Todo es simulación.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from functools import lru_cache

from probable import cot, lectura, mente

LADO = {1: "sube", -1: "baja", 0: "nada claro"}
VERSION = 2  # 2: el gráfico suma 4 horas, día, semana y mes ya cerrados (27-dic-2026)
MIN_VOCES = 2  # con una sola familia no hay inclinación
MIN_CASOS = 200  # antes de eso, el marcador en vivo no dice nada
FOOTPRINT_MIN = 0.05  # parte del volumen que tiene que dominar un lado
EDAD_MAX = 50 / 60  # horas: con la bolsa abierta, una vela más vieja es para repasar, no para decidir (observador)
CRIPTO = {"BTC/USD": "BTCUSDT", "ETH/USD": "ETHUSDT"}


@dataclass
class Voz:
    familia: str
    lado: int  # +1 sube, −1 baja, 0 nada claro
    texto: str
    fecha: str
    vieja: bool = False


@dataclass
class Decision:
    activo: str
    accion: str  # COMPRAR, VENDER, MANTENER, ESPERAR
    porque: str
    voces: list[Voz] = field(default_factory=list)
    inclina: int = 0
    a_favor: int = 0
    opinan: int = 0
    precio: float | None = None
    soporte: float | None = None
    resistencia: float | None = None
    lado: int = 1  # de qué lado se mide el riesgo: −1 si vende
    pierde: dict[int, float] = field(default_factory=dict)  # por lado, lo que se pierde 1 día de cada 20, en fracción
    banda: tuple[float, float] = (0.0, 0.0)  # entre qué precios queda en ese plazo, 9 de cada 10 veces
    rango_de: str = ""  # cierre desde el que se midió, si no es el último
    recorre: float | None = None  # lo que recorre un día normal, si no hay rango medido
    al_extremo: str = ""
    titulares: list[str] = field(default_factory=list)
    salida: str = ""
    proxima: str = ""
    cuando: str = ""


# ---------------------------------------------------------------- lo que dice cada fuente
def ultima_sesion(ahora: datetime) -> date:
    """La última sesión de NYSE ya cerrada (o la de hoy, si ya abrió)."""
    ny = ahora.astimezone(mente.NY)
    hasta = ny.date() if (ny.hour, ny.minute) >= (9, 45) else ny.date() - timedelta(days=1)
    return mente.sesiones(hasta - timedelta(days=12), hasta)[-1]


@lru_cache(maxsize=64)
def cierre(dia: date) -> datetime:
    """Hora real de cierre de esa sesión: 13:00 en los días cortos."""
    try:
        import pandas_market_calendars as mcal
        h = mcal.get_calendar("XNYS").schedule(dia.isoformat(), dia.isoformat())
        return h["market_close"].iloc[0].tz_convert(mente.NY).to_pydatetime()
    except Exception:  # noqa: BLE001 - sin calendario o sin sesión, la hora normal
        return datetime.combine(dia, time(16), mente.NY)


def _signo(x: float) -> int:
    return (x > 0) - (x < 0)


def _previa(d: date) -> date:
    return mente.sesiones(d - timedelta(days=12), d - timedelta(days=1))[-1]


def voces(s: mente.Saber, a: str, ahora: datetime) -> list[Voz]:
    """Una voz por familia, con la fecha de su dato. Una vieja se muestra pero no cuenta."""
    ses = ultima_sesion(ahora)
    # Los indicadores diarios se calculan tras el cierre: durante la sesión, lo vigente es el cierre anterior.
    cerrada = _ultimo_cierre(ahora)
    abierta = ses == ahora.astimezone(mente.NY).date() and ahora < cierre(ses)

    def pasada(t: str | None) -> bool:
        return _dia_ny(t) < ses.isoformat() or (abierta and _horas(t, ahora) > EDAD_MAX)
    out = []
    m = (s.ojos.get("miradas") or {}).get(a) or {}
    lec = s.lectura.get(a) or {}
    cerrados = lectura.lados(lec) if lec.get("fecha", "") >= cerrada.isoformat() else {}
    if m.get("tendencia"):
        t = m["tendencia"]
        vela = s.ojos.get("cierre_vela") or s.ojos.get("cuando")
        if cerrados and not pasada(vela):  # los plazos largos, de sus velas cerradas; sigue siendo una sola voz
            t = {k: v for k, v in t.items() if k not in ("semana", "mes")} | {k: lectura.PALABRA[v] for k, v in cerrados.items()}
        out.append(Voz("gráfico", _signo(sum({"sube": 1, "baja": -1}.get(x, 0) for x in t.values())),
                       ", ".join(f"{k} {v}" for k, v in t.items()), _dia_ny(vela), pasada(vela)))
    if cerrados and not (out and not out[0].vieja):  # sin vela al día orienta, pero no alcanza para entrar
        out.append(Voz("gráfico al cierre", _signo(sum(cerrados.values())), ", ".join(f"{k} {lectura.PALABRA[v]}" for k, v in cerrados.items()),
                       lec["fecha"]))
    g = s.graficos.get(a)
    if g:
        x = list(g["senales"].values())
        mas, menos = sum(v > 0 for v in x), sum(v < 0 for v in x)
        out.append(Voz("indicadores clásicos", _signo(mas - menos), f"{mas} dicen sube y {menos} dicen baja",
                       g["fecha"], g["fecha"] < cerrada.isoformat()))
    tv = (s.indicadores.get("lectura") or {}).get(a)
    if tv:
        x = [v["lado"] for v in tv.values() if v.get("lado")]
        fecha = str(s.indicadores.get("cierre", ""))
        out.append(Voz("indicadores de TradingView", _signo(sum(x)), f"{x.count(1)} al alza y {x.count(-1)} a la baja",
                       fecha, fecha < cerrada.isoformat()))
    f = (s.footprint.get("miradas") or {}).get(CRIPTO.get(a, a))
    if f:
        cvd = (f.get("lecturas") or {}).get("cvd_larga") or 0.0
        lado = _signo(cvd) if abs(cvd) >= FOOTPRINT_MIN else 0
        dia = _dia_ny(f.get("cierre_vela"))
        vieja = _horas(f.get("cierre_vela"), ahora) > 2 if a in CRIPTO else pasada(f.get("cierre_vela"))
        out.append(Voz("footprint", lado, {1: "empujan los compradores", -1: "empujan los vendedores", 0: "parejo"}[lado], dia, vieja))
    return out


def _dia_ny(t: str | None) -> str:
    try:
        return datetime.fromisoformat(t).astimezone(mente.NY).date().isoformat()
    except (TypeError, ValueError):
        return ""


def _horas(t: str | None, ahora: datetime) -> float:
    try:
        return (ahora - datetime.fromisoformat(t)).total_seconds() / 3600
    except (TypeError, ValueError):
        return float("inf")


def _ultimo_cierre(ahora: datetime) -> date:
    """La sesión cuyos datos de cierre ya deberían estar: la de hoy, solo desde las 20:00 de Nueva York."""
    ny, ses = ahora.astimezone(mente.NY), ultima_sesion(ahora)
    return ses if ses < ny.date() or ny.hour >= 20 else _previa(ses)


def inclinacion(vs: list[Voz]) -> tuple[int, int, int]:
    """(lado, cuántas familias van con él, cuántas opinan). Empate o muy pocas: ninguna."""
    vivas = [v.lado for v in vs if not v.vieja and v.lado]
    lado = _signo(sum(vivas)) if len(vivas) >= MIN_VOCES else 0
    return lado, vivas.count(lado) if lado else 0, len(vivas)


# ---------------------------------------------------------------- señales con fecha y posiciones
def _lado_en(regla: dict, a: str) -> int | None:
    """Lado de `a` en la señal: ±1; 0 si se fija al entrar; None si no lo toca."""
    if a not in set(regla.get("patas") or {}) | {x for p in regla.get("pares") or [] for x in p}:
        return None
    if regla.get("sentido") == "contra_mes" or "pares" in regla:
        return 0
    return _signo(regla["patas"][a])


def _otras(regla: dict, a: str, lado: int) -> str:
    otras = [f"{'compro' if x > 0 else 'vendo'} {b}" for b, x in (regla.get("patas") or {}).items() if b != a and _signo(x) != lado]
    if len(otras) > 5:
        otras = [*otras[:3], f"otros {len(otras) - 3} activos"]
    return f" A la vez {' y '.join(otras)}: la operación son los dos lados juntos." if otras else ""


def abiertas(s: mente.Saber, ahora: datetime) -> list[tuple[dict, list[tuple[str, int]]]]:
    """Operaciones simuladas del consejo que siguen abiertas, con sus lados si ya están fijados."""
    from probable import consejo as co
    def hora(dia: str, h: str) -> datetime:
        d = date.fromisoformat(dia)
        return cierre(d) if h == "cierre" else datetime.combine(d, time.fromisoformat(h), mente.NY)
    fin = {r["clave"] for r in s.consejo if r.get("tipo") == "calificada"}
    freno = set(co.detenidas(s.consejo))

    def lados(clave: str) -> list[tuple[str, int]]:  # sin lado definitivo aún, el de su última revisión
        rev = [r for r in s.consejo if r.get("tipo") == "revision" and r.get("clave") == clave and r.get("detalle")]
        return co.lados_definitivos(clave, s.consejo) or [
            (a, 1 if x["lado"] == "compra" else -1) for a, x in (rev[-1]["detalle"] if rev else {}).items()]
    return [(d, lados(d["clave"])) for d in s.consejo
            if d.get("tipo") == "decision" and d.get("accion") == "APOSTAR" and d["clave"] not in fin | freno
            and hora(d["entrada"], d["hora_entra"]) <= ahora < hora(d["salida"], d["hora_sale"])]


def _votos(s: mente.Saber, ahora: datetime) -> list[dict]:
    """Entradas próximas de las piezas que hoy votan."""
    if not s.piezas:
        return []
    from probable import consejo as co
    w = co.pesos(s.piezas, s.consejo)
    return [{**v, "prob": w[v["pieza"]]["prob"]} for v in mente.voces_proximas(s, ahora.astimezone(mente.NY).date())
            if w[v["pieza"]]["vota"]]


# ---------------------------------------------------------------- la decisión
def decidir(s: mente.Saber, a: str, ahora: datetime, votos: list[dict] | None = None) -> Decision:
    from probable import consejo as co
    votos = _votos(s, ahora) if votos is None else votos
    vs = voces(s, a, ahora)
    m = (s.ojos.get("miradas") or {}).get(a) or {}
    r = s.rangos.get(a) or {}
    x1 = r[min(r)] if r else {}
    d = Decision(a, "ESPERAR", "", vs, *inclinacion(vs), cuando=ahora.isoformat(timespec="seconds"))
    d.precio = m.get("precio") or (s.graficos.get(a) or {}).get("cierre") or x1.get("cierre")
    d.soporte, d.resistencia = ((m.get(k) or {}).get("precio") for k in ("soporte", "resistencia"))
    d.recorre = m.get("rango_tipico")
    if x1:
        d.rango_de = x1["fecha"] if x1["fecha"] < _ultimo_cierre(ahora).isoformat() else ""
        d.pierde = {1: max(-x1["p05"], 0.0), -1: max(x1["p95"], 0.0)}
        d.banda = (x1["cierre"] * (1 + x1["p05"]), x1["cierre"] * (1 + x1["p95"]))
    q = m.get("posicion")
    if q is not None:
        d.al_extremo = "máximo" if q >= 0.9 else "mínimo" if q <= 0.1 else ""
    d.titulares = [t["titular"] for t in s.titulares if a in (t.get("simbolos") or []) and _horas(t.get("publicado"), ahora) <= 48][-2:]

    for z, lados in abiertas(s, ahora):
        mios = [n for b, n in lados if b == a]
        if mios:
            d.accion, d.salida, d.lado = "MANTENER", z["salida"], _signo(sum(mios)) or 1
            d.porque = (f"ya tengo abierta en simulación la señal «{z['nombre']}» desde el {z['entrada']} "
                        f"({'compré' if sum(mios) > 0 else 'vendí'} {a}); sale el {z['salida']}. No la muevo por lo que diga el gráfico.")
            return d
    hoy = ahora.astimezone(mente.NY).date().isoformat()
    mias = [(v, lado) for v in votos if (lado := _lado_en(v["regla"], a)) is not None]
    de_hoy = [(v, lado) for v, lado in mias if v["entrada"] == hoy]
    if de_hoy:
        v, lado = de_hoy[0]
        no = co.detenidas(s.consejo).get(v["clave"])
        mirada = any(z.get("tipo") == "revision" and z.get("clave") == v["clave"] and z.get("condicion") for z in s.consejo)
        if no:
            d.porque = f"hoy tocaba «{v['nombre']}», pero no entro: {no}."
        elif v["regla"].get("filtro") and not mirada:
            d.porque = f"hoy toca «{v['nombre']}», pero todavía no comprobé su condición de tendencia y sin eso no entro."
        elif not co.a_tiempo(v["entrada"], v["hora_entra"], ahora, cierre(date.fromisoformat(hoy)).time()):
            d.porque = f"hoy tocaba «{v['nombre']}», pero ya pasó la hora de decidirla y no persigo el precio."
        elif not any(z.familia == "gráfico" and not z.vieja for z in vs):
            d.porque = f"hoy toca «{v['nombre']}», pero mis datos de {a} están vencidos y así no entro."
        elif lado == 0:
            d.porque = f"hoy toca «{v['nombre']}», pero de qué lado va {a} se sabe recién con el cierre."
        else:
            d.accion, d.salida, d.lado = "COMPRAR" if lado > 0 else "VENDER", v["salida"], lado
            d.porque = (f"hoy toca «{v['nombre']}», la clase de señal que ganó su voto ({100 * v['prob']:.0f} % de que su ventaja sea real, "
                        f"no de acertar esta vez). Entro {mente._hora(v['hora_entra'])} y salgo el {v['salida']}.{_otras(v['regla'], a, lado)}")
        return d
    d.porque = "no hay hoy ninguna señal con evidencia sobre él. Los indicadores solos no me alcanzan para poner dinero, ni ficticio."
    if mias:
        d.proxima = f"El {mias[0][0]['entrada']}: {mias[0][0]['nombre']}."
    return d


def marcador(filas: list[dict]) -> str:
    """Cuánto acertaron en vivo sus inclinaciones ya calificadas."""
    x = [f for f in filas if f.get("acerto") is not None]
    if not x:
        return "Mis inclinaciones se anotan antes de cada sesión; todavía no hay ninguna calificada."
    p = 100 * sum(f["acerto"] for f in x) / len(x)
    dias = len({f["sesion"] for f in x})
    cola = " Es muy poco para creerle." if len(x) < MIN_CASOS or dias < 20 else ""
    return f"En vivo, mis inclinaciones acertaron {p:.0f} % de {len(x):,} en {dias} {'sesión' if dias == 1 else 'sesiones'}.{cola}"


def _monto(d: Decision, monto: float = 100) -> str:
    if d.pierde:
        return (f"Riesgo{' (medido el ' + d.rango_de + ', está viejo)' if d.rango_de else ''}: 9 de cada 10 días queda entre {d.banda[0]:,.2f} y {d.banda[1]:,.2f}. Con {monto:.0f} {'vendidos' if d.lado < 0 else 'comprados'}, 1 día de cada 20 "
                f"perderías más de {monto * d.pierde[d.lado]:.2f}{', porque al vender pierdes si sube' if d.lado < 0 else ''}.")
    if d.recorre:
        return f"Riesgo: no tengo su rango medido; en un día normal recorre {100 * d.recorre:.1f} % de punta a punta."
    return "Riesgo: no tengo su rango medido, así que no te invento cuánto puedes perder."


def marcador_planes(filas: list[dict]) -> str:
    x = [f for f in filas if f.get("fin") in ("objetivo", "stop", "tiempo")]
    if not x:
        return "Los anoto cada noche y los califico a los 10 días; todavía no venció ninguno."
    return (f"En vivo terminaron {len(x):,}: {100 * sum(f['fin'] == 'objetivo' for f in x) / len(x):.0f} % llegó al objetivo 1 y "
            f"{100 * sum(f['fin'] == 'stop' for f in x) / len(x):.0f} % cayó al stop. En promedio, {sum(f['pct'] for f in x) / len(x):+.2%} por plan, sin costos.")


def plan_en_palabras(d: Decision, p: dict, filas: list[dict]) -> list[str]:
    """El plan de la app de análisis, con lo que ella no dice: cuántas veces hace falta acertar y cuántas se acierta (LAB-PL1)."""
    veces = lambda x: f"{x[0]['precio']:,.2f} ({x[0]['toques']} {'giro' if x[0]['toques'] == 1 else 'giros'})" if x else "no veo"
    out = [f"Niveles: soporte {veces(p.get('soportes'))}, resistencia {veces(p.get('resistencias'))}. Figura: {p.get('figura') or 'ninguna clara'}."] if p.get("cierre") else []
    if not p["lado"]:
        return [*out, f"Sin plan de gráfico: {p['sin_plan']}."]
    t1, t2 = p["objetivos"]
    out.append(f"Plan del gráfico (lo describe, no abre nada): si {'comprara' if p['lado'] > 0 else 'vendiera'}, entrada {p['entrada']:,.2f}, stop {p['stop']:,.2f}, "
               f"objetivos {t1:,.2f} y {t2:,.2f}. Arriesgo {p['riesgo_pct']:.1f} % para buscar {p['beneficio_riesgo'][0]:.2f} veces eso.")
    if ch := p.get("chances"):
        out.append(f"Ojo con esa proporción: llega antes al objetivo 1 el {100 * ch['objetivo']:.0f} % de las veces y al stop el {100 * ch['stop']:.0f} %. Si saliera "
                   f"entero en el objetivo 1, de los que tocan uno de los dos ganaría el {100 * ch['objetivo'] / max(ch['objetivo'] + ch['stop'], 1e-9):.0f} %, y hace falta {100 * p['base']:.0f} % para empatar. En 2022–2024 estos planes, que cobran la mitad en cada objetivo, perdieron un poco tras costos. {marcador_planes(filas)}")
    if d.pierde and p["riesgo_pct"] / 100 < d.pierde[p["lado"]]:
        out.append("El stop queda dentro de lo que se mueve en un solo día malo: puede saltar sin que la lectura haya cambiado.")
    if d.inclina and d.inclina != p["lado"]:
        out.append("El plan va al revés de mi inclinación: otra razón para esperar.")
    return out


def contar(s: mente.Saber, a: str, ahora: datetime) -> list[str]:
    """La decisión en palabras: qué hago, por qué, qué dice cada fuente, dónde se cae la lectura y cuánto se arriesga."""
    d = decidir(s, a, ahora)
    out = [f"{a}: {d.accion} (simulación). Por qué: {d.porque}"]
    vivas, viejas = [v for v in d.voces if not v.vieja], [v for v in d.voces if v.vieja]
    if vivas:
        out.append("Lo que miré:")
        out += [f"- {v.familia[0].upper() + v.familia[1:]}: {v.texto} → {LADO[v.lado]}." for v in vivas]
    lec = s.lectura.get(a) or {}
    if lec.get("fecha", "") >= _ultimo_cierre(ahora).isoformat() and (fr := lectura.frases(lec)):
        out.append(f"En el gráfico diario (cierre del {lec['fecha']}), " + "; ".join(fr) + ".")
    pl = lec.get("plan") or {}
    pl = pl if pl.get("fecha", "") >= _ultimo_cierre(ahora).isoformat() else {}
    if d.inclina:
        out.append(f"Si me obligas a elegir, me inclino a que {LADO[d.inclina]} ({d.a_favor} de {d.opinan} fuentes). Tómalo como una "
                   f"moneda: en mis pruebas juntar indicadores acertó entre 46 y 51 %. {marcador(s.trader)}")
        nivel = d.soporte if d.inclina > 0 else d.resistencia
        if nivel and not pl:
            out.append(f"Esa lectura se cae si cierra {'debajo' if d.inclina > 0 else 'encima'} de {nivel:,.2f}.")
    elif vivas:
        out.append("Las fuentes no se ponen de acuerdo: ni siquiera tengo una inclinación.")
    else:
        out.append("No tengo una lectura al día de su gráfico ni de sus indicadores.")
    if d.al_extremo:
        out.append(f"Ojo: está pegado al {d.al_extremo} del día. Entrar ahí es perseguir el precio.")
    if pl:
        out += plan_en_palabras(d, pl, s.planes)
    out.append(_monto(d))
    if posiciones := cot.contar(s.cot, a, ahora.astimezone(mente.NY).date()):
        out.append(posiciones)
    if s.mundo:
        from probable import mundo
        out += mundo.de_activo(s, a, ahora)
    if d.titulares:
        out.append("Titulares recientes (los leo como contexto, no como señal): " + " · ".join(d.titulares))
    if viejas:
        out.append("No conté por viejo: " + ", ".join(f"{v.familia} (del {v.fecha or '?'})" for v in viejas) + ".")
    out.append(f"Próxima revisión: {d.proxima or (('El ' + d.salida + ', su salida.') if d.salida else 'en el siguiente cierre.')}")
    return out


# ---------------------------------------------------------------- entre todos, ¿dónde está lo mejor?
def conocidos(s: mente.Saber) -> list[str]:
    return sorted(set(s.ojos.get("miradas") or {}) | set(s.graficos) | set(s.indicadores.get("lectura") or {}))


def todas(s: mente.Saber, ahora: datetime) -> list[Decision]:
    votos = _votos(s, ahora)
    return [decidir(s, a, ahora, votos) for a in conocidos(s)]


def oportunidades(s: mente.Saber, ahora: datetime) -> list[str]:
    ds = todas(s, ahora)
    if not ds:
        return ["No pude leer mis fuentes de mercado, así que no elijo nada: esperar."]
    out = []
    for z, lados in abiertas(s, ahora):
        t = ", ".join(f"{'compré' if n > 0 else 'vendí'} {b}" for b, n in dict(lados).items())
        out.append(f"Primero lo abierto (simulación): «{z['nombre']}»{', ' + t if t else ''}; sale el {z['salida']}.")
    entrar = [d for d in ds if d.accion in ("COMPRAR", "VENDER")]
    if entrar:
        out.append("Lo mejor hoy (simulación): " + " y ".join(f"{d.accion} {d.activo}" for d in entrar) + f". Por qué: {entrar[0].porque}")
    else:
        prox = next(iter(_votos(s, ahora)), None)
        out.append(f"Miré {len(ds)} activos y hoy ninguno tiene una razón que haya ganado su voto: lo mejor es ESPERAR."
                   + (f" Lo próximo es el {prox['entrada']}: {prox['nombre']}." if prox else ""))
    for lado, titulo in ((1, "Donde más fuentes coinciden al alza"), (-1, "Donde más coinciden a la baja")):
        x = sorted((d for d in ds if d.inclina == lado and d.opinan >= 3 and d.a_favor == d.opinan), key=lambda d: (-d.opinan, d.activo))
        if x:
            out.append(f"{titulo}: " + ", ".join(d.activo for d in x[:6]) + (f" y {len(x) - 6} más" if len(x) > 6 else "") + ".")
    out.append("Esa lista es para mirar, no para comprar: que coincidan los indicadores no ha servido para acertar. " + marcador(s.trader))
    if s.cuentas:
        out.append(mente.lectura_razones(s))
    sin = sum(any(v.vieja for v in d.voces) for d in ds)
    if sin:
        out.append(f"En {sin} activos alguna fuente estaba vieja y no la conté.")
    return out


# ---------------------------------------------------------------- anotar antes, calificar después
def anotar(s: mente.Saber, ahora: datetime, filas: list[dict]) -> list[dict]:
    """Una fila por activo para la próxima sesión, solo si falta para que abra. No se reescribe."""
    ny = ahora.astimezone(mente.NY)
    desde = ny.date() if (ny.hour, ny.minute) < (9, 30) else ny.date() + timedelta(days=1)
    sesion = mente.sesiones(desde, desde + timedelta(days=12))[0]
    base = _previa(sesion).isoformat()
    ya = {(f["sesion"], f["activo"]) for f in filas}
    return [{"sesion": sesion.isoformat(), "activo": d.activo, "accion": d.accion, "inclina": d.inclina, "a_favor": d.a_favor,
             "opinan": d.opinan, "base": base, "cierre_base": g["cierre"], "voces": {v.familia: v.lado for v in d.voces if not v.vieja},
             "registrada": d.cuando, "version": VERSION}
            for d in todas(s, ahora) if (g := s.graficos.get(d.activo)) and g["fecha"] == base and (sesion.isoformat(), d.activo) not in ya]


def calificar(filas: list[dict], cierres: dict[tuple[str, str], float]) -> int:
    """Compara con el cierre de la sesión anotada, de cierre a cierre y sin costos. Es acierto de dirección, no dinero."""
    n = 0
    for f in filas:
        c = cierres.get((f["sesion"], f["activo"]))
        if f.get("r") is None and c:
            f["r"] = round(c / f["cierre_base"] - 1, 6)
            f["acerto"] = None if not f["inclina"] or f["r"] == 0 else int(f["inclina"] * f["r"] > 0)
            n += 1
    return n


# ---------------------------------------------------------------- qué le preguntan
_MEJOR = re.compile(r"mejor (oportunidad|jugada|activo|operacion|entrada|trade)|busca (lo|el|la) mejor|oportunidad(es)?\b|"
                    r"que (compro|compras|comprarias|vendo|vendes|venderias|activo)\b|donde (entro|entras|entrarias|esta lo mejor)")
_DECIDE = re.compile(r"que (hago|harias|haces) con|compro o vendo|comprar o vender|(sube|subira|subir) o (baja|bajara|bajar)|analiza|"
                     r"(compro|vendo|entro|compras|vendes|comprarias|venderias|entrarias)\b|indicador|como (lo|la) ves|que dice[ns]?\b|decide|decision|\bplan\b|\bstop\b|objetivos?\b|soporte|resistencia|\bmacd\b")


def intencion(pregunta: str, activos: list[str]) -> str | None:
    q = mente._norm(pregunta)
    if len(activos) == 1 and _DECIDE.search(q):
        return "activo"
    if not activos and _MEJOR.search(q):
        return "oportunidad"
    return None
