"""Seguimiento en sombra de los experimentos de la mente (pedido de Rivera, 22-dic-2026: «sigue probando la pista
DIA/TLT y las demás pistas abiertas», solo en simulación).

Lo que la mente encontró con la historia (candidatas, prometedoras, las que pasaron el diseño y las pistas abiertas)
se pone a prueba HACIA ADELANTE, sin órdenes:

1. `agendar` (de madrugada, antes de que abra el mercado): con el calendario de eventos FUTUROS ya publicado
   (sesiones NYSE, Fed, IPC, empleo, subastas anunciadas) anota cada señal cuya entrada cae en las próximas
   sesiones. La regla queda congelada antes de la entrada; en la nube el archivo se sube en el commit de
   pre-registro, así la hora del commit prueba que se anotó antes.
2. `calificar` (después): cuando ya cerró la sesión de salida, mide la señal con la misma función del experimentador
   (entrada al cierre, salida al cierre, costos). Regla 2 (desde 23-dic, auditoría de Codex en el PR 243): el filtro
   se mira con el cierre de la sesión ANTERIOR a la entrada, porque al decidir una entrada al cierre todavía no se
   conoce ese cierre. Las anotaciones viejas (sin campo «regla») se califican con la regla 1 con la que se anotaron.
   Si el filtro no se cumplía, la señal queda como «no aplica» (abstención registrada, no se borra).

El archivo es de solo agregar: una línea «anotada» por señal y, más tarde, una «calificada». Nada aquí opera, toca el
libro paper ni lo que corre en vivo. Los precios recientes solo sirven para calificar señales anotadas antes; no se
reevalúa ninguna regla en 2025–26 (ese tramo sigue sellado para la historia).
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from probable import canastas
from probable import experimentador as ex

RAIZ = Path(__file__).resolve().parents[1]
NY = ZoneInfo("America/New_York")
HORIZONTE = 5  # sesiones hacia adelante en las que se anota una entrada
SOLTAR = ("se cae", "eco", "regla vieja")  # lo que la memoria larga (LAB-ML1) tumbó deja de anotarse
NIVELES = ("candidata", "prometedora", "pasó el diseño", "pista")
# Eventos sin fecha futura publicada en una fuente que la nube lea a diario: no se anotan (sin adivinar fechas).
SIN_FECHA_FUTURA = ("reembolso", "russell")


def halladas_en_lo_viejo(raiz: Path = RAIZ) -> list[ex.Espec]:
    """Ideas nuevas de la búsqueda en 1994–2015 que pasaron 2016–24 y además resistieron al retador (LAB-RT1, adenda 1)."""
    try:
        ideas = json.loads((raiz / "calibraciones" / "labml1.json").read_text(encoding="utf-8"))["descubrir"]
        retos = {r["id"]: r for r in json.loads((raiz / "calibraciones" / "labrt1.json").read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError):
        return []
    return [ex.Espec(**x["espec"]) for x in ideas if x["pasa"] and not x["ya_conocido"]
            and (r := retos.get(x["id"], {})).get("resistencia", 0) >= 4 and r.get("eco", {}).get("propia")]


def candidatos(libro: list[dict], estado: dict) -> list[tuple[ex.Espec, str]]:
    """Lo que vale la pena seguir, del más fuerte al más débil, sin repetir un mismo experimento."""
    larga = {k: x["veredicto"] for k, x in estado.get("larga", {}).get("ideas", {}).items()}
    out: dict[str, tuple[ex.Espec, str]] = {}
    for r in libro:
        if "espec" not in r or not r.get("verificacion") or r.get("tipo") == "amplio":  # «amplio» habla de todos los activos: no es una operación
            continue
        v = str(r.get("veredicto", ""))
        if v == ex.CAE:
            continue
        nivel = ("candidata" if v.startswith("PASA") else "prometedora" if v.startswith("prometedora")
                 else "pasó el diseño")
        e = ex.Espec(**r["espec"])
        if larga.get(e.id) in SOLTAR:
            continue
        if larga.get(e.id) == "confirmada":
            nivel = "candidata"
        elif e.activo.startswith("@acciones"):  # hoy se sabe qué empresas crecieron: sin 1994–2015 a favor, se sigue sin apostar
            nivel = "pasó el diseño"
        if e.id not in out or NIVELES.index(nivel) < NIVELES.index(out[e.id][1]):
            out[e.id] = (e, nivel)
    for e in halladas_en_lo_viejo():
        out.setdefault(e.id, (e, "pasó el diseño"))  # se sigue sin apostar: ese nivel no entra a su libro
    for p in estado.get("pistas", []):
        e = ex.Espec(**p["espec"])
        if larga.get(e.id) in SOLTAR:
            continue
        out.setdefault(e.id, (e, "pista"))
    return sorted(out.values(), key=lambda x: NIVELES.index(x[1]))


def sesiones_nyse(desde: date, hasta: date) -> list[date]:
    import pandas_market_calendars as mcal
    cal = mcal.get_calendar("NYSE").schedule(start_date=desde, end_date=hasta)
    return [d.date() for d in cal.index]


def _leer_fechas(ruta: Path, clave: str) -> list[date]:
    try:
        return [date.fromisoformat(x) for x in json.loads(ruta.read_text(encoding="utf-8"))[clave]]
    except (OSError, KeyError, ValueError):
        return []


def calendarios_futuros(ses: list[date], raiz: Path = RAIZ) -> dict[str, list[date]]:
    """Calendario de eventos sobre sesiones que incluyen el futuro. Los eventos mecánicos salen de las sesiones
    NYSE; Fed, IPC, empleo y subastas, de los calendarios oficiales guardados (no se inventa ninguna fecha)."""
    ev = ex.calendarios(ses, raiz)
    from probable.calendario import EMPLEO, FOMC, IPC
    macro = raiz / "calibraciones" / "macro_proximas.json"
    ev["fomc"] = ex._en_sesion(sorted(set(FOMC) | set(_leer_fechas(raiz / "calibraciones" / "fomc_proximas.json",
                                                                    "fechas"))), ses)
    ev["ipc"] = ex._exactas(set(IPC) | set(_leer_fechas(macro, "ipc")), ses)
    ev["empleo"] = ex._exactas(set(EMPLEO) | set(_leer_fechas(macro, "empleo")), ses)
    sub = set(ev.get("subasta_larga", []))
    prox = raiz / "salidas" / "subastas_proximas.jsonl"
    if prox.exists():
        for x in prox.read_text(encoding="utf-8").splitlines():
            if x.strip():
                sub.add(date.fromisoformat(json.loads(x)["fecha"]))
    ev["subasta_larga"] = ex._en_sesion(sorted(sub), ses)
    for k in SIN_FECHA_FUTURA:
        ev[k] = []
    return ev


def clave(e: ex.Espec, evento: date) -> str:
    return f"{e.id}@{evento.isoformat()}"


REGLA = 2  # 1: filtro con el cierre de entrada; 2: con el cierre de la sesión anterior (sin mirar el cierre de entrada)


def filtro_en(a: dict, ent: int) -> int:
    """Sesión con la que se evalúa el filtro de una señal anotada, según la regla con que se anotó."""
    return ent - 1 if a.get("regla", 1) >= 2 else ent


def antes_de_entrar(registrada: datetime, entrada: date) -> bool:
    """¿Se anotó antes del cierre de la sesión de entrada (con 30 min de margen)?"""
    limite = datetime.combine(entrada, time(15, 30), NY)
    return registrada < limite


def agendar(cands: list[tuple[ex.Espec, str]], ses: list[date], eventos: dict[str, list[date]], hoy: date,
            ahora: datetime, ya: set[str], horizonte: int = HORIZONTE, momentos: dict[str, list[date]] | None = None) -> list[dict]:
    """Anota las señales cuya ENTRADA (cierre) cae entre hoy y `horizonte` sesiones después, solo si `ahora` es
    antes de ese cierre (una corrida a mano por la tarde no anota la entrada de ese mismo día). `ses` debe llegar
    al menos dos meses más allá de hoy, así el último mes de la lista no corta el fin de mes. `momentos` trae, por idea, los
    días en que se dio su momento del mercado: no tienen fecha futura, se ven con los cierres de hasta ayer."""
    pos = pd.Index(ses)
    h = int(pos.searchsorted(hoy))
    if h >= len(ses):
        return []
    limite = ses[min(h + horizonte, len(ses) - 1)]
    out = []
    for e, nivel in cands:
        for ev in (momentos or {}).get(e.id, []) if e.evento in ex.ESTADOS else eventos.get(e.evento, []):
            if ev not in pos:
                continue
            i = pos.get_loc(ev)
            ent, sal = i + e.desfase - 1, i + e.desfase - 1 + e.dias
            if ent < 0 or sal >= len(ses) or not (hoy <= ses[ent] <= limite) or not antes_de_entrar(ahora, ses[ent]):
                continue
            k = clave(e, ev)
            if k in ya:
                continue
            ya.add(k)
            out.append({"tipo": "anotada", "clave": k, "id": e.id, "nivel": nivel, "espec": asdict(e),
                        "descripcion": e.describir(), "evento_fecha": ev.isoformat(),
                        "entrada": ses[ent].isoformat(), "salida": ses[sal].isoformat(),
                        "registrada": ahora.isoformat(timespec="seconds"), "regla": REGLA})
    return out


def calificar(anotadas: list[dict], calificadas: set[str], m: ex.Mercado) -> list[dict]:
    """Califica lo anotado cuya sesión de salida ya cerró en los datos de `m` (cierres hasta el último día)."""
    pos = pd.Index(m.ses)
    ultimo = m.ses[-1] if m.ses else date.min
    out = []
    for a in anotadas:
        if a["clave"] in calificadas or date.fromisoformat(a["salida"]) > ultimo:
            continue
        e = ex.Espec(**a["espec"])
        ev, ent_f, sal_f = (date.fromisoformat(a[k]) for k in ("evento_fecha", "entrada", "salida"))
        if ev > ultimo:  # sale antes de su evento: espera a que esa sesión exista para ubicarla
            continue
        base = {"tipo": "calificada", "clave": a["clave"], "id": a["id"], "nivel": a["nivel"]}
        if not antes_de_entrar(datetime.fromisoformat(a["registrada"]), ent_f):
            out.append({**base, "resultado": "anulada (se anotó después del cierre de entrada)"})
            continue
        if ev not in pos or ent_f not in pos or sal_f not in pos or not (canastas.miembros(m, e.activo) if canastas.es(e.activo) else e.activo in m.cierres):
            out.append({**base, "resultado": "sin datos"})
            continue
        ent = pos.get_loc(ent_f)
        if pos.get_loc(sal_f) != ent + e.dias or pos.get_loc(ev) + e.desfase - 1 != ent:
            out.append({**base, "resultado": "sesiones distintas a las anotadas"})
            continue
        if not m.condicion("SPY" if canastas.es(e.activo) else e.activo, e.filtro)[filtro_en(a, ent)]:
            out.append({**base, "resultado": "no aplica (el filtro no se cumplía al decidir)"})
            continue
        g = ex.ganancias(m, ex.Espec(**{**a["espec"], "filtro": "ninguno"}), anclas=[ev])
        if g.empty:
            out.append({**base, "resultado": "sin datos"})
            continue
        neto = float(g.iloc[0])
        out.append({**base, "resultado": "acierto" if neto > 0 else "fallo", "neto_pb": round(1e4 * neto, 1)})
    return out


def leer(ruta: Path) -> list[dict]:
    if not ruta.exists():
        return []
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]


def marcador(registros: list[dict]) -> dict:
    """Acierto en sombra por nivel (solo señales con resultado; las abstenciones se cuentan aparte)."""
    anot = {r["clave"]: r for r in registros if r["tipo"] == "anotada"}
    cal = {r["clave"]: r for r in registros if r["tipo"] == "calificada"}
    out = {}
    for nivel in NIVELES:
        cs = [c for k, c in cal.items() if anot.get(k, {}).get("nivel", c["nivel"]) == nivel]
        res = [c for c in cs if c["resultado"] in ("acierto", "fallo")]
        out[nivel] = {"anotadas": sum(1 for a in anot.values() if a["nivel"] == nivel),
                      "calificadas": len(res), "aciertos": sum(c["resultado"] == "acierto" for c in res),
                      "no_aplica": sum(c["resultado"].startswith("no aplica") for c in cs),
                      "anuladas": sum(c["resultado"].startswith("anulada") for c in cs),
                      "media_pb": round(float(np.mean([c["neto_pb"] for c in res])), 1) if res else None}
    out["pendientes"] = sorted((a for k, a in anot.items() if k not in cal), key=lambda a: a["entrada"])
    return out


def seccion(registros: list[dict]) -> str:
    mk = marcador(registros)
    t = ["## Seguimiento en sombra (hacia adelante, sin órdenes)", "",
         ("Cada señal se anota de madrugada, antes de su entrada, con la regla congelada; se califica cuando cierra "
         "la sesión de salida. Hacen falta muchas señales antes de sacar conclusiones."), "",
         "| nivel | anotadas | calificadas | aciertos | no aplica | anuladas | neto medio |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for nivel in NIVELES:
        x = mk[nivel]
        ac = f"{x['aciertos']} ({100 * x['aciertos'] / x['calificadas']:.0f} %)" if x["calificadas"] else "—"
        media = "—" if x["media_pb"] is None else f"{x['media_pb']:+.1f} pb"
        t.append(f"| {nivel} | {x['anotadas']} | {x['calificadas']} | {ac} | {x['no_aplica']} | {x['anuladas']} | {media} |")
    pend = [p for p in mk["pendientes"] if p["nivel"] != "pista"][:10]
    if pend:
        t += ["", "Próximas señales (sin las pistas):", ""]
        t += [f"- {p['entrada']} → {p['salida']} · {p['nivel']}: {p['descripcion']}" for p in pend]
    n_pistas = sum(1 for p in mk["pendientes"] if p["nivel"] == "pista")
    if n_pistas:
        t += ["", f"Además, {n_pistas} señal(es) de pistas abiertas esperando su salida."]
    return "\n".join(t) + "\n"
