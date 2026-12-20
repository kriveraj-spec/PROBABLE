"""Ejecutar sin red con python -m investigacion.flujos01 CARPETA_SIP."""

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .auditoria import diferencial, estadisticas, marcas, pruebas_fed, pruebas_mes, pruebas_subastas
from .contrastes import reconciliar
from .datos import INDICES, INV, LOCAL, MEDIO, cotizaciones, externo, horarios, sip
from .eventos import eventos, reembolso
from .inferencia import familia
from .vx import CACHE, VENCIMIENTOS, vx


def huellas(b, cot):
    entradas = [INV / f"flujo_{n}.csv" for n in ("anuncios_tesoro", "fomc", "fechas_publicas")]
    entradas += [LOCAL / f"{a}.csv" for a in ("SPY", "TLT", "IEF", "VOO", "QQQ", "UPRO", "SPXU")]
    entradas += [CACHE / f"VX_{v}.csv" for v in VENCIMIENTOS]
    archivos = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else None
        for f in entradas
    }
    # Identificar los insumos SIP ya acotados y alineados, sin releer el parquet.
    for a, df in b.items():
        archivos["SIP_" + a] = hashlib.sha256(df.to_csv(lineterminator="\n").encode()).hexdigest()
    archivos["resumen_cotizaciones"] = hashlib.sha256(
        json.dumps(serializar(cot), sort_keys=True).encode()
    ).hexdigest()
    return archivos


def sensibilidad(cot, fed, sub, mes, casos):
    """Sustitución del medio spread, sin cambiar préstamo ni deslizamiento."""
    comparaciones = {
        "Fed": (fed["estricto"], INDICES, 4),
        "TLT": (sub["anuncio"]["tramos"], ("TLT",), 1),
        "SPY_TLT": (mes["siguiente"], ("SPY", "TLT"), 1),
    }
    salida = {}
    for k, (r, activos, n) in comparaciones.items():
        salida[k] = {
            q: r["juicio"]["neto"] - 2 * sum(cot[a][q] - MEDIO[a] for a in activos) / n
            for q in ("mediana", "p90")
        }
    # Tarifa XC de CFE a partir del 1 de septiembre de 2024. Sólo para esos contratos.
    últimos = casos[4].loc["2024-09":]
    salida["VX_XC"] = {
        "n": len(últimos),
        "base": (últimos.bruto - últimos.coste).mean(),
        "solo_bolsa_y_tick": (últimos.bruto - últimos.coste * (50 + 1.51) / 52.50).mean(),
    }
    return salida


def serializar(d):
    if isinstance(d, dict):
        return {str(k): serializar(v) for k, v in d.items()}
    if isinstance(d, np.generic):
        d = d.item()
    if isinstance(d, float):
        return round(d, 8) if math.isfinite(d) else None
    return d


def correr(carpeta):
    h = horarios()
    b = sip(carpeta, h)
    e = {a: externo(a, h.index) for a in ("SPY", "TLT", "IEF", "VOO", "QQQ", "UPRO", "SPXU")}
    casos = eventos(b, e, vx(h.index))
    resultados = familia(casos)
    avisos = pd.read_csv(
        INV / "flujo_anuncios_tesoro.csv", parse_dates=["fecha", "anuncio"], index_col="fecha"
    )
    m = marcas(h.index, avisos)
    sub = pruebas_subastas(b["TLT"].close, e)
    sub["reloj_fijo"] = diferencial(b["TLT"].fijo_close, m, replicar=True)
    # Prueba de borde aislada, sin consultar ningún evento posterior.
    borde = m.copy()
    borde.iloc[-1] = True
    sub["forzar_ultimo_dia"] = diferencial(b["TLT"].fijo_close, borde, replicar=True)
    sub["medias_sesiones"] = int((b["TLT"].fijo_close != b["TLT"].close).sum())
    separacion = h.index.get_indexer(avisos.index) - h.index.searchsorted(
        avisos.anuncio, side="left"
    )
    sub["antelacion"] = pd.Series(separacion).value_counts().sort_index().to_dict()
    cot = cotizaciones(carpeta)
    fed = pruebas_fed(b, e)
    mes = pruebas_mes(e, b)
    return serializar(
        {
            "familia": resultados,
            "contrastes": reconciliar(b, avisos.index, casos),
            "fed": fed,
            "subastas": sub,
            "mes": mes,
            "costes": cot,
            "sensibilidad": sensibilidad(cot, fed, sub, mes, casos),
            "reembolso_IEF": estadisticas(reembolso(e["IEF"], casos[6].index, "IEF")),
            "sesiones": len(h),
            "medias_sesiones": int((~b["SPY"].completa).sum()),
            "huellas": huellas(b, cot),
        }
    )


def tabla(r):
    """Tabla compartible, sin precios, cotizaciones individuales ni órdenes."""
    filas = []

    def agregar(grupo, nombre, prueba):
        for bloque in ("diseño", "juicio", "total"):
            if bloque not in prueba:
                continue
            m = prueba[bloque]
            fila = {"grupo": grupo, "variante": nombre, "bloque": bloque}
            fila.update({k: v for k, v in m.items() if k not in ("anual", "sin_un_anio")})
            if grupo == "familia" and bloque == "juicio":
                fila.update({k: prueba[k] for k in ("p", "holm", "pasa")})
            fila.update({f"anio_{a}": v for a, v in m["anual"].items()})
            fila.update({f"sin_{a}": v for a, v in m["sin_un_anio"].items()})
            filas.append(fila)

    for grupo in ("familia", "fed", "subastas", "mes", "contrastes"):
        for nombre, d in r[grupo].items():
            if isinstance(d, dict):
                agregar(grupo, nombre, d.get("tramos", d))
    for nombre in ("mes", "trimestre_menos_mes"):
        agregar("base_mensual", nombre, r["contrastes"]["base_mensual"][nombre])
    agregar("reembolso", "IEF", r["reembolso_IEF"])
    return pd.DataFrame(filas)


if __name__ == "__main__":
    resultado = correr(Path(sys.argv[1]))
    LOCAL.mkdir(parents=True, exist_ok=True)
    destino = LOCAL / "resultados.json"
    tabla(resultado).to_csv(
        LOCAL / "flujo_resultados.csv", index=False, float_format="%.6f", lineterminator="\n"
    )
    destino.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    for k, r in resultado["familia"].items():
        print(k, r["juicio"]["neto"], r["holm"], r["pasa"])
    print(destino)
