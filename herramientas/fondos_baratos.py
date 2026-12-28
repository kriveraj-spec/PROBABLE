"""Fondos cerrados más baratos de lo normal, mes a mes y sin órdenes (protocolo en investigacion/FONDOS_BARATOS.md).

Cada corrida califica los meses que ya terminaron y anota la lista del mes nuevo si todavía no cerró la sesión de entrada.
Uso: uv run python -m herramientas.fondos_baratos CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo, barras, giro
from herramientas.labmm9 import MINIMO, REFERENCIA, fondos
from herramientas.labmm10 import COSTO, QUINTA, baratos, tablas
from probable.adaptador_comparador import calendario_nyse

LIBRO = RAIZ / "calibraciones" / "fondos_baratos.json"
INFORME = RAIZ / "investigacion" / "FONDOS_BARATOS_resultados.md"
NY = ZoneInfo("America/New_York")
ARCHIVO, PRIMERA = date(2026, 12, 15), date(2026, 12, 31)


def mes_nuevo(ses: list[date], ahora: datetime) -> tuple[date, date, date] | None:
    """(señal, entrada, salida) del último fin de mes ya cerrado, si la sesión de entrada no ha cerrado todavía."""
    fines = [i for i in range(len(ses) - 1) if ses[i].month != ses[i + 1].month]
    hoy = ahora.astimezone(NY)
    for i, j in itertools.pairwise(fines):
        senal, entrada = ses[i], ses[i + 1]
        if senal >= PRIMERA and senal < hoy.date() and (hoy.date(), hoy.hour) < (entrada, 16):
            return senal, entrada, ses[j + 1]
    return None


def anotar(precio: pd.DataFrame, valor: pd.DataFrame, senal: date, entrada: date, salida: date, ahora: datetime) -> dict:
    z = baratos(precio, valor, senal)
    if len(z) < MINIMO:
        raise SystemExit(f"Solo {len(z)} fondos con señal al {senal}: no se anota.")
    d = precio.loc[senal] / valor.loc[senal] - 1
    n = int(len(z) * QUINTA)
    return {"anotada": ahora.strftime("%Y-%m-%d %H:%M %Z"), "senal": str(senal), "entrada": str(entrada), "salida": str(salida),
            "baratos": {s: round(100 * float(d[s]), 1) for s in z.index[:n]}, "grupo": sorted(z.index)}


def calificar(mes: dict, antes: list[str], p: pd.DataFrame) -> dict | None:
    """`p` trae los precios de todos los fondos anotados y de MUB. Si falta alguno al entrar, el mes sigue pendiente.
    El fondo que deja de cotizar con la posición abierta vale su último precio."""
    a, b = date.fromisoformat(mes["entrada"]), date.fromisoformat(mes["salida"])
    t = p.reindex(columns=[REFERENCIA, *mes["grupo"]])
    if a not in t.index or b not in t.index or t.loc[a].isna().any() or pd.isna(t.loc[b, REFERENCIA]):
        return None
    t = t.loc[a:b]
    r = t.ffill().iloc[-1] / t.iloc[0] - 1
    mub, r, lista = r[REFERENCIA], r[mes["grupo"]], list(mes["baratos"])
    costo = COSTO * giro(pd.Index(antes), pd.Index(lista))
    return {"contra_grupo_pb": 1e4 * float(r[lista].mean() - r.mean() - costo), "baratos_pb": 1e4 * float(r[lista].mean() - costo),
            "mub_pb": 1e4 * float(mub), "fondos": len(r)}


def texto(libro: list[dict]) -> str:
    t = ["# Fondos cerrados más baratos de lo normal · seguimiento sin órdenes", "",
         "Generado por `herramientas/fondos_baratos.py` con el protocolo de `investigacion/FONDOS_BARATOS.md`. En pb, con costos.", "",
         "| entrada | salida | fondos baratos (distancia al valor) | contra el grupo | solos | MUB |", "|---|---|---|---:|---:|---:|"]
    for m in reversed(libro):
        r = m.get("resultado")
        notas = [f"{r[k]:+.0f}" for k in ("contra_grupo_pb", "baratos_pb", "mub_pb")] if r else ["pendiente"] * 3
        t.append(f"| {m['entrada']} | {m['salida']} | " + ", ".join(f"{s} {x:+.1f} %" for s, x in m["baratos"].items())
                 + " | " + " | ".join(notas) + " |")
    hechos = [m["resultado"]["contra_grupo_pb"] for m in libro if "resultado" in m]
    if hechos:
        t += ["", f"Promedio contra el grupo en {len(hechos)} meses: {sum(hechos) / len(hechos):+.0f} pb. En la historia fue +39."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(NY)
    ses = calendario_nyse(ahora.date() - timedelta(500), ahora.date() + timedelta(70))
    libro = json.loads(LIBRO.read_text(encoding="utf-8")) if LIBRO.exists() else []
    nuevo = mes_nuevo(ses, ahora)
    if nuevo and any(m["senal"] == str(nuevo[0]) for m in libro):
        nuevo = None  # lo anotado no se cambia
    toca = [i for i, m in enumerate(libro) if "resultado" not in m and date.fromisoformat(m["salida"]) < ahora.date()]
    if not nuevo and not toca:
        raise SystemExit("No hay lista por anotar ni mes por calificar.")
    cambios = 0
    for i in toca:
        m = libro[i]
        entrada, salida = date.fromisoformat(m["entrada"]), date.fromisoformat(m["salida"])
        # Los precios se piden por lo anotado, no por lo que Yahoo tenga hoy: Alpaca conserva los fondos que desaparecen.
        r = calificar(m, list(libro[i - 1]["baratos"]) if i else [],
                      barras([REFERENCIA, *m["grupo"]], entrada, salida, entrada, True))
        if r:
            m["resultado"], cambios = r, cambios + 1
        else:
            print(f"Faltan precios del mes que entró el {entrada}: sigue pendiente.")
    if nuevo:
        _, p, v = tablas(fondos(archivo(ARCHIVO)), [d for d in ses if d < ahora.date()], ahora.date())
        ahora = datetime.now(NY)  # la descarga tarda: el límite se mira otra vez al anotar
        if mes_nuevo(ses, ahora) == nuevo:
            libro.append(anotar(p, v, *nuevo, ahora))
            cambios += 1
        else:
            print("La sesión de entrada cerró durante la descarga: no se anota.")
    if not cambios:
        raise SystemExit("Nada que guardar.")
    LIBRO.write_text(json.dumps(libro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(libro), encoding="utf-8")
    print(texto(libro))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
