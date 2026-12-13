"""Apuestas de dirección de Claude para la liga en vivo (LAB-42). Claude decide; este módulo solo muestra los datos
ya publicados y registra las apuestas con su hora, rechazando las que lleguen tarde.

  uv run python -m herramientas.apuesta_claude contexto DIARIO.jsonl
  uv run python -m herramientas.apuesta_claude registrar APUESTAS.json SALIDA.jsonl

APUESTAS.json: lista de {"activo": "SPY", "franja": 5, "dir": 1 | -1 | 0, "nota": "por qué, corto"}."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from herramientas.liga_direccion import FRANJAS, TOLERANCIA, _leer, tabla
from probable import intradia

AUTOR = "claude"


def inicio_de(fecha: str, franja: int) -> pd.Timestamp:
    return pd.Timestamp(f"{fecha} 09:30", tz=intradia.ZONA) + franja * intradia.VELA


def abiertas(ahora: pd.Timestamp, fecha: str) -> list[int]:
    """Decisiones de hoy que todavía aceptan apuesta (hasta 30 min después del cierre de su vela)."""
    return [f for f in FRANJAS if ahora <= inicio_de(fecha, f) + intradia.VELA + TOLERANCIA]


def contexto(diario: list[dict], ahora: pd.Timestamp) -> str:
    t = tabla(diario)
    if t.empty:
        return "Diario vacío: no apostar."
    hoy = str(ahora.tz_convert(intradia.ZONA).date())
    lineas = [(f"Ahora: {ahora.tz_convert(intradia.ZONA):%Y-%m-%d %H:%M} NY. Decisiones abiertas hoy (franja → vela que "
              f"cierra): {', '.join(f'{f} → {inicio_de(hoy, f) + intradia.VELA:%H:%M}' for f in abiertas(ahora, hoy)) or 'ninguna'}.")]
    if hoy not in set(t.fecha):
        lineas.append("Hoy no hay velas en el diario (mercado cerrado o aún sin datos): no apostar.")
    fechas = sorted(set(t.fecha))[-4:]
    for a, x in t.loc[t.fecha.isin(fechas)].groupby("activo"):
        partes = []
        for f, d in x.groupby("fecha"):
            cierres = [str(round(c, 2)) for c in d.sort_values("inicio").cierre]
            partes.append(f"{f}: " + " ".join(cierres))
        u = x.sort_values("inicio").iloc[-1]
        banda = (f"banda 2 h vigente {100 * u.p05:+.2f} % a {100 * u.p95:+.2f} %"
                 if pd.notna(u.p05) and pd.notna(u.p95) else "sin banda")
        lineas.append(f"\n{a} (última vela {u.inicio:%m-%d %H:%M}, {banda}). Cierres de 15 min:\n  " + "\n  ".join(partes))
    return "\n".join(lineas)


def registrar(apuestas: list[dict], salida: Path, ahora: pd.Timestamp) -> tuple[int, list[str]]:
    hoy = str(ahora.tz_convert(intradia.ZONA).date())
    previas = {(x["autor"], x["activo"], x["inicio"]) for x in _leer(salida)}
    nuevas, rechazos = [], []
    for x in apuestas:
        f, d = int(x["franja"]), int(x["dir"])
        i = inicio_de(hoy, f)
        clave = (AUTOR, x["activo"], str(i))
        if f not in abiertas(ahora, hoy) or d not in (1, -1, 0) or clave in previas:
            rechazos.append(f"{x['activo']} franja {f}: tarde, inválida o repetida")
            continue
        nuevas.append({"autor": AUTOR, "activo": x["activo"], "inicio": str(i), "franja": f, "dir": d,
                       "nota": str(x.get("nota", ""))[:200], "hecho_en": ahora.isoformat()})
        previas.add(clave)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("a", encoding="utf-8") as h:
        for n in nuevas:
            h.write(json.dumps(n, ensure_ascii=False) + "\n")
    return len(nuevas), rechazos


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = pd.Timestamp(datetime.now(UTC))
    if sys.argv[1] == "contexto":
        print(contexto(_leer(Path(sys.argv[2])), ahora))
    else:
        n, rech = registrar(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]), ahora)
        print(f"Registradas {n} apuestas." + ("".join(f"\n  rechazada: {r}" for r in rech)))


if __name__ == "__main__":
    main()
