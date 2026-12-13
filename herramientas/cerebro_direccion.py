"""Ejecuta el cerebro en sombra con diarios locales. No descarga datos ni transmite votos.

Uso: python -m herramientas.cerebro_direccion intradia [--registrar]
     python -m herramientas.cerebro_direccion diaria
"""

from __future__ import annotations

import argparse
import json
import math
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
    por_activo = defaultdict(list)
    precios = defaultdict(dict)
    for p in diario:
        a, fecha = p["activo"], p["fecha"]
        if fecha < sombra_diaria.INICIO:
            continue
        if precios[a].setdefault(fecha, p["cierre"]) != p["cierre"]:
            raise ValueError("Cierres contradictorios entre horizontes")
        por_activo[a].append(p)
    # GLD y TLT comienzan más tarde por su volatilidad propia. Se conserva
    # el inicio de cada serie y se siguen rechazando sus huecos interiores.
    series = defaultdict(list)
    cuentas = {}
    corte = max((max(dias) for dias in precios.values()), default=None)
    for activo, pronosticos in por_activo.items():
        cierres = pd.DataFrame({activo: precios[activo]}).sort_index()
        cierres.index = pd.to_datetime(cierres.index)
        filas = sombra_diaria.reproducir(pronosticos, cierres)
        for f in filas:
            series[activo, f["h"]].append(f)
        if activo == "SPY":
            cuentas = {str(h): sombra_diaria.comparar(cierres, filas, h) for h in (2, 5)}
    return {
        "version": direccion.VERSION, "modo": "simulación con cierres de fecha supuesta", "corte": corte,
        "series": [{"activo": a, "h": h, "ultima": fs[-1], "al_dia": fs[-1]["fecha"] == corte, **evaluar(fs)}
                   for (a, h), fs in sorted(series.items())],
        "cuentas_spy": cuentas,
    }


def nota_diaria(diario: list[dict], cierres: pd.DataFrame) -> str:
    """Anexo de SPY con el mismo corte del informe. No alimenta la cuenta operativa."""
    if cierres.empty or not diario:
        return ""
    titulo = "\n## Dirección de SPY en simulación paralela\n\n"
    try:
        corte = str(cierres.index[-1].date())
        if corte < sombra_diaria.INICIO:
            return ""
        spy = [p for p in diario if p["activo"] == "SPY" and p["fecha"] >= sombra_diaria.INICIO]
        if not spy or max(p["fecha"] for p in spy) != corte:
            return titulo + "Sin pronóstico sincronizado con el último cierre.\n"
        for p in spy:
            if not math.isclose(p["cierre"], cierres.at[pd.Timestamp(p["fecha"]), "SPY"], rel_tol=1e-9):
                raise ValueError("El precio archivado difiere del cierre de la simulación")
        filas = sombra_diaria.reproducir(spy, cierres)
    except (ValueError, KeyError, TypeError, AttributeError):
        return titulo + "Evaluación suspendida por fechas o precios inconsistentes.\n"
    lineas = [titulo + f"Corte {corte}. Se supone que cada pronóstico ya existía al cierre. "
              "Los votos experimentales no cambian las posiciones del agente.", ""]
    for h in (1, 2, 5):
        serie = [f for f in filas if f["h"] == h]
        if not serie or serie[-1]["fecha"] != corte:
            continue
        ultima = serie[-1]
        p = ultima["prediccion"]
        plazo = "una sesión" if h == 1 else f"{h} sesiones"
        if p is None:
            lineas.append(f"- A {plazo} aún faltan cierres para formar contexto.")
            continue
        voto = {-1: "Vota por una bajada", 0: "Se abstiene", 1: "Vota por una subida"}[p["dir"]]
        t = (f"- A {plazo}, P(sube) {p['p_sube']:.1%} "
             f"frente a {p['referencia']:.1%} de base. {voto}. {p['motivo']}. "
             f"Tamaño simulado {ultima['tamano']:.1%} frente a {ultima['tamano_base']:.1%} de base.")
        e = evaluar(serie)
        if e["evaluadas"]:
            b = e["brier"]
            t += (f" Brier {b['p_sube']:.4f} frente a {b['referencia']:.4f} de base en "
                  f"{e['evaluadas']} ventanas, incluidas abstenciones. Aprendió de {e['aprendidas']}.")
        lineas.append(t)
    return "\n".join(lineas) + "\n"


def _ahora() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC")


def _entrega(ahora: pd.Timestamp, diario: list[dict], previas: list[dict], nuevas: list[dict]) -> dict:
    """Separa la falta de datos, un voto de abstención y una oportunidad vencida."""
    hoy = ahora.tz_convert(intradia.ZONA).date()
    ventanas = sombra_intradia._ventanas(hoy)
    if not ventanas:
        return {"estado": "sin sesión admisible"}
    for inicio in ventanas:
        cierre = inicio + intradia.VELA
        limite = cierre + sombra_intradia.TOLERANCIA
        if ahora > limite:
            continue
        estado = {"cierre": cierre.isoformat(), "limite": limite.isoformat()}
        if ahora < cierre:
            return estado | {"estado": "pendiente de cierre"}
        # Un voto de cero cuenta como emitido. Una vela ausente no cuenta como voto.
        publicados = {p["activo"] for p in previas if p.get("autor") == sombra_intradia.AUTOR
                      and pd.Timestamp(p["inicio"]) == inicio and pd.Timestamp(p["hecho_en"]) <= ahora}
        observados = {p["activo"] for p in diario if isinstance(p.get("activo"), str)
                      and "/" not in p["activo"] and pd.Timestamp(p["inicio"]) == inicio}
        candidatos = {p["activo"] for p in nuevas}
        return estado | {
            "estado": "en plazo" if observados else "sin vela de decisión",
            "con_voto_previo": sorted(publicados),
            "sin_contexto_valido": sorted(observados - publicados - candidatos),
            "abstenciones_propuestas": sum(p["dir"] == 0 for p in nuevas),
        }
    return {"estado": "plazos de hoy vencidos"}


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
        "propuestas": nuevas, "entrega": _entrega(corte, diario, previas, nuevas),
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
