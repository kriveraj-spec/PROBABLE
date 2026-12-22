"""Pronóstico a dos horas en vivo, con diario de aciertos (salidas/intradia.jsonl, sin versionar).

Cada corrida descarga las barras de 15 minutos desde el inicio de la vigilancia (SIP, con retraso),
califica los pronósticos que ya vencieron y agrega los de todas las barras nuevas, cada uno usando
solo lo que se sabía al cierre de su barra (el σ del cierre anterior, el perfil y la calibración
hasta 2024). Así una sola corrida al final del día deja la evidencia de toda la sesión; con --ahora
imprime además el pronóstico de la última barra para decidir en el momento.
Uso: uv run python -m herramientas.intradia_vivo [--ahora]"""

from __future__ import annotations

import json
import math
import os
import sys
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from herramientas import activos, descargar_cripto
from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from herramientas.lab25 import realizada
from herramientas.lab30 import ETF, mezcla
from herramientas.reparar_barras import calendario
from probable import intradia, monitor, stooq
from probable import pronostico as pn
from probable.lab7 import fred

DIARIO = RAIZ / "salidas" / "intradia.jsonl"
CAL = RAIZ / "salidas" / "intradia_calibracion.npz"
RESUMEN = RAIZ / "coordinacion" / "Pronostico_intradia.md"
EXTRA = ["CPER", "FCX", "SCCO", "NVDA", "AAPL", "MSFT"]  # activos concretos (herramientas/activos.py)
CRIPTO = ["BTC/USD", "ETH/USD"]  # operan siempre: día UTC completo
ACCIONES = pdx.ACTIVOS + EXTRA
SIMBOLOS = ACCIONES + CRIPTO
VOL_PROPIA = set(pdx.VOL_PROPIA) | set(EXTRA)  # el VIX no describe su riesgo propio
PERDIDA = pn.PERDIDA_MAX * (intradia.BARRAS / 26 / pn.H) ** 0.5  # presupuesto semanal escalado a 2 horas


ESCALA_SESION = "sesion"  # LAB-38: escala con la volatilidad de la sesión en curso (acciones y ETF; cripto no)
CAL_REPO = RAIZ / "calibraciones" / "intradia_2h.npz"  # versión compacta (2.001 cuantiles de z, sin fechas)
VELA = intradia.VELA
HORIZONTE = intradia.HORIZONTE
RETRASO = timedelta(minutes=20)  # margen de las corridas normales sobre los 15 min de retraso del SIP gratuito
VIX_RELLENO = 1  # sesiones que se puede arrastrar el último VIX conocido (13-dic-2026, revisión de PR 121)


@lru_cache(maxsize=16)
def _rejilla_nyse(anio: int) -> pd.DatetimeIndex:
    """Aperturas de velas completas del calendario, independientes de los precios recibidos."""
    return calendario(f"{anio}-01-01", f"{anio}-12-31")[1]


def _sesion(barras: pd.DataFrame, activo: str) -> pd.DataFrame:
    s = intradia.sesion(barras, cripto=activo in CRIPTO)
    if activo not in CRIPTO and not s.empty:
        rejillas = [_rejilla_nyse(int(a)) for a in s.fecha.dt.year.unique()]
        s = s.loc[s.inicio.isin(rejillas[0].append(rejillas[1:]))]
    return s.sort_values("inicio").reset_index(drop=True)


def _cabe(inicio: pd.Timestamp, activo: str) -> bool:
    """Ambas etiquetas son de apertura. La última vela debe cerrar dentro de la sesión."""
    if inicio.tzinfo is None:
        return False
    inicio = inicio.tz_convert("UTC")
    fin = inicio + HORIZONTE
    if activo in CRIPTO:
        return inicio == inicio.floor("15min") and inicio.date() == fin.date()
    rejilla = _rejilla_nyse(inicio.year)
    return inicio in rejilla and fin in rejilla


def _vigente(d: dict) -> bool:
    return set(d) >= set(SIMBOLOS) and all(d[a].get("escala") == ESCALA_SESION for a in ACCIONES)


