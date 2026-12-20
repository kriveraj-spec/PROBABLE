"""Integra los tres cerebros y el gráfico en el diario v3. No envía ni modifica órdenes."""

from __future__ import annotations

import math
from collections import defaultdict

import pandas as pd

from probable import cerebro_integrado as cb
from probable import intradia
from probable import tendencia_comparada as tc

TOLERANCIA = pd.Timedelta(minutes=30)


def _hora(valor) -> pd.Timestamp | None:
    try:
        t = pd.Timestamp(valor)
        return t.tz_convert(intradia.ZONA) if t.tzinfo is not None else None
    except (TypeError, ValueError, OverflowError):
        return None


def _valida(p) -> bool:
    return type(p) in (int, float) and 0 <= p <= 1


def _precios(barras: pd.DataFrame, corte: pd.Timestamp) -> dict:
    """Solo barras cerradas. Una clave repetida deja el precio indeterminado."""
    if barras.empty:
        return {}
    b = barras.loc[pd.to_datetime(barras.timestamp, utc=True) + intradia.VELA <= corte]
    precios = {}
    for a, t, o, c in b[["symbol", "timestamp", "open", "close"]].itertuples(index=False, name=None):
        clave = (a, pd.Timestamp(t))
        if clave in precios or not (math.isfinite(o) and o > 0 and math.isfinite(c) and c > 0):
            precios[clave] = None
        else:
            precios[clave] = (float(o), float(c))
    return precios


def vencidas(votos: list[dict], barras: pd.DataFrame, corte: pd.Timestamp) -> list[dict]:
    """Revela solo resultados completos. Conserva precio y probabilidades originales."""
    if corte.tzinfo is None:
        raise ValueError("Se requiere un corte con zona horaria")
    candidatos = defaultdict(list)
    for v in votos:
        if v.get("autor") != cb.VERSION3:
            continue
        t = _hora(v.get("inicio"))
        if t is not None and t + intradia.VELA + intradia.HORIZONTE <= corte:
            candidatos[v["activo"], t].append(v)
    if not candidatos:
        return []
    precios = _precios(barras, corte)
    salida = []
    for (a, t), grupo in candidatos.items():
        if len(grupo) != 1:
            continue
        v = grupo[0]
        q = v.get("contraste_2h")
        if not isinstance(q, dict) or q.get("version") != tc.VERSION or "p" not in q:
            continue
        sello = _hora(v.get("hecho_en"))
        cierre = t + intradia.VELA
        if sello is None or not cierre <= sello <= cierre + TOLERANCIA:
            continue
        if not (_valida(q["p"]) and _valida(q.get("sin_grafico"))
                and all(_valida(q.get("modelos", {}).get(k)) for k in tc.PESOS)
                and q.get("dir") in (-1, 0, 1) and q.get("regimen") in (-1, 0, 1)
                and _valida(v.get("costo")) and v["costo"] < 1):
            continue
        inicial = q.get("cierre")
        if not isinstance(inicial, (int, float)) or not (math.isfinite(inicial) and inicial > 0):
            continue
        secuencia = [(a, cierre + i * intradia.VELA) for i in range(intradia.BARRAS)]
        if not all(precios.get(k) for k in secuencia):
            continue
        ultimo = precios[secuencia[-1]][1]
        entrada = next((precios[k][0] for k in secuencia if k[1] > sello), None)
        salida.append(q | {"activo": a, "fecha": str(t.date()), "r": ultimo / inicial - 1,
                           "costo": v["costo"], "ejecutable": ultimo / entrada - 1 if entrada else None})
    return salida


def agregar(nuevas: list[dict], previas: list[dict], x: pd.DataFrame, historia: list[dict],
            umbral_noticias: float) -> None:
    """Anexa una predicción en sombra al registro de v3, antes de que se selle en disco."""
    if not nuevas:
        return
    panel = x.set_index(["activo", "inicio"])
    pares = defaultdict(list)
    for v in previas:
        if v.get("autor") in (cb.VERSION, cb.VERSION2):
            pares[v["activo"], _hora(v.get("inicio")), v["autor"]].append(v)
    for v in nuevas:
        if v["autor"] != cb.VERSION3:
            raise ValueError("El contraste se archiva exclusivamente con v3")
        a, t, sello = v["activo"], _hora(v["inicio"]), _hora(v["hecho_en"])
        sin = {"version": tc.VERSION, "dir": 0, "frenos": ["Pronósticos incompletos o ambiguos"]}
        v["contraste_2h"] = sin
        if t is None or sello is None or not t + intradia.VELA <= sello <= t + intradia.VELA + TOLERANCIA:
            continue
        ps = {"v3": v["p_sube_2h"]}
        for autor, nombre in ((cb.VERSION, "v1"), (cb.VERSION2, "v2")):
            grupo = pares[a, t, autor]
            if len(grupo) == 1:
                hora = _hora(grupo[0].get("hecho_en"))
                if hora is not None and t + intradia.VELA <= hora <= sello:
                    ps[nombre] = grupo[0].get("p_sube_2h")
        if len(ps) != 3 or not all(_valida(p) for p in ps.values()):
            continue
        fila = panel.loc[(a, t), :]
        rasgos = {k: float(fila[k]) for k in tc.RASGOS}
        signo = tc.regimen(rasgos)
        revision = v["revision"]
        opiniones = revision["opiniones_2h"]
        noticias = revision["noticias"]
        vetos = []
        if noticias is None or signo * noticias <= -umbral_noticias:
            vetos.append("Noticias contrarias o no evaluables")
        if signo and opiniones and all(d == -signo for d in opiniones.values()):
            vetos.append("Todas las opiniones comparables discrepan")
        prev = [f for f in historia if f["activo"] == a and f["fecha"] < str(t.date())]
        pred = tc.predecir(rasgos, ps, prev, v["costo"], revision["riesgo_2h_disponible"], vetos)
        v["contraste_2h"] = pred | {"cierre": float(fila.close), "rasgos": rasgos}


