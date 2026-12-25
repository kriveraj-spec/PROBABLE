"""Primera noche de #233 con el motor original aislado y cierres externos 2016–24.

Desde la raíz del repositorio, con los commits de origin/experimentador disponibles.
Sólo --descargar habilita las consultas públicas. No se invoca al cliente de Alpaca.
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
import pandas_market_calendars as mcal

import probable
from herramientas import flujo_etf_externos as fuente
from herramientas.lab39 import costo

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "replica233"
CODIGO = "5b8a795981688721c6f50c1b3bae88580bbd0a32"
PRE = "51f73ca0a3e42e09ee516019cda5f7b3f4a1bcb9"
POST = "5ac45bad4c0c319dc9af0077d7405e0aa1410f90"
ARCHIVOS = (
    "probable/experimentador.py",
    "herramientas/experimentador.py",
    "probable/dias.py",
    "probable/mente.py",
    "coordinacion/contexto/lecciones.md",
    "coordinacion/contexto/errores.json",
    "coordinacion/registro_hipotesis.json",
    "investigacion/flujo_anuncios_tesoro.csv",
    "investigacion/flujo_fomc.csv",
    "investigacion/flujo_fechas_publicas.csv",
)


def _git(*args):
    return subprocess.check_output(["git", *args], cwd=RAIZ)


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {nombre: mod}):
        spec.loader.exec_module(mod)
    return mod


def _universo(archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    nodo = next(
        n for n in arbol.body if isinstance(n, ast.Assign) and n.targets[0].id == "UNIVERSO"
    )
    return tuple(ast.literal_eval(nodo.value))


def _calendario(raiz, nombre):
    with (raiz / "investigacion" / f"flujo_{nombre}.csv").open(encoding="utf8") as f:
        d = [date.fromisoformat(x["fecha"]) for x in csv.DictReader(f)]
    if not all(2016 <= t.year <= 2024 for t in d):
        raise ValueError("Fecha fuera de la réplica")
    return d


def serie(path, sesiones):
    fechas = pd.read_csv(path, usecols=["fecha"])["fecha"].tolist()
    if not fechas or fechas != sorted(set(fechas)) or not set(fechas) <= sesiones:
        raise ValueError("Fecha externa, duplicada o desordenada")
    x = pd.read_csv(path, usecols=["fecha", "close"], index_col="fecha")["close"]
    if not all(math.isfinite(v) and v > 0 for v in x):
        raise ValueError("Cierre inválido")
    return x


def _cierres(activos, descargar):
    carpeta = SALIDA / "series"
    carpeta.mkdir(exist_ok=True, parents=True)
    idx = mcal.get_calendar("NYSE").schedule("2016-01-01", "2024-12-31").index
    fechas = set(idx.strftime("%Y-%m-%d"))
    if descargar:
        with patch.object(fuente, "ACTIVOS", activos), ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda a: fuente.guardar(a, carpeta, fechas), activos))
    precios = pd.DataFrame({a: serie(carpeta / f"{a}.csv", fechas) for a in activos})
    precios = precios.reindex(idx.strftime("%Y-%m-%d"))
    precios.index = idx.date
    return precios


def contrastar(registros, originales):
    if [x["id"] for x in registros] != [x["id"] for x in originales]:
        raise ValueError("Cambió la identidad o el orden de la tanda")
    filas = []
    for nuevo, anterior in zip(registros, originales, strict=True):
        fila = {"id": nuevo["id"]}
        for nombre, r in (("sip", anterior), ("externo", nuevo)):
            for t in ("diseno", "verificacion"):
                for metrica in ("n", "media_pb", "acierto", "acierto_base", "p"):
                    fila[f"{nombre}_{t}_{metrica}"] = (r[t] or {}).get(metrica)
            fila[nombre + "_veredicto"] = r["veredicto"]
        filas.append(fila)
    return pd.DataFrame(filas)


def diagnostico(registros, mercado, avisos):
    """Cuenta ventanas sin modificar resultados ni mover la fecha de entrada."""
    pos = {d: i for i, d in enumerate(mercado.ses)}
    cruce_diseno = set()
    cruce_juicio = set()
    mismo_cierre = 0
    subastas = []
    for r in registros:
        e = r["espec"]
        sigue = e["modo"] in ("sigue5", "revierte5")
        mismo_cierre += sigue
        for t in mercado.eventos[e["evento"]]:
            a = pos[t] + e["desfase"] - 1
            b = a + e["dias"]
            if a < 5 or b >= len(pos):
                continue
            entra = mercado.ses[a]
            sale = mercado.ses[b]
            if t.year <= 2021 < sale.year:
                cruce_diseno.add(r["id"])
            if entra.year <= 2021 < t.year:
                cruce_juicio.add(r["id"])
            if r["id"] == "X-76307e4cd3":
                subastas.append(
                    {
                        "ancla": t,
                        "entrada": entra,
                        "salida": sale,
                        "aviso": avisos[t],
                        "dias": set(range(a + 1, b + 1)),
                    }
                )
    out = {
        "mismo_cierre": mismo_cierre,
        "cruce_diseno": len(cruce_diseno),
        "cruce_juicio": len(cruce_juicio),
    }
    for tramo, diseno in (("diseno", True), ("juicio", False)):
        grupo = [z for z in subastas if (z["ancla"].year <= 2021) == diseno]
        out[tramo] = {
            "n": len(grupo),
            "aviso_posterior": sum(x["aviso"] > x["entrada"] for x in grupo),
            "aviso_mismo_dia": sum(x["aviso"] == x["entrada"] for x in grupo),
            "dias_distintos": len(set().union(*(z["dias"] for z in grupo))),
            "dias_brutos": sum(len(z["dias"]) for z in grupo),
        }
    return out


def replicar(temp, descargar):
    # Las únicas fuentes ejecutables históricas son las del commit fijo de #233.
    with zipfile.ZipFile(BytesIO(_git("archive", "--format=zip", CODIGO, *ARCHIVOS))) as z:
        for ruta in ARCHIVOS:
            z.extract(ruta, temp)
    pre = json.loads(_git("show", f"{PRE}:salidas/experimentos_preregistro.json"))
    cuando = datetime.fromisoformat(pre["preregistrado"])
    activos = _universo(temp / "probable/dias.py")
    ex = _modulo("experimento233", temp / "probable/experimentador.py")
    mente = _modulo("mente233", temp / "probable/mente.py")
    with patch.object(probable, "experimentador", ex, create=True):
        cli = _modulo("cli233", temp / "herramientas/experimentador.py")
    with (
        patch.object(probable, "dias", SimpleNamespace(UNIVERSO=activos), create=True),
        patch.object(probable, "mente", mente, create=True),
    ):
        regs = cli.preregistrar(len(pre["tanda"]), cuando)
    if [r["espec"] for r in regs] != [r["espec"] for r in pre["tanda"]]:
        raise ValueError("No se reprodujo la selección")
    print(
        "Registros enteros iguales",
        sum(a == b for a, b in zip(regs, pre["tanda"], strict=True)),
        flush=True,
    )
    # Únicamente calendarios dentro de la ventana. Evita las fechas externas del fichero original.
    (temp / "calibraciones").mkdir()
    avisos = _calendario(temp, "anuncios_tesoro")
    (temp / "calibraciones/subastas_tesoro.json").write_text(
        json.dumps({"fechas": [str(x) for x in avisos]}), encoding="utf8"
    )
    c = _cierres(activos, descargar)
    print("Dimensiones", c.shape, "huecos", int(c.isna().sum().sum()), flush=True)
    print("SHA-256 matriz", hashlib.sha256(c.to_csv(lineterminator="\n").encode()).hexdigest())
    fed = SimpleNamespace(FOMC=_calendario(temp, "fomc"))
    with patch.dict(sys.modules, {"probable.calendario": fed}):
        m = ex.Mercado(c, {a: costo(a) for a in activos})
    with (temp / "investigacion/flujo_anuncios_tesoro.csv").open(encoding="utf8") as f:
        anuncios = {
            date.fromisoformat(r["fecha"]): date.fromisoformat(r["anuncio"])
            for r in csv.DictReader(f)
        }
    print("Diagnóstico de calendario", diagnostico(regs, m, anuncios), flush=True)
    with patch.object(cli, "mercado", return_value=m):
        cli.probar(temp, cuando)
    publicados = [
        json.loads(x) for x in _git("show", f"{POST}:salidas/experimentos_mente.jsonl").splitlines()
    ]
    return contrastar(cli._libro(), publicados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--descargar", action="store_true")
    args = p.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SALIDA) as d:
        tabla = replicar(Path(d), args.descargar)
    tabla.to_csv(SALIDA / "contraste.csv", index=False, lineterminator="\n")
    print("Mismo veredicto", sum(tabla.sip_veredicto == tabla.externo_veredicto))
    print("Mismo N", sum(tabla.sip_diseno_n == tabla.externo_diseno_n))
    print(
        "Diferencia absoluta mediana en pb",
        (tabla.sip_diseno_media_pb - tabla.externo_diseno_media_pb).abs().median(),
    )
    print(
        tabla[tabla.sip_verificacion_n.notna() | tabla.externo_verificacion_n.notna()].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    main()
