"""Describe ausencias SIP de diseño. No imputa, atribuye causas ni cambia el dictamen A1."""

import argparse
import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import integridad_sip as sip
from herramientas.auditar_lab1 import RAIZ, guardar, sha
from herramientas.reparar_barras import calendario
from probable.diario_experimentos import huella
from probable.g01 import ET

FUENTES = (
    "herramientas/diagnosticar_huecos.py",
    "herramientas/integridad_sip.py",
    "herramientas/reparar_barras.py",
    "herramientas/auditar_lab1.py",
    "probable/diario_experimentos.py",
    "probable/g01.py",
)
ERRORES = (ValueError, TypeError, KeyError, OSError)


def _rachas(faltan: pd.DatetimeIndex, rejilla: pd.DatetimeIndex) -> dict:
    """Una noche, fin de semana o feriado siempre corta la racha."""
    sesiones = faltan.normalize().value_counts()
    esperadas = rejilla.normalize().value_counts().reindex(sesiones.index)
    cortes = np.flatnonzero((faltan[1:] - faltan[:-1]) != pd.Timedelta("15min")) + 1
    longitudes = np.diff(np.r_[0, cortes, len(faltan)])
    return {
        "faltantes": len(faltan),
        "sesiones_con_huecos": len(sesiones),
        "sesiones_ausentes": int(sesiones.eq(esperadas).sum()),
        "rachas": int((longitudes > 0).sum()),
        "racha_maxima_barras": int(longitudes.max()),
        "por_anio": {str(a): int(n) for a, n in faltan.year.value_counts().items()},
    }


def _defectos(r: pd.DataFrame) -> dict:
    """Contar por etiqueta presente. Los duplicados pueden coexistir con otro defecto."""
    marca = r.get("sintetica", pd.Series(False, index=r.index))
    if not pd.api.types.is_bool_dtype(marca):
        marca = pd.Series(pd.NA, dtype="boolean", index=r.index)
    sintetica = marca.fillna(False)
    ceros = r.volume.eq(0) & r.trade_count.eq(0)
    invalido = pd.Series(False, index=r.index)
    for c in [*sip.PRECIOS, "volume", "trade_count"]:
        if r[c].dtype.kind not in "iuf":
            invalido[:] = True
            break
        invalido |= r[c].isna() | ~np.isfinite(r[c]) | (r[c] <= 0)
    else:
        invalido |= (
            (r.trade_count % 1 != 0)
            | (r.low > r[["open", "close"]].min(axis=1))
            | (r.high < r[["open", "close"]].max(axis=1))
        )

    def contar(mascara):
        return r.loc[mascara, "timestamp"].nunique()

    return {
        "duplicadas": contar(r.timestamp.duplicated()),
        "sinteticas_marcadas": contar(sintetica),
        "marca_desconocida": contar(marca.isna()),
        "posible_relleno_sin_marca": contar(ceros & ~sintetica),
        "otros_valores_invalidos": contar(invalido & ~sintetica & ~ceros.fillna(False)),
    }


def describir(b, activo, cal, rejilla):
    """La ausencia es física. Una fila defectuosa no desaparece al medir los huecos."""
    if b.empty or b.symbol.isna().any() or not b.symbol.eq(activo).all():
        return {"estado_a1": "rechazado", "motivo": "símbolo incorrecto o sin datos"}, None
    try:
        _, control = sip.auditar(b, activo)
    except ERRORES:
        control = None
    t = b.timestamp.dt.tz_convert("UTC")
    k = cal.market_open.searchsorted(t, side="right") - 1
    regular = (k >= 0) & (t.array < cal.market_close.array[k])
    r = b.loc[regular].copy().sort_values("timestamp", kind="stable").reset_index(drop=True)
    alineada = r.timestamp.isin(rejilla)
    ausentes = ~rejilla.isin(r.timestamp)
    defectos = _defectos(r.loc[alineada])
    # Huella solo de filas regulares de diseño, incluso si el control las rechazó.
    r["timestamp"] = r.timestamp.dt.as_unit("ns").astype("int64")
    datos = r.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode()
    resumen = {
        "estado_a1": "íntegro" if control else "rechazado",
        "sha256_regulares": hashlib.sha256(datos).hexdigest(),
        "franjas_presentes": int((~ausentes).sum()),
        "filas_desalineadas": int((~alineada).sum()),
        "defectos_franjas_presentes": defectos,
        **_rachas(rejilla[ausentes], rejilla),
    }
    return resumen, ausentes


