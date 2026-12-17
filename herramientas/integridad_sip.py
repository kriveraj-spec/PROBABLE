"""Control estricto previo a cualquier simulación A1. Sin imputación."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from herramientas.reparar_barras import calendario
from probable import g01

INICIO, FIN = "2016-01-01", "2022-01-01"
FIN_HISTORICO = "2025-01-01"
PRECIOS = ["open", "high", "low", "close"]
CAMPOS = ["timestamp", "symbol", *PRECIOS, "volume", "trade_count"]


def _intervalo(inicio, fin, limite):
    inicio, fin = pd.Timestamp(inicio), pd.Timestamp(fin)
    if any(
        pd.isna(t) or t.tz is not None or t != t.normalize() for t in (inicio, fin)
    ) or not pd.Timestamp(INICIO) <= inicio < fin <= pd.Timestamp(limite):
        raise ValueError("Corte fuera de investigación")
    return inicio, fin


def _leer(ruta, fin, obligatorias, opcionales):
    # El filtro temporal descarta NaT en silencio. Comprobar solo los contadores
    # del pie de Parquet antes de pedir filas, sin ampliar el periodo de lectura.
    with pq.ParquetFile(ruta) as archivo:
        esquema = archivo.schema_arrow
        if not getattr(esquema.field("timestamp").type, "tz", None):
            raise ValueError("timestamp sin zona horaria")
        posicion = archivo.schema.names.index("timestamp")
        for i in range(archivo.num_row_groups):
            estadisticas = archivo.metadata.row_group(i).column(posicion).statistics
            if estadisticas is None or not estadisticas.has_null_count:
                raise ValueError("No se pueden descartar timestamps nulos sin estadísticas")
            if estadisticas.null_count:
                raise ValueError("timestamps nulos sin fecha atribuible")
    columnas = obligatorias + [c for c in opcionales if c in esquema.names]
    return pd.read_parquet(
        ruta,
        engine="pyarrow",
        columns=columnas,
        filters=[
            ("timestamp", ">=", pd.Timestamp(INICIO, tz="UTC")),
            ("timestamp", "<", pd.Timestamp(fin, tz="UTC")),
        ],
    )


def leer(ruta: Path) -> pd.DataFrame:
    return _leer(ruta, FIN, CAMPOS, ["sintetica"])


def leer_cerebro(ruta: Path, fin: str) -> pd.DataFrame:
    """LAB-54 a LAB-59. Aplicar el corte exclusivo en Parquet antes de construir rasgos."""
    inicio, limite = _intervalo(INICIO, fin, FIN_HISTORICO)
    activo = ruta.name.split("_", 1)[0].upper()
    if activo not in UNIVERSO:
        raise ValueError("Activo fuera del universo SIP")
    b = _leer(
        ruta,
        limite,
        ["timestamp", *PRECIOS, "volume"],
        ["symbol", "trade_count", "vwap", "sintetica"],
    )
    if b.empty:
        raise ValueError("Sin barras en el intervalo de investigación")
    if "symbol" in b and (b.symbol.isna().any() or not b.symbol.eq(activo).all()):
        raise ValueError("Símbolo mezclado o distinto del archivo SIP")
    if not isinstance(b.timestamp.dtype, pd.DatetimeTZDtype) or b.timestamp.isna().any():
        raise ValueError("Se requieren timestamps con zona y sin nulos")
    t = b.timestamp.dt.tz_convert("UTC")
    if t.min() < inicio.tz_localize("UTC") or t.max() >= limite.tz_localize("UTC"):
        raise ValueError("Barras fuera del intervalo de investigación")
    return b if "symbol" in b else b.assign(symbol=activo)


def auditar(b, simbolo, inicio=INICIO, fin=FIN):
    inicio, fin = _intervalo(inicio, fin, FIN)
    if b.empty or b.symbol.isna().any() or not b.symbol.eq(simbolo).all():
        raise ValueError("Símbolo incorrecto, mezclado o sin datos")
    if not isinstance(b.timestamp.dtype, pd.DatetimeTZDtype) or b.timestamp.isna().any():
        raise ValueError("Se requieren timestamps con zona y sin nulos")
    ultimo = pd.Timestamp(fin) - pd.Timedelta(days=1)
    cal, rejilla = calendario(inicio, ultimo)
    if not len(rejilla):
        raise ValueError("Sin sesiones")
    t = b.timestamp.dt.tz_convert("UTC")
    if t.min() < pd.Timestamp(inicio, tz="UTC") or t.max() >= pd.Timestamp(fin, tz="UTC"):
        raise ValueError("Datos fuera de diseño")
    # El filtro de G01 requiere una vela entera. Detectar también una
    # marca desalineada en los últimos 14 minutos de la sesión.
    k = cal.market_open.searchsorted(t, side="right") - 1
    regular = (k >= 0) & (t.array < cal.market_close.array[k])
    r = b.loc[regular].copy()
    if r.timestamp.duplicated().any() or not r.timestamp.isin(rejilla).all():
        raise ValueError("Barras duplicadas o fuera de rejilla")
    faltan = rejilla.difference(r.timestamp)
    if len(faltan):
        raise ValueError(
            f"{len(faltan)} ausentes en {faltan.normalize().nunique()} sesiones, primera {faltan[0]}"
        )
    if "sintetica" in r and (
        not pd.api.types.is_bool_dtype(r.sintetica) or r.sintetica.fillna(True).any()
    ):
        raise ValueError("Marca sintética o desconocida")
    for col in [*PRECIOS, "volume", "trade_count"]:
        if (
            r[col].dtype.kind not in "iuf"
            or r[col].isna().any()
            or not np.isfinite(r[col]).all()
            or (r[col] <= 0).any()
        ):
            raise ValueError(f"Valor no observado o inválido en {col}")
    if (
        (r.trade_count % 1 != 0).any()
        or (r.low > r[["open", "close"]].min(axis=1)).any()
        or (r.high < r[["open", "close"]].max(axis=1)).any()
    ):
        raise ValueError("OHLC o número de operaciones incoherente")
    barras = g01.sesion_regular(r[CAMPOS])
    if not barras.timestamp.reset_index(drop=True).eq(pd.Series(rejilla)).all() or len(
        barras
    ) != len(rejilla):
        raise ValueError("Desacuerdo entre G01 y calendario")
    # Hora UTC en ns y valores en orden fijo, sin rutas ni bytes del tramo reservado.
    datos = barras[CAMPOS].copy()
    datos["timestamp"] = datos.timestamp.dt.as_unit("ns").astype("int64")
    huella = hashlib.sha256(
        datos.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode()
    ).hexdigest()
    return barras, {
        "simbolo": simbolo,
        "sesiones": len(cal),
        "barras": len(r),
        "fuera_sesion": len(b) - len(r),
        "faltantes": 0,
        "sha256": huella,
    }


def leer_rango(ruta, fin):
    """Lectura histórica para los estudios de rango de renta variable."""
    _, fin = _intervalo(INICIO, fin, FIN_HISTORICO)
    return _leer(
        ruta, fin, ["symbol", "timestamp", "close"], ["sintetica", "volume", "trade_count"]
    )


def sesion_historica(barras, fin):
    """Aplicar calendario antes de crear objetivos. No conectar dos lados de un hueco."""
    from probable import intradia

    _, fin = _intervalo(INICIO, fin, FIN_HISTORICO)
    if not isinstance(barras.timestamp.dtype, pd.DatetimeTZDtype) or barras.timestamp.isna().any():
        raise ValueError("Se requieren timestamps con zona y sin nulos")
    t = barras.timestamp.dt.tz_convert("UTC")
    datos = barras.loc[(t >= pd.Timestamp(INICIO, tz="UTC")) & (t < pd.Timestamp(fin, tz="UTC"))]
    if datos.empty or (
        "symbol" in datos and (datos.symbol.isna().any() or datos.symbol.nunique() != 1)
    ):
        raise ValueError("Se requiere un activo por serie")
    reg = g01.sesion_regular(datos)
    if "sintetica" in reg:
        if not pd.api.types.is_bool_dtype(reg.sintetica):
            raise ValueError("Marca sintética inválida")
        reg = reg.loc[~reg.sintetica.fillna(True)]
    for c in ("volume", "trade_count"):
        if c in reg:
            if (
                reg[c].dtype.kind not in "iuf"
                or reg[c].isna().any()
                or not np.isfinite(reg[c]).all()
                or (reg[c] < 0).any()
                or (c == "trade_count" and (reg[c] % 1 != 0).any())
            ):
                raise ValueError(f"Valor inválido en {c}")
            reg = reg.loc[reg[c] > 0]
    if (
        reg.empty
        or reg.timestamp.duplicated().any()
        or not reg.timestamp.dt.floor("15min").eq(reg.timestamp).all()
        or reg.close.dtype.kind not in "iuf"
        or reg.close.isna().any()
        or not np.isfinite(reg.close).all()
        or (reg.close <= 0).any()
    ):
        raise ValueError("Barras regulares inválidas")
    return intradia.sesion(reg).sort_values("inicio")


# Universo de la réplica de 2 h. No reducir el denominador cuando falte un archivo.
UNIVERSO = [
    "AAPL",
    "CPER",
    "DIA",
    "FCX",
    "GLD",
    "IWM",
    "MSFT",
    "NVDA",
    "QQQ",
    "SCCO",
    "SPY",
    "TLT",
    "XLE",
    "XLF",
    "XLK",
    "XLV",
]


def revisar_carpeta(carpeta):
    """Audita cada serie del universo antes de decidir si admitirla. No entrena."""
    informe = {}
    for activo in UNIVERSO:
        candidatos = sorted(carpeta.glob(f"{activo.lower()}_15m_sip_*.parquet"))
        if len(candidatos) != 1:
            informe[activo] = {
                "estado": "ausente" if not candidatos else "ambiguo",
                "archivos": len(candidatos),
            }
            continue
        try:
            _, datos = auditar(leer(candidatos[0]), activo)
            informe[activo] = {"estado": "íntegro", **datos}
        except (ValueError, TypeError, KeyError, OSError) as exc:
            informe[activo] = {"estado": "rechazado", "motivo": str(exc)}
    return informe


if __name__ == "__main__":
    import argparse
    import json

    p = argparse.ArgumentParser(description="Auditoría de 16 archivos SIP 2016-2021")
    p.add_argument("carpeta", type=Path)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    if not args.carpeta.is_dir():
        p.error("Carpeta inexistente")
    informe = revisar_carpeta(args.carpeta)
    texto = json.dumps(informe, ensure_ascii=False, sort_keys=True, indent=2)
    print(texto)
    if args.salida:
        args.salida.parent.mkdir(exist_ok=True, parents=True)
        with args.salida.open("x", encoding="utf-8") as f:
            f.write(texto + "\n")
    if any(r["estado"] != "íntegro" for r in informe.values()):
        raise SystemExit(1)
