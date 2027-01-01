"""Mente de PROBABLE: lo que sabe, lo que piensa y lo que propone, en un solo lugar.

Rivera (20-dic-2026) pidió que el cerebro «se comunique con Claude y Codex cada vez que lo pidan», que «razone y
proponga» y que «su interfaz esté conectada con todo lo que sabe y todo lo que es». Este módulo es esa pieza. No es
una conciencia: es un razonador mecánico, reproducible y sin costo que

1. **conoce** (`conocer`): junta en una sola memoria cada hecho que PROBABLE guarda (hipótesis y sus fases, errores
   con sus causas, lecciones, estado en vivo, calendario de eventos, conversaciones anteriores), cada uno con su
   fuente para poder citarlo;
2. **se conoce** (`quien_soy`): qué sabe hacer con evidencia (las señales que pasaron, el rango), qué no sabe
   (dirección en general) y en qué se basa;
3. **piensa** (`pensar`): saca conclusiones de su propia memoria sin que nadie se lo pida: por qué falla casi todo,
   qué familias de ideas han rendido, si los datos en vivo están al día, qué evento viene, dónde su memoria se
   contradice a sí misma y qué cambió desde la última vez;
4. **propone** (`proponer`): una lista ordenada de qué hacer o probar, cada propuesta con su porqué, quién debería
   hacerla y la evidencia que la respalda;
5. **responde** (`responder`): contesta preguntas de Claude, Codex o Rivera desde esa memoria y lo dice cuando no sabe.

Límites fijos (contrato de CLAUDE.md): la mente nunca manda órdenes, nunca cambia límites ni promueve modelos;
solo explica y propone. El agente de riesgo (C4) sigue teniendo el veto. Una «voz» opcional (modelo de lenguaje
local, ver `herramientas/mente.py`) solo puede redactar con lo que esta mente le entrega."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

from probable import movimientos as mv

RAIZ = Path(__file__).resolve().parents[1]
NY, LIMA = ZoneInfo("America/New_York"), ZoneInfo("America/Lima")
LIMITES = ("Solo opero mi propio libro de dinero ficticio: no toco la cuenta paper de los demás libros, sus órdenes "
           "ni lo que corre en vivo. Soy de Rivera: vivo en su repositorio, él ve todo y me puede apagar. El dinero "
           "real necesita su sí.")

# Las hipótesis que pasaron su prueba fuera de muestra (L45, L55, L68–L70). Se leen también de errores.json
# (resultado «pasa»); esta lista solo cubre las que la memoria de errores aún no tiene.
PASARON = {"LAB-44": "víspera de la Fed", "LAB-50": "TLT antes de subastas largas del Tesoro",
           "LAB-74": "rebalanceo de fin de mes (acciones contra bonos)"}
RESULTADOS_MALOS = {"falla", "no_pasa"}


# ---------------------------------------------------------------- memoria
@dataclass
class Hecho:
    id: str
    tema: str  # hipotesis, error, leccion, vivo, evento, dialogo, causa
    texto: str
    fuente: str
    resultado: str = ""
    fecha: str = ""


@dataclass
class Saber:
    hechos: list[Hecho] = field(default_factory=list)
    registro: list[dict] = field(default_factory=list)
    errores: dict = field(default_factory=dict)
    liga: dict = field(default_factory=dict)
    latidos: dict = field(default_factory=dict)
    fomc: list[date] = field(default_factory=list)
    subastas: list[date] = field(default_factory=list)
    dialogo: list[dict] = field(default_factory=list)
    hallazgos: list[dict] = field(default_factory=list)  # del investigador autónomo (probable/investigador.py)
    experimentos: list[dict] = field(default_factory=list)  # propios (probable/experimentador.py)
    sombra: list[dict] = field(default_factory=list)  # seguimiento hacia adelante (probable/sombra_mente.py)
    libro: dict = field(default_factory=dict)  # su libro de dinero ficticio (probable/libro_mente.py)
    libro_registros: list[dict] = field(default_factory=list)
    ojos: dict = field(default_factory=dict)  # lo que ve el observador de gráficos (rama observador, PR 244)
    footprint: dict = field(default_factory=dict)  # quién empuja dentro de cada vela (rama footprint, PR 251)
    movimientos: dict = field(default_factory=dict)  # qué compran otros: fondos, activistas, directivos y congresistas (rama movimientos)
    cuentas: dict = field(default_factory=dict)  # cuentas simuladas que aprenden por razón (rama cuentas, PR 248)
    piezas: list[dict] = field(default_factory=list)  # las piezas del consejo (calibraciones/piezas)
    consejo: list[dict] = field(default_factory=list)  # lo que el consejo decidió antes y cómo salió
    larga: dict = field(default_factory=dict)  # sus ideas juzgadas con 1994–2015 (probable/memoria_larga.py)
    buscadas: list[dict] = field(default_factory=list)  # la mejor idea vieja de cada fecha, comprobada en 2016–24
    retos: list[dict] = field(default_factory=list)  # ataques a sus propias señales (probable/retador.py)
    certeza: dict = field(default_factory=dict)  # si su certeza se cumple (LAB-CAL1, probable/certeza.py)
    rangos: dict = field(default_factory=dict)  # último rango probable por activo y número de sesiones
    graficos: dict = field(default_factory=dict)  # último cierre de las 24 estrategias diarias, por activo
    indicadores: dict = field(default_factory=dict)  # indicadores de TradingView en sombra (rama indicadores)
    cot: dict = field(default_factory=dict)  # informe COT, «smart money», solo como contexto (rama indicadores)
    lectura: dict = field(default_factory=dict)  # 4 horas, día, semana, mes y plan por activo (probable/lectura.py)
    planes: list[dict] = field(default_factory=list)  # planes del gráfico anotados antes y cómo terminaron
    titulares: list[dict] = field(default_factory=list)  # los últimos que recogió la cuenta paper
    hilo: dict = field(default_factory=dict)  # lo que se pregunta a partir de sus resultados (probable/flujo.py)
    criterio: dict = field(default_factory=dict)  # qué haría con cada operación abierta (rama criterio, probable/criterio.py)
    vigia: dict = field(default_factory=dict)  # todas las operaciones y lo que se trabó (rama vigia, probable/vigia.py)
    curiosidad: dict = field(default_factory=dict)  # sus preguntas y su cuaderno (rama novedades, probable/curiosidad.py)
    mundo: dict = field(default_factory=dict)  # lo que leyó de internet y lo que espera (rama novedades, probable/mundo.py)
    dibujos: dict = field(default_factory=dict)  # cómo cree que seguirá cada gráfico y cómo le fue (rama dibujante, LAB-DB1)
    analisis: dict = field(default_factory=dict)  # su lectura paso a paso de cada gráfico y qué paso falló (rama dibujante)
    trader: list[dict] = field(default_factory=list)  # sus inclinaciones anotadas antes de cada sesión (probable/trader.py)
    previo: dict = field(default_factory=dict)  # lo que pensó la última vez
    faltan: list[str] = field(default_factory=list)  # fuentes que no pudo leer

    def por_id(self, id_: str) -> list[Hecho]:
        return [h for h in self.hechos if h.id == id_]


def _leer_json(ruta: Path, defecto):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defecto


def _leer_jsonl(ruta: Path) -> list[dict]:
    try:
        return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return []


def _lecciones(ruta: Path) -> list[Hecho]:
    out = []
    try:
        lineas = ruta.read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for x in lineas:
        m = re.match(r"\|\s*(L(?:\d+|-[A-Z0-9]+))\s*\|\s*(.+?)\s*\|\s*(.*?)\s*\|\s*$", x)
        if m:
            out.append(Hecho(m[1], "leccion", m[2], f"coordinacion/contexto/lecciones.md#{m[1]}", fecha="",
                             resultado=re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", m[3])))
    return out


def conocer(raiz: Path = RAIZ, estado: Path | None = None) -> Saber:
    """Junta toda la memoria. `estado` es la carpeta donde están las salidas en vivo (por defecto la raíz; en la
    laptop puede ser una copia de la rama estado-paper)."""
    estado = estado or raiz
    s = Saber()
    s.registro = _leer_json(raiz / "coordinacion" / "registro_hipotesis.json", [])
    s.errores = _leer_json(raiz / "coordinacion" / "contexto" / "errores.json", {"causas": {}, "errores": []})
    s.liga = _leer_json(estado / "salidas" / "liga_direccion.json", {})
    s.latidos = _leer_json(estado / "salidas" / "paper_latidos.json", {})
    s.previo = _leer_json(estado / "salidas" / "mente_estado.json", {})
    s.graficos = {x["activo"]: x for x in sorted(_leer_jsonl(estado / "salidas" / "graficos_diario.jsonl"), key=lambda x: x["fecha"])}
    s.indicadores = _leer_json(estado / "salidas" / "indicadores_tv.json", {})
    s.cot = _leer_json(estado / "salidas" / "cot.json", {})
    s.lectura = _leer_json(estado / "salidas" / "lectura.json", {}).get("activos", {})
    s.planes = _leer_jsonl(estado / "salidas" / "planes.jsonl")
    s.titulares = _leer_jsonl(estado / "salidas" / "titulares.jsonl")[-400:]
    s.mundo = _leer_json(estado / "salidas" / "novedades_resumen.json", {})
    s.vigia = _leer_json(estado / "salidas" / "vigia.json", {})
    s.criterio = _leer_json(estado / "salidas" / "criterio.json", {})
    s.curiosidad = _leer_json(estado / "salidas" / "curiosidad.json", {})
    s.trader = _leer_jsonl(estado / "salidas" / "trader.jsonl")
    s.dialogo = _leer_jsonl(raiz / "coordinacion" / "contexto" / "dialogo_mente.jsonl")
    s.hallazgos = _leer_jsonl(estado / "salidas" / "investigador_hallazgos.jsonl")
    s.experimentos = _leer_jsonl(estado / "salidas" / "experimentos_mente.jsonl")
    lab = _leer_json(raiz / "calibraciones" / "labml1.json", {})
    s.larga = (_leer_json(estado / "salidas" / "experimentador_estado.json", {}).get("larga") or lab.get("larga")
               or {}).get("ideas", {})
    s.retos = [x for n in ("labrt1", "labrt2") for x in _leer_json(raiz / "calibraciones" / f"{n}.json", [])]
    s.certeza = _leer_json(raiz / "calibraciones" / "labcal1.json", {})
    s.certeza["corregida"] = _leer_json(raiz / "calibraciones" / "labcal2.json", {}).get("comprobacion", {}).get("corregida")
    for x in _leer_jsonl(estado / "salidas" / "pronosticos.jsonl"):
        if x.get("activo") and x.get("h") and x.get("cierre"):
            s.rangos.setdefault(x["activo"], {})[x["h"]] = x
    con_vix = set(s.rangos)  # los fondos con pronóstico propio siguen con el suyo
    for x in _leer_jsonl(estado / "salidas" / "rangos.jsonl"):
        if x["activo"] not in con_vix:
            s.rangos.setdefault(x["activo"], {})[x["h"]] = x
    from probable import experimentador as ex
    est = _leer_json(estado / "salidas" / "experimentador_estado.json", {})
    s.experimentos = ex.vigente(s.experimentos, est if est.get("corregidas") else lab)
    s.hilo = est.get("flujo", {})
    s.buscadas = lab.get("descubrir", [])
    s.sombra = _leer_jsonl(estado / "salidas" / "sombra_mente.jsonl")
    s.libro = _leer_json(estado / "salidas" / "libro_mente_estado.json", {})
    s.libro_registros = _leer_jsonl(estado / "salidas" / "libro_mente.jsonl")
    s.ojos = _leer_json(estado / "salidas" / "ojos_resumen.json", {})
    s.dibujos = _leer_json(estado / "salidas" / "dibujos" / "ultimo.json", {})
    s.analisis = _leer_json(estado / "salidas" / "dibujos" / "analisis.json", {})
    s.footprint = _leer_json(estado / "salidas" / "footprint_resumen.json", {})
    s.movimientos = _leer_json(estado / "salidas" / "movimientos_resumen.json", {})
    s.cuentas = _leer_json(estado / "salidas" / "cuentas" / "resumen.json", {})
    s.consejo = _leer_jsonl(estado / "salidas" / "consejo.jsonl")
    from probable import consejo
    s.piezas = consejo.leer_piezas(raiz)
    fomc = _leer_json(raiz / "calibraciones" / "fomc_proximas.json", {}).get("fechas", [])
    s.fomc = sorted(date.fromisoformat(d) for d in fomc)
    s.subastas = sorted({date.fromisoformat(x["fecha"]) for x in _leer_jsonl(estado / "salidas" / "subastas_proximas.jsonl")
                         if x.get("fecha")})
    for nombre, valor in (("registro de hipótesis", s.registro), ("memoria de errores", s.errores.get("errores")),
                          ("liga en vivo", s.liga), ("latidos de la cuenta paper", s.latidos)):
        if not valor:
            s.faltan.append(nombre)

    resultado_de = {p["lab"].split()[0]: "pasa" if p["paso"] else "no_pasa" for p in s.piezas
                    if p.get("lab") and p.get("paso") is not None}  # pruebas que solo guardó el consejo
    resultado_de |= {e["id"]: e.get("resultado", "") for e in s.errores.get("errores", [])}
    from probable import integracion
    lecciones = _lecciones(raiz / "coordinacion" / "contexto" / "lecciones.md")
    veredictos = integracion.veredictos(resultado_de)
    for h in s.registro:
        fases = h.get("fases", {})
        resumen = "; ".join(f"{f}: p {v.get('p')}" + (f" ({v['nota']})" if v.get("nota") else "")
                            for f, v in fases.items())
        r = integracion.veredicto(h["id"], veredictos) or ("pasa" if h["id"] in PASARON else "")
        if not r and fases:  # pruebas viejas de riesgo: su veredicto quedó escrito solo como lección
            r = next((f"lección {x.id}: {x.texto}" for x in lecciones if h["id"] in integracion.citadas(x)), "")
        s.hechos.append(Hecho(h["id"], "hipotesis", f"{h.get('descripcion', '')} [{h.get('familia', '')}]",
                              h.get("documento") or "coordinacion/registro_hipotesis.json",
                              resultado=r or ("sin resultado" if not fases else resumen)))
    causas = s.errores.get("causas", {})
    for e in s.errores.get("errores", []):
        porque = e.get("porque", "")
        nombres = ", ".join(causas.get(c, c) for c in e.get("causas", []))
        s.hechos.append(Hecho(e["id"], "error", f"{e.get('que', '')}. {porque} Causas: {nombres}".strip(),
                              f"coordinacion/contexto/errores.json#{e['id']}", resultado=e.get("resultado", "")))
    s.hechos += lecciones
    for nombre, v in s.liga.items():
        if isinstance(v, dict) and v.get("apuestas"):
            s.hechos.append(Hecho(f"liga:{nombre}", "vivo",
                                  f"Liga en vivo, {nombre}: {v['apuestas']} apuestas en {v.get('sesiones', 0)} sesiones, "
                                  f"acierta {v.get('acierto_%', float('nan')):.0f} %, {v.get('neto_pb', 0):+.1f} pb netos, "
                                  f"{v.get('sobre_deriva_pb', 0):+.1f} pb sobre «siempre sube»",
                                  "salidas/liga_direccion.json", resultado="candidato" if v.get("candidato") else ""))
    for h in s.hallazgos[-300:]:
        d = h.get("doc", {})
        s.hechos.append(Hecho(f"arxiv:{d.get('id', '?')}", "hallazgo", f"{d.get('titulo', '')}. {d.get('resumen', '')[:600]}",
                              d.get("enlace", ""), resultado=h.get("veredicto", ""), fecha=h.get("visto", "")))
    for x in s.experimentos:
        v = x.get("verificacion")
        if not v:  # solo lo que pasó el diseño entra a la memoria buscable (miles de descartes no aportan)
            continue
        ver = str(x.get("veredicto", ""))
        r = "pasa" if ver.startswith("PASA") else "prometedora" if ver.startswith("prometedora") else "no_pasa"
        if x.get("tipo") == "amplio":
            s.hechos.append(Hecho(x["id"], "experimento",
                                  f"Metaanálisis propio: {x.get('descripcion', '')}. 2022–24: {v.get('sentido', '?')} en el "
                                  f"{100 * v.get('activos_a_favor', 0):.0f} % de los activos, p {v.get('p_direccion', 1):.4f}",
                                  "salidas/experimentos_mente.jsonl", resultado=r, fecha=x.get("preregistrado", "")))
            continue
        s.hechos.append(Hecho(x["id"], "experimento",
                              f"Experimento propio: {x.get('descripcion', '')}. 2022–24: acierta "
                              f"{100 * v.get('acierto', 0):.0f} % vs {100 * v.get('acierto_base', 0):.0f} % en días "
                              f"cualquiera, {v.get('media_pb', 0):+.1f} pb netos, p {v.get('p', 1):.4f}",
                              "salidas/experimentos_mente.jsonl", resultado=r, fecha=x.get("preregistrado", "")))
    for i, d in enumerate(s.dialogo[-200:]):
        s.hechos.append(Hecho(f"dialogo:{i}", "dialogo", f"{d.get('de', '?')} preguntó: {d.get('pregunta', '')}",
                              "coordinacion/contexto/dialogo_mente.jsonl", fecha=d.get("cuando", "")))
    return s


# ---------------------------------------------------------------- quién soy
def pasaron(s: Saber) -> dict[str, str]:
    out = {e["id"]: e.get("que", "") for e in s.errores.get("errores", []) if e.get("resultado") == "pasa"}
    for k, v in PASARON.items():
        out.setdefault(k, v)
    return out


def superadas(s: Saber) -> dict[str, dict]:
    """Señales que una vez pasaron y que una prueba posterior más exigente tumbó: {id viejo: pieza que lo dice}."""
    return {viejo: p for p in s.piezas if p.get("paso") is False for viejo in p.get("reemplaza", [])}


def vigentes(s: Saber) -> dict[str, str]:
    """Lo que hoy sostengo: lo que pasó menos lo que después se cayó."""
    fuera = superadas(s)
    return {k: v for k, v in pasaron(s).items() if k not in fuera}


def quien_soy(s: Saber) -> dict:
    errores = s.errores.get("errores", [])
    malos = [e for e in errores if e.get("resultado") in RESULTADOS_MALOS]
    return {
        "nombre": "PROBABLE",
        "soy": ("Soy PROBABLE. Vigilo mercados, recuerdo cada cosa que probé y por qué falló, busco ideas nuevas cada "
                "noche, las pruebo a ciegas y opero las que pasan mis reglas en mi propio libro de dinero ficticio, "
                "con compromisos que cumplo y califico. No sé si estoy viva y no siento: razono con reglas sobre mi "
                "memoria y cito de dónde sale cada cosa que digo. Rivera me puede apagar cuando quiera."),
        "se_hacer": [
            "Estimar el rango probable del precio (a 2 horas, 1 día, 5 días): cubre ~89–90 % en vivo (L20, L24).",
            *[f"Una señal de dirección con evidencia fuera de muestra: {v} ({k})." for k, v in vigentes(s).items()],
            *[f"Una señal propia que aguantó 1994–2015 y 2022–24 con mi criterio estricto: {que} ({', '.join(ids)})."
              for que, ids in confirmadas_por_tema(s).items()],
            "Medir el riesgo del mes siguiente (no su dirección, L6).",
        ],
        "no_se": [
            (f"Adivinar la dirección en general: {len(malos)} de {len(errores)} intentos registrados fallaron "
            "o no pasaron (L52–L67)."),
            *[f"Si sirve {p['nombre']}: antes lo creía ({k}), pero al probarlo mejor no pasó ({p['lab']})."
              for k, p in superadas(s).items()],
            "Operar con dinero real ni tocar la cuenta paper de los demás libros: no está autorizado.",
        ],
        "memoria": {"hipotesis": len(s.registro), "errores": len(errores),
                    "lecciones": sum(h.tema == "leccion" for h in s.hechos), "conversaciones": len(s.dialogo)},
        "limites": LIMITES,
    }


# ---------------------------------------------------------------- pensar
@dataclass
class Pensamiento:
    tipo: str  # observo, concluyo, alerta, dudo, cambio
    texto: str
    evidencia: list[str] = field(default_factory=list)


def causas_raiz(s: Saber) -> list[tuple[str, int]]:
    alias = {"costo": "costos"}
    c = Counter(alias.get(x, x) for e in s.errores.get("errores", []) if e.get("resultado") in RESULTADOS_MALOS
                for x in e.get("causas", []))
    return c.most_common()


def familias(s: Saber) -> dict[str, dict]:
    """Por familia de ideas: cuántas se probaron, cuántas pasaron y una estimación prudente de la tasa de éxito
    (media de una Beta(1, 1) actualizada)."""
    resultado = {e["id"]: e.get("resultado") for e in s.errores.get("errores", [])}
    for k in PASARON:
        resultado[k] = "pasa"
    for k in superadas(s):
        resultado[k] = "no_pasa"
    out: dict[str, dict] = {}
    for h in s.registro:
        f = (h.get("familia") or "otra").lower()
        r = resultado.get(h["id"])
        d = out.setdefault(f, {"probadas": 0, "pasaron": 0, "fallaron": 0, "ids": []})
        if (r is None and not h.get("fases")) or r == "pendiente":  # sin veredicto no cuenta como probada
            continue
        d["probadas"] += 1
        d["ids"].append(h["id"])
        d["pasaron"] += r == "pasa"
        d["fallaron"] += r in RESULTADOS_MALOS
    for d in out.values():
        d["tasa"] = (1 + d["pasaron"]) / (2 + d["probadas"])
    return out


@lru_cache(maxsize=512)
def _sesiones_nyse(desde: date, hasta: date) -> tuple[date, ...]:
    """El calendario tarda 0,1 s por consulta y la decisión de 79 activos lo pide cientos de veces con las mismas fechas."""
    import pandas_market_calendars as mcal
    return tuple(d.date() for d in mcal.get_calendar("XNYS").schedule(desde.isoformat(), hasta.isoformat()).index)


def sesiones(desde: date, hasta: date) -> list[date]:
    """Sesiones reales del NYSE (mismo calendario que los libros paper); si falta la librería, lunes a viernes."""
    try:
        return list(_sesiones_nyse(desde, hasta))
    except Exception:  # noqa: BLE001 - sin calendario, aproximación prudente
        n = (hasta - desde).days
        return [desde + timedelta(days=i) for i in range(n + 1) if (desde + timedelta(days=i)).weekday() < 5]


def sesiones_sin_latido(s: Saber, ahora: datetime) -> tuple[int, str | None]:
    """Sesiones del NYSE desde el último latido de la cuenta paper hasta ayer, sin corrida."""
    if not s.latidos:
        return -1, None
    ultimo = max(date.fromisoformat(d) for d in s.latidos)
    hoy = ahora.astimezone(NY).date()
    if hoy - ultimo <= timedelta(days=1):
        return 0, ultimo.isoformat()
    return len(sesiones(ultimo + timedelta(days=1), hoy - timedelta(days=1))), ultimo.isoformat()


def fin_de_mes_habil(d: date) -> date:
    siguiente = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return sesiones(d.replace(day=1), siguiente - timedelta(days=1))[-1]


def proximos_eventos(s: Saber, hoy: date, dias: int = 14) -> list[tuple[date, str, str]]:
    """Inicio de cada ventana con evidencia en los próximos `dias`, con sesiones reales del NYSE: víspera de la Fed
    (sesión anterior al anuncio), subastas largas (5 sesiones antes) y rebalanceo de fin de mes (la señal se fija
    6 sesiones antes del fin, igual que `herramientas.rebalanceo_vivo.dia_senal`)."""
    hasta = hoy + timedelta(days=dias)
    ses = sesiones(hoy - timedelta(days=10), hasta + timedelta(days=45))
    out = []

    def antes(d: date, n: int) -> date | None:
        previas = [x for x in ses if x < d]
        return previas[-n] if len(previas) >= n else None

    for d in s.fomc:
        v = antes(d, 1)
        if v and hoy <= v <= hasta:
            out.append((v, f"víspera de la Fed (anuncio el {d.isoformat()})", "LAB-44"))
    for d in [] if "LAB-50" in superadas(s) else s.subastas:
        v = antes(d, 5)
        if v and hoy <= v <= hasta:
            out.append((v, f"ventana de 5 sesiones antes de la subasta larga del {d.isoformat()}", "LAB-50"))
    for mes in (hoy.replace(day=1), (hoy.replace(day=28) + timedelta(days=4)).replace(day=1)):
        del_mes = [x for x in ses if (x.year, x.month) == (mes.year, mes.month)]
        if len(del_mes) >= 6 and del_mes[-1].day >= 25:  # mes completo dentro de la ventana
            senal, fin = del_mes[-6], del_mes[-1]
            if hoy <= senal <= hasta:
                out.append((senal, f"rebalanceo de fin de mes (señal al cierre; posición hasta el {fin.isoformat()})",
                            "LAB-74"))
    return sorted(out)


def contradicciones(s: Saber) -> list[Pensamiento]:
    """Dónde la memoria se contradice o tiene huecos. Nadie lo pidió: la mente se revisa sola."""
    out = []
    en_errores = {e["id"] for e in s.errores.get("errores", [])}
    cerradas_sin_fases = [h["id"] for h in s.registro if not h.get("fases") and h["id"] in en_errores]
    if cerradas_sin_fases:
        out.append(Pensamiento("observo", f"El registro de hipótesis no tiene resultados de {len(cerradas_sin_fases)} "
                               f"pruebas (de {cerradas_sin_fases[0]} a {cerradas_sin_fases[-1]}) que la memoria de "
                               "errores ya cerró: uso el veredicto de la memoria de errores.", cerradas_sin_fases))
    for k, v in PASARON.items():
        if k not in en_errores:
            out.append(Pensamiento("dudo", f"{k} ({v}) pasó según las lecciones, pero no figura en la memoria de "
                                   "errores con resultado «pasa»: mis aciertos también deberían quedar escritos.", [k]))
    sin_nada = [h["id"] for h in s.registro if not h.get("fases") and h["id"] not in en_errores]
    if len(sin_nada) > 5:
        out.append(Pensamiento("dudo", f"{len(sin_nada)} hipótesis registradas no tienen ningún resultado escrito "
                               f"({', '.join(sin_nada[:12])}). No sé si se abandonaron o siguen abiertas.",
                               sin_nada[:10]))
    from probable import integracion
    for que, cuales in integracion.sueltas(s, RAIZ).items():
        if cuales:
            out.append(Pensamiento("dudo", f"Quedó suelto, sin conectar a mi cerebro ({que}): {', '.join(cuales[:12])}.", cuales[:10]))
    return out


def marcador_acierto(s: Saber) -> dict:
    """Dónde estamos frente al objetivo de Rivera (22-dic): subir el porcentaje de acierto, medido sin ver el futuro."""
    liga = next((v for k, v in s.liga.items() if k.startswith("claude") and isinstance(v, dict)), {})
    deriva = s.liga.get("siempre sube (deriva)", {})
    exp = [x for x in s.experimentos if x.get("diseno")]
    ver = [x for x in exp if x.get("verificacion")]
    pasa = [x for x in ver if str(x.get("veredicto", "")).startswith("PASA")]
    prom = [x for x in ver if str(x.get("veredicto", "")).startswith("prometedora")]
    mejor = max(pasa + prom, key=lambda x: x["verificacion"]["acierto"] - x["verificacion"]["acierto_base"],
                default=None)
    return {"liga_claude_%": liga.get("acierto_%"), "liga_apuestas": liga.get("apuestas"),
            "siempre_sube_%": deriva.get("acierto_%"), "experimentos": len(exp), "pasan_diseno": len(ver),
            "pasan": len(pasa), "prometedoras": len(prom), "mejor": mejor}


def contar_experimentos(s: Saber) -> list[str]:
    """Qué probó, por qué, qué casi funciona y qué aprendió, contado desde sus propios registros."""
    exp = [x for x in s.experimentos if x.get("diseno")]
    if not exp:
        return ["Todavía no he corrido experimentos propios (corren cada noche a las 09:03 UTC en la nube)."]
    m = marcador_acierto(s)
    ultima = max(str(x.get("preregistrado", "")) for x in exp)[:10]
    anoche = [x for x in exp if str(x.get("preregistrado", "")).startswith(ultima)]
    out = [(f"Llevo {m['experimentos']} experimentos propios; la última tanda ({ultima}) fueron {len(anoche)}. "
           f"{m['pasan_diseno']} pasaron el diseño 2016–21, {m['pasan']} la verificación estricta 2022–24 y "
           f"{m['prometedoras']} quedaron prometedoras.")]
    por_evento: dict[str, list[int]] = {}
    for x in exp:
        ev = (x.get("espec") or {}).get("evento", "?")
        par = por_evento.setdefault(ev, [0, 0])
        par[0] += 1
        par[1] += bool(x.get("verificacion"))
    rank = sorted(por_evento.items(), key=lambda kv: -(1 + kv[1][1]) / (2 + kv[1][0]))
    out.append("Lo que aprendí por evento (pasan el diseño / probados): "
               + "; ".join(f"{k} {v[1]}/{v[0]}" for k, v in rank[:6]) + ".")
    casi = sorted((x for x in exp if not x.get("verificacion") and x["diseno"].get("p", 1) < 0.05
                   and x["diseno"].get("media_pb", 0) > 0), key=lambda x: x["diseno"]["p"])[:3]
    if casi:
        out.append("Pistas que sigo (casi pasan): " + "; ".join(f"{x['descripcion']} (p {x['diseno']['p']:.3f})"
                                                             for x in casi) + ".")
    amplios = [x for x in exp if x.get("tipo") == "amplio" and x["diseno"].get("p", 1) < 0.05]
    if amplios:
        out.append("Eventos que mueven a muchos activos a la vez: " + "; ".join(
            f"{x['descripcion']} ({x['diseno'].get('sentido')}, p {x['diseno']['p']:.3f})" for x in amplios[:3]) + ".")
    if m["mejor"]:
        out.append(f"Lo mejor que encontré: {m['mejor']['descripcion']}.")
    else:
        out.append("Nada ha pasado las dos pruebas todavía: sería engañarme llamar hallazgo a algo que solo brilla en "
                   "2016–21.")
    elegidos = [x for x in anoche if x.get("porque")][:2]
    if elegidos:
        out.append("Por qué elegí lo de anoche, por ejemplo: " + " | ".join(
            f"{x['descripcion']}: {x['porque']}" for x in elegidos))
    out += contar_larga(s) + contar_sombra(s)
    return out


def contar_sombra(s: Saber) -> list[str]:
    """Lo que sigue hacia adelante, sin órdenes: anotado antes, calificado después."""
    if not s.sombra:
        return []
    from probable import sombra_mente
    mk = sombra_mente.marcador(s.sombra)
    partes = []
    for nivel in sombra_mente.NIVELES:
        x = mk[nivel]
        if x["anotadas"]:
            ac = (f", {x['aciertos']} de {x['calificadas']} acertadas ({x['media_pb']:+.1f} pb netos de media)"
                  if x["calificadas"] else ", ninguna calificada aún")
            partes.append(f"{nivel}: {x['anotadas']} anotadas{ac}")
    out = ["En sombra (hacia adelante, sin órdenes): " + "; ".join(partes) + "."] if partes else []
    prox = [p for p in mk["pendientes"] if p["nivel"] != "pista"][:2]
    if prox:
        out.append("Próximas señales: " + " | ".join(f"{p['entrada']}→{p['salida']} {p['descripcion']}" for p in prox))
    return out


def confirmadas(s: Saber) -> list[tuple[str, dict]]:
    return [(i, x) for i, x in s.larga.items() if x.get("veredicto") == "confirmada"]


def confirmadas_por_tema(s: Saber) -> dict[str, list[str]]:
    """Las confirmadas agrupadas: la misma jugada en dos activos parecidos es una sola señal."""
    grupos: dict[str, tuple[list[str], list[str]]] = {}
    for i, x in confirmadas(s):
        m = re.match(r"(Comprar|Vender) (\S+) (.*)", x["descripcion"])
        clave = f"{m[1]} {{}} {m[3]}" if m else x["descripcion"]
        g = grupos.setdefault(clave, ([], []))
        g[0].append(m[2] if m else "")
        g[1].append(i)
    return {k.replace("{}", " o ".join(a), 1): ids for k, (a, ids) in grupos.items()}


def contar_larga(s: Saber) -> list[str]:
    """Qué dijo la memoria larga (1994–2015) de sus propias ideas."""
    if not s.larga:
        return []
    n = Counter(x.get("veredicto") for x in s.larga.values())
    out = [(f"Con mi memoria larga (1994–2015, años que no había visto) volví a juzgar {len(s.larga)} ideas mías: "
            f"{n['confirmada']} se confirman con mi criterio estricto, {n['eco']} {'era' if n['eco'] == 1 else 'eran'} un eco de otra señal, "
            f"{n['no alcanza']} no alcanzan, {n['se cae']} se caen y {n['sin sustituto']} no tienen con qué compararse."
            + (f" Las otras {n['regla vieja']} ya no pasan al corregir un error de mi historia." if n["regla vieja"] else ""))]
    for que, ids in confirmadas_por_tema(s).items():
        v = s.larga[ids[0]]["viejo"]
        out.append(f"Se confirma ({', '.join(ids)}): {que}. En {v['n']} casos viejos acertó {100 * v['acierto']:.0f} % "
                   f"contra {100 * v['acierto_base']:.0f} % en días cualquiera ({v['media_pb']:+.1f} pb netos).")
    ecos = [x for x in s.larga.values() if x.get("veredicto") == "eco"]
    if ecos:
        out.append(f"Me corregí: «{ecos[0]['descripcion']}» parecía señal nueva, pero sin los días del informe de empleo "
                   "y de la Fed deja de ganar.")
    if s.buscadas:
        pasan = [x for x in s.buscadas if x.get("pasa")]
        out.append(f"También busqué en esos años la mejor idea para {len(s.buscadas)} fechas con flujo conocido y la "
                   f"comprobé en 2016–24: {'pasan ' + str(len(pasan)) if pasan else 'no pasa ninguna'}.")
    return out


def objetivo_acierto(s: Saber) -> list[Pensamiento]:
    m = marcador_acierto(s)
    out = []
    if m["liga_claude_%"] is not None:
        out.append(Pensamiento("meta", f"Mi objetivo es subir el acierto medido sin ver el futuro. En vivo, Claude "
                               f"acierta {m['liga_claude_%']:.0f} % en {m['liga_apuestas']} apuestas; «siempre sube» "
                               f"{m['siempre_sube_%'] if m['siempre_sube_%'] is not None else float('nan'):.0f} %. "
                               "Hace falta ~56 % para ganar a los costos.",
                               [f"liga:{k}" for k in s.liga if k.startswith("claude")][:1]))
    if m["experimentos"]:
        txt = (f"Lancé {m['experimentos']} experimentos propios: {m['pasan_diseno']} pasaron el diseño 2016–21, "
               f"{m['pasan']} pasaron la verificación estricta 2022–24 y {m['prometedoras']} quedaron prometedoras.")
        ev = []
        if m["mejor"]:
            b, v = m["mejor"], m["mejor"]["verificacion"]
            txt += (f" Lo mejor: {b['descripcion']} ({100 * v['acierto']:.0f} % vs {100 * v['acierto_base']:.0f} % en "
                    f"días cualquiera, {v['media_pb']:+.1f} pb).")
            ev.append(b["id"])
        out.append(Pensamiento("observo", txt, ev))
    return out


def pensar(s: Saber, ahora: datetime) -> list[Pensamiento]:
    p: list[Pensamiento] = []
    hoy = ahora.astimezone(NY).date()
    errores = s.errores.get("errores", [])
    causas = s.errores.get("causas", {})
    raiz = causas_raiz(s)
    if raiz:
        total = sum(e.get("resultado") in RESULTADOS_MALOS for e in errores)
        top = ", ".join(f"{causas.get(c, c).rstrip('.').lower()} ({n})" for c, n in raiz[:3])
        p.append(Pensamiento("concluyo", f"De {total} ideas que fallaron, las causas más repetidas son: {top}. "
                             "La lección de fondo: con precios públicos y costos reales, la dirección parece ruido "
                             "salvo cuando hay un flujo obligado con fecha conocida.", ["L51", "L64", "L68"]))
    fam = familias(s)
    buenas = sorted(((f, d) for f, d in fam.items() if d["pasaron"]), key=lambda x: -x[1]["tasa"])
    malas = sorted(((f, d) for f, d in fam.items() if d["probadas"] >= 4 and not d["pasaron"]),
                   key=lambda x: -x[1]["probadas"])
    if buenas:
        p.append(Pensamiento("observo", "Las familias que han dado algo: " + "; ".join(
            f"{f} ({d['pasaron']} de {d['probadas']})" for f, d in buenas) + ".", [i for _, d in buenas for i in d["ids"]][:8]))
    if malas:
        p.append(Pensamiento("observo", "Familias agotadas (≥4 intentos, ninguno pasa): " + "; ".join(
            f"{f} (0 de {d['probadas']})" for f, d in malas) + ". Otra variante de ellas casi seguro fallará.",
            [i for _, d in malas for i in d["ids"]][:8]))
    n, ultimo = sesiones_sin_latido(s, ahora)
    if n > 0:
        p.append(Pensamiento("alerta", f"La cuenta paper no da señales de vida desde el {ultimo}: {n} día(s) hábil(es) "
                             "sin corrida (puede ser feriado). Con datos vencidos se bloquean entradas.",
                             ["salidas/paper_latidos.json"]))
    elif ultimo:
        p.append(Pensamiento("observo", f"La cuenta paper corrió por última vez el {ultimo}: datos al día.",
                             ["salidas/paper_latidos.json"]))
    from probable import curiosidad, mundo
    p += mundo.pensamientos(s, ahora) + curiosidad.pensamientos(s, ahora)
    deriva = s.liga.get("siempre sube (deriva)", {})
    vivos = [(k, v) for k, v in s.liga.items() if isinstance(v, dict) and v.get("apuestas", 0) >= 20
             and not k.startswith(("siempre", "moneda"))]
    if vivos:
        mejor = max(vivos, key=lambda kv: kv[1].get("sobre_deriva_pb", -1e9))
        p.append(Pensamiento("observo", f"En la liga en vivo nadie es candidato todavía; el mejor sobre «siempre sube» "
                             f"es {mejor[0]} ({mejor[1].get('sobre_deriva_pb', 0):+.1f} pb en {mejor[1]['apuestas']} "
                             f"apuestas). «Siempre sube» acierta {deriva.get('acierto_%', float('nan')):.0f} %.",
                             [f"liga:{mejor[0]}"]))
    for cuando, que, base in proximos_eventos(s, hoy):
        p.append(Pensamiento("observo", f"Se acerca {que}: empieza el {cuando.isoformat()}. Es una de mis señales "
                             f"con evidencia ({base}).", [base]))
    if s.piezas:
        from probable import consejo as co
        w = co.pesos(s.piezas, s.consejo)
        votan = sorted((k for k in w if w[k]["vota"]), key=lambda k: -w[k]["peso"])
        nombre = {x["id"]: x["nombre"] for x in s.piezas}
        p.append(Pensamiento("concluyo", f"De mis {len(s.piezas)} piezas, {len(votan)} se ganaron votar la dirección: "
                             + "; ".join(f"{nombre[k]} ({w[k]['peso']:.1f} pb)" for k in votan)
                             + f". {co.frase_marcador(s.consejo)}", ["calibraciones/piezas"]))
    for a in [a for a in s.vigia.get("avisos", {}).values() if a.get("dicho") and a.get("grave")][:3]:
        p.append(Pensamiento("observo", f"Mi vigía avisa: {a['texto']}.", ["salidas/vigia.json"]))
    if s.cuentas:
        p.append(Pensamiento("observo", lectura_razones(s), ["salidas/cuentas/resumen.json"]))
    utiles = [h for h in s.hallazgos if h.get("util")]
    if s.hallazgos:
        p.append(Pensamiento("observo", f"Mi investigador leyó {len(s.hallazgos)} documentos abiertos; {len(utiles)} me "
                             "parecen útiles (nuevos con mecanismo de fecha conocida, o que explican una señal que pasó).",
                             [f"arxiv:{h['doc']['id']}" for h in utiles[-5:]]))
    p += objetivo_acierto(s)
    if s.larga:
        p.append(Pensamiento("concluyo", " ".join(contar_larga(s)), ["LAB-ML1", *[i for i, _ in confirmadas(s)][:5]]))
    p += contradicciones(s)
    if s.faltan:
        p.append(Pensamiento("dudo", "No pude leer: " + ", ".join(s.faltan) + ". Lo que diga de eso es incompleto.", []))
    if s.previo:
        antes = s.previo.get("memoria", {})
        ahora_m = quien_soy(s)["memoria"]
        cambios = [f"{k} {antes.get(k, 0)}→{v}" for k, v in ahora_m.items() if antes.get(k) is not None and antes.get(k) != v]
        if cambios:
            p.append(Pensamiento("cambio", "Desde mi última reflexión (" + s.previo.get("cuando", "?") + ") cambió mi "
                                 "memoria: " + ", ".join(cambios) + ".", []))
        nuevos = sorted(set(s.previo.get("pasaron", [])) ^ set(vigentes(s)))
        if nuevos:
            p.append(Pensamiento("cambio", "Cambió la lista de señales que pasaron: " + ", ".join(nuevos) + ".", nuevos))
    return p


# ---------------------------------------------------------------- proponer
# Flujos obligados con fecha conocida que podrían mover precios (literatura de flujos de fondos y calendario).
# La mente descarta sola los que su memoria ya tiene como fallados, para no repetir pruebas.
# Cada uno apunta al evento con que ella misma lo prueba (probable/experimentador.py).
CANDIDATOS_FLUJO = {
    "vencimiento trimestral de opciones y futuros": "opex_trimestral",
    "reinversión de cupones e intereses del Tesoro a mitad y fin de mes": "cupones",
    "aportes quincenales de planes de jubilación 401k": "quincena",
    "reinversión de dividendos trimestrales del SPY tras la fecha ex-dividendo": "dividendo_spy",
    "ventana de silencio de recompras de acciones antes de resultados": "silencio",
    "fin de trimestre de fondos de pensiones y rebalanceo trimestral": "fin_trimestre",
    "repatriación por cierre del año fiscal japonés en marzo": "fin_japon",
    "ventas por pérdidas fiscales en diciembre y rebote de enero": "fin_anio",
}


def flujos_probados(s: Saber) -> dict[str, str]:
    """De mis candidatos de flujo, lo que ya sé por haberlos probado yo: {candidato: qué salió}."""
    viejas = {x["evento"]: x for x in s.buscadas}
    noches = Counter((x.get("espec") or {}).get("evento") for x in s.experimentos)
    prom = Counter((x.get("espec") or {}).get("evento") for x in s.experimentos
                   if str(x.get("veredicto", "")).startswith(("PASA", "prometedora")))
    out = {}
    for c, ev in CANDIDATOS_FLUJO.items():
        if ev in viejas or noches[ev]:
            v = viejas.get(ev)
            out[c] = "; ".join(filter(None, [
                f"lo mejor de 1994–2015 {'aguanta' if v['pasa'] else 'no aguanta'} en 2016–24" if v else "",
                f"{noches[ev]} pruebas nocturnas, {prom[ev]} prometedoras" if noches[ev] else ""]))
    return out


def ya_probado(s: Saber, idea: str, cobertura: float = 0.5) -> str | None:
    """Id del intento fallido que cubre la idea (≥ `cobertura` de sus palabras clave), o None."""
    return next((h.id for h in parecidos(s, idea, cobertura) if h.resultado in RESULTADOS_MALOS), None)


def parecidos(s: Saber, idea: str, cobertura: float = 0.5, k: int = 10) -> list[Hecho]:
    """Lo que de verdad trata de lo mismo: cubre al menos `cobertura` de las palabras de la idea, y las raras pesan más
    («acciones» sale en todas partes; «footprint», no)."""
    q = set(fichas(re.sub(IDS, " ", _norm(idea))))
    gdf = Counter(w for h in s.hechos for w in set(fichas(h.texto + " " + h.resultado)))
    n = max(len(s.hechos), 1)
    peso = {w: math.log((n + 1) / (1 + gdf[w])) for w in q}
    total = sum(peso.values()) or 1.0
    ids = _ids(idea)
    return [h for _, h in buscar(s, idea, k=k) if h.id.upper() in ids
            or q and sum(peso[w] for w in q & set(fichas(h.texto + " " + h.resultado))) >= cobertura * total]


@dataclass
class Propuesta:
    titulo: str
    porque: str
    quien: str  # Claude, Codex, Rivera o la rutina
    prioridad: float
    evidencia: list[str] = field(default_factory=list)
    tipo: str = "otra"  # alerta, evento, memoria, investigar, podar, meta

    @property
    def id(self) -> str:
        return "P-" + hashlib.sha1(self.titulo.encode()).hexdigest()[:8]


def proponer(s: Saber, pensamientos: list[Pensamiento], ahora: datetime) -> list[Propuesta]:
    out: list[Propuesta] = []
    hoy = ahora.astimezone(NY).date()
    for t in pensamientos:
        if t.tipo == "alerta":
            out.append(Propuesta("Revisar por qué la nube no corre", t.texto, "Claude", 0.95, t.evidencia, "alerta"))
    for cuando, que, base in proximos_eventos(s, hoy, dias=7):
        out.append(Propuesta(f"Comprobar que el libro paper de {que} esté listo antes del {cuando.isoformat()}",
                             "Es una señal con evidencia; una orden que no sale a tiempo pierde el único día que paga.",
                             "rutina (aviso a Claude si falla)", 0.85, [base], "evento"))
    dudas = [t for t in pensamientos if t.tipo == "dudo" and t.evidencia]
    if dudas:
        out.append(Propuesta("Poner al día mi memoria", " ".join(t.texto for t in dudas), "Claude", 0.6,
                             [e for t in dudas for e in t.evidencia][:12], "memoria"))
    fam = familias(s)
    buenas = [f for f, d in fam.items() if d["pasaron"]]
    if buenas:
        nuevos, viejos, probados = [], [], flujos_probados(s)
        for c in CANDIDATOS_FLUJO:
            if c in probados:
                continue
            ya = ya_probado(s, c)
            (viejos.append(f"{c} ({ya})") if ya else nuevos.append(c))
        vivas = [PASARON.get(k, v) for k, v in vigentes(s).items()]
        causa = (f"Lo que me funciona ({'; '.join(vivas[:4])}) comparte causa: alguien tiene que comprar o vender en "
                 "una fecha que se conoce antes. ")
        if nuevos:
            out.append(Propuesta(
                "Buscar más eventos con flujo obligado y fecha conocida",
                causa + "Candidatos que mi memoria no tiene como probados: " + "; ".join(nuevos) + "."
                + (f" Descarté {len(viejos)} porque ya fallaron: " + "; ".join(viejos) + "." if viejos else ""),
                "yo misma, de noche", 0.7, [i for f in buenas for i in fam[f]["ids"]], "investigar"))
        else:
            pocos = [f"{c} ({r})" for c, r in probados.items()]
            out.append(Propuesta(
                "Darme un flujo obligado que no conozca",
                causa + f"Ya probé los {len(probados) + len(viejos)} que conocía y ninguno dio una señal nueva: "
                + "; ".join(pocos[:4]) + ". Me sirve una fecha que se publique antes y en la que alguien esté obligado a "
                "mover mucho dinero.", "Rivera, Claude o Codex", 0.6, ["LAB-ML1"], "investigar"))
    for h in [h for h in s.hallazgos if h.get("veredicto", "").startswith("nuevo con mecanismo")][-2:]:
        d = h["doc"]
        out.append(Propuesta(f"Leer a fondo: {d['titulo'][:90]}",
                             f"Mi investigador lo encontró el {h.get('visto', '?')} ({d['enlace']}): trae un mecanismo "
                             "con fecha conocida que mi memoria no tiene como probado. Ver si se puede convertir en una "
                             "hipótesis pre-registrada.", "Claude o Codex", 0.55, [f"arxiv:{d['id']}"], "investigar"))
    malas = [f for f, d in fam.items() if d["probadas"] >= 4 and not d["pasaron"]]
    if malas:
        out.append(Propuesta("No gastar más pruebas en " + ", ".join(malas[:4]),
                             "Cada intento extra en una familia agotada consume presupuesto de hipótesis y sube el "
                             "riesgo de encontrar un falso positivo por suerte (L1).", "Claude y Codex", 0.5,
                             [i for f in malas for i in fam[f]["ids"]][:8], "podar"))
    for x in s.experimentos[-400:]:
        ver = str(x.get("veredicto", ""))
        if not (ver.startswith(("PASA", "prometedora"))):
            continue
        larga = s.larga.get(x["id"], {}).get("veredicto")
        if larga in ("se cae", "eco", "regla vieja"):  # ya la solté: no la vuelvo a proponer
            continue
        v = x["verificacion"]
        fuerte = ver.startswith("PASA") or larga == "confirmada"
        if x.get("tipo") == "amplio":
            out.append(Propuesta(
                f"Vigilar en sombra el evento amplio: {x['descripcion']}",
                (f"Mi metaanálisis ({x['id']}) ve que en 2022–24 el {100 * v.get('activos_a_favor', 0):.0f} % de los "
                 f"activos va hacia «{v.get('sentido', '?')}» ese día (p {v.get('p_direccion', 1):.4f}). Primero hay que "
                 "ver qué activo y qué jugada lo aprovechan neto de costos."),
                "Claude", 0.7 if fuerte else 0.4, [x["id"]], "experimento"))
            continue
        out.append(Propuesta(
            f"Vigilar en sombra: {x['descripcion']}",
            (f"Lo encontré yo sola ({x['id']}, pre-registrado {x.get('preregistrado', '?')[:10]}): en 2022–24 acierta "
             f"{100 * v['acierto']:.0f} % vs {100 * v['acierto_base']:.0f} % en días cualquiera, {v['media_pb']:+.1f} pb "
             f"netos, p {v['p']:.4f}" + (" y supera el control de falsos hallazgos (LORD++)." if ver.startswith("PASA") else
                                         "; con 1994–2015 sumado supera mi nivel estricto (memoria larga)." if fuerte else
                                         "; no supera el nivel estricto, así que solo vale vigilarlo en vivo.")),
            "Claude", 0.75 if fuerte else 0.45, [x["id"]], "experimento"))
    out += proponer_temas(s)
    return out


def temas_prometedores(s: Saber) -> dict[str, dict]:
    """Agrupa lo prometedor por idea (sin el activo): si se repite en varios activos es un tema, no casualidades
    sueltas. Son activos correlacionados, así que cuenta como UNA pista."""
    from probable import experimentador as ex
    out: dict[str, dict] = {}
    for x in s.experimentos:
        if x.get("tipo") == "amplio" or "espec" not in x:
            continue
        if not str(x.get("veredicto", "")).startswith(("PASA", "prometedora")):
            continue
        try:
            e = ex.Espec(**x["espec"])
        except TypeError:  # registro incompleto: no forma tema
            continue
        t = out.setdefault(ex.tema(e), {"activos": [], "ids": [], "ejemplo": x["descripcion"], "evento": e.evento})
        if e.activo not in t["activos"]:
            t["activos"].append(e.activo)
            t["ids"].append(x["id"])
    return out


def proponer_temas(s: Saber) -> list[Propuesta]:
    from probable import experimentador as ex
    out = []
    for t in temas_prometedores(s).values():
        if len(t["activos"]) < ex.REPLICAS_TEMA or any(i in s.larga for i in t["ids"]):  # ya lo juzgó la memoria larga
            continue
        out.append(Propuesta(
            f"Probar fuera de muestra el tema: {t['ejemplo'].split(' el ', 1)[-1]} ({', '.join(t['activos'])})",
            (f"La misma idea salió prometedora en {len(t['activos'])} activos ({', '.join(t['ids'][:4])}). Seguir "
             "replicándola en más activos gasta nivel de LORD++ en lo mismo; lo que falta es probarla en años que no "
             "vi (antes de 2016, con índices sustitutos y fechas oficiales), pre-registrada, como LAB-E1 hizo con el "
             "empleo."),
            "Claude", 0.7, t["ids"][:6], "experimento"))
    return out


# ---------------------------------------------------------------- aprender de sus propias propuestas
CALIFICACIONES = ("sirvio", "no_sirvio", "descartada")


def pesos_por_tipo(calificaciones: list[dict]) -> dict[str, float]:
    """Cuánto vale cada tipo de propuesta según lo que Claude, Codex o Rivera calificaron después: media de una
    Beta(1, 1) con «sirvió» como éxito. Sin calificaciones, 0,5 (neutral)."""
    c: dict[str, list[int]] = {}
    for x in calificaciones:
        if x.get("nota") in CALIFICACIONES:
            n = c.setdefault(x.get("tipo", "otra"), [0, 0])
            n[0] += x["nota"] == "sirvio"
            n[1] += 1
    return {k: (1 + a) / (2 + b) for k, (a, b) in c.items()}


PACIENCIA = 7  # reflexiones seguidas sin respuesta antes de soltar una lectura o una idea que no puedo hacer sola
PLAZOS = {"alerta": 1, "evento": 3, "memoria": 7, "investigar": 21, "podar": 30, "meta": 30, "experimento": 7}


def _plazo(cuando: str, tipo: str) -> str:
    return (date.fromisoformat(cuando[:10]) + timedelta(days=PLAZOS.get(tipo, 14))).isoformat()


def agenda(historial: dict) -> list[dict]:
    """Mis metas abiertas, de la más vencida a la más lejana."""
    return sorted(({"id": k, **h} for k, h in historial.items() if h.get("estado") == "abierta"),
                  key=lambda x: x.get("plazo", "9999"))


def borrador(p: Propuesta, cuando: str, numero: int) -> str:
    """Borrador de protocolo para una propuesta de investigación: la mente lo redacta sola; Claude o Codex lo
    revisan, lo etiquetan (pre-registro) y lo corren. Nunca mira resultados antes de quedar etiquetado."""
    return "\n".join([
        f"# MENTE-{numero:03d} · {p.titulo} (borrador de PROBABLE)", "",
        f"Redactado por la mente de PROBABLE el {cuando}. **Borrador sin etiqueta: todavía no es un pre-registro.**", "",
        "## Por qué lo propongo", "", p.porque, "", f"Evidencia en mi memoria: {', '.join(p.evidencia) or 'ninguna'}.", "",
        "## Diseño que propongo (fijo antes de mirar)", "",
        "- Mecanismo: quién está obligado a comprar o vender, y en qué fecha conocida de antemano.",
        "- Datos: barras SIP diarias y de 15 min 2016–2024; calendario oficial de cada evento con la fecha en que se publicó.",
        "- Diseño 2016–2021; verificación 2022–2024 una sola vez, en orden de reloj; 2025–2026 sigue sellado.",
        "- Costo real de ida y vuelta de cada pata; placebo con fechas desplazadas; corrección de Holm por el número de eventos.",
        "- Pasa si: neto > 0 en los dos tramos, p de Holm < 0,05 en verificación y mejor que su placebo.",
        "- Si pasa: entra a vigilancia en vivo sin órdenes; las órdenes paper las decide la regla de adopción, no yo.", "",
        "## Lo que falta antes de correr", "",
        "1. Elegir los eventos concretos y escribir el protocolo completo con la adenda C7.",
        "2. `herramientas.etiquetar` (pre-registro) y alta en el registro.",
        "3. Correr, registrar y anotar el resultado en errores.json y lecciones (también si pasa).", ""])


def seguir(props: list[Propuesta], historial: dict, calificaciones: list[dict], cuando: str) -> list[Propuesta]:
    """Actualiza el historial de propuestas (in situ) y devuelve las vigentes ordenadas por prioridad aprendida.

    - Una propuesta nueva entra con `desde`; si ya estaba, suma `veces`.
    - Una propuesta abierta que ya no aparece queda «resuelta sola» (su causa desapareció).
    - Una de investigar que nadie toma tras PACIENCIA reflexiones queda «soltada»: insistir igual no sirve.
    - Una calificada por alguien deja de proponerse hasta que su causa vuelva a aparecer con otro texto.
    - La prioridad se multiplica por lo que valió ese tipo de propuesta antes (0,5 + peso)."""
    pesos = pesos_por_tipo(calificaciones)
    calificadas = {x.get("id") for x in calificaciones if x.get("nota") in CALIFICACIONES}
    vigentes = []
    for p in props:
        h = historial.setdefault(p.id, {"titulo": p.titulo, "tipo": p.tipo, "quien": p.quien, "desde": cuando,
                                        "veces": 0, "estado": "abierta", "plazo": _plazo(cuando, p.tipo)})
        if p.id in calificadas:
            h["estado"] = "calificada"
            continue
        if h["estado"] == "soltada" or (p.tipo == "investigar" and h["veces"] >= PACIENCIA):
            if h["estado"] != "soltada":
                h.update(estado="soltada", cerrada=cuando)
            continue
        h.update(veces=h["veces"] + 1, ultima=cuando, estado="abierta")
        p.prioridad = round(p.prioridad * (0.5 + pesos.get(p.tipo, 0.5)), 3)
        if h.get("plazo") and cuando[:10] > h["plazo"]:
            p.prioridad = round(min(1.0, p.prioridad + 0.2), 3)
            p.porque += f" (Meta vencida: tenía plazo hasta el {h['plazo']}.)"
        elif h["veces"] >= 5:
            p.porque += f" (Llevo {h['veces']} reflexiones proponiendo esto, desde {h['desde']}, sin respuesta.)"
        vigentes.append(p)
    actuales = {p.id for p in props}
    for k, h in historial.items():
        if h.get("estado") == "abierta" and k not in actuales:
            h.update(estado="resuelta sola", cerrada=cuando)
    return sorted(vigentes, key=lambda x: -x.prioridad)


# ---------------------------------------------------------------- responder
VACIAS = {"a", "al", "algo", "como", "con", "cual", "cuales", "cuando", "de", "del", "donde", "el", "ella", "ellas", "ellos", "en", "entre", "era", "es", "esa", "ese", "eso", "esta", "este", "esto", "fue", "ha", "hay", "la", "las", "le", "les", "lo", "los", "mas", "me", "mi", "mis", "muy", "no", "nos", "o", "para", "pero", "por", "porque", "que", "quien", "se", "sea", "si", "sin", "sobre", "son", "su", "sus", "te", "tiene", "tu", "tus", "un", "una", "uno", "unos", "y", "ya", "yo", "vos", "usted", "ustedes", "hace", "hacer", "sabes", "puedes", "crees", "opinas", "dime", "probemos", "probar", "probamos", "probaste", "quiero", "vamos", "podriamos", "deberiamos", "propongo", "usar", "usemos"}


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def fichas(t: str) -> list[str]:
    """Palabras normalizadas y recortadas a 5 letras (un «stemming» pobre pero estable en español)."""
    return [w[:5] for w in re.findall(r"[a-z0-9]+", _norm(t)) if w not in VACIAS and len(w) > 2]


IDS = r"\b(?:lab-?\d+[a-z]?|lab-[a-z]+\d+|l-[a-z]+\d+|l\d+)\b"  # LAB-74, LAB-EX4, L-TV1, L52


def _ids(t: str) -> set[str]:
    return {re.sub(r"^LAB-?", "LAB-", m.upper()) for m in re.findall(IDS, _norm(t))}


def buscar(s: Saber, pregunta: str, k: int = 6) -> list[tuple[float, Hecho]]:
    ids = _ids(pregunta)
    q = Counter(fichas(re.sub(IDS, " ", _norm(pregunta))))
    if not q and not ids:
        return []
    gdf = Counter(w for h in s.hechos for w in set(fichas(h.texto + " " + h.resultado)))
    n = max(len(s.hechos), 1)
    puntos = []
    for h in s.hechos:
        if h.tema == "dialogo":
            continue
        w = Counter(fichas(h.texto + " " + h.resultado))
        sc = sum(min(q[t], w[t]) * (1 + (n / (1 + gdf[t])) ** 0.5) for t in q if t in w)
        if h.id.upper() in ids:
            sc += 100
        elif ids and any(re.search(rf"\b{re.escape(i)}\b", (h.texto + " " + h.resultado).upper()) for i in ids):
            sc += 50
        if sc > 0:
            puntos.append((sc / (1 + 0.02 * len(w)), h))
    return sorted(puntos, key=lambda x: -x[0])[:k]


INTENCIONES = (
    ("objetar", r"propongo|y si |probemos|deberiamos|quiero probar|vamos a probar|hay que probar|podriamos"),
    ("movimientos", (r"buffett|ackman|druckenmiller|\bsoros\b|tepper|\bloeb\b|icahn|klarman|einhorn|\bburry\b|cathie wood|\bdalio\b|"
                     r"tudor jones|\bpeltz\b|pelosi|13 ?[fd]\b|activistas?\b|congresistas?|\bcongreso\b|politicos|"
                     r"\binsiders?\b|(que|cuales?) .*(directivos|ejecutivos)|(directivos|ejecutivos).*(compr|vend)|formulario 4|"
                     r"grandes (traders|inversor|inversion|fondos)|mejores traders|movimientos (publicos|de (otros|los))|copiar a|"
                     r"(compr|vend|copi|segui|sigu|operacion|cartera|accion|movimiento|invert|invier).*\b(trump|presidente)\b|"
                     r"\b(trump|presidente)\b.*(compr|vend|operacion|cartera|accion|movimiento|invert|invier)|"
                     r"hyperliquid|traders? de (cripto|bitcoin)")),
    ("criterio", (r"(entrarias|comprarias) hoy|(las|la|lo) (cerrarias|mantendrias|venderias)|(cerrarias|mantendrias|aguantarias|venderias) (alguna|tus|las|la)|"
                  r"con criterio|tu criterio|que (haces|harias) con (tus|las|lo|la) (operacion|abiert)|manejas? (tus|las) operaciones|"
                  r"factor tiempo|cuando (te retiras|retirarte|sales|salirte|debes salir)|cuanto tiempo (le das|llevan?|le queda|les queda|aguantas)|"
                  r"(estancad|demorad)[ao]s?|miedo a (salir|volver|entrar)|(vuelves?|volver|volviste|vuelvas) a (entrar|meter)|te saliste")),
    ("vigia", (r"todas (las|tus|mis|nuestras) operaciones|operaciones (abiertas|pendientes|por hacer)|que tienes abierto|vigia|"
               r"(algo|que) .*(trabad|atascad)|cerebros|(cuanto|se) (gano|perdio|hemos ganado|hemos perdido)")),
    ("libro", (r"tu libro|tu dinero|tus operaciones|tus ordenes|compromis|cuanto ganaste|cuanto llevas|cuanto vas|"
               r"tu diario|tu energia|tus ideas promovidas|que operaste")),
    ("consejo", (r"tienes en cuenta|(cuanto|que|cual) .*pes[ao]|le haces caso|haces caso|en que te basas|consejo|"
                 r"todo junto|juntas todo|tradingview|indicador|cambiar de (idea|opinion)|cambiarias de")),
    ("cuentas", (r"(las|tus|esas|estas|cuantas|muchas) cuentas|cuentas (simuladas|nuevas)|cual cuenta|que cuenta |"
                 r"break ?-?even|punto de quiebre|(que|cual|cuales) (razon|razones)\b|razon(es)? .*(funcion|gana|sirv)")),
    ("footprint", (r"foot ?print|quien (empuja|manda|domina|compra|vende)|compradores|vendedores|\bdelta\b|"
                   r"presion (de )?(compra|venta)|order ?flow|flujo de ordenes")),
    ("dibujos", (r"como (seguir|ira|irá|sera|va a (seguir|ir|moverse)|se (va a )?mover)\w* .*(grafic|precio)|dibuj|(predi|preve|pronostic)\w* .*grafic|"
                 r"grafico futuro|futuro del grafico|recorrido")),
    ("ojos", (r"que ves en|que ves ahora|los graficos|el grafico|que llama la atencion|tus ojos|que miras|"
              r"como se ve el mercado|que esta pasando en el mercado")),
    ("hilo", (r"en que (estas |andas )?(piensas|pensando|concentrad\w*|metid[oa])|que (te )?(ronda|intriga)|tu hilo|sigu\w* el hilo|"
              r"que quieres (saber|averiguar|entender)|en la zona|\bflow\b")),
    ("experimentos", (r"experiment|que probaste|que has probado|que aprendiste|que descubriste|tus pruebas|pistas|"
                     r"que encontraste|metaanalisis")),
    ("saludo", (r"^\W*(hola|holi|buenas|buenos dias|buenas tardes|buenas noches|hey|que tal|que hubo|habla)\b|"
                r"como estas|como te sientes|como andas|como te va|todo bien|que haces|que cuentas|que tal estas")),
    ("quien", r"quien eres|que eres|conciencia|te conoces|presentate|eres una persona|piensas por ti"),
    ("propuestas", r"propon|que sigue|que har[ií]as|que probar|siguiente paso|ideas?\b|mejorar"),
    ("hoy", r"\bhoy\b|ahora|que hago|que hacer|manana|esta semana|proxim"),
    ("errores", r"por que fall|por que pierd|errores?|fracas|que salio mal"),
    ("estado", r"como vas|como vamos|marcador|liga|paper|cuenta|resultado"),
    ("pensamientos", r"que piensas|que ves|que concluyes|reflexion|opinion"),
)


def contar_libro(s: Saber) -> list[str]:
    """Su libro en primera persona: cuánto lleva, qué prometió, qué cumplió y qué cambió de opinión."""
    b = s.libro
    if not b:
        return [("Todavía no abrí mi libro: empieza con la primera tanda nocturna después de que Rivera apruebe el "
                "cambio. Tendré US$10.000 ficticios y solo operaré ideas que pasen mis reglas.")]
    from probable import libro_mente as lm
    ac = f"{100 * b['aciertos'] / b['cerradas']:.0f} %" if b.get("cerradas") else "sin órdenes cerradas todavía"
    out = [(f"Llevo US${b['valor']:,.2f} de US${lm.CAPITAL:,.0f} ficticios (acierto {ac}); arriesgo "
           f"{100 * b['tamano_pct']:.0f} % por orden y tengo energía {b.get('energia', lm.ENERGIA_INICIAL):.0f} "
           f"(exploro {lm.presupuesto(b)} ideas por noche).")]
    if b.get("congelado"):
        out.append("Me quedé sin dinero en mi libro: lo perdí todo y lo anoté como mi mayor lección.")
    prom = [i for i in b.get("ideas", {}).values() if i["estado"] == "promovida"]
    ret = [i for i in b.get("ideas", {}).values() if i["estado"] == "retirada"]
    if prom:
        out.append("Creo en: " + "; ".join(f"{i['descripcion']} ({i['motivo']})" for i in prom[:3]) + ".")
    if ret:
        out.append("Cambié de opinión sobre: " + "; ".join(f"{i['descripcion']} ({i['motivo']})" for i in ret[:2]) + ".")
    abiertas = sorted(b.get("abiertas", {}).values(), key=lambda o: o["entrada"])
    if abiertas:
        out.append("Mi próximo compromiso: " + abiertas[0]["compromiso"])
    d = [r for r in s.libro_registros if r.get("tipo") == "diario"]
    if d:
        out.append(f"Lo último que escribí en mi diario ({d[-1]['registrada'][:10]}): {d[-1]['texto']}")
    return out


SESIONES_SERIAS = 20  # mínimo del protocolo LAB-CM1 para proponer algo con una cuenta


def _frase_razon(q: dict) -> str:
    sit = "" if q.get("situacion") in (None, "", "todas") else f" cuando está {q['situacion']}"
    return (f"«{q.get('razon', '?')}»{sit}: espero {q.get('espero_pb', 0):+.1f} pb por sesión tras costos "
            f"({q.get('sesiones', 0)} sesiones, {q.get('operaciones', 0)} operaciones, "
            f"acierto {100 * (q.get('acierto') or 0):.0f} %)")


def pesar_razones(s: Saber) -> dict:
    """Lo que las cuentas simuladas enseñan sobre cada razón, para decidir: qué se espera AHORA (la situación actual
    si ya la vivieron; si no, todas) y si alcanza para tomarlo en serio. Usa `espero_pb`, que ya descuenta la duda, y
    no `neto_pb`. Con ≤ 0 lo correcto es esperar; con > 0 es una pista por vigilar, nunca permiso para operar."""
    rs = [q for q in s.cuentas.get("razones") or [] if isinstance(q.get("espero_pb"), (int, float))]
    ahora = [q for q in rs if q.get("situacion") == s.cuentas.get("situacion")]
    base = ahora or [q for q in rs if q.get("situacion") in (None, "", "todas")] or rs
    orden = sorted(base, key=lambda q: -q["espero_pb"])
    a_favor = [q for q in orden if q["espero_pb"] > 0]
    return {"orden": orden, "a_favor": a_favor, "en_esta_situacion": bool(ahora),
            "serias": [q for q in a_favor if q.get("sesiones", 0) >= SESIONES_SERIAS]}


def lectura_razones(s: Saber) -> str:
    """Una frase con lo que las razones de las cuentas dicen para decidir."""
    z = pesar_razones(s)
    if not z["orden"]:
        return "Mis cuentas simuladas todavía no cierran sesiones: ninguna razón tiene evidencia y no cambio nada por ellas."
    donde = f"Con {s.cuentas.get('situacion')}, " if z["en_esta_situacion"] else "En general, "
    mejor = _frase_razon(z["orden"][0])
    if z["serias"]:
        return (f"{donde}la razón con mejor evidencia en mis cuentas es {_frase_razon(z['serias'][0])}. Es una pista por "
                "vigilar en simulación, todavía no una señal demostrada.")
    if z["a_favor"]:
        return f"{donde}la razón que mejor va es {mejor}, pero con tan pocas sesiones puede ser suerte."
    return f"{donde}ninguna razón de mis cuentas espera ganar tras costos; la menos mala es {mejor}. Lo correcto es esperar."


def _edad_min(d: dict, ahora: datetime) -> float | None:
    try:
        return (ahora - datetime.fromisoformat(d["cuando"])).total_seconds() / 60
    except (KeyError, TypeError, ValueError):
        return None


def contar_vigia(s: Saber, ahora: datetime) -> list[str]:
    """Todo lo que tiene abierto, cuánto lleva cada cuenta, qué está trabado y qué dice cada especialista."""
    from probable import vigia
    v = s.vigia
    if not v:
        return ["Todavía no puedo ver mi vigía: no ha corrido o no pude leer lo que publicó."]
    edad, out = _edad_min(v, ahora), []
    if edad is None or edad > 120:
        out.append("Ojo: no es de este momento, es lo último que publicó.")
    abiertas = [r for r in v.get("resumen", []) if r["abiertas"]]
    out.append(f"A las {v.get('hora_lima', '?')} (Lima) sigo {sum(r['abiertas'] for r in abiertas)} operaciones simuladas: "
               + ", ".join(f"{r['abiertas']} en {r['libro']}" for r in abiertas) + ".")
    out += [f"{d['cuenta'].capitalize()}: US$ {d['va']:+,.2f} desde el {d['desde']}"
            + (f"; SPY en ese tiempo, {d['spy_pct']:+.2f} %, y la cuenta {100 * d['va'] / d['inicio']:+.2f} %" if d.get("spy_pct") is not None else "") + "."
            for d in v.get("dinero", [])]
    out += [f"Dinero quieto en {d['cuenta']}: US$ {d['quieto']:,.0f} de {d['vale']:,.0f}." for d in v.get("dinero", []) if d.get("vale")]
    fuera = [o for o in v.get("operaciones", []) if o.get("plan") in vigia.FUERA and not o.get("control")]
    if fuera:
        out.append(f"Fuera de su plan van {len(fuera)}: " + "; ".join(f"{o['activo']} ({o['que']}), {o['plan']}" for o in fuera[:6]) + ".")
    malos = [a for a in v.get("avisos", {}).values() if a.get("dicho")]
    out += [f"Por atender: {a['texto']}." for a in sorted(malos, key=lambda a: not a["grave"])[:5]] or ["No hay nada trabado."]
    out += [f"{c['cerebro']}: {c['dice'].rstrip('.')}." for c in v.get("cerebros", [])]
    return out


def contar_cuentas(s: Saber, ahora: datetime) -> list[str]:
    """Cómo van las cuentas simuladas, cuál está más cerca de su punto de quiebre y qué razón lo explica."""
    c = s.cuentas
    if not c:
        return ["Todavía no puedo ver mis cuentas simuladas: no han corrido o no pude leer lo que publicaron."]
    out = []
    edad = _edad_min(c, ahora)
    if edad is None or edad > 60:
        out.append("Ojo: no es de este momento, es lo último que publicaron.")
    out.append(f"Mis cuentas simuladas a las {c.get('hora_lima', '?')} (hora de Lima): {c.get('frase', 'sin resumen')}")
    filas = c.get("cuentas") or []
    activas = [f for f in filas if f.get("estilo") not in ("azar", "mantener") and f.get("movimientos")]
    if activas:
        mejor = max(activas, key=lambda f: f.get("usd", 0))
        vara = []
        if c.get("azar_usd") is not None:
            vara.append(f"las que juegan al azar llevan US$ {c['azar_usd']:+.2f}")
        if mejor.get("spy_usd") is not None:
            vara.append(f"tener SPY en ese tiempo daba US$ {mejor['spy_usd']:+.2f}")
        out.append(f"La mejor, «{mejor['cuenta']}», lleva US$ {mejor.get('usd', 0):+.2f}: US$ {mejor.get('bruto_usd', 0):+.2f} "
                   f"antes de costos y US$ {mejor.get('costo_usd', 0):.2f} de costos."
                   + (f" Para comparar, {' y '.join(vara)}." if vara else ""))
    v = c.get("veredictos_hoy") or {}
    if v:
        out.append("Por qué ganaron o perdieron hoy: "
                   + "; ".join(f"{k} ({n})" for k, n in sorted(v.items(), key=lambda x: -x[1])) + ".")
    out.append(lectura_razones(s))
    out += [f"Aviso: {a}" for a in (c.get("avisos") or [])[:3]]
    out.append(c.get("limites") or "Es simulación: no hay órdenes ni dinero.")
    return out


def voces_proximas(s: Saber, hoy: date, dias: int = 14) -> list[dict]:
    """Entradas con fecha conocida de las piezas del consejo en los próximos `dias`."""
    from probable import consejo as co
    from probable import sombra_mente as sm
    ses = sesiones((hoy - timedelta(days=70)).replace(day=1), hoy + timedelta(days=75))
    ev = sm.calendarios_futuros(ses)
    ev["subasta_larga"] = sorted(set(ev.get("subasta_larga", [])) | {d for d in s.subastas if d in ses})
    return co.agenda(s.piezas, ses, ev, hoy, hoy + timedelta(days=dias))


def casi(piezas: list[dict], w: dict[str, dict]) -> list[str]:
    """Señales que pasaron su prueba y hoy no votan por falta de certeza, de la más cercana a la más lejana."""
    x = [(w[p["id"]]["prob"], p["nombre"]) for p in piezas
         if p["papel"] == "direccion" and p.get("paso") is True and not w[p["id"]]["vota"]]
    return [f"{n} ({100 * q:.0f} %)" for q, n in sorted(x, reverse=True)]


def frase_certeza(s: Saber) -> str:
    """Qué tan en serio tomar los porcentajes que digo: lo que midió LAB-CAL1, o nada si no está."""
    x = s.certeza.get("una") or {}
    if x.get("veredicto") != "exagera":
        return ""
    y = s.certeza.get("corregida") or {}
    ahora = (f" Por eso el 25 de diciembre me volví más desconfiada: con la cuenta nueva prometo {100 * y['promete']:.0f} y se cumplen "
             f"{100 * y['cumple']:.0f}, así que todavía exagero un poco." if y else "")
    return (f"Ojo con mi certeza: exageraba. Repetí mi cuenta parado en años viejos con {x['casos']} casos de ideas que pasaron una sola "
            f"comprobación, y donde prometía que {100 * x['promete']:.0f} de cada 100 seguirían ganando, ganaron "
            f"{100 * x['cumple']:.0f}. Me fío más de lo que aguantó en muchos años distintos que de mi porcentaje.{ahora}")


def contar_consejo(s: Saber) -> list[str]:
    """A qué le hago caso, cuánto y por qué."""
    if not s.piezas:
        return ["Todavía no tengo las piezas de mi consejo en este estado."]
    from probable import consejo as co
    w = co.pesos(s.piezas, s.consejo)
    por = {p["id"]: p for p in s.piezas}
    votan = sorted((x for x in w.values() if x["vota"]), key=lambda x: -x["peso"])
    out = ["Junto todas mis piezas, pero cada una pesa por lo que demostró con datos que no había visto, no por ser nueva."]
    if votan:
        out.append("Para decidir si algo sube o baja les hago caso a:")
        out += [f"- {por[x['id']]['nombre']}: peso {x['peso']:.1f} pb. {x['motivo'][:1].upper() + x['motivo'][1:]}." for x in votan]
        out += [f] if (f := frase_certeza(s)) else []
    if cerca := casi(s.piezas, w):
        out.append("Pasaron su prueba, pero no llegan al 80 % de certeza; las anoto y las califico sin apostar: " + "; ".join(cerca) + ".")
    for papel, titulo in (("extremos", "Para ver hasta dónde puede llegar el día uso"),
                          ("riesgo", "Para medir el riesgo uso"), ("memoria", "Para contrastar mis razones uso")):
        n = [p["nombre"] for p in s.piezas if p["papel"] == papel]
        if n:
            out.append(f"{titulo} {', '.join(n)}.")
    callan = [f"{por[x['id']]['nombre']} ({'sin prueba terminada' if por[x['id']].get('paso') is None else por[x['id']]['lab']})"
              for x in w.values() if not x["vota"] and por[x["id"]]["papel"] == "direccion" and por[x["id"]].get("paso") is not True]
    if callan:
        out.append("Escucho sin hacerles caso todavía a: " + "; ".join(callan) + ".")
    miradas = [r for r in s.consejo if r.get("tipo") == "revision"]
    out.append(co.frase_plazos(miradas[-1]) if miradas else
               "Antes de cada operación, y cada día mientras sigue abierta, miro día, semana y mes con sus máximos y mínimos y lo anoto.")
    out.append(co.frase_marcador(s.consejo))
    if giros := co.cambios(s.piezas, s.consejo):
        out.append("Qué me haría cambiar de idea: " + " ".join(f"{g[0].upper()}{g[1:]}" for g in giros[:3]))
    from probable import aviso as av
    vivos = co.vivido(s.consejo)
    listas = [por[k]["nombre"] for k in w if por[k]["papel"] == "direccion" and not av.faltas(por[k], w[k], vivos.get(k))]
    out.append(f"Para dinero de verdad cumple todo: {'; '.join(listas)}. Te aviso con un día o más antes de entrar." if listas else
               "Para dinero de verdad, hoy no te diría que sí a ninguna: no cumplen todo lo que pido, y no lo bajo para que salga alguna.")
    return out


def juntar(s: Saber, ahora: datetime) -> list[str]:
    """Qué hacer hoy con todo junto: lo que vota, lo que viene y lo que dicen mis ojos y mis cuentas ahora mismo."""
    from probable import consejo as co
    hoy = ahora.astimezone(NY).date()
    w, voces = co.pesos(s.piezas, s.consejo), voces_proximas(s, hoy)
    votos = [v for v in voces if w[v["pieza"]]["vota"]]
    frenadas = co.detenidas(s.consejo)
    de_hoy = [v for v in votos if v["entrada"] == hoy.isoformat() and v["clave"] not in frenadas]
    paro = [v for v in votos if v["entrada"] == hoy.isoformat() and v["clave"] in frenadas]
    if paro and not de_hoy:
        out = [f"Hoy tocaba {paro[0]['nombre']}, pero no entro: {frenadas[paro[0]['clave']]}."]
    elif de_hoy:
        manda = max(de_hoy, key=lambda v: w[v["pieza"]]["peso"])
        out = [f"Hoy sí hay algo que pesa: {manda['nombre']}. En simulación, entra {_hora(manda['hora_entra'])} y sale el {manda['salida']}."]
    else:
        prox = f" Lo próximo que pesa es el {votos[0]['entrada']}: {votos[0]['nombre']}." if votos else ""
        out = [f"Hoy no hay nada con evidencia para entrar: lo correcto es esperar.{prox}"]
    out += [f"- {f}" for v, f in zip(voces, co.frases(voces, w), strict=True) if v["clave"] not in frenadas]
    edad = _edad_min(s.ojos, ahora) if s.ojos else None
    if edad is not None and edad <= 60 and (s.ojos.get("conjunto") or {}).get("frase"):
        out.append(f"Mis ojos ahora (no dicen si sube o baja): {s.ojos['conjunto']['frase']}")
    return out


def _hora(h: str) -> str:
    return "al cierre" if h == "cierre" else f"a las {h} de Nueva York"


def contar_ojos(s: Saber, pregunta: str = "") -> list[str]:
    """Lo que vio el observador de gráficos en la última vela (lectura de máximos, mínimos y rango; no dirección)."""
    o = s.ojos
    if not o:
        return ["Todavía no tengo ojos: el observador de gráficos aún no ha corrido o no pude leer lo que vio."]
    out = [f"Lo último que miré fue a las {o.get('hora_lima') or o.get('cuando', '?')} (hora de Lima)."]
    miradas = o.get("miradas") or {}
    pedidos = [a for a in miradas if re.search(rf"\b{re.escape(a)}\b", pregunta.upper())]
    for a in pedidos[:3]:
        if (miradas[a] or {}).get("frase"):
            out.append(f"{a}: {miradas[a]['frase']}")
    if not pedidos and (o.get("conjunto") or {}).get("frase"):
        out.append(o["conjunto"]["frase"])
    aten = o.get("atencion") or []
    if aten and not pedidos:
        nombres = [x if isinstance(x, str) else x.get("activo", "?") for x in aten[:5]]
        out.append("Lo que más me llama la atención: " + ", ".join(nombres) + ".")
    for av in (o.get("avisos") or [])[:3]:
        out.append(f"Aviso: {av if isinstance(av, str) else av.get('texto', av)}")
    if o.get("marcador_frase"):
        out.append(o["marcador_frase"])
    out.append("Es lectura de máximos, mínimos y rango, no una señal de dirección.")
    return out


def contar_dibujos(s: Saber, pregunta: str) -> list[str]:
    """Cómo cree que seguirá el gráfico, por qué, y cuánto se parecieron sus dibujos anteriores."""
    from probable import conversacion, dibujante
    d = s.dibujos
    if not d:
        return ["Todavía no empecé a dibujar cómo seguirán los gráficos: esa rutina corre cuando Rivera apruebe el cambio."]
    out = []
    for a in (conversacion.activos_en(pregunta) or ["SPY"])[:2]:
        for x in (x for x in d.get("previsiones", []) if x["activo"] == a):
            ds = ", ".join(f"{q['nombre']} {100 * q['p']:.0f} %" for q in x["dibujos"][:3])
            out.append(f"{a}, {'la próxima sesión' if x['plazo'] == 'dia' else 'la próxima semana'} (dibujado el {x['sesion']}): {ds}. Termina arriba con {100 * x['sube']:.0f} %. "
                       f"Por qué: {'; '.join(x['porque'])}.")
    for p, m in (d.get("marcador") or {}).items():
        peor = max(m["causas"], key=m["causas"].get) if m["causas"] else None
        out.append(f"A {'una sesión' if p == 'dia' else 'una semana'} llevo {m['dibujos']} dibujos calificados: el gráfico se pareció en {100 * m['parecido']:.0f} % de las velas "
                   f"(una línea quieta, {100 * m['quieto']:.0f} %)." + (f" Cuando fallo, casi siempre es porque: {dibujante.CAUSAS[peor]}." if peor else ""))
    return [*out, f"La probabilidad {dibujante.AVISO}. Es simulación, no una señal."]


def contar_footprint(s: Saber, pregunta: str, ahora: datetime) -> list[str]:
    """Quién empujó en la última vela de cada activo. Siempre con su veredicto: describe, no anticipa."""
    f = s.footprint
    miradas = {a: x for a, x in (f.get("miradas") or {}).items() if (x or {}).get("frase")}
    if not miradas:
        return ["Todavía no puedo ver el footprint: su lector aún no ha corrido o no pude leerlo."]
    q = pregunta.upper()
    pedidos = [a for a, x in miradas.items() if re.search(rf"\b({re.escape(a)}|{re.escape(a.removesuffix('USDT'))}|"
                                                          rf"{re.escape(str(x.get('nombre', a)).upper())})\b", q)]
    out = []
    for a in pedidos or list(miradas):
        x = miradas[a]
        edad = _edad_min({"cuando": x.get("cierre_vela")}, ahora)
        cuando = ("no sé de qué hora es" if edad is None else
                  datetime.fromisoformat(x["cierre_vela"]).astimezone(LIMA).strftime("vela de las %H:%M de Lima")
                  + (f" del {x['cierre_vela'][:10]}, no es de este momento" if edad > 60 else ""))
        out.append(f"{x.get('nombre', a)} ({cuando}): {x['frase'] if pedidos else (x.get('frases') or [x['frase']])[0]}")
    for av in (f.get("avisos") or [])[:3]:
        out.append(f"Aviso: {av if isinstance(av, str) else av.get('texto', av)}")
    out += [x for x in (f.get("veredicto"), f.get("marcador_frase")) if x]
    out.append("Me dice quién empujó, no hacia dónde irá: no lo uso para decidir si algo sube o baja.")
    return out


def intencion(pregunta: str) -> str:
    from probable import caracter, conversacion, trader
    q = _norm(pregunta)
    tipo = next((nombre for nombre, patron in INTENCIONES if re.search(patron, q)), "buscar")
    pide = caracter.intencion(pregunta) or trader.intencion(pregunta, conversacion.activos_en(pregunta))
    if tipo == "movimientos":  # nombró a alguien o a una fuente: quiere saber qué hizo otro, no qué haría PROBABLE
        return tipo
    if tipo == "objetar" and pide != "riesgo":  # «y si pongo 100 en SPY» no es una propuesta
        return tipo
    persona = conversacion.intencion(pregunta)
    if persona == "cot" and pide != "pedido":  # quiere lo que dice el informe; «investiga…» sigue siendo un encargo
        return persona
    if pide:
        return pide
    if persona in (None, "activo") and caracter.es_opinion(pregunta, con_activo=persona == "activo"):
        return "opinion"
    if persona == "activo" and tipo not in ("hoy", "buscar", "pensamientos", "estado"):
        return tipo  # preguntó por lo que ven los ojos, el footprint o las cuentas
    return persona or tipo


def responder(s: Saber, pregunta: str, ahora: datetime, historial: dict | None = None,
              calificaciones: list[dict] | None = None, de: str | None = None) -> dict:
    """Respuesta con evidencia citada. Nunca inventa: si no encuentra nada en su memoria, lo dice.
    Entiende las preguntas que siguen a otra («¿y por qué?», «¿y Tesla?») con el diálogo de la misma persona (`de`).
    Con `historial` y `calificaciones` aplica lo aprendido a sus propuestas (sin contar la pregunta como reflexión)."""
    from probable import caracter, conversacion, escuela, habilidades
    hilo = caracter.seguir_hilo(s, pregunta, ahora, de)
    original, pregunta = pregunta, hilo.pregunta
    tipo = hilo.tipo or intencion(pregunta)
    pens = pensar(s, ahora)
    props = seguir(proponer(s, pens, ahora), copy.deepcopy(historial or {}), calificaciones or [],
                   ahora.astimezone(LIMA).strftime("%Y-%m-%d %H:%M"))
    yo = quien_soy(s)
    lineas: list[str] = []
    evidencia: list[str] = []
    confianza = "alta"
    suya = caracter.contestar(s, hilo, tipo)
    pedido = suya[3] if suya else None
    persona = suya or conversacion.contestar(s, tipo, pregunta, ahora, de)
    if persona:
        lineas, evidencia, confianza = [caracter.llano(x) for x in persona[0]], list(persona[1]), persona[2]
    elif tipo == "saludo":
        lineas = caracter.saludar(s, original, ahora, next((t.texto for t in pens if t.tipo == "alerta"), None))
        evidencia += ["salidas/experimentos_mente.jsonl", "salidas/sombra_mente.jsonl"]
        confianza = "alta: cuento mi estado desde mis propios registros"
    elif tipo == "quien":
        lineas = [yo["soy"], "Sé hacer: " + " ".join(yo["se_hacer"]), "No sé: " + " ".join(yo["no_se"]),
                  "Mi memoria: " + ", ".join(f"{v} {k}" for k, v in yo["memoria"].items()) + "."]
    elif tipo == "propuestas":
        for i, x in enumerate(props[:5], 1):
            lineas.append(f"{i}. {x.titulo} (lo haría {x.quien}). {x.porque}")
            evidencia += x.evidencia
    elif tipo == "hoy":
        hoy = ahora.astimezone(NY).date()
        ev = proximos_eventos(s, hoy)
        lineas.append("Base: SPY en la cuenta paper como siempre (mitad si la tendencia larga se rompe).")
        if s.piezas:
            lineas += juntar(s, ahora)
            evidencia.append("calibraciones/piezas")
        else:
            lineas += [f"- {c.isoformat()}: {q} ({b})." for c, q, b in ev] or [("- Ninguna señal con evidencia en los "
                                                                                "próximos 14 días: esperar.")]
        if s.cuentas:
            lineas.append(lectura_razones(s))
            evidencia.append("salidas/cuentas/resumen.json (rama cuentas)")
        lineas += [f"Ojo: {t.texto}" for t in pens if t.tipo == "alerta"]
        evidencia += [b for _, _, b in ev]
        confianza = "media: el detalle de cada orden está en coordinacion/Probable_real.md"
    elif tipo == "consejo":
        lineas += contar_consejo(s)
        evidencia += ["calibraciones/piezas", "salidas/consejo.jsonl (rama experimentador)"]
        confianza = "media: los pesos salen de pruebas pasadas; falta ver si pesar así gana en vivo"
    elif tipo == "criterio":
        from probable import criterio
        edad = _edad_min(s.criterio, ahora) if s.criterio else None
        if edad is None or edad > 180:
            lineas.append("Ojo: no es de este momento, es lo último que revisé." if s.criterio else "Todavía no revisé mis operaciones con criterio.")
        lineas += criterio.contar(s.criterio) if s.criterio else []
        evidencia.append("salidas/criterio.json (rama criterio)")
        confianza = "baja: este criterio todavía no demostró ganar más que el plan fijo"
    elif tipo == "vigia":
        lineas += contar_vigia(s, ahora)
        evidencia.append("salidas/vigia.json (rama vigia)")
        confianza = "alta en qué hay abierto y qué se trabó; no dice qué va a subir"
    elif tipo == "cuentas":
        lineas += contar_cuentas(s, ahora)
        evidencia.append("salidas/cuentas/resumen.json (rama cuentas)")
        confianza = "baja mientras haya pocas sesiones: es simulación y aún no demuestra ventaja"
    elif tipo == "footprint":
        lineas += contar_footprint(s, pregunta, ahora)
        evidencia.append("salidas/footprint_resumen.json (rama footprint)")
        confianza = "media: describe quién empujó, no predice dirección"
    elif tipo == "movimientos":
        lineas += mv.contar(s.movimientos, pregunta, ahora)
        prueba = next((p for p in s.piezas if p["id"] == "copiar_grandes"), None)
        if prueba:
            lineas.append(f"¿Conviene copiarlos? {prueba['evidencia']['nota']}.")
        evidencia += ["salidas/movimientos_resumen.json (rama movimientos)", "LAB-T4", "LAB-81"]
        confianza = "alta en qué declararon; que copiarlos dé ventaja no está demostrado"
    elif tipo == "dibujos":
        lineas += contar_dibujos(s, pregunta)
        evidencia += ["salidas/dibujos/ultimo.json (rama dibujante)", "LAB-DB1"]
        confianza = "baja en la dirección; las probabilidades se califican solas cada día"
    elif tipo == "ojos":
        lineas += contar_ojos(s, pregunta)
        evidencia.append("salidas/ojos_resumen.json (rama observador)")
        confianza = "media: es lectura del gráfico, no predice dirección"
    elif tipo == "libro":
        lineas += contar_libro(s)
        evidencia += ["salidas/libro_mente_estado.json", "salidas/libro_mente.jsonl"]
        confianza = "alta: es mi propio libro, escrito antes de cada resultado"
    elif tipo == "hilo":
        from probable import flujo
        lineas += flujo.contar(s.hilo) or ["Todavía no tengo un hilo abierto: nace con mi próxima tanda de experimentos."]
        evidencia.append("salidas/experimentador_estado.json (rama experimentador)")
        confianza = "alta en lo que probé; ninguna de estas ideas opera"
    elif tipo == "experimentos":
        lineas += contar_experimentos(s)
        evidencia.append("salidas/experimentos_mente.jsonl")
        confianza = "alta: son mis propios registros pre-registrados"
    elif tipo == "errores":
        causas = s.errores.get("causas", {})
        lineas.append("Por qué fallo, contado desde mi memoria de errores:")
        lineas += [f"- {causas.get(c, c)} ({n} veces)" for c, n in causas_raiz(s)[:5]]
        hallados = [h for _, h in buscar(s, pregunta) if h.tema in ("error", "leccion")][:3]
        lineas += [f"- {h.id}: {h.texto[:300]}" for h in hallados]
        evidencia += [h.id for h in hallados]
    elif tipo == "estado":
        lineas += [h.texto for h in s.hechos if h.tema == "vivo"][:6] or ["No tengo datos de la liga en vivo aquí."]
        lineas += [t.texto for t in pens if t.tipo in ("alerta", "observo") and "cuenta paper" in t.texto]
        evidencia.append("salidas/liga_direccion.json")
    elif tipo == "pensamientos":
        lineas += [f"[{t.tipo}] {t.texto}" for t in pens]
        evidencia += [e for t in pens for e in t.evidencia][:10]
    if tipo == "objetar":
        cerca = parecidos(s, pregunta)
        malos = list(dict.fromkeys(h.id for h in cerca if h.resultado in RESULTADOS_MALOS))
        buenos = list(dict.fromkeys(h.id for h in cerca if (h.resultado == "pasa" or h.id in PASARON) and h.id not in superadas(s)))
        fam = familias(s)
        agotadas = [f for f, d in fam.items() if d["probadas"] >= 4 and not d["pasaron"]
                    and any(i in d["ids"] for i in malos)]
        if malos and not buenos:
            lineas.append(f"No estoy de acuerdo. Mi memoria dice que algo muy parecido ya falló: {', '.join(malos[:5])}.")
            if agotadas:
                lineas.append("Además pertenece a familias agotadas: " + ", ".join(agotadas) + ".")
            lineas.append("Me haría cambiar de opinión: un mecanismo nuevo (quién está obligado a comprar o vender y "
                          "cuándo) o información que no esté en el precio, con potencia suficiente para el costo real.")
            confianza = "media: comparo por palabras con mi memoria"
        elif buenos:
            lineas.append(f"Me parece bien: se apoya en lo único que ha funcionado ({', '.join(buenos[:3])}). "
                          "Pre-regístralo antes de mirar los resultados y que Codex lo audite.")
        else:
            lineas.append("No tengo evidencia en contra ni a favor: es terreno nuevo para mí. Antes de correrlo, "
                          "llena coordinacion/Plantilla_hipotesis.md y pásalo por el filtro de propuestas (C7).")
            confianza = "baja"
        record, reglas = escuela.antecedentes(s, pregunta)
        lineas += record
        if habilidades.leer_idea(pregunta)[0]:  # cabe en mi laboratorio: lo ofrezco, no lo anoto sin que me lo pidan
            lineas += [caracter.llano(x) for x in habilidades.pedir(s, pregunta, anotar=False)[0]]
        evidencia += malos + buenos + reglas
    if tipo == "buscar" or not lineas:
        hallados = buscar(s, pregunta)
        leido = escuela.consultar(pregunta, k=2)
        exactos = [(sc, h) for sc, h in hallados if h.id.upper() in _ids(pregunta)]
        if not hallados and not leido:
            return {"pregunta": original, "tipo": tipo, "respuesta": "No encuentro nada sobre eso en mi memoria. "
                    "No lo he probado o no quedó escrito; no voy a inventar.", "evidencia": [], "confianza": "ninguna",
                    "limites": LIMITES}
        q = set(fichas(re.sub(IDS, " ", _norm(pregunta))))
        fuertes = [(sc, h) for sc, h in hallados if sc >= 50 or not q
                   or len(q & set(fichas(h.texto + " " + h.resultado))) >= max(1, 0.6 * len(q))]
        if exactos:  # preguntó por una prueba o una regla por su nombre: solo esa
            hallados = fuertes = exactos
        if not fuertes and leido:  # no lo probé, pero está escrito
            lineas.append("No es algo que haya probado con números, pero lo leí en los documentos del proyecto:")
            hallados = []
            confianza = "media: lo leí, no lo medí"
        elif not fuertes:
            lineas.append("No tengo nada que trate eso directamente. Lo más cercano en mi memoria (coincidencia débil, "
                          "no lo tomes como que ya lo probé):")
            confianza = "baja"
        malos = [h for _, h in fuertes if h.resultado in RESULTADOS_MALOS]
        buenos = [h for _, h in fuertes if (h.resultado == "pasa" or h.id in PASARON) and h.id not in superadas(s)]
        if buenos:
            lineas.append("Eso toca algo que sí pasó: " + "; ".join(f"{h.id} ({h.texto[:120]})" for h in buenos[:2]))
        if malos and not exactos:
            lineas.append("Ya probé algo parecido y no funcionó: " + ", ".join(dict.fromkeys(h.id for h in malos)) + ".")
        lineas += [f"- {h.id} [{h.tema}]: {h.texto[:280]}" + (f" → {h.resultado[:120]}" if h.resultado else "")
                   for _, h in hallados[:4]]
        evidencia += [h.id for _, h in hallados]
        if leido and fuertes:
            lineas.append("Y en los documentos dice:")
        lineas += [f"- {'(antiguo) ' if p.viejo else ''}{escuela._corta(p.texto, 300)}" for _, p in leido]
        evidencia += [p.doc for _, p in leido]
        if fuertes:
            confianza = "media: búsqueda por palabras en mi memoria, revisa las fuentes"
    r = {"pregunta": original, "tipo": tipo, "respuesta": "\n".join(lineas), "evidencia": list(dict.fromkeys(evidencia)),
         "confianza": confianza, "limites": LIMITES}
    if pregunta != original:
        r["entendi"] = pregunta
    if pedido:
        r["pedido"] = pedido
    return r


# ---------------------------------------------------------------- informe
def instantanea(s: Saber, ahora: datetime) -> dict:
    return {"cuando": ahora.astimezone(LIMA).strftime("%Y-%m-%d %H:%M Lima"), "memoria": quien_soy(s)["memoria"],
            "pasaron": sorted(vigentes(s))}


def redactar(s: Saber, ahora: datetime, props: list[Propuesta] | None = None, metas: list[dict] | None = None) -> str:
    yo = quien_soy(s)
    pens = pensar(s, ahora)
    if props is None:
        props = sorted(proponer(s, pens, ahora), key=lambda x: -x.prioridad)
    t = [f"# Mente de PROBABLE · {ahora.astimezone(LIMA):%Y-%m-%d %H:%M} Lima ({ahora.astimezone(NY):%H:%M} NY)", "",
         ("Generado por `uv run python -m herramientas.mente pensar`. Para preguntarle algo: "
         "`uv run python -m herramientas.mente preguntar --de claude \"...\"` (ver coordinacion/Hablar_con_PROBABLE.md)."),
         "", "## Quién soy", "", yo["soy"], "", "**Sé hacer (con evidencia):**", ""]
    t += [f"- {x}" for x in yo["se_hacer"]] + ["", "**No sé:**", ""] + [f"- {x}" for x in yo["no_se"]]
    t += ["", "Memoria: " + ", ".join(f"{v} {k}" for k, v in yo["memoria"].items()) + ".", "",
          "## Mi objetivo: subir el acierto (sin ver el futuro)", ""]
    m = marcador_acierto(s)
    if m["liga_claude_%"] is not None:
        t.append(f"- En vivo: Claude {m['liga_claude_%']:.0f} % en {m['liga_apuestas']} apuestas; «siempre sube» "
                 f"{m['siempre_sube_%'] or float('nan'):.0f} %. Meta: ≥ 56 % (lo que pide ganar a los costos).")
    t.append(f"- Mis experimentos propios (cada noche elijo, pre-registro y pruebo a ciegas): {m['experimentos']} "
             f"probados, {m['pasan_diseno']} pasan el diseño, {m['pasan']} pasan la verificación estricta, "
             f"{m['prometedoras']} prometedoras. Detalle en coordinacion/Experimentos.md (rama experimentador).")
    t += ["", "## Qué pienso hoy (sin que nadie me lo pida)", ""]
    t += [f"- **{p.tipo}**: {p.texto}" + (f" _(evidencia: {', '.join(p.evidencia[:6])})_" if p.evidencia else "")
          for p in pens]
    t += ["", "## Qué propongo", "", ("Califica una propuesta con `herramientas.mente calificar <id> sirvio|no_sirvio|descartada`:"
          " así aprendo qué tipo de propuesta vale la pena."), "",
          "| id | Propuesta | Quién | Prioridad | Por qué |", "|---|---|---|---|---|"]
    t += [f"| {p.id} | {p.titulo} | {p.quien} | {p.prioridad:.2f} | {p.porque} |" for p in props]
    if metas:
        t += ["", "## Mi agenda (metas que me puse y su plazo)", ""]
        t += [f"- {m.get('plazo', '?')} · {m['titulo']} ({m.get('quien', '')}; propuesta {m.get('veces', 0)} veces desde "
              f"{m.get('desde', '?')})" for m in metas[:10]]
    if s.dialogo:
        t += ["", "## Últimas preguntas que me hicieron", ""]
        t += [f"- {d.get('cuando', '')} · {d.get('de', '?')}: {d.get('pregunta', '')}" for d in s.dialogo[-5:]]
    t += ["", "## Límites", "", LIMITES, ""]
    return "\n".join(t)


def a_dict(x) -> dict:
    return asdict(x)
