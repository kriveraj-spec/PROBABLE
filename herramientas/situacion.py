"""Escribe la situación del momento (qué hacer, activo por activo) en coordinacion/Situacion.md y
agrega las alertas nuevas a salidas/alertas.jsonl. Solo lee la cuenta paper; nunca manda órdenes.
Corre en la nube después de cada revisión (paper.yml) y se puede correr a mano.
Uso: uv run python -m herramientas.situacion"""

from __future__ import annotations

import json
import sys
from datetime import UTC, date, datetime, timedelta

from herramientas import cuenta_paper as cp
from herramientas import (
    intradia_vivo,
    paper_base,
    paper_fomc,
    paper_intradia,
    paper_rebalanceo,
    paper_relleno,
    paper_subastas,
)
from herramientas import pronostico_diario as pdx
from probable import calendario
from probable import situacion as si

SALIDA = cp.RAIZ / "coordinacion" / "Situacion.md"
ALERTAS = cp.RAIZ / "salidas" / "alertas.jsonl"
VIGILADOS = list(pdx.ACTIVOS)


def ultimos(diario: list[dict], clave: str, filtro=lambda p: True) -> dict[str, dict]:
    salida: dict[str, dict] = {}
    for p in diario:
        if filtro(p) and (p["activo"] not in salida or p[clave] >= salida[p["activo"]][clave]):
            salida[p["activo"]] = p
    return salida


def proxima_diaria(ahora: datetime) -> datetime:
    """La corrida diaria de paper.yml la lanza cron-job.org a las 18:15 de Nueva York, de lunes a viernes."""
    t = ahora.astimezone(paper_intradia.NY).replace(hour=18, minute=15, second=0, microsecond=0)
    while t <= ahora or t.weekday() >= 5:
        t += timedelta(days=1)
    return t.astimezone(UTC)


def linea_liga() -> str:
    """Una línea honesta sobre dirección: qué dice la liga en vivo (LAB-42) y si alguien ya es candidato."""
    ruta = cp.RAIZ / "salidas" / "liga_direccion.json"
    if not ruta.exists():
        return ""
    liga = json.loads(ruta.read_text(encoding="utf-8"))
    cand = [n for n, r in liga.items() if r.get("candidato")]
    otros = [(n, r) for n, r in liga.items() if r.get("apuestas") and not n.startswith("siempre sube")]
    detalle = "; ".join(f"{n}: {r['acierto_%']:.0f} % de acierto en {r['apuestas']} apuestas, "
                        f"{r['sobre_deriva_pb']:+.1f} pb sobre «siempre sube»" for n, r in otros)
    estado = (f"candidato a revisión: {', '.join(cand)}" if cand else
              "ninguna señal de dirección validada; no se apuesta a la dirección")
    return f"\n**Dirección (liga en vivo, LAB-42):** {estado}." + (f" {detalle}." if detalle else "") + "\n"


def _fomc_como_horas() -> list[dict]:
    """Las operaciones de la deriva previa a la Fed se muestran como posiciones de horas (vencen al día siguiente)."""
    return [o | {"vence": datetime.combine(date.fromisoformat(o["salida_prevista"]), paper_fomc.SALIDA,
                                           paper_fomc.NY).isoformat()} for o in paper_fomc.leer()
            if o.get("entrada_id") and "salida_id" not in o]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    cli = cp.cliente_paper()
    reloj = cli.get_clock()
    posiciones = {p.symbol: {"cantidad": float(p.qty), "precio": float(p.current_price or 0) or None,
                             "cierre_previo": float(p.lastday_price or 0) or None}
                  for p in cli.get_all_positions()}
    pendientes = {o.symbol for o in cli.get_orders() if str(o.client_order_id or "").startswith("probable-")}
    corrida = ahora + timedelta(minutes=30) if reloj.is_open else reloj.next_open.astimezone(UTC)
    p1 = ultimos(pdx.leer_diario(), "fecha", lambda p: p["h"] == 1)
    diario_2h = ([json.loads(x) for x in intradia_vivo.DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()]
                 if intradia_vivo.DIARIO.exists() else [])
    p2 = intradia_vivo.vigentes(diario_2h, ahora)
    ultimos_2h = ultimos(diario_2h, "inicio")
    bloqueados = {a for a, p in ultimos_2h.items() if intradia_vivo._bloqueado(p, ahora) and a not in p2}
    libros = cp.leer_libros()
    # Cortos de evento (TLT antes de las subastas, LAB-50): no son de los libros diarios ni de horas; se apartan
    # para que la conciliación no los tome por descuadre y se informan aparte.
    cortos = paper_subastas.abiertas()
    # La base de PROBABLE real (SPY siempre invertido) y los pares de fin de mes tampoco son de los libros diarios.
    # El relleno (VOO) es un libro aparte: no hay pronóstico ni decisión por ese símbolo.
    relleno = posiciones.pop(paper_relleno.SIMBOLO, None) if paper_relleno.leer() else None
    apartadas = [cortos, paper_base.abiertas(), paper_rebalanceo.abiertas()]
    for grupo in apartadas:
        for s, q in grupo.items():
            if s in posiciones:
                posiciones[s] = posiciones[s] | {"cantidad": posiciones[s]["cantidad"] - q}
    lineas, avisos = si.evaluar(ahora, posiciones, libros, paper_intradia.leer() + _fomc_como_horas(), p1, p2, pendientes,
                                proxima_diaria(ahora), corrida, VIGILADOS, bloqueados)
    p5 = ultimos(pdx.leer_diario(), "fecha", lambda p: p["h"] == 5)
    precios = {s: d["cierre_previo"] or d["precio"] for s, d in posiciones.items() if d["cierre_previo"] or d["precio"]}
    for s, p in p5.items():
        precios.setdefault(s, p["cierre"])
    lineas = si.del_agente(libros.get("agente"), p5, p1, precios, avisos, proxima_diaria(ahora),
                           {s: d["precio"] for s, d in posiciones.items() if d["precio"]}) + lineas
    aviso = paper_intradia.aviso_latidos(ahora.astimezone(paper_intradia.NY).date().isoformat())
    if aviso:
        avisos.append(aviso)
    if relleno:
        avisos.append(f"El dinero que ningún libro usa está en VOO ({relleno['cantidad']:g} acciones, simulación); se vende cuando otro libro lo pide.")
    for s, q in cortos.items():
        avisos.append(f"Posición de evento abierta (simulación): {s} en corto {-q:g} acciones antes de la subasta del Tesoro "
                      "(libro subastas_previa o su placebo); se recompra al cierre del día de la subasta.")
    fed = calendario.aviso_fomc(ahora)
    if fed:
        avisos.append(fed)
    previas: dict[str, str] = {}
    if ALERTAS.exists():
        for x in ALERTAS.read_text(encoding="utf-8").splitlines():
            if x.strip():
                a = json.loads(x)
                previas[f"{a['origen']}|{a['activo']}"] = a["clave"]
    nuevas = si.nuevas(lineas, previas)
    ALERTAS.parent.mkdir(exist_ok=True)
    with ALERTAS.open("a", encoding="utf-8") as f:
        for x in nuevas:
            f.write(json.dumps({"hora_utc": ahora.isoformat(), "hora_lima": si.lima(ahora), "clave": x.clave(),
                                **si.a_dict(x)}, ensure_ascii=False) + "\n")
    texto = si.redactar(ahora, lineas, avisos, nuevas, si.marcador(diario_2h)) + linea_liga()
    SALIDA.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