def compactar(d: dict, puntos: int = 2001) -> dict:
    """Guarda cada z como sus cuantiles: mismo rango, misma probabilidad de caída y misma memoria, sin fechas."""
    return {a: {**v, "z": np.quantile(v["z"], np.linspace(0, 1, puntos))} for a, v in d.items()}


def calibracion() -> dict[str, dict]:
    """z y perfil por activo con las barras SIP 2016–2024. Orden: salidas/ (local o de la nube), la versión
    compacta del repositorio y, si ninguna está al día, se recalcula con los datos locales."""
    for ruta in (CAL, CAL_REPO):
        if ruta.exists():
            d = np.load(ruta, allow_pickle=True)["cal"].item()
            if _vigente(d):
                return d
    vix, salida = fred("VIXCLS"), {}
    for a in SIMBOLOS:
        archivo = (descargar_cripto.ruta(a) if a in CRIPTO
                   else RAIZ / "datos" / f"{a.lower()}_15m_sip_20160101_20250101.parquet")
        barras = pd.read_parquet(
            archivo, columns=["timestamp", "close"],
            filters=[("timestamp", "<", pd.Timestamp("2025-01-01", tz="UTC"))],
        )
        s = _sesion(barras, a)
        prf = intradia.perfil(s)
        if a in VOL_PROPIA and a not in CRIPTO:  # LAB-25: volatilidad realizada con las barras de 15 minutos
            sig = realizada(s)[1] / 100
        elif a in ETF:  # LAB-30: mitad VIX, mitad volatilidad realizada
            sig = mezcla(vix, realizada(s)[1]) / 100
        else:
            diarios = stooq.leer(a)["cierre"] if a in pdx.ACTIVOS else activos.cierres(a)
            sig = intradia.sigma_diaria(a, diarios, vix, VOL_PROPIA)
        t = intradia.tabla(s, sig, prf, en_curso=a not in CRIPTO)
        salida[a] = {"z": t["z"].to_numpy(), "perfil": prf, "escala": None if a in CRIPTO else ESCALA_SESION}
    CAL.parent.mkdir(exist_ok=True)
    if not CAL.exists():
        with CAL.open("xb") as archivo:
            np.savez(archivo, cal=np.array(salida, dtype=object))
    return salida


def descargar(retraso: timedelta = RETRASO) -> pd.DataFrame:
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    from dotenv import load_dotenv

    from herramientas.red import reintentar
    load_dotenv(RAIZ / ".env")
    inicio = datetime.combine(monitor.INICIO_VIGILANCIA, datetime.min.time(), UTC)
    fin = datetime.now(UTC) - retraso
    if fin <= inicio:
        return pd.DataFrame(columns=["symbol", "timestamp", "close"])
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    pedido = StockBarsRequest(symbol_or_symbols=ACCIONES, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                              start=inicio, end=fin, feed=DataFeed.SIP, adjustment=Adjustment.ALL)
    df = reintentar(lambda: cliente.get_stock_bars(pedido)).df.reset_index()
    from alpaca.data.requests import CryptoBarsRequest
    _, cri = activos._clientes()
    cr = reintentar(lambda: cri.get_crypto_bars(CryptoBarsRequest(symbol_or_symbols=CRIPTO, timeframe=TimeFrame(15, TimeFrameUnit.Minute),
                                                                   start=inicio, end=fin))).df.reset_index()
    df = pd.concat([df, cr], ignore_index=True)
    if not df.empty and pd.to_datetime(df["timestamp"]).min().date() < monitor.INICIO_VIGILANCIA:
        raise ValueError("se recibieron datos del bloque sellado")
    # El proveedor etiqueta cada barra por su apertura.
    lote = df.loc[pd.to_datetime(df["timestamp"], utc=True) + intradia.VELA <= fin].copy()
    lote.attrs["corte_utc"] = fin
    return lote


def valido(p: dict) -> bool:
    """Una predicción incompleta no aporta evidencia ni puede sugerir una entrada."""
    campos = ("s", "cierre", "p05", "p50", "p95", "p_caida", "ventaja", "ajuste", "tamano", "costo")
    resultado = p.get("resultado")
    if "resultado" in p:
        if not isinstance(resultado, dict) or not {"dentro", "cayo"} <= resultado.keys():
            return False
        if not all(resultado.get(k) is not None and math.isfinite(resultado[k])
                   for k in ("r", "brier_caida")):
            return False
    if any(p.get(k) is None or not math.isfinite(p[k]) for k in campos):
        return False
    return (
        p["s"] > 0 and p["cierre"] > 0 and p["ajuste"] > 0
        and p["p05"] <= p["p50"] <= p["p95"] and 0 <= p["p_caida"] <= 1
        and 0 < p["tamano"] <= 1 and p["costo"] >= 0 and "excluido" not in p
    )