def coincidencias(panel: pd.DataFrame) -> dict:
    """Cada fila es una única apertura NYSE. No comparar horas iguales de fechas distintas."""
    n = panel.sum(axis=1)
    comunes = n[n >= 2].sort_values(ascending=False, kind="stable")
    return {
        "activos_comparables": list(panel.columns),
        "franjas_compartidas": len(comunes),
        "sesiones_compartidas": comunes.index.normalize().nunique(),
        "por_numero_de_activos": {str(k): int(v) for k, v in comunes.value_counts().items()},
        "por_activo": {a: int(v) for a, v in panel.loc[comunes.index].sum().items()},
        "primeras_12_por_numero_de_activos_y_fecha": [
            {
                "inicio_et": t.tz_convert(ET).isoformat(),
                "activos": list(panel.columns[panel.loc[t]]),
            }
            for t in comunes.index[:12]
        ],
    }


def diagnosticar(carpeta: Path) -> dict:
    cal, rejilla = calendario(sip.INICIO, pd.Timestamp(sip.FIN) - pd.Timedelta(days=1))
    series, mascaras = {}, {}
    for activo in sip.UNIVERSO:
        archivos = list(carpeta.glob(f"{activo.lower()}_15m_sip_*.parquet"))
        if len(archivos) != 1:
            series[activo] = {
                "estado_a1": "ambiguo" if archivos else "ausente",
                "archivos": len(archivos),
            }
            continue
        try:
            b = sip.leer(archivos[0])
        except ERRORES:
            # Las excepciones de Parquet pueden incluir rutas locales y valores de filas.
            series[activo] = {"estado_a1": "rechazado", "motivo": "lectura o esquema inválido"}
            continue
        series[activo], mascara = describir(b, activo, cal, rejilla)
        if mascara is not None:
            mascaras[activo] = mascara
    informe = {
        "metodo": {
            "inicio": sip.INICIO,
            "fin_exclusivo": sip.FIN,
            "universo_sip": sip.UNIVERSO,
            "calendario": "NYSE, etiquetas de apertura de 15 minutos",
            "sesiones": len(cal),
            "franjas_por_activo": len(rejilla),
            "sha256_rejilla": huella(rejilla.as_unit("ns").asi8.tolist()),
            "fuentes": {f: sha(RAIZ / f) for f in FUENTES},
            "python": platform.python_version(),
            "versiones": {
                p: version(p)
                for p in ("numpy", "pandas", "pyarrow", "pandas_market_calendars", "tzdata")
            },
            "alcance": (
                "Solo ausencias físicas coincidentes entre series legibles con símbolo verificado. "
                "Las filas defectuosas cuentan como presentes y sus defectos pueden coexistir. "
                "Sin imputación ni atribución de causas. Los rechazos A1 se mantienen."
            ),
        },
        "activos": series,
        "coincidencias": coincidencias(pd.DataFrame(mascaras, index=rejilla)),
    }
    return {**informe, "sha256_informe": huella(informe)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("carpeta", type=Path)
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--verificar", type=Path, help="Informe anterior para comprobar la repetición")
    args = p.parse_args(argv)
    if not args.carpeta.is_dir():
        p.error("Carpeta inexistente")
    referencia = json.loads(args.verificar.read_text(encoding="utf-8")) if args.verificar else None
    informe = diagnosticar(args.carpeta)
    guardar(args.salida, informe)
    if args.verificar and referencia != informe:
        raise SystemExit("El diagnóstico difiere de la referencia. Se conservan ambos informes.")
    print(
        "Coincidencia íntegra" if args.verificar else "Informe generado", informe["sha256_informe"]
    )


if __name__ == "__main__":
    main()
