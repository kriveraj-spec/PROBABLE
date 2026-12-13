"""Ejecuta el cerebro en sombra con diarios locales. No descarga datos ni transmite votos.

Uso: python -m herramientas.cerebro_direccion intradia [--registrar]
     python -m herramientas.cerebro_direccion diaria
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from probable import direccion, intradia, sombra_diaria, sombra_intradia

SALIDAS = Path(__file__).resolve().parents[1] / "salidas"


def _leer(ruta: Path) -> list[dict]:
    with ruta.open(encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def evaluar(filas: list[dict], *, dos_horas: bool = False) -> dict:
    """Los rechazos también cuentan al medir la calidad de la probabilidad."""
    errores = Counter()
    motivos = Counter()
    netos, extras = [], []
    n = votos = aciertos = aprendidas = 0
    for f in filas:
        p, r = f["prediccion"], f["retorno"]
        if p is None or r is None:
            continue
        n += 1
        aprendidas += f["aprende"]
        errores.update(direccion.perdidas(p, r))
        if p["dir"]:
            votos += 1
            aciertos += p["dir"] * r > 0
            if dos_horas:
                netos.append(p["dir"] * r - p["costo"])
                extras.append((p["dir"] - 1) * r)
        else:
            motivos[p["motivo"]] += 1
    brier = {k: v / n for k, v in errores.items()}
    mejores = [k for k in direccion.CONTROLES if n and brier[k] <= brier["p_sube"]]
    informe = {
        "evaluadas": n, "aprendidas": aprendidas, "votos": votos,
        "cobertura": votos / n if n else None,
        "acierto_votos": aciertos / votos if votos else None,
        "abstenciones": dict(motivos), "brier": brier,
        "controles_no_superados": mejores if n else None,
    }
    if dos_horas and votos:
        neto, extra = sum(netos) / votos, sum(extras) / votos
        avisos = []
        if neto <= 0:
            avisos.append("La mayoría de votos acertó pero el neto no fue positivo"
                          if aciertos * 2 > votos else "Neto no positivo")
        if extra <= 0:
            avisos.append("No supera a siempre subir en las mismas ventanas")
        if mejores:
            avisos.append("La probabilidad no mejora a todos los controles")
        informe["contraste_descriptivo"] = {
            "neto_pb": 1e4 * neto, "sobre_deriva_pb": 1e4 * extra,
            "peor_voto_neto_pb": 1e4 * min(netos), "avisos": avisos,
        }
    return informe


def diaria(diario: list[dict]) -> dict:
    """Reproduce el panel de cierres del diario sin usar los resultados guardados."""
    panel = defaultdict(dict)
    for p in diario:
        a, fecha = p["activo"], p["fecha"]
        if fecha < sombra_diaria.INICIO:
            continue
        if panel[fecha].setdefault(a, p["cierre"]) != p["cierre"]:
            raise ValueError("Cierres contradictorios entre horizontes")
    cierres = pd.DataFrame.from_dict(panel, orient="index").sort_index()
    cierres.index = pd.to_datetime(cierres.index)
    filas = sombra_diaria.reproducir(diario, cierres)
    series = defaultdict(list)
    for f in filas:
        series[f["activo"], f["h"]].append(f)
    return {
        "version": direccion.VERSION, "modo": "simulación con cierres de fecha supuesta",
        "series": [{"activo": a, "h": h, "ultima": fs[-1], **evaluar(fs)}
                   for (a, h), fs in sorted(series.items())],
        "cuentas_spy": {str(h): sombra_diaria.comparar(cierres, filas, h) for h in (2, 5)},
    }


def _ahora() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC")


def _examinar(diario: list[dict], previas: list[dict]) -> dict:
    corte = _ahora()
    nuevas = sombra_intradia.proponer(diario, previas, corte)
    resueltas = sombra_intradia.calificar(diario, previas, corte)
    grupos = defaultdict(list)
    for f in resueltas:
        grupos[f["activo"]].append(f)
    emitidas = Counter(p["activo"] for p in previas if p.get("autor") == sombra_intradia.AUTOR
                       and (p.get("prediccion") or {}).get("version") == direccion.VERSION)
    return {
        "version": direccion.VERSION, "corte": corte.isoformat(), "registradas": 0,
        "propuestas": nuevas,
        "historial": {a: {"emitidas_previas": n, "sin_calificar": n - len(grupos[a]),
                         "fuentes": dict(Counter(f["fuente"] for f in grupos[a])),
                         **evaluar(grupos[a], dos_horas=True)} for a, n in sorted(emitidas.items())},
    }


def ejecutar(diario: Path, apuestas: Path, registrar: bool = False) -> dict:
    """Solo añade al diario de votos. Dos instancias locales no pueden votar a la vez."""
    if not registrar:
        return _examinar(_leer(diario), _leer(apuestas) if apuestas.exists() else [])
    if diario.resolve() == apuestas.resolve() or (apuestas.exists() and apuestas.samefile(diario)):
        raise ValueError("El diario de entrada no puede usarse como salida")
    apuestas.parent.mkdir(parents=True, exist_ok=True)
    candado = apuestas.with_suffix(apuestas.suffix + ".lock")
    candado.touch(exist_ok=False)
    try:
        previas = _leer(apuestas) if apuestas.exists() else []
        if any(not {"autor", "inicio", "activo", "dir", "hecho_en"} <= p.keys() for p in previas):
            raise ValueError("La salida no es un archivo de votos de LAB-42")
        if any(p["autor"] == sombra_intradia.AUTOR and pd.Timestamp(p["hecho_en"]) > _ahora()
               for p in previas):
            raise ValueError("Voto propio fechado en el futuro")
        informe = _examinar(_leer(diario), previas)
        nuevas = informe["propuestas"]
        if not nuevas:
            return informe
        ahora = _ahora()
        for p in nuevas:
            limite = pd.Timestamp(p["inicio"]) + intradia.VELA + sombra_intradia.TOLERANCIA
            if not pd.Timestamp(p["hecho_en"]) <= ahora <= limite:
                raise ValueError("La hora retrocedió o venció el plazo antes de registrar")
            p["hecho_en"] = ahora.isoformat()
        bloque = "".join(json.dumps(p, ensure_ascii=False, allow_nan=False) + "\n" for p in nuevas)
        with apuestas.open("a+b") as f:
            if f.tell():
                f.seek(-1, os.SEEK_END)
                if f.read(1) != b"\n":
                    bloque = "\n" + bloque
            f.write(bloque.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        informe["registradas"] = len(nuevas)
        return informe
    finally:
        candado.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="modo", required=True)
    dos = comandos.add_parser("intradia")
    dos.add_argument("--diario", type=Path, default=SALIDAS / "intradia.jsonl")
    dos.add_argument("--apuestas", type=Path, default=SALIDAS / "apuestas_direccion.jsonl")
    dos.add_argument("--registrar", action="store_true", help="Añade votos al archivo local")
    dia = comandos.add_parser("diaria")
    dia.add_argument("--diario", type=Path, default=SALIDAS / "pronosticos.jsonl")
    args = parser.parse_args()
    try:
        resultado = (diaria(_leer(args.diario)) if args.modo == "diaria"
                     else ejecutar(args.diario, args.apuestas, args.registrar))
        print(json.dumps(resultado, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