def _admisible(p: dict) -> bool:
    """Excluir las ventanas antiguas fuera de horario sin reescribir su evidencia."""
    if not valido(p):
        return False
    inicio = pd.Timestamp(p["inicio"])
    if not _cabe(inicio, p["activo"]):
        return False
    zona = "UTC" if p["activo"] in CRIPTO else intradia.ZONA
    return p.get("fecha") == str(inicio.tz_convert(zona).date()) and not _bloqueado(p, inicio + VELA)


def _bloqueado(p: dict, ahora: datetime) -> bool:
    if "bloqueado_desde" not in p:
        return False
    desde = pd.to_datetime(p["bloqueado_desde"], errors="coerce")
    return pd.isna(desde) or desde.tzinfo is None or ahora >= desde


def _marcar_hueco(p: dict, bloqueos: dict) -> None:
    """No cambia la decisión previa. Solo registra desde cuándo deja de ser utilizable."""
    desde = bloqueos.get(p["fecha"])
    if (desde is not None and desde < pd.Timestamp(p["inicio"]) + VELA + HORIZONTE
            and not _bloqueado(p, desde)):
        p["bloqueado_desde"] = desde.tz_convert("UTC").isoformat()


def normalizar(diario: list[dict]) -> None:
    """Conserva las claves originales para evitar reemitir a posteriori una predicción fallida."""
    for p in diario:
        if not valido(p):
            p.setdefault("excluido", "pronóstico incompleto o inválido")
            p.update(entrar=False, tamano=None, p_caida=None, porque=p["excluido"])
            if "resultado" in p:
                p["resultado_original"] = p.pop("resultado")
            for registro in (p, p.get("resultado_original") or {}):
                for k, valor in registro.items():
                    if isinstance(valor, float) and not math.isfinite(valor):
                        registro[k] = None


def vigentes(diario: list[dict], ahora: datetime) -> dict[str, dict]:
    """La etiqueta de Alpaca indica apertura. El horizonte empieza al cierre de la vela."""
    ultimos = {}
    for p in diario:
        decision = datetime.fromisoformat(p["inicio"]) + VELA
        if decision.tzinfo is None or decision > ahora:
            continue
        a = p["activo"]
        if a not in ultimos or decision >= ultimos[a][0]:
            ultimos[a] = (decision, p)
    return {a: {k: v for k, v in p.items() if k != "bloqueado_desde"} for a, (t, p) in ultimos.items()
            if ahora < t + HORIZONTE and "resultado" not in p and _admisible(p)
            and not _bloqueado(p, ahora)}


def _calificar(p: dict, cierres: pd.Series) -> None:
    """Exige el cierre exacto de las dos horas, incluso si faltaron barras intermedias."""
    inicio = pd.Timestamp(p["inicio"])
    fin = inicio + HORIZONTE
    precio = cierres.get(fin)
    if precio is None or not math.isfinite(precio) or precio <= 0 or inicio.date() != fin.date():
        return
    r = float(precio / p["cierre"] - 1)
    p["resultado"] = {"r": r, "dentro": bool(p["p05"] <= r <= p["p95"]),
                      "cayo": bool(r < intradia.CAIDA),
                      "brier_caida": (p["p_caida"] - float(r < intradia.CAIDA)) ** 2}


def _observaciones(b: pd.DataFrame, activo: str) -> pd.DataFrame:
    """Un dato inválido interrumpe la secuencia. Su hora sigue indicando cuándo se detectó."""
    precios = pd.to_numeric(b["close"], errors="coerce")
    valido = np.isfinite(precios) & (precios > 0)
    if "sintetica" in b:
        valido &= b.sintetica.eq(False).fillna(False)
    for campo in ("volume", "trade_count"):
        if campo in b:
            observado = pd.to_numeric(b[campo], errors="coerce")
            valido &= np.isfinite(observado) & (observado > 0)
    s = _sesion(b.assign(close=precios.where(valido)), activo)
    s = s.loc[s.inicio.eq(s.inicio.dt.floor("15min"))]
    if s.inicio.duplicated().any():
        raise ValueError(f"Barras duplicadas de {activo}")
    return s