def calibracion(historia: list[dict]) -> list[str]:
    """Frecuencia de subida observada por banda, promediando dentro de sesión antes de comparar."""
    if not historia:
        return []
    x = pd.DataFrame(historia, columns=["fecha", "p", "r"])
    x["subio"] = x.r.gt(0).astype(float)
    bandas = pd.cut(x.p, [0, 0.4, 0.5, 0.6, float("inf")], right=False,
                    labels=["<40 %", "40 a <50 %", "50 a <60 %", "≥60 %"])
    lin = ["", "### ¿Con qué frecuencia se cumplió la subida?", "",
           "Cada sesión pesa una vez por banda. La frecuencia observada puede fluctuar mucho con pocas sesiones.", "",
           "| Probabilidad | Sesiones | Ventanas | Pronóstico medio | Subió |", "|---|---|---|---|---|"]
    for banda, g in x.groupby(bandas, observed=True):
        dia = g.groupby("fecha")[["p", "subio"]].mean()
        lin.append(f"| {banda} | {len(dia)} | {len(g)} | {dia.p.mean():.1%} | {dia.subio.mean():.1%} |")
    return [*lin, ""]


def informe(votos: list[dict], historia: list[dict], corte: pd.Timestamp) -> str:
    """Separa la señal registrada de su vigencia y del resultado económico simulado."""
    lin = ["## Tendencia comparada a dos horas · simulación", "",
           ("La probabilidad combina tres cerebros, el gráfico, la tasa previa y un 50 % fijo. "
            "Cada sesión anterior del mismo activo pesa una vez. Las esperas también se califican."), ""]
    vistos = [v for v in votos if isinstance(v.get("contraste_2h"), dict)
              and v["contraste_2h"].get("version") == tc.VERSION and _hora(v.get("hecho_en")) is not None
              and _hora(v.get("inicio")) is not None and _hora(v["hecho_en"]) <= corte]
    n = sum("p" in v["contraste_2h"] for v in vistos)
    lin += [f"Con los tres pronósticos a tiempo, {n} de {len(vistos)} ventanas registradas.", ""]
    hoy = [v for v in vistos if _hora(v["inicio"]).date() == corte.tz_convert(intradia.ZONA).date()]
    if hoy:
        lin.extend(["| Cierre Lima | Activo | Tendencia | P(sube) | Sin gráfico | Propuesta | Motivo |",
                    "|---|---|---|---|---|---|---|"])
        ultima = max(_hora(v["inicio"]) for v in hoy)
        for v in hoy:
            t, q = _hora(v["inicio"]), v["contraste_2h"]
            if t != ultima:
                continue
            cierre = t + intradia.VELA
            tendencia = {1: "alcista", -1: "bajista", 0: "mixta"}.get(q.get("regimen"), "—")
            accion = {1: "sube", -1: "baja", 0: "esperar"}[q["dir"]]
            if corte > cierre + TOLERANCIA:
                accion = "vencida"
            razon = ", ".join(q["frenos"]) or "Margen positivo tras demora y costo"
            p = f"{q['p']:.1%}" if "p" in q else "—"
            sin = f"{q['sin_grafico']:.1%}" if "sin_grafico" in q else "—"
            lin.append(f"| {cierre.tz_convert('America/Lima'):%H:%M} | {v['activo']} | {tendencia} | "
                       f"{p} | {sin} | {accion} | {razon} |")
        lin.append("")
    r = tc.resumen(historia)
    if not r:
        return "\n".join([*lin, "Sin resultados maduros comparables.", ""])
    lin += [f"Brier por sesión en {r['maduras']} ventanas y {r['sesiones']} sesiones. Menor es mejor.", "",
            "| Pronóstico | Brier |", "|---|---|",
            *[f"| {k} | {b:.5f} |" for k, b in r["brier"].items()], ""]
    lin += calibracion(historia)
    if r["ejecutables"]:
        lin += [(f"{r['entradas']} entradas simuladas en {r['ejecutables']} oportunidades. "
                 f"Frente a seguir la tendencia, {r['perdidas_evitadas']} pérdidas evitadas y "
                 f"{r['ganancias_omitidas']} ganancias omitidas."), "",
                ("Neto medio por oportunidad y sesión desde la apertura posterior al sello. "
                 "Duplicar el costo conserva las mismas decisiones."), "",
                "| Regla | pb |", "|---|---|",
                *[f"| {k} | {x:+.2f} |" for k, x in r["neto_pb"].items()], ""]
    return "\n".join(lin)
