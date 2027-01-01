"""El vigía: sigue TODAS las operaciones de PROBABLE en un solo lugar y avisa cuando algo se traba (todo es simulación).

Rivera, 29-dic-2026: «que probable esté al pendiente de todo, siempre actualizándose… al pendiente de TODAS las operaciones que
estamos haciendo y por hacer, que tenga múltiples cerebros o como si fuera así».

Mira y avisa; nunca manda órdenes, no vota en el consejo ni cambia un libro. Funciones puras y solo biblioteca estándar: la
lectura de ramas y precios está en `herramientas/vigia.py`. Un aviso nace una vez, se mantiene mientras siga el problema y se
cierra solo cuando se arregla: así se sabe cuánto duró cada falla."""

from __future__ import annotations

import re
from collections import Counter
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

NY, LIMA = ZoneInfo("America/New_York"), ZoneInfo("America/Lima")
# Días sin bolsa en Nueva York y días que cierra a las 13:00 (se comprueban contra pandas_market_calendars en las pruebas).
FERIADOS = {date.fromisoformat(x) for x in (
    "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
    "2027-11-25", "2027-12-24")}
MEDIOS = {date.fromisoformat(x) for x in ("2026-12-24", "2027-11-26")}
VELAS_SESION = 13  # velas de 30 minutos en una sesión
ESPERA_SALIDA = timedelta(minutes=45)  # la cuenta paper pasa cada 30 minutos: más que eso ya es tarde
CONFIRMA = timedelta(minutes=45)  # cuánto debe durar un precio pasado de su nivel antes de llamarlo falla
# Trabajo: (qué hace, minutos sin publicar que se toleran, cuándo). «siempre»: a toda hora; «sesion»: solo con la bolsa abierta;
# «diario»: debe publicar tras cada cierre. `grave` si de él dependen operaciones abiertas.
TRABAJOS = {
    "estado-paper": ("la cuenta paper de siempre", 75, "sesion", True),
    "mercados": ("la cuenta de todos los mercados", 90, "siempre", True),
    "cuentas": ("las cuentas simuladas de bolsa", 45, "sesion", True),
    "cuentas-cripto": ("las cuentas simuladas de cripto", 360, "siempre", False),
    "observador": ("los ojos", 60, "sesion", False),
    "footprint": ("compradores y vendedores", 300, "siempre", False),
    "novedades": ("las noticias", 300, "siempre", False),
    "investigador": ("el investigador", 960, "siempre", False),
    "experimentador": ("el experimentador y el consejo", 1800, "siempre", False),
    "dibujante": ("la lectura de gráficos", 0, "diario", False),
    "indicadores": ("los indicadores", 0, "diario", False),
    "movimientos": ("lo que compran los grandes", 0, "diario", False),
}


# ---------------------------------------------------------------- el reloj de la bolsa
def hay_bolsa(d: date) -> bool:
    return d.weekday() < 5 and d not in FERIADOS


def horario(d: date) -> tuple[datetime, datetime]:
    return (datetime.combine(d, time(9, 30), NY), datetime.combine(d, time(13 if d in MEDIOS else 16), NY))


def abierta(t: datetime) -> bool:
    d = t.astimezone(NY).date()
    return hay_bolsa(d) and horario(d)[0] <= t < horario(d)[1]


def sesion_mas(d: date, n: int) -> date:
    """La sesión que está n sesiones después de d."""
    while n > 0:
        d += timedelta(days=1)
        n -= hay_bolsa(d)
    return d


def cierres(desde: datetime, hasta: datetime) -> int:
    """Cuántos cierres de la bolsa hubo entre dos momentos."""
    d, n = desde.astimezone(NY).date(), 0
    while d <= hasta.astimezone(NY).date():
        n += hay_bolsa(d) and desde < horario(d)[1] <= hasta
        d += timedelta(days=1)
    return n


def en_bolsa(desde: datetime, hasta: datetime) -> timedelta:
    """Tiempo con la bolsa abierta entre dos momentos."""
    d, suma = desde.astimezone(NY).date(), timedelta()
    while d <= hasta.astimezone(NY).date():
        if hay_bolsa(d):
            a, c = horario(d)
            suma += max(min(c, hasta) - max(a, desde), timedelta())
        d += timedelta(days=1)
    return suma