def revisar_entrega(diario, barras, corte, recibido):
    """Bloquear la vigencia si falta la última vela ya exigible en un lote completo.

    El corte incorpora la demora del proveedor. El bloqueo solo rige desde la
    recepción. No se supone que una vela en formación ya debía estar disponible.
    """
    corte, recibido = pd.Timestamp(corte), pd.Timestamp(recibido)
    if (pd.isna(corte) or pd.isna(recibido) or corte.tzinfo is None
            or recibido.tzinfo is None or recibido < corte):
        raise ValueError("Corte y recepción deben tener zona y respetar la cronología")
    esperada = corte.tz_convert("UTC").floor("15min") - VELA
    disponibles = set()
    if not barras.empty:
        ultima = barras.loc[pd.to_datetime(barras.timestamp, utc=True) == esperada]
        for activo, grupo in ultima.groupby("symbol"):
            if _observaciones(grupo, activo).close.notna().any():
                disponibles.add(activo)
    for p in diario:
        if "resultado" in p or p["activo"] in disponibles or not _admisible(p):
            continue
        decision = pd.Timestamp(p["inicio"]) + VELA
        if decision <= corte and recibido < decision + HORIZONTE:
            _marcar_hueco(p, {p["fecha"]: recibido})


def _continuidad(s: pd.DataFrame, activo: str):
    """Los pronósticos de hoy solo requieren el prefijo hasta su propia vela."""
    inicio, fin = s.fecha.min(), s.fecha.max()
    if activo in CRIPTO:
        previstas = pd.Series(96, index=pd.date_range(inicio, fin))
    else:
        rejillas = [_rejilla_nyse(a) for a in range(inicio.year, fin.year + 1)]
        dias = rejillas[0].append(rejillas[1:]).tz_convert(intradia.ZONA).normalize().tz_localize(None)
        previstas = dias.value_counts().sort_index().loc[inicio:fin]
    continua = s.close.notna() & s.groupby("fecha").cumcount().eq(s.franja)
    prefijo = s.loc[continua.groupby(s.fecha).cummin()]
    completas = prefijo.groupby("fecha").size().reindex(previstas.index, fill_value=0).eq(previstas)
    previa = completas.shift(1, fill_value=False)
    aptas = prefijo.loc[prefijo.fecha.map(previa)]
    # En la primera sesión del lote solo son observables los huecos del propio día.
    interrupcion = ~s.index.isin(prefijo.index) | ((s.fecha > inicio) & ~s.fecha.map(previa))
    corte = s.loc[interrupcion].groupby("fecha").inicio.min()
    bloqueos = {str(d.date()): t + VELA for d, t in corte.items()}
    return prefijo, aptas, completas, bloqueos


def _sigma_previa(s, activo, completas, vix):
    """Desplaza sobre el calendario completo. La RV no enlaza lados opuestos de un hueco."""
    fechas = completas.index
    v = pd.to_numeric(vix.reindex(fechas), errors="coerce")
    v = v.where(np.isfinite(v) & (v > 0))
    # Si Cboe falla, FRED publica con un día de retraso: sin este relleno de UNA sesión, un día entero se
    # quedaría sin pronósticos a 2 h. Un VIX de más de una sesión de antigüedad sigue sin usarse.
    v = v.ffill(limit=VIX_RELLENO)
    if activo in CRIPTO:
        cierres = s.groupby("fecha").close.last().reindex(fechas).where(completas)
        sigma = intradia.sigma_diaria(activo, cierres, v, VOL_PROPIA)
    else:
        normales = s.loc[s.fecha.map(completas)]
        bloque = normales.fecha.map((~completas).cumsum())
        partes = [realizada(g, minimo=5)[1] for _, g in normales.groupby(bloque)]
        rv = pd.concat(partes).reindex(fechas) if partes else pd.Series(np.nan, index=fechas)
        if activo in ETF:
            # LAB-30 usa solo VIX durante el calentamiento. No propagar un VIX ni una RV viejos.
            ambos = v.notna() & rv.notna()
            sigma = mezcla(v[ambos], rv[ambos]).reindex(fechas).fillna(v) / 100
        else:
            sigma = rv / 100
    return sigma.where(completas).shift(1)


