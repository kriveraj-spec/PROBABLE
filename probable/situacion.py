"""Situación: qué hacer ahora, activo por activo (todo en simulación).

Cumple el contrato de comportamiento de CLAUDE.md: primero las posiciones abiertas, luego la
vigilancia; cada línea dice activo, hora de Lima, estado, motivo, acción, invalidación y próxima
revisión. Separa decisión y ejecución: una «REDUCCIÓN propuesta» no es una orden (los libros deciden
con sus reglas al cierre). Si los datos fallan o la cuenta no cuadra con los libros, bloquea las
entradas y lo dice. Las alertas solo se repiten cuando algo cambia.

Función pura: recibe el estado ya leído (posiciones de la cuenta paper, libros, operaciones de horas,
pronósticos) y devuelve líneas; `herramientas/situacion.py` hace la lectura y escribe el resultado."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

LIMA = ZoneInfo("America/Lima")
TOLERANCIA = 0.01  # acciones: diferencias menores son redondeo de fracciones
NY = ZoneInfo("America/New_York")
SESIONES_PERDIDAS = 3  # sesiones terminadas sin pronóstico nuevo que bloquean las entradas


def lima(t: datetime) -> str:
    return t.astimezone(LIMA).strftime("%d-%m %H:%M")


def vencido(ultimo: str | None, ahora: datetime) -> bool:
    """¿El pronóstico diario se quedó atrás? Se cuenta en sesiones de bolsa, no en días: con «4 días» el del jueves
    24-dic salía vencido el lunes 28, que es la sesión siguiente."""
    if ultimo is None:
        return True
    import pandas_market_calendars as mcal
    hoy = ahora.astimezone(NY).date()
    ses = mcal.get_calendar("NYSE").schedule(ultimo, hoy).index if ultimo <= hoy.isoformat() else []
    return sum(date.fromisoformat(ultimo) < d.date() < hoy for d in ses) >= SESIONES_PERDIDAS


@dataclass
class Linea:
    activo: str
    estado: str  # BÚSQUEDA, ESPERA, ENTRADA, MANTENIMIENTO, REDUCCIÓN, SALIDA (siempre simulados)
    motivo: str
    accion: str
    invalidacion: str
    proxima_revision: str
    origen: str  # «horas», «libros», «vigilancia»
    rota: bool = False  # ¿el precio ya rompió la invalidación?

    def clave(self) -> str:
        return f"{self.origen}|{self.activo}|{self.estado}|{self.rota}"


def _nivel(precio_ref: float, p05: float) -> float:
    return precio_ref * (1 + p05)


def evaluar(ahora: datetime, posiciones: dict[str, dict], libros: dict, ops_horas: list[dict],
            pronos_1d: dict[str, dict], pronos_2h: dict[str, dict], pendientes: set[str],
            proxima_diaria: datetime, proxima_corrida: datetime, vigilados: list[str],
            bloqueados: frozenset[str] | set[str] = frozenset()) -> tuple[list[Linea], list[str]]:
    """Devuelve (líneas, avisos). `posiciones`: {símbolo: {cantidad, precio}} de la cuenta paper.
    `pendientes`: símbolos con órdenes propias aún sin ejecutar."""
    avisos: list[str] = []
    ultimo = max((p["fecha"] for p in pronos_1d.values()), default=None)
    if vencido(ultimo, ahora):
        avisos.append(f"Pronóstico a 1 día vencido (último: {ultimo or 'ninguno'}): entradas bloqueadas.")

    abiertas_h = [o for o in ops_horas if "salida_id" not in o
                  or (o.get("salida_tipo") in ("al_cierre", "red") and o.get("precio_salida") is None
                      and o["fecha"] == ahora.date().isoformat())]
    horas: dict[str, float] = {}
    for o in abiertas_h:
        horas[o["simbolo"]] = horas.get(o["simbolo"], 0.0) + o["cantidad"]
    objetivo: dict[str, float] = {}
    for lb in libros.values():
        for s, q in lb.get("acciones", {}).items():
            objetivo[s] = objetivo.get(s, 0.0) + q

    lineas: list[Linea] = []
    rev_diaria = f"{lima(proxima_diaria)} (rutina diaria)"
    for o in abiertas_h:  # 1) operaciones de horas abiertas
        s, ref = o["simbolo"], o.get("precio_entrada") or o["senal_precio"]
        p2 = pronos_2h.get(s)
        nivel = _nivel(ref, p2["p05"]) if p2 else None
        precio = posiciones.get(s, {}).get("precio")
        rota = bool(nivel and precio and precio < nivel)
        al_cierre = o.get("salida_tipo") in ("al_cierre", "red")
        vence = datetime.fromisoformat(o["vence"])
        lineas.append(Linea(
            s, "SALIDA" if al_cierre else "MANTENIMIENTO",
            f"operación de horas «{o['estrategia']}» abierta a {ref:.2f}",
            "sale con la orden al cierre ya enviada" if al_cierre else
            f"mantener hasta {lima(vence)} y salir" + (" (red al cierre ya puesta en Alpaca)" if o.get("red_id") else ""),
            f"bajo {nivel:.2f} (escenario malo a 2 h)" if nivel else "sin pronóstico a 2 h: solo el vencimiento",
            lima(min(vence, proxima_corrida)), "horas", rota))

    for s in sorted(set(objetivo) | (set(posiciones) - set(horas))):  # 2) libros diarios
        real = posiciones.get(s, {}).get("cantidad", 0.0) - horas.get(s, 0.0)
        meta = objetivo.get(s, 0.0)
        if abs(real) < TOLERANCIA and meta < TOLERANCIA:
            continue
        p1, precio = pronos_1d.get(s), posiciones.get(s, {}).get("precio")
        # El pronóstico a 1 día suele ser de una sesión anterior (el VIX llega con un día de retraso): se usa su
        # ancho (p05) sobre el último cierre conocido, no su precio viejo.
        ref = posiciones.get(s, {}).get("cierre_previo") or (p1["cierre"] if p1 else None)
        nivel = _nivel(ref, p1["p05"]) if p1 and ref else None
        rota = bool(nivel and precio and precio < nivel)
        inval = f"bajo {nivel:.2f} (escenario malo a 1 día)" if nivel else "sin pronóstico a 1 día"
        if abs(real - meta) < TOLERANCIA:
            estado, accion = ("REDUCCIÓN", "propuesta: revisar el tamaño al cierre (no es una orden)") if rota else ("MANTENIMIENTO", "mantener")
            motivo = f"{meta:.3f} acciones según los libros"
        elif s in pendientes:
            estado = "ENTRADA" if meta > real else ("SALIDA" if meta < TOLERANCIA else "REDUCCIÓN")
            accion, motivo = "orden ya enviada: se ejecuta a la apertura", f"de {real:.3f} a {meta:.3f} acciones"
        else:
            estado, accion = "MANTENIMIENTO", "pendiente de conciliación: no abrir nada en este activo"
            motivo = f"la cuenta tiene {real:.3f} y los libros {meta:.3f}, sin orden pendiente"
            avisos.append(f"{s}: la cuenta paper no cuadra con los libros ({real:.3f} frente a {meta:.3f}).")
        lineas.append(Linea(s, estado, motivo, accion, inval, rev_diaria, "libros", rota))

    bloqueo = next((a for a in avisos if "bloqueadas" in a or "no cuadra" in a), None)
    con_posicion = {x.activo for x in lineas}
    for s in vigilados:  # 3) vigilancia: activos sin posición
        if s in con_posicion:
            continue
        p2 = pronos_2h.get(s)
        if p2 is None and s in bloqueados:
            lineas.append(Linea(s, "ESPERA", "faltan velas recientes: el pronóstico a 2 h quedó bloqueado",
                                "no entrar hasta que los datos vuelvan a estar completos", "—", lima(proxima_corrida), "vigilancia"))
        elif p2 is None:
            lineas.append(Linea(s, "BÚSQUEDA", "sin pronóstico a 2 h todavía", "esperar datos", "—", lima(proxima_corrida), "vigilancia"))
        elif p2.get("entrar") and not bloqueo:
            lineas.append(Linea(s, "ENTRADA", p2.get("porque", ""), "candidata (las estrategias de horas deciden)",
                                f"bajo {_nivel(p2['cierre'], p2['p05']):.2f}", lima(proxima_corrida), "vigilancia"))
        else:
            motivo = p2.get("porque", "") if not bloqueo else f"{bloqueo} ({p2.get('porque', '')})"
            lineas.append(Linea(s, "ESPERA", motivo, "no entrar", "—", lima(proxima_corrida), "vigilancia"))
    return lineas, avisos


def _pct(x: float) -> str:
    return f"{100 * x:.0f} %"


UMBRAL_PESO = 0.02  # cambios de peso menores (2 puntos del capital del libro) se tratan como «mantener»


def del_agente(libro: dict | None, pronos_5d: dict[str, dict], pronos_1d: dict[str, dict], precios: dict[str, float],
               avisos: list[str], proxima_diaria: datetime, actuales: dict[str, float] | None = None) -> list[Linea]:
    """Qué haría el agente, activo por activo: solo el libro «agente» (los demás libros son experimentos y
    controles al azar, no recomendaciones). Compara lo que tenía antes de la última decisión con lo de ahora
    y explica con su pronóstico a 5 días (tamaño, confianza, razones). Todo en simulación."""
    if not libro:
        return []
    ahora_q, antes_q = libro.get("acciones", {}), libro.get("previas", libro.get("acciones", {}))
    def peso(q: dict) -> dict[str, float]:
        v = libro.get("efectivo", 0.0) + sum(x * precios.get(a, 0.0) for a, x in q.items())
        return {a: x * precios.get(a, 0.0) / v for a, x in q.items()} if v > 0 else {}
    w1, w0 = peso(ahora_q), peso(antes_q)
    bloqueo = next((a for a in avisos if "bloqueadas" in a or "no cuadra" in a), None)
    rev = f"{lima(proxima_diaria)} (rutina diaria)"
    lineas = []
    for s in sorted(set(w1) | set(w0) | set(pronos_5d)):
        a, b = w0.get(s, 0.0), w1.get(s, 0.0)
        p5, p1 = pronos_5d.get(s, {}), pronos_1d.get(s)
        dec = p5.get("decision", {})
        # Se muestra el riesgo (lo validado en vivo), no la «probabilidad de subir», que es casi toda deriva histórica.
        por = [f"5 % peor a 5 días: {100 * p5['p05']:+.1f} %"] if p5.get("p05") is not None else []
        if dec.get("confianza"):
            por.append(f"confianza {dec['confianza']}")
        por += dec.get("razones", [])[:1]
        motivo = "; ".join(por) or "sin pronóstico a 5 días"
        if b < 1e-6 and a < 1e-6:
            estado, accion = "ESPERA", "no entrar"
        elif a < 1e-6:
            estado, accion = "ENTRADA", f"comprar hasta {_pct(b)} del capital"
        elif b < 1e-6:
            estado, accion = "SALIDA", f"vender todo (tenía {_pct(a)})"
        elif b - a > UMBRAL_PESO:
            estado, accion = "ENTRADA", f"aumentar de {_pct(a)} a {_pct(b)} del capital"
        elif a - b > UMBRAL_PESO:
            estado, accion = "REDUCCIÓN", f"reducir de {_pct(a)} a {_pct(b)} del capital"
        else:
            estado, accion = "MANTENIMIENTO", f"mantener {_pct(b)} del capital"
        if estado == "ENTRADA" and bloqueo:
            estado, accion, motivo = "ESPERA", "no entrar hasta que se resuelva el aviso de datos", f"{bloqueo} ({motivo})"
        ref = precios.get(s)
        nivel = _nivel(ref, p1["p05"]) if p1 and ref else None
        precio = (actuales or {}).get(s)
        inval = f"bajo {nivel:.2f} (escenario malo a 1 día)" if nivel and b > 1e-6 else "—"
        lineas.append(Linea(s, estado, motivo, accion, inval, rev, "agente", bool(nivel and precio and precio < nivel and b > 1e-6)))
    return lineas


def marcador(diario_2h: list[dict]) -> list[str]:
    """¿Acierta al decir ENTRAR o ESPERAR a 2 horas? Con los pronósticos ya calificados en vivo: cuánto se
    movió el activo después y en qué fracción de los casos entrar habría cubierto el costo de ida y vuelta.
    «Esperar» acierta cuando entrar no habría cubierto el costo."""
    filas = []
    for nombre, entrar in (("ENTRAR", True), ("ESPERAR", False)):
        g = [p for p in diario_2h if "resultado" in p and "excluido" not in p and "bloqueado_desde" not in p
             and bool(p.get("entrar")) == entrar and p.get("costo") is not None]
        if not g:
            filas.append(f"| {nombre} | 0 | – | – |")
            continue
        r = [p["resultado"]["r"] for p in g]
        cubre = sum(x > p["costo"] for x, p in zip(r, g, strict=True)) / len(g)
        acierto = cubre if entrar else 1 - cubre
        filas.append(f"| {nombre} | {len(g)} | {1e4 * sum(r) / len(r):+.1f} | {_pct(acierto)} |")
    return ["| decisión | casos | movimiento medio después (pb) | acierto |", "|---|---:|---:|---:|", *filas]


def nuevas(lineas: list[Linea], previas: dict[str, str]) -> list[Linea]:
    """Solo lo que cambió respecto del último estado avisado de cada activo (evita alertas repetidas).
    `previas`: {«origen|activo»: última clave}. De la vigilancia solo alerta una ENTRADA. De la suma de libros
    (que incluye controles al azar) solo alerta una invalidación rota o un descuadre, no las órdenes de rutina."""
    return [x for x in lineas if previas.get(f"{x.origen}|{x.activo}") != x.clave()
            and (x.origen != "vigilancia" or x.estado == "ENTRADA")
            and (x.origen != "libros" or x.rota or "conciliación" in x.accion)]


def redactar(ahora: datetime, lineas: list[Linea], avisos: list[str], alertas: list[Linea],
             historial: list[str] | None = None) -> str:
    def tabla(filas: list[Linea]) -> list[str]:
        return ["| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |", "|---|---|---|---|---|---|",
                *[f"| {x.activo} | {x.estado}{' ⚠' if x.rota else ''} | {x.motivo} | {x.accion} | {x.invalidacion} | {x.proxima_revision} |"
                  for x in filas]]
    ag = [x for x in lineas if x.origen == "agente"]
    pos = [x for x in lineas if x.origen in ("horas", "libros")]
    vig = [x for x in lineas if x.origen == "vigilancia"]
    return "\n".join([
        f"# Situación a las {lima(ahora)} de Lima (simulación)", "",
        ("Generado por `herramientas/situacion.py`. Todo es simulación en la cuenta paper: un estado no es una orden "
         "y una decisión no confirma una ejecución. ⚠ = el precio ya rompió la invalidación."), "",
        "## Datos", "", *([f"- {a}" for a in avisos] or ["- Sin problemas detectados."]), "",
        "## Alertas nuevas", "", *([f"- {x.activo}: {x.estado} · {x.motivo} · {x.accion}" for x in alertas] or ["- Ninguna."]), "",
        *(["## Qué haría el agente (a días, simulación)", "",
            ("Solo el libro «agente» (pronóstico a 5 días con su tamaño por riesgo). Compara lo que tenía antes de su "
             "última decisión con lo de ahora. No hay ventaja de dirección demostrada: es un tamaño por riesgo, no una apuesta."),
            "", *tabla(ag), ""] if ag else []),
        "## Posiciones abiertas de la cuenta paper", "",
        ("Suma de todos los libros, incluidos los experimentos y los controles al azar: muestra órdenes y conciliación, "
         "**no** recomendaciones."), "",
        *(tabla(pos) if pos else ["Sin posiciones."]), "",
        "## Vigilancia", "", *tabla(vig), "",
        *(["## ¿Acierta? Decisiones a 2 h ya calificadas (en vivo)", "",
            ("Acierto de ENTRAR: el movimiento cubrió el costo de ida y vuelta. Acierto de ESPERAR: no lo habría "
             "cubierto. Activos con costos muy distintos (cripto) se mezclan: es un termómetro, no una prueba."), "",
            *historial, ""] if historial else [])])


def a_dict(x: Linea) -> dict:
    return asdict(x)
