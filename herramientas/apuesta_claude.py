"""Apuestas de dirección de Claude para la liga en vivo (LAB-42). Claude decide; este módulo solo muestra los datos
ya publicados y registra las apuestas con su hora, rechazando las que lleguen tarde.

  uv run python -m herramientas.apuesta_claude contexto DIARIO.jsonl [APUESTAS.jsonl]
  uv run python -m herramientas.apuesta_claude registrar APUESTAS.json SALIDA.jsonl

APUESTAS.json: lista de {"activo": "SPY", "franja": 5, "dir": 1 | -1 | 0, "nota": "por qué, corto"}."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from herramientas.liga_direccion import FRANJAS, TOLERANCIA, _leer, calificar, externas, tabla
from probable import errores, intradia

AUTOR = "claude"
# Versión de las instrucciones con que Claude apuesta. Se guarda en cada apuesta para comparar antes y después;
# cambiarla cuando cambie la tarea programada o lo que muestra `contexto` (coordinacion/Claude_en_PROBABLE.md).
VERSION = "2-numeros"  # 23-dic-2026: números calculados por código + instrucciones según la guía de Opus 5.6


def inicio_de(fecha: str, franja: int) -> pd.Timestamp:
    return pd.Timestamp(f"{fecha} 09:30", tz=intradia.ZONA) + franja * intradia.VELA


def abiertas(ahora: pd.Timestamp, fecha: str) -> list[int]:
    """Decisiones de hoy que todavía aceptan apuesta (hasta 30 min después del cierre de su vela)."""
    return [f for f in FRANJAS if ahora <= inicio_de(fecha, f) + intradia.VELA + TOLERANCIA]


APUESTAS = Path(__file__).resolve().parents[1] / "salidas" / "apuestas_direccion.jsonl"


def previas() -> list[dict]:
    """Apuestas anteriores: el archivo local o, si no está (la tarea diaria corre en un clon limpio), la rama
    `apuestas-direccion` del repositorio (solo lectura)."""
    if APUESTAS.exists():
        return _leer(APUESTAS)
    import subprocess
    try:
        subprocess.run(["git", "fetch", "-q", "origin", "apuestas-direccion"], cwd=APUESTAS.parents[1], timeout=60,
                       check=True, capture_output=True)
        txt = subprocess.run(["git", "show", "FETCH_HEAD:salidas/apuestas_direccion.jsonl"], cwd=APUESTAS.parents[1],
                             timeout=60, check=True, capture_output=True, text=True).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [json.loads(x) for x in txt.splitlines() if x.strip()]


META_ACIERTO = 55.0  # meta de Rivera (22-dic-2026): subir el % de acierto; se mide solo en apuestas ya calificadas


def objetivo(t: pd.DataFrame, apuestas: list[dict]) -> list[str]:
    """Meta explícita de acierto (pedido de Rivera, 22-dic): marcador, sesgo y cómo apostar para subirlo sin trampas.
    Pasar (0) no cuenta ni a favor ni en contra: el acierto se mide sobre las apuestas sube/baja."""
    d, _ = externas(t, apuestas, AUTOR)
    c = calificar(t, d)
    L = ["", f"== OBJETIVO: subir tu % de acierto (meta {META_ACIERTO:.0f} % en las últimas 100 apuestas) =="]
    if not c.get("apuestas"):
        return [*L, "Aún sin apuestas calificadas.", ""]
    ult = d[d.isin((-1, 1))].tail(100)
    c100 = calificar(t, d.where(d.index.isin(ult.index), 0))
    L.append(f"Total: {c['acierto_%']:.0f} % en {c['apuestas']} apuestas (dijiste sube el {c['sube_%']:.0f} %). "
             f"Últimas {c100['apuestas']}: {c100['acierto_%']:.0f} %.")
    L += ["Cómo subirlo (sin mirar el futuro):",
          "- Apuesta POCO: solo cuando al menos 2 motivos concretos y distintos apuntan al mismo lado; si no, 0 (pasar).",
          "- Sigue la dirección del día del índice: en LAB-67/68 la tendencia dentro del día solo aparece en SPY/QQQ/XLK.",
          "- No digas sube por costumbre: a 2 h el mercado sube ~50 % de las veces."]
    if c["sube_%"] > 60:
        L.append(f"- Hoy equilibra: llevas {c['sube_%']:.0f} % de «sube». Un «sube» necesita un motivo anotado en «nota».")
    return [*L, ""]


def aprendido(t: pd.DataFrame, apuestas: list[dict]) -> list[str]:
    """Diagnóstico de las apuestas previas de Claude y las reglas que salen de él (memoria de errores)."""
    d, _ = externas(t, apuestas, AUTOR)
    if not (d != 0).any():
        return []
    dg = errores.diagnosticar(t.assign(dir=d, contexto=errores.contexto_dia(t)))
    reglas = errores.reglas_para_claude(dg)
    return ["", "== Lo que tus apuestas anteriores enseñan (léelo antes de apostar) ==", errores.texto(dg, "Tus apuestas"),
            *(["Reglas para hoy:", *[f"- {r}" for r in reglas]] if reglas else []),
            "Anota en «nota» qué regla seguiste o por qué la rompes.", ""]


def numeros(t: pd.DataFrame, hoy: str) -> pd.DataFrame:
    """Lo que antes había que calcular de cabeza sobre la lista de cierres, en %: movimiento de hoy, última hora y dos
    horas, parte del rango de hoy (0 = mínimo, 100 = máximo), diferencia con SPY y cuánto recorrió de la
    banda pronosticada hace 2 h. Solo usa cierres de velas ya publicadas en `t`; donde falta historia queda NaN."""
    filas = {}
    for a, x in t.loc[t.fecha == hoy].groupby("activo"):
        c = x.set_index("franja").cierre.astype(float).dropna().sort_index()
        if c.empty:
            continue
        u = c.index[-1]
        cambio = lambda k, c=c, u=u: 100 * (c[u] / c[u - k] - 1) if u - k in c.index else float("nan")
        ancho = c.max() - c.min()
        fila = x.loc[x.franja == u].iloc[0]
        dos = cambio(8)
        # La banda de una vela mide las 2 h SIGUIENTES a su cierre: para lo ya recorrido vale la de hace 2 h.
        antes = x.loc[x.franja == u - 8, ["p05", "p95"]].dropna()
        tope = 100 * float(antes.p95.iloc[0] if dos > 0 else -antes.p05.iloc[0]) if len(antes) else float("nan")
        previo = t.loc[(t.activo == a) & (t.fecha < hoy)].sort_values("inicio").cierre.astype(float).dropna()
        filas[a] = {"hasta": f"{fila.inicio + intradia.VELA:%H:%M}", "previo": 100 * (c[u] / previo.iloc[-1] - 1) if len(previo) else float("nan"),
                    "hoy": 100 * (c[u] / c.iloc[0] - 1), "1h": cambio(4),
                    "2h": dos, "rango": 100 * (c[u] - c.min()) / ancho if ancho > 0 else float("nan"),
                    "2h/banda": abs(dos) / tope if tope > 0 else float("nan")}
    n = pd.DataFrame.from_dict(filas, orient="index", columns=["hasta", "previo", "hoy", "1h", "2h", "rango", "2h/banda"])
    # Solo se compara con SPY si los dos llegan hasta la misma vela.
    n["hoy-SPY"] = (n.hoy - n.hoy["SPY"]).where(n.hasta == n.hasta["SPY"]) if "SPY" in n.index else float("nan")
    return n


def tabla_numeros(n: pd.DataFrame) -> list[str]:
    if n.empty:
        return []
    def f(v: float, d: str) -> str:
        return "—" if pd.isna(v) else format(v, d)
    L = ["", "== Números de hoy, ya calculados (en %; úsalos en vez de calcular sobre los cierres) ==",
         ("previo = desde el último cierre del diario en la sesión anterior (incluye el salto de la noche). "
          "hoy = desde el cierre de la primera vela. rango = lugar entre el mínimo (0) y el máximo (100) de hoy. "
         "2h/banda = parte que recorrió de la banda pronosticada hace 2 h (1 = llegó al borde)."),
         "| activo | hasta | previo | hoy | última hora | últimas 2 h | hoy menos SPY | rango | 2h/banda |", "|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {a} | {x.hasta} | {f(x.previo, '+.2f')} | {f(x.hoy, '+.2f')} | {f(x['1h'], '+.2f')} | {f(x['2h'], '+.2f')} | {f(x['hoy-SPY'], '+.2f')} | "
          f"{f(x.rango, '.0f')} | {f(x['2h/banda'], '.2f')} |" for a, x in n.iterrows()]
    return [*L, ""]


def por_version(t: pd.DataFrame, apuestas: list[dict]) -> list[str]:
    """Acierto con cada versión de las instrucciones: dice si el último cambio ayudó."""
    mias = [x for x in apuestas if x.get("autor") == AUTOR]
    versiones = list(dict.fromkeys(str(x.get("version", "1")) for x in mias))
    if len(versiones) < 2:
        return []
    partes = []
    for v in versiones:
        c = calificar(t, externas(t, [x for x in mias if str(x.get("version", "1")) == v], AUTOR)[0])
        partes.append(f"versión {v}: {c['acierto_%']:.0f} % en {c['apuestas']}" if c.get("apuestas") else f"versión {v}: sin calificar")
    return ["Acierto por versión de las instrucciones: " + "; ".join(partes) + "."]


def contexto(diario: list[dict], ahora: pd.Timestamp, apuestas: list[dict] | None = None) -> str:
    t = tabla(diario)
    if t.empty:
        return "Diario vacío: no apostar."
    hoy = str(ahora.tz_convert(intradia.ZONA).date())
    lineas = [(f"Ahora: {ahora.tz_convert(intradia.ZONA):%Y-%m-%d %H:%M} NY. Decisiones abiertas hoy (franja → vela que "
              f"cierra): {', '.join(f'{f} → {inicio_de(hoy, f) + intradia.VELA:%H:%M}' for f in abiertas(ahora, hoy)) or 'ninguna'}.")]
    if hoy not in set(t.fecha):
        lineas.append("Hoy no hay velas en el diario (mercado cerrado o aún sin datos): no apostar.")
    previas_ = apuestas if apuestas is not None else previas()
    lineas += objetivo(t, previas_)
    lineas += por_version(t, previas_)
    lineas += aprendido(t, previas_)
    lineas += tabla_numeros(numeros(t, hoy))
    if hoy in set(t.fecha):
        spy = t.loc[(t.activo == "SPY") & (t.fecha == hoy)].sort_values("inicio")
        if len(spy) > 1:
            mov = spy.cierre.iloc[-1] / spy.cierre.iloc[0] - 1
            lineas.append(f"Hoy SPY va {100 * mov:+.2f} % desde la primera vela: {'en BAJA' if mov <= 0 else 'en alza'}.")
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
        nuevas.append({"autor": AUTOR, "activo": x["activo"], "inicio": str(i), "franja": f, "dir": d, "version": VERSION,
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
        apuestas = _leer(Path(sys.argv[3])) if len(sys.argv) > 3 else None
        print(contexto(_leer(Path(sys.argv[2])), ahora, apuestas))
    else:
        n, rech = registrar(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]), ahora)
        print(f"Registradas {n} apuestas." + ("".join(f"\n  rechazada: {r}" for r in rech)))


if __name__ == "__main__":
    main()