def actualizar(diario: list[dict], barras: pd.DataFrame, vix: pd.Series, cal: dict[str, dict]) -> list[dict]:
    """Califica lo vencido y agrega los pronósticos de las barras nuevas (sin duplicar ni mirar adelante)."""
    normalizar(diario)
    hechos = {(pd.Timestamp(p["inicio"]), p["activo"]) for p in diario}
    if len(hechos) != len(diario):
        raise ValueError("Pronósticos duplicados en el diario intradía")
    for a in SIMBOLOS:
        b = barras.loc[barras["symbol"] == a] if "symbol" in barras else barras.iloc[0:0]
        if b.empty:
            continue
        observadas = _observaciones(b, a)
        if observadas.empty:
            continue
        cierres = observadas.set_index("inicio")["close"].dropna()
        prefijo, s, completas, bloqueos = _continuidad(observadas, a)
        sigma = _sigma_previa(prefijo, a, completas, vix)
        z, prf = cal[a]["z"], cal[a]["perfil"]
        partes = intradia.partes_dos_horas(prf)
        # LAB-38: la escala suma lo que ya se movió la sesión (solo si la calibración se hizo igual).
        en_curso = cal[a].get("escala") == ESCALA_SESION
        rv_hoy, lam = intradia.rv_sesion(s), intradia.peso_sesion(prf)
        escala = cal[a].get("escala")
        # Ambas rutas (diario previo y lote nuevo) alimentan la misma cola cronológica.
        memoria = intradia.MemoriaEscala(z)
        cuantiles = np.quantile(z, pn.CUANTILES)
        perdidas = []
        for p in diario:
            if p["activo"] != a or not _admisible(p):
                continue
            _marcar_hueco(p, bloqueos)
            if "resultado" not in p:
                _calificar(p, cierres)
            # La memoria solo aprende de pronósticos hechos con la misma escala que la calibración vigente.
            if "resultado" in p and p.get("escala") == escala and _admisible(p):
                memoria.registrar(pd.Timestamp(p["inicio"]), p["resultado"]["r"], p["s"])
                perdidas.append(_perdidas(p, cuantiles))
        media = float(np.mean(z))
        # Mezcla aprendida entre la escala fija y la memoria (réplica en 16 activos, Respuesta_Claude_04):
        # cada sesión vota con el Winkler de sus pronósticos ya calificados; el peso se fija antes de la sesión.
        pesos = {}
        for _, x in s.iterrows():
            if (x.inicio, a) in hechos or not _cabe(x.inicio, a):
                continue
            parte = partes.get(x["franja"], np.nan)
            vol = sigma.get(x["fecha"], np.nan)
            if not all(math.isfinite(v) and v > 0 for v in (vol, parte, x["close"])):
                continue
            if en_curso:
                vol = float(intradia.sigma_en_curso(vol, rv_hoy.loc[x.name], lam.get(x["franja"], 0.0)))
            esc = float(vol * np.sqrt(parte / 252))
            m = memoria.ajuste(x.inicio)
            fecha = str(x["fecha"].date())
            if fecha not in pesos:
                previas = [q for q in perdidas if q[0] < fecha]
                pesos[fecha] = intradia.pesos_mezcla(*zip(*previas))[1] if previas else 0.5
            w = pesos[fecha]
            k = 1 + w * (m - 1)
            q05, q50, q95 = (float(q) * esc * k for q in cuantiles)
            ventaja = media * esc * k  # deriva histórica: no hay señal de dirección validada
            entrar, porque = intradia.decidir(ventaja, a)
            pred = {"inicio": str(x.inicio), "fecha": str(x["fecha"].date()), "activo": a, "cierre": float(x["close"]),
                           "s": esc, "escala": escala, "ajuste": k, "ajuste_memoria": m, "peso_memoria": w, "p05": q05, "p50": q50, "p95": q95,
                           "p_caida": float(np.mean(z * esc * k < intradia.CAIDA)),
                           "tamano": 1.0 if q05 >= 0 else min(1.0, PERDIDA / -q05),
                           "ventaja": ventaja, "costo": float(intradia.costo_ida_vuelta(a)), "entrar": bool(entrar), "porque": porque}
            if not valido(pred):
                raise ValueError(f"Pronóstico inválido de {a} en {x.inicio}")
            _marcar_hueco(pred, bloqueos)
            _calificar(pred, cierres)
            diario.append(pred)
            if "resultado" in pred:
                memoria.registrar(x.inicio, pred["resultado"]["r"], esc)
                perdidas.append(_perdidas(pred, cuantiles))
    return diario


