"""Escribe la situación del momento (qué hacer, activo por activo) en coordinacion/Situacion.md y
agrega las alertas nuevas a salidas/alertas.jsonl. Solo lee la cuenta paper; nunca manda órdenes.
Corre en la nube después de cada revisión (paper.yml) y se puede correr a mano.
Uso: uv run python -m herramientas.situacion"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta

from herramientas import cuenta_paper as cp
from herramientas import intradia_vivo, paper_intradia
from herramientas import pronostico_diario as pdx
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
    """La corrida diaria de paper.yml es a las 21:30 UTC de lunes a viernes."""
    t = ahora.replace(hour=21, minute=30, second=0, microsecond=0)
    while t <= ahora or t.weekday() >= 5:
        t += timedelta(days=1)
    return t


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
    lineas, avisos = si.evaluar(ahora, posiciones, cp.leer_libros(), paper_intradia.leer(), p1, p2, pendientes,
                                proxima_diaria(ahora), corrida, VIGILADOS)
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
    texto = si.redactar(ahora, lineas, avisos, nuevas)
    SALIDA.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
