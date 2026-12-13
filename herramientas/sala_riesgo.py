"""Revisión local de aperturas de dos horas y autocrítica de F1, sin cotizaciones ni red."""

import argparse
import json
import math
import sqlite3
from pathlib import Path

import pandas as pd

from herramientas.auditar_lab1 import RAIZ, guardar, sha
from herramientas.consultar_f1 import resultados, verificado
from herramientas.integridad_sip import UNIVERSO
from probable.diario_experimentos import huella
from probable.memoria_f1 import calendario
from probable.revision_rango import revisar

PLANTILLA = Path(__file__).with_name("sala_riesgo.html")
FUENTES = (
    "investigacion/Revision_rango_F1.md",
    "probable/revision_rango.py",
    "probable/memoria_f1.py",
    "probable/diario_experimentos.py",
    "herramientas/consultar_f1.py",
    "herramientas/sala_riesgo.py",
)


def historia(diario):
    """Recupera una sola versión y verifica su cronología, incluidos los cierres cortos."""
    registros = diario.db.execute(
        "SELECT dia,apertura,sesiones,reciente,acumulada,estado,disponible,fallos,ventanas "
        "FROM aperturas LEFT JOIN cierres USING(activo,version,dia) "
        "WHERE activo=? AND version=? ORDER BY dia",
        diario.serie,
    ).fetchall()
    if [r[0] for r in registros] != list(calendario()):
        raise ValueError("El diario no cubre el calendario de diseño")
    filas = []
    previo = None
    for i, (dia, hora, n, p, a, estado, disponible, k, v) in enumerate(registros):
        apertura, cierre, ventanas = calendario()[dia]
        t = pd.Timestamp(disponible)
        if (
            n != i
            or pd.Timestamp(hora) != apertura
            or ventanas != v
            or pd.isna(t)
            or t.tzinfo is None
            or t < cierre
            or (previo is not None and previo > apertura)
        ):
            raise ValueError("Sesión incompleta o cierre no disponible al abrir")
        esperado = "calentamiento" if i < 20 else "cautela" if p >= 0.15 else "seguimiento"
        if estado != esperado:
            raise ValueError("Estado incompatible con la estimación de apertura")
        filas.append({"dia": dia, "reciente": p, "acumulada": a, "fallos": k, "ventanas": v})
        previo = t
    return filas


def secuencia(filas):
    """Las métricas de apertura solo ven el prefijo cerrado. Los cierres se entregan aparte."""
    aperturas, cierres = [], []
    for i, fila in enumerate(filas):
        anterior = revisar(filas[:i])
        ultimas = revisar(filas[max(0, i - 20) : i])["delta_brier"]
        omision = anterior["sin_bloque"]
        aperturas.append(
            {
                "p": fila["reciente"],
                "a": fila["acumulada"],
                "dn": anterior["delta_brier"]["nominal"],
                "da": anterior["delta_brier"]["acumulada"],
                "dn20": ultimas["nominal"],
                "da20": ultimas["acumulada"],
                "bloques": omision["bloques"],
                "favorables": omision["mejora_ambos"],
                "reves": omision["primer_reves"],
            }
        )
        cierres.append(fila["fallos"])
    return {"aperturas": aperturas, "cierres": cierres}


def construir(ruta, informe, con_panel=True):
    original = resultados(informe)
    datos = original["activos"]
    if not datos or not set(datos).issubset(UNIVERSO):
        raise ValueError("Universo de instrumentos inválido")
    resumen = {
        "sha_resultado_f1": huella(original),
        "fuentes": {f: sha(RAIZ / f) for f in FUENTES},
        "activos": {},
        "excluidos": sorted(set(UNIVERSO) - set(datos)),
    }
    sesiones = [
        {
            "dia": dia,
            "hora": inicio.tz_convert("America/Lima").strftime("%H:%M"),
            "fin": fin.tz_convert("America/Lima").strftime("%H:%M"),
            "ventanas": n,
        }
        for dia, (inicio, fin, n) in calendario().items()
    ]
    panel = {"sesiones": sesiones, "series": {}, "excluidos": resumen["excluidos"]}
    for activo, meta in sorted(datos.items()):
        with verificado(ruta, original, activo) as diario:
            filas = historia(diario)
        total = revisar(filas)
        if (
            total["por_estado"]["cautela"]["sesiones"] != meta["total"]["cautelas"]
            or total["ventanas"] != meta["ventanas"]
            or not all(
                math.isclose(v, meta["total"]["brier"][m], rel_tol=0, abs_tol=1e-14)
                for m, v in total["brier"].items()
            )
        ):
            raise ValueError(f"{activo} no reproduce la referencia F1")
        resumen["activos"][activo] = total
        if con_panel:
            panel["series"][activo] = secuencia(filas)
    return panel, {**resumen, "sha_revision": huella(resumen)}


def renderizar(panel):
    # La plantilla es local. Evitar que un valor se interprete como cierre de script.
    carga = json.dumps(panel, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return PLANTILLA.read_text(encoding="utf-8").replace(
        "__DATOS_F1__", carga.replace("<", r"\u003c")
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--diario", type=Path, default=RAIZ / "salidas/f1/memoria_f1.sqlite")
    p.add_argument("--informe", type=Path, default=RAIZ / "coordinacion/F1_16.json")
    p.add_argument("--salida", type=Path, help="HTML privado dentro de salidas/")
    p.add_argument("--resumen", type=Path, help="Solo agregados por activo")
    p.add_argument("--verificar", type=Path, help="Revisión agregada para comparar")
    args = p.parse_args()
    if not (args.salida or args.resumen or args.verificar):
        args.salida = RAIZ / "salidas/sala_riesgo.html"
    if args.salida and (
        not args.salida.resolve().is_relative_to((RAIZ / "salidas").resolve())
        or args.salida.suffix.lower() != ".html"
    ):
        p.error("El panel contiene el diario de diseño. Guardarlo en salidas/ como HTML.")
    for destino in (args.salida, args.resumen):
        if destino and destino.exists():
            p.error(f"El archivo ya existe. Elija otro nombre para {destino.name}")
    try:
        panel, resumen = construir(args.diario, args.informe, bool(args.salida))
        if args.verificar and resumen != json.loads(args.verificar.read_text(encoding="utf-8")):
            raise ValueError("La revisión difiere de la referencia")
        if args.resumen:
            guardar(args.resumen, resumen)
        if args.salida:
            texto = renderizar(panel)
            args.salida.parent.mkdir(parents=True, exist_ok=True)
            with args.salida.open("x", encoding="utf-8", newline="\n") as f:
                f.write(texto)
            print(args.salida)
    except (ValueError, OSError, sqlite3.Error, KeyError) as exc:
        p.error(f"{exc}. Compruebe la réplica y su diario local.")
    print("Revisión descriptiva", resumen["sha_revision"])


if __name__ == "__main__":
    main()