def _perdidas(p: dict, cuantiles) -> tuple[str, float, float]:
    """Winkler de la escala fija y de la escala con memoria para un pronóstico calificado.
    Los pronósticos anteriores a la mezcla guardaban la memoria en `ajuste`."""
    m = p.get("ajuste_memoria", p["ajuste"])
    lo, hi, r = cuantiles[0] * p["s"], cuantiles[-1] * p["s"], p["resultado"]["r"]
    return p["fecha"], float(intradia.winkler(lo, hi, r)), float(intradia.winkler(lo * m, hi * m, r))


def agregados(diario: list[dict]) -> dict:
    admitidos = [p for p in diario if _admisible(p)]
    cal = [p for p in admitidos if "resultado" in p]
    conteos = {"pronosticos": len(diario), "calificados": len(cal),
               "excluidos": len(diario) - len(admitidos)}
    if not cal:
        return conteos
    return {**conteos,
            "cobertura_5_95": float(np.mean([p["resultado"]["dentro"] for p in cal])),
            "caidas_mas_1": float(np.mean([p["resultado"]["cayo"] for p in cal])),
            "brier_caida": float(np.mean([p["resultado"]["brier_caida"] for p in cal]))}


def guardar(diario: list[dict]) -> None:
    """Mantiene intacto el último diario completo si falla la escritura."""
    with TemporaryDirectory(dir=DIARIO.parent) as carpeta:
        temporal = Path(carpeta) / DIARIO.name
        with temporal.open("w", encoding="utf-8") as salida:
            for p in diario:
                salida.write(json.dumps(p, ensure_ascii=False, allow_nan=False) + "\n")
        temporal.replace(DIARIO)


def main(retraso: timedelta = RETRASO) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    diario = [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()] if DIARIO.exists() else []
    try:
        barras = descargar(retraso)
        recibido = datetime.now(UTC)
        vix = pdx.vix_vivo()
    except ValueError:
        barras, vix = pd.DataFrame(), pd.Series(dtype=float)
    if not barras.empty:
        diario = actualizar(diario, barras, vix, calibracion())
    else:
        normalizar(diario)
    if "corte_utc" in barras.attrs:
        revisar_entrega(diario, barras, barras.attrs["corte_utc"], recibido)
    DIARIO.parent.mkdir(exist_ok=True)
    guardar(diario)
    ag = agregados(diario)
    RESUMEN.write_text("\n".join(["# Pronóstico a dos horas: diario de aciertos (agregados)", "",
                                  "Generado por `herramientas/intradia_vivo.py`. Solo agregados; los pronósticos viven en `salidas/`.", "",
                                  *[f"- {k}: {round(v, 4) if isinstance(v, float) else v}" for k, v in ag.items()], ""]),
                       encoding="utf-8")
    if "--ahora" in sys.argv:
        actuales = vigentes(diario, datetime.now(UTC))
        if not actuales:
            print("Sin pronósticos vigentes de dos horas.")
        for p in sorted(actuales.values(), key=lambda q: q["activo"]):
            print(f"{p['activo']}: próximas 2 h entre {100 * p['p05']:+.2f} % y {100 * p['p95']:+.2f} %; "
                  f"P(caer > 1 %) {100 * p['p_caida']:.1f} %; tamaño máx. {100 * p['tamano']:.0f} %; "
                  f"{'entrar' if p['entrar'] else 'no entrar'}: {p['porque']}")
    print(ag)


if __name__ == "__main__":
    main()