def lima(t: datetime) -> str:
    return t.astimezone(LIMA).strftime("%d-%m %H:%M")


def _t(x: str) -> datetime:
    t = datetime.fromisoformat(x)
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def dura(d: timedelta) -> str:
    m = max(int(d.total_seconds() // 60), 0)
    return f"{m} min" if m < 90 else f"{m / 60:.0f} h" if m < 2880 else f"{m / 1440:.0f} días"


# ---------------------------------------------------------------- las operaciones, todas con la misma forma
def _op(libro: str, clave: str, activo: str, que: str, abierta: str, lado: int = 1, entrada: float | None = None, precio: float | None = None,
        limite: datetime | None = None, sale: str = "", **mas) -> dict:
    va = lado * (precio / entrada - 1) * 100 if entrada and precio else None
    return {"libro": libro, "clave": f"{libro}|{clave}", "activo": activo, "lado": lado, "que": que, "abierta": abierta, "entrada": entrada,
            "precio": precio, "va_pct": None if va is None else round(va, 2), "limite": limite.isoformat() if limite else None,
            "sale": sale, **mas}


SIN_PLAZO = {"presencia": "no tiene: está siempre en ese mercado", "relleno": "cuando otra operación pide ese dinero",
             "base": "no tiene: baja a la mitad si la tendencia larga se daña"}


def de_mercados(d: dict, precios: dict[str, float]) -> list[dict]:
    """La cuenta aparte de todos los mercados: objetivo, freno y plazo de cada operación."""
    out = []
    for o in d.get("ops", []):
        if o.get("cerrada"):
            continue
        t, limite, p = _t(o["abierta"]), None, precios.get(o["simbolo"])
        if n := o.get("vence"):
            if "/" in o["simbolo"]:
                limite = t + timedelta(minutes=30 * n)
            else:
                limite = horario(sesion_mas(t.astimezone(NY).date(), -(-n // VELAS_SESION)))[1]
        elif o.get("sale_el"):
            limite = horario(date.fromisoformat(o["sale_el"][:10]))[1]
        mas = {}
        if o.get("objetivo") and o.get("freno"):
            mas = {k: o[k] for k in ("objetivo", "freno", "vence", "tarda") if o.get(k)}
            if p:
                mas["falta_pct"] = round((o["objetivo"] / p - 1) * 100, 2)
                mas["al_freno_pct"] = round((o["freno"] / p - 1) * 100, 2)
        out.append(_op("todos los mercados", o["id"], o["simbolo"], f"{o['lectura']} {o.get('plazo') or ''}".strip(), o["abierta"], 1, o["precio"], p,
                       limite, SIN_PLAZO.get(o["lectura"], ""), usd=o.get("usd_entrada"),
                       control=bool(o.get("control")), **mas))
    return out


def de_paper(libros: dict, horas: list[dict], pares: list[dict], precios: dict[str, float],
             relleno: list[dict] | None = None, base: list[dict] | None = None) -> list[dict]:
    """La cuenta paper de siempre: operaciones de horas, pares de fin de mes, libros de largo plazo, la base en SPY y el relleno."""
    out = []
    for o in horas:
        if not o.get("salida_hora") and not o.get("anulada"):
            out.append(_op("paper, horas", f"{o['fecha']}|{o['estrategia']}|{o['simbolo']}", o["simbolo"], o["estrategia"], o["entrada_hora"], 1,
                           o.get("precio_entrada") or o.get("senal_precio"), precios.get(o["simbolo"]), _t(o["vence"]), control="azar" in o["estrategia"]))
    for o in pares:
        if not o.get("salida_hora"):
            out.append(_op("paper, fin de mes", f"{o['fecha']}|{o['par']}|{o['simbolo']}", o["simbolo"], f"par {o['par']}", o["entrada_hora"], o["lado"],
                           o.get("precio_entrada") or o.get("senal_precio"), precios.get(o["simbolo"]),
                           horario(date.fromisoformat(o["salida_prevista"]))[1], par=o["par"], fecha=o["fecha"]))
    for nombre, x in libros.items():
        for s, q in x.get("acciones", {}).items():
            if abs(q) > 1e-6:
                out.append(_op("paper, largo plazo", f"{nombre}|{s}", s, nombre, "", 1 if q > 0 else -1, None, precios.get(s), None,
                               "lo decide cada noche con su regla", control=nombre.startswith(("azar", "aleatorio"))))
    if b := en_base(base or []):
        out.append(_op("paper, largo plazo", f"base|{b['simbolo']}", b["simbolo"], "base", b["desde"], 1, b["entrada"], precios.get(b["simbolo"]), None,
                       SIN_PLAZO["base"], usd=round(b["cantidad"] * b["entrada"], 2)))
    for s, q in en_relleno(relleno or []).items():
        out.append(_op("paper, largo plazo", f"relleno|{s}", s, "relleno", "", 1, None, precios.get(s), None, SIN_PLAZO["relleno"]))
    return out


def entraron(filas: list[dict]) -> list[dict]:
    """Sin las órdenes que Alpaca rechazó: quedan anotadas con su error, pero nunca se abrieron."""
    return [o for o in filas if not (o.get("error") and not o.get("entrada_id"))]


def en_base(filas: list[dict]) -> dict | None:
    """La base de la cuenta de siempre (herramientas/paper_base.py), que no es uno de los libros: cuánto tiene y a qué precio medio compró."""
    f = [o for o in filas if o.get("orden_id") and o.get("precio")]
    compras = [o for o in f if o["cantidad"] > 0]
    if not compras or (q := sum(o["cantidad"] for o in f)) <= 1e-6:
        return None
    return {"simbolo": f[0]["simbolo"], "cantidad": q, "desde": f[0]["hora"],
            "entrada": sum(o["cantidad"] * o["precio"] for o in compras) / sum(o["cantidad"] for o in compras)}


def en_relleno(filas: list[dict]) -> dict[str, float]:
    """Lo que tiene puesto el libro que ocupa el dinero libre: la suma de lo llenado."""
    c: Counter = Counter()
    for f in filas:
        c[f["simbolo"]] += f.get("llenada") or 0.0
    return {s: q for s, q in c.items() if q > 1e-6}


def de_cuentas(estado: dict) -> list[dict]:
    """Las cuentas simuladas de US$1.000."""
    return [_op("cuentas simuladas", f"{c['id']}|{a}|{p['hora']}", a, c["id"], p["hora"], p["dir"], p["precio"], p.get("ultimo"), None,
                "cuando su razón deja de cumplirse", control=c.get("estilo") == "azar")
            for c in estado.get("cuentas", {}).values() for a, p in (c.get("pos") or {}).items()]


def de_senales(consejo: list[dict], sombra: list[dict], hoy: date) -> tuple[list[dict], list[dict], list[dict]]:
    """Señales con fecha: (abiertas, por entrar, cumplidas sin nota)."""
    abiertas, vienen, sin_nota = [], [], []
    for quien, regs, tipo in (("consejo", consejo, "decision"), ("ideas propias", sombra, "anotada")):
        notas = {r["clave"] for r in regs if r.get("tipo") == "calificada"}
        for r in regs:
            if r.get("tipo") != tipo or r["clave"] in notas:
                continue
            ent, sal = date.fromisoformat(r["entrada"]), date.fromisoformat(r["salida"])
            x = _op(f"señales, {quien}", r["clave"], "–", r.get("nombre") or r.get("descripcion", ""), r["entrada"], 1, None, None, horario(sal)[1],
                    apuesta=r.get("accion") == "APOSTAR", entra=r["entrada"])
            # Una idea que sale antes de su evento se califica cuando el evento pasa (sombra_mente.calificar): hasta entonces no le falta nota.
            nota = max(sal, date.fromisoformat(r.get("evento_fecha") or r["salida"]))
            if ent > hoy:
                vienen.append(x)
            elif sal >= hoy:
                abiertas.append(x)
            elif nota < hoy:
                sin_nota.append(x | {"nota": horario(nota)[1].isoformat()})
    return abiertas, vienen, sin_nota


# ---------------------------------------------------------------- ¿va según su plan?
FUERA = ("pasó su tiempo", "pasó su freno", "cerca del freno", "estancada")
MITAD, POCO = 0.5, 0.25  # parte del tiempo gastada / parte del camino recorrida: fijadas antes de mirar resultados


def plan(o: dict, ahora: datetime) -> dict:
    """Compara lo planeado con lo que pasó: tiempo gastado contra camino recorrido hacia el objetivo (o hacia el freno).

    El tiempo planeado es `tarda` (lo que suele tardar, en velas) si la operación lo trae; si no, su plazo máximo. Describe:
    que una operación vaya atrasada no prueba que convenga cerrarla antes."""
    if not (o.get("objetivo") and o["precio"] and (velas := o.get("tarda") or o.get("vence"))):
        return {}
    t = _t(o["abierta"])
    usado = (ahora - t if "/" in o["activo"] else en_bolsa(t, ahora)) / timedelta(minutes=30 * velas)
    ent, p = o["entrada"], o["precio"]
    camino = (p - ent) / (o["objetivo"] - ent) if p >= ent else -(ent - p) / (ent - o["freno"])
    if usado >= 1:
        estado = "pasó su tiempo"
    elif camino <= -1:
        estado = "pasó su freno"
    elif camino <= -MITAD:
        estado = "cerca del freno"
    elif usado >= MITAD and camino < POCO:
        estado = "estancada"
    else:
        estado = "adelantada" if camino >= MITAD and camino > usado else "en plan"
    return {"tiempo_pct": round(100 * usado), "camino_pct": round(100 * camino), "plan": estado}


def recordar(ops: list[dict], previas: dict[str, dict], ahora: datetime, todo: bool = True) -> dict[str, dict]:
    """Lo mejor y lo peor que se le vio a cada operación abierta y cuándo; se lo apunta también a la operación. Sin eso no se
    sabe si una que va en cero nunca subió o ya devolvió su ganancia. Solo cuenta lo visto por el vigía, no lo anterior.
    `todo`: se pudo leer todo; si no, se guarda la memoria de las que faltan en vez de darlas por cerradas."""
    hora = ahora.isoformat(timespec="seconds")
    out = {} if todo else dict(previas)
    for o in ops:
        k, va = o["clave"], o["va_pct"]
        h = previas.get(k)
        if va is not None:
            h = dict(h) if h else {"mejor_pct": va, "mejor_hora": hora, "peor_pct": va, "peor_hora": hora, "vista_desde": hora}
            if va > h["mejor_pct"]:
                h |= {"mejor_pct": va, "mejor_hora": hora}
            if va < h["peor_pct"]:
                h |= {"peor_pct": va, "peor_hora": hora}
        if not h:
            continue
        out[k] = h
        o |= h
        if o.get("objetivo") and o.get("entrada") and va is not None:
            mejor = h["mejor_pct"] / (100 * (o["objetivo"] / o["entrada"] - 1))
            o["mejor_camino_pct"] = round(100 * mejor)
            o["devolvio"] = mejor >= MITAD and va <= 0
    return out


# ---------------------------------------------------------------- lo que está mal
def _aviso(clave: str, texto: str, grave: bool) -> dict:
    return {"clave": clave, "texto": texto, "grave": grave}


def revisar_operaciones(ops: list[dict], sin_nota: list[dict], pares: list[dict], ahora: datetime) -> list[dict]:
    """Lo que no cuadra en las operaciones. Con la bolsa cerrada no se exige salir de lo que solo cotiza en bolsa."""
    out = []
    for o in ops:
        lim, cripto = o["limite"] and _t(o["limite"]), "/" in o["activo"]
        nombre = f"{o['activo']} ({o['que']}, {o['libro']})"
        if o["libro"].startswith("señales"):
            continue
        puede = cripto or abierta(ahora)
        if lim and o["libro"] == "paper, fin de mes":
            tarde = cierres(lim, ahora) >= 1  # sale con la orden del cierre: se da un cierre más para verla confirmada
        elif lim:
            tarde = puede and ahora > lim + ESPERA_SALIDA
        else:
            tarde = False
        if tarde:
            out.append(_aviso(f"tarde|{o['clave']}", f"{nombre} debía cerrar el {lima(lim)} y sigue abierta", True))
        elif puede and o.get("objetivo") and o["precio"]:
            pasado = "objetivo" if o["precio"] >= o["objetivo"] else "freno" if o["precio"] <= o["freno"] else None
            if pasado:
                out.append(_aviso(f"nivel|{pasado}|{o['clave']}", f"{nombre} ya pasó su {pasado} y sigue abierta", True) | {"confirmar": True})
    for (fecha, par), patas in _por_par(pares).items():
        if len(patas) > 1 and 0 < sum(not p.get("salida_hora") for p in patas) < len(patas):
            quedan = ", ".join(p["simbolo"] for p in patas if not p.get("salida_hora"))
            sale = patas[0]["salida_prevista"]
            out.append(_aviso(f"par|{fecha}|{par}", f"al par {par} le cerraron una mitad antes de tiempo; queda abierto {quedan} hasta el {sale}: "
                              "ya no mide la señal", False))
    for x in sin_nota:
        if cierres(_t(x["nota"]), ahora) >= 2:
            out.append(_aviso(f"nota|{x['clave']}", f"«{x['que']}» terminó el {x['limite'][:10]} y todavía no tiene nota", False))
    return out


def _por_par(pares: list[dict]) -> dict:
    out: dict = {}
    for p in pares:
        out.setdefault((p["fecha"], p["par"]), []).append(p)
    return out


def revisar_trabajos(ultimas: dict[str, datetime | None], ahora: datetime) -> list[dict]:
    """¿Quién dejó de publicar? `ultimas`: hora del último guardado de cada rama (None: la rama todavía no existe)."""
    out = []
    for rama, (que, minutos, cuando, grave) in TRABAJOS.items():
        u = ultimas.get(rama)
        if u is None:
            continue
        edad = ahora - u
        if cuando == "diario":
            falla = cierres(u, ahora - timedelta(hours=16)) >= 1  # el cierre ya pasó hace 16 horas y no publicó después
        elif cuando == "sesion":
            tope = timedelta(minutes=minutos)
            falla = abierta(ahora) and ahora - horario(ahora.astimezone(NY).date())[0] > tope and edad > tope
        else:
            falla = edad > timedelta(minutes=minutos)
        if falla:
            out.append(_aviso(f"trabajo|{rama}", f"no hay nada nuevo de {que} desde el {lima(u)} (hace {dura(edad)})", grave))
    return out


def seguir(avisos: list[dict], previos: dict[str, dict], ahora: datetime) -> tuple[dict[str, dict], list[dict], list[dict]]:
    """(avisos abiertos, los que nacen ahora, los que se arreglaron). Los de nivel esperan a repetirse: entre dos pasadas de la
    cuenta es normal que el precio ya haya cruzado."""
    hora, vivos, nacen = ahora.isoformat(timespec="seconds"), {}, []
    for a in avisos:
        x = {**previos.get(a["clave"], {"desde": hora, "dicho": False}), **a}
        if not x["dicho"] and (not a.get("confirmar") or ahora - _t(x["desde"]) >= CONFIRMA):
            x["dicho"] = True
            nacen.append(x)
        vivos[a["clave"]] = x
    fin = [x | {"hasta": hora} for k, x in previos.items() if k not in vivos and x.get("dicho")]
    return vivos, nacen, fin


# ---------------------------------------------------------------- los cerebros: qué dice cada especialista ahora
def cerebros(f: dict, ultimas: dict[str, datetime | None], piezas: dict[str, bool] | None = None) -> list[dict]:
    """Un renglón por especialista con lo último que publicó. No suma opiniones: quién pesa lo decide solo el consejo."""
    out = []

    def pon(nombre: str, rama: str, dice: str | None) -> None:
        u = ultimas.get(rama)
        out.append({"cerebro": nombre, "rama": rama, "dice": dice or "todavía no publicó nada que pueda leer", "hora": u.isoformat() if u else None})
    act = (f.get("analisis") or {}).get("activos", {})
    if act:
        c = Counter((x.get("conclusion") or {}).get("accion", "esperar") for x in act.values())
        spy = ((act.get("SPY") or {}).get("conclusion") or {}).get("accion")
        dice = f"de {len(act)} gráficos: {c['sube']} suben, {c['baja']} bajan, {len(act) - c['sube'] - c['baja']} esperar" + (f"; SPY: {spy}" if spy else "")
    pon("Gráficos", "dibujante", dice if act else None)
    j = (f.get("ojos") or {}).get("conjunto") or {}
    pon("Ojos (altos y bajos del día)", "observador", f"{j['suben']} de {j['activos']} activos suben" if {"suben", "activos"} <= j.keys() else None)
    pon("Compradores y vendedores", "footprint", (f.get("footprint") or {}).get("frase"))
    n = f.get("novedades") or {}
    malas = [k for k, v in (n.get("fuentes") or {}).items() if v.get("fallas")]
    pon("Noticias", "novedades", (f"{len(n.get('expectativas') or [])} movimientos fuertes esperados"
                                  + (f"; sin respuesta: {', '.join(malas)}" if malas else "; todas las fuentes responden")) if n else None)
    r = {x["activo"]: x for x in f.get("riesgo") or []}
    si = sorted(a for a, x in r.items() if x.get("entrar"))
    pon("Riesgo a 2 horas", "estado-paper", (f"{len(r)} activos medidos; " + (f"entrar en {', '.join(si)}" if si else "en ninguno la ganancia esperada paga el costo"))
        if r else None)
    pon("Cuentas simuladas", "cuentas", (f.get("resumen_cuentas") or {}).get("frase"))
    e = f.get("experimentador") or {}
    pon("Experimentador", "experimentador", f"{len(e['probados']):,} ideas probadas en {e.get('noches', '?')} tandas".replace(",", ".") if e.get("probados") else None)
    pon("Investigador", "investigador", f"{f['hallazgos']} hallazgos leídos" if f.get("hallazgos") else None)
    if piezas:
        votan = [k for k, v in piezas.items() if v]
        pon("Consejo (el que decide)", "experimentador", f"escucha {len(piezas)} piezas y le hace caso a {len(votan)}" + (f": {'; '.join(votan)}" if votan else ""))
    return out


def piezas_que_votan(consejo_md: str) -> dict[str, bool]:
    """La tabla del informe del consejo: pieza → ¿vota?"""
    filas = [[c.strip() for c in x.strip().strip("|").split("|")] for x in consejo_md.splitlines() if x.startswith("| ")]
    return {f[0]: f[1] == "sí" for f in filas if len(f) >= 4 and f[1] in ("sí", "no")}


# ---------------------------------------------------------------- el informe
def resumen(ops: list[dict]) -> list[dict]:
    """Por libro, sin los controles al azar: cuántas hay, cuántas van ganando y cuánto van de media, antes de costos."""
    out = []
    for libro in dict.fromkeys(o["libro"] for o in ops):
        mias = [o for o in ops if o["libro"] == libro and not o.get("control")]
        con = [o["va_pct"] for o in mias if o["va_pct"] is not None]
        out.append({"libro": libro, "abiertas": len(mias), "controles": sum(o["libro"] == libro for o in ops) - len(mias), "con_precio": len(con),
                    "ganan": sum(x > 0 for x in con), "media_pct": round(sum(con) / len(con), 2) if con else None})
    return out


def va_mercados(md: str) -> float | None:
    """Lo que el informe de la cuenta de todos los mercados dice que gana (+) o pierde (-), en US$."""
    m = re.search(r"Va (ganando|perdiendo) US\$ ([+-]?)([\d,]*\.?\d+)", md)
    return None if m is None else float(m[3].replace(",", "")) * (-1 if m[1] == "perdiendo" or m[2] == "-" else 1)


def dinero(mercados: dict, libros: dict, cuentas: dict, precios: dict[str, float], mercados_md: str = "",
           relleno: list[dict] | None = None, base: list[dict] | None = None) -> list[dict]:
    """Cuánto lleva cada cuenta desde que empezó, con el último valor que publicó, cuánto habría dado quedarse con SPY y
    cuánto está quieto: lo que no está puesto en ninguna operación."""
    out, spy = [], precios.get("SPY")
    spy_quieto = (libros.get("mantener_spy") or {}).get("historia")
    if h := [x["historia"] for x in libros.values() if x.get("historia")]:
        a, b = sum(x[0][1] for x in h), sum(x[-1][1] for x in h)
        out.append({"cuenta": f"paper de siempre ({len(h)} libros)", "inicio": a, "va": b - a, "desde": min(x[0][0] for x in h), "dato": max(x[-1][0] for x in h),
                    "spy_pct": 100 * (spy_quieto[-1][1] / spy_quieto[0][1] - 1) if spy_quieto else None,
                    "quieto": sum(max(x.get("efectivo", 0.0), 0.0) for x in libros.values()), "vale": b})
        if relleno:  # la cuenta entera: lo que no usa ningún libro ni el relleno
            u = relleno[-1]
            puesto = sum(q * precios.get(s, u.get("precio") or 0.0) for s, q in en_relleno(relleno).items())
            out[-1] |= {"vale": u["patrimonio"], "quieto": max(u["patrimonio"] - u["usado_por_otros"] - puesto, 0.0)}
    if (b := en_base(base or [])) and (p := precios.get(b["simbolo"])):
        f = [o for o in base if o.get("orden_id") and o.get("precio")]
        out.append({"cuenta": f"paper de siempre, la base en {b['simbolo']}", "inicio": sum(o["cantidad"] * o["precio"] for o in f if o["cantidad"] > 0),
                    "va": sum(o["cantidad"] * (p - o["precio"]) for o in f), "desde": f[0]["fecha"], "dato": "ahora",
                    "spy_pct": 100 * (spy / f[0]["precio"] - 1) if spy and b["simbolo"] == "SPY" else None, "vale": b["cantidad"] * p, "quieto": 0.0})
    if mercados.get("inicio") and mercados.get("valor"):
        i, (dia, v) = mercados["inicio"], mercados["valor"][-1]  # el libro solo guarda el primer valor de cada día
        if (va := va_mercados(mercados_md)) is not None:  # el de la última pasada está en su informe
            v = i["valor"] + va
        out.append({"cuenta": "todos los mercados", "inicio": i["valor"], "va": v - i["valor"], "desde": i["fecha"][:10], "dato": dia,
                    "spy_pct": 100 * (spy / i["spy"] - 1) if spy and i.get("spy") else None, "vale": v,
                    "quieto": max(v - sum(o["cantidad"] * precios.get(o["simbolo"], o["precio"]) for o in mercados.get("ops", [])
                                          if not o.get("cerrada") and not o.get("control")), 0.0)})
    if c := [x for x in cuentas.get("cuentas", {}).values() if x.get("valor")]:
        out.append({"cuenta": f"cuentas simuladas ({len(c)}, incluidas las retiradas)", "inicio": 1000.0 * len(c), "va": sum(x["valor"] for x in c) - 1000 * len(c),
                    "desde": min(x["nacio"] for x in c)[:10], "dato": (cuentas.get("ultima") or "")[:10],
                    "spy_pct": (cuentas["cuentas"]["mantener-spy"]["valor"] / 1000 - 1) * 100 if "mantener-spy" in cuentas["cuentas"] else None,
                    "vale": sum(x["valor"] for x in c),
                    "quieto": sum(max(x["valor"] - sum(abs(p["acciones"]) * (p.get("ultimo") or p["precio"]) for p in (x.get("pos") or {}).values()), 0.0)
                                  for x in c)})
    return out


def _p(x: float | None) -> str:
    return "–" if x is None else f"{x:.0f} %"


def _n(x: float | None, suf: str = " %") -> str:
    return "–" if x is None else f"{x:+.2f}{suf}"


def redactar(ahora: datetime, ops: list[dict], vienen: list[dict], vivos: dict[str, dict], arreglados: list[dict], cer: list[dict],
             proximas: list[str], faltan: list[str], dinero: list[dict]) -> str:
    dichos = sorted((a for a in vivos.values() if a["dicho"]), key=lambda a: (not a["grave"], a["desde"]))
    reales = [o for o in ops if not o.get("control")]
    L = [f"# El vigía de PROBABLE · {lima(ahora)} de Lima (simulación)", "",
         "Mira todas las operaciones abiertas cada minuto, de día y de noche, y publica cada diez o apenas algo cambia. No manda órdenes.", "",
         f"**{len(reales)} operaciones abiertas** y {len(ops) - len(reales)} de control al azar. " +
         (f"**{len(dichos)} cosas por atender.**" if dichos else "Nada trabado."), "", "## Por atender", ""]
    L += [f"- {'🔴' if a['grave'] else '🟡'} {a['texto']}. Visto desde el {lima(_t(a['desde']))}." for a in dichos] or ["- Nada."]
    if faltan:
        L.append(f"- ⚪ No pude leer: {', '.join(faltan)}.")
    if arreglados:
        L += ["", "Se arregló desde la última mirada:", ""] + [f"- {a['texto']} (duró {dura(_t(a['hasta']) - _t(a['desde']))})." for a in arreglados]
    L += ["", "## Cuánto se ha ganado o perdido", "", "Dinero simulado. Incluye lo ya cerrado y los controles al azar.", "",
          "| cuenta | empezó con US$ | va US$ | SPY en ese tiempo | dinero quieto | desde | dato del |", "|---|---:|---:|---:|---:|---|---|"]
    L += [f"| {d['cuenta']} | {d['inicio']:,.0f} | **{d['va']:+,.2f}** ({100 * d['va'] / d['inicio']:+.2f} %) | {_n(d['spy_pct'])} | US$ {d['quieto']:,.0f} ({100 * d['quieto'] / d['vale']:.0f} %) | {d['desde']} | {d['dato']} |" for d in dinero]
    L += ["", "## Cómo van las abiertas, por libro", "", "Antes de costos y desde que se abrió cada una.", "",
          "| libro | abiertas | van ganando | media | controles al azar |", "|---|---:|---:|---:|---:|"]
    for r in resumen(ops):
        L.append(f"| {r['libro']} | {r['abiertas']} | {f'{r["ganan"]} de {r["con_precio"]}' if r['con_precio'] else '–'} | {_n(r['media_pct'])} | {r['controles']} |")
    con = sorted((o for o in reales if o["limite"] and not o["libro"].startswith("señales")), 
                 key=lambda o: (o.get("plan") not in FUERA, _t(o["limite"])))
    fuera = Counter(o["plan"] for o in con if o.get("plan"))
    L += ["", "## Las que tienen hora de salida, contra su plan", "",
          (", ".join(f"{n} {k}" for k, n in fuera.most_common()) + "." if fuera else "Sin precios para comparar con el plan."), "",
          ("Tiempo gastado: parte del plazo que ya pasó. Camino: 100 % es el objetivo y -100 % el freno. Estancada: gastó la mitad del tiempo y "
          "recorrió menos de un cuarto del camino. Es un aviso para mirar, no una orden de cerrar. Lo mejor: lo más que se le vio ganar desde que el vigía la mira."), "",
          "| activo | por qué | libro | va | lo mejor | le falta al objetivo | al freno | tiempo gastado | camino | plan | sale a más tardar (Lima) |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---|---|"]
    L += [f"| {o['activo']}{' (en contra)' if o['lado'] < 0 else ''} | {o['que']} | {o['libro']} | {_n(o['va_pct'])} | {_n(o.get('mejor_pct'))} | {_n(o.get('falta_pct'))} | "
          f"{_n(o.get('al_freno_pct'))} | {_p(o.get('tiempo_pct'))} | {_p(o.get('camino_pct'))} | {o.get('plan', '–')} | {lima(_t(o['limite']))} |" for o in con[:30]] or ["| – | ninguna | | | | | | | | | |"]
    if dev := [o for o in con if o.get("devolvio")]:
        L += ["", "Llegaron a la mitad del camino o más y ya devolvieron esa ganancia: "
              + ", ".join(f"{o['activo']} (llegó a {_n(o['mejor_pct'])}, va {_n(o['va_pct'])})" for o in dev[:10]) + "."]
    if len(con) > 30:
        L += ["", f"Y {len(con) - 30} con salida más adelante (en salidas/vigia.json)."]
    sen, ideas = [o for o in ops if o["libro"] == "señales, consejo"], [o for o in ops if o["libro"] == "señales, ideas propias"]
    por = Counter(o["entra"] for o in vienen if o["libro"] == "señales, ideas propias")
    L += ["", "## Señales con fecha", ""]
    L += [f"- En curso hasta el {o['limite'][:10]}: {o['que']}{'' if o['apuesta'] else ' (solo se anota)'}." for o in sen]
    L += [f"- {x}" for x in proximas]
    L.append(f"- Ideas propias que solo se anotan para calificarlas después: {len(ideas)} en curso y {sum(por.values())} por entrar"
             + (f" ({', '.join(f'{n} el {d}' for d, n in sorted(por.items())[:4])})" if por else "") + ".")
    L += ["", "## Los cerebros", "", "Cada especialista mira lo suyo. Solo el consejo junta y decide, según lo que cada uno demostró.", "",
          "| cerebro | qué dice ahora | última vez (Lima) |", "|---|---|---|"]
    L += [f"| {c['cerebro']} | {c['dice'].replace('|', '/')} | {lima(_t(c['hora'])) if c['hora'] else '–'} |" for c in cer]
    return "\n".join(L) + "\n"
