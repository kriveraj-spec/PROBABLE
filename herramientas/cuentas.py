"""Muchas cuentas simuladas moviéndose toda la sesión (LAB-CM1). Solo LEE precios y titulares de Alpaca: no manda
órdenes, no toca la cuenta paper ni la rama `estado-paper`. Todo queda en la rama `cuentas`.

    uv run python -m herramientas.cuentas esperar --minutos 330   # duerme hasta la próxima vela; 1 si no queda ninguna
    uv run python -m herramientas.cuentas mirar                   # una vuelta: todas las cuentas miran y deciden
    uv run python -m herramientas.cuentas historia CARPETA        # la prueba con 2022–2024 (nunca pide 2025+)

En vivo decide con velas de 5 min de IEX (sin retraso) y ejecuta al último precio negociado DESPUÉS de decidir."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import requests
from dotenv import load_dotenv

from herramientas.red import reintentar
from probable import cuentas as cu
from probable import temporalidades
from probable.intradia import ZONA, costo_ida_vuelta

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "cuentas"
ESTADO, RESUMEN = SALIDA / "estado.json", SALIDA / "resumen.json"
INFORME = RAIZ / "coordinacion" / "Cuentas.md"
MEMORIA = RAIZ / "calibraciones" / "cuentas_memoria.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_CM1_resultados.md"
RESULTADOS_7T = RAIZ / "investigacion" / "LAB_CM2_resultados.md"
RESULTADOS_7S = RAIZ / "investigacion" / "LAB_CM3_resultados.md"
LIMA = "America/Lima"
API = "https://data.alpaca.markets"
ESPERA = timedelta(seconds=12)  # lo que tarda en aparecer la vela
VIEJO = timedelta(minutes=2)  # un precio más viejo que esto no sirve para ejecutar
INICIO, FIN = date(2022, 1, 1), date(2024, 12, 31)
SEMILLA = 231226
EXAMEN = RAIZ / "calibraciones" / "examen"  # neto diario agregado de cada cuenta para el examen de todo el cerebro


# ---------------------------------------------------------------- datos
def _pedir(ruta: str, params: dict, pausa: float = 0.0) -> dict:
    time.sleep(pausa)
    r = requests.get(f"{API}{ruta}", params=params, timeout=60, headers={
        "APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    r.raise_for_status()
    return r.json()


def barras(inicio: datetime, fin: datetime, feed: str, pausa: float = 0.0, simbolos: tuple[str, ...] = cu.ACTIVOS) -> pd.DataFrame:
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: _pedir("/v2/stocks/bars", {
            "symbols": ",".join(simbolos), "timeframe": "5Min", "start": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": fin.strftime("%Y-%m-%dT%H:%M:%SZ"), "feed": feed, "adjustment": "all", "limit": 10000,
            **({"page_token": pagina} if pagina else {})}, pausa), intentos=5)
        partes += [pd.DataFrame(b).assign(symbol=a) for a, b in (d.get("bars") or {}).items() if b]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    if not partes:
        return pd.DataFrame(columns=["symbol", "timestamp", "open", "high", "low", "close", "volume"])
    b = pd.concat(partes, ignore_index=True).rename(
        columns={"t": "timestamp", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
    b["timestamp"] = pd.to_datetime(b.timestamp, utc=True)
    ny = b.timestamp.dt.tz_convert(ZONA)
    m = ny.dt.hour * 60 + ny.dt.minute
    return b.loc[(m >= 570) & (m < 960), ["symbol", "timestamp", "open", "high", "low", "close", "volume"]]


def diarias(inicio: datetime, fin: datetime, simbolos: tuple[str, ...] = cu.ACTIVOS) -> pd.DataFrame:
    """Barras diarias SIP de sesiones terminadas, para el mes, la semana y el día."""
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: _pedir("/v2/stocks/bars", {
            "symbols": ",".join(simbolos), "timeframe": "1Day", "start": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "end": fin.strftime("%Y-%m-%dT%H:%M:%SZ"), "feed": "sip", "adjustment": "all", "limit": 10000,
            **({"page_token": pagina} if pagina else {})}), intentos=5)
        partes += [pd.DataFrame(b).assign(symbol=a) for a, b in (d.get("bars") or {}).items() if b]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    x = pd.concat(partes, ignore_index=True).rename(columns={"h": "high", "l": "low", "c": "close"})
    return x.assign(fecha=pd.to_datetime(x.t, utc=True).dt.tz_convert(ZONA).dt.date)[["symbol", "fecha", "high", "low", "close"]]


# Pocos titulares nombran a los 14 activos (12 en 24 h el 23-dic-2026), pero salen más de 50 por hora en total. En vivo se
# leen todos y se reconoce por el texto a quién tocan. Las palabras son fijas: no se ajustan mirando resultados.
TEMAS = tuple((re.compile(q), a) for q, a in (
    (r"\b(Fed|FOMC|Powell|Federal Reserve|CPI|PCE|[Ii]nflation|[Pp]ayrolls?|[Jj]obless [Cc]laims|GDP|[Rr]ecession|[Tt]ariffs?)\b", ("SPY", "QQQ", "IWM", "DIA", "TLT", "GLD")),
    (r"\b(Treasury|Treasuries) ([Yy]ields?|[Aa]uction|[Bb]onds?|[Nn]otes?)\b", ("TLT",)),
    (r"\b(S&P 500|Wall Street|[Ss]tock [Mm]arket|U\.?S\.? [Ss]tocks)\b", ("SPY",)), (r"\b(Nasdaq 100|Big Tech|Magnificent (7|Seven))\b", ("QQQ", "XLK")),
    (r"\bDow Jones Industrial\b", ("DIA",)), (r"\bRussell 2000\b", ("IWM",)), (r"\b([Ss]emiconductors?|[Cc]hipmakers?|AI [Cc]hips?|TSMC)\b", ("SMH", "NVDA", "AMD")),
    (r"\b([Gg]old [Pp]rices?|[Bb]ullion|[Ss]pot [Gg]old)\b", ("GLD",)), (r"\b([Cc]opper|Freeport)\b", ("FCX",)), (r"\b(Nvidia|NVIDIA)\b", ("NVDA",)),
    (r"\b(Apple|iPhone)\b", ("AAPL",)), (r"\bMicrosoft\b", ("MSFT",)), (r"\bAMD\b", ("AMD",)), (r"\b(Tesla|Musk)\b", ("TSLA",))))


def tocados(titular: str) -> list[str]:
    """A qué activos toca un titular, según las palabras fijas de TEMAS."""
    return [a for a in cu.ACTIVOS if any(a in quienes and q.search(titular) for q, quienes in TEMAS)]


def titulares(inicio: datetime, fin: datetime, pausa: float = 0.0, todos: bool = False) -> list[dict]:
    """Titulares de Alpaca. Con `todos` lee también los que no llevan nuestros símbolos y los reconoce por el texto."""
    out, pagina = [], None
    for _ in range(8 if todos else 100_000):  # en vivo, como mucho 400 titulares: la clave la comparte la cuenta paper
        d = reintentar(lambda pagina=pagina: _pedir("/v1beta1/news", {
            "start": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": fin.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 50,
            "sort": "desc" if todos else "asc", **({} if todos else {"symbols": ",".join(cu.ACTIVOS)}), **({"page_token": pagina} if pagina else {})}, pausa), intentos=5)
        for n in d.get("news") or []:
            texto = " ".join(str(n.get("headline", "")).split()).replace("|", "/")
            sim = [s for s in n.get("symbols") or [] if s in cu.ACTIVOS]
            nombrados = len(n.get("symbols") or [])
            por_texto = tocados(texto) if todos and not sim and nombrados <= 3 else []
            out.append({"publicado": n["created_at"], "titular": texto, "simbolos": sim or por_texto, "nombrados": 1 if por_texto else nombrados})
        pagina = d.get("next_page_token")
        if not pagina:
            break
    return out


def probar_noticias() -> None:
    """Cuántos titulares devuelve Alpaca según cómo se le pida (para saber hasta dónde llega su historia gratuita)."""
    ahora = datetime.now(UTC)
    casos = {"última hora": (ahora - timedelta(hours=1), ahora), "últimas 24 h": (ahora - timedelta(days=1), ahora), "jun 2024": (datetime(2024, 6, 3), datetime(2024, 6, 4))}
    lineas = [f"Prueba de titulares, {ahora:%F %H:%M} UTC"]
    for n, (a, b) in casos.items():
        for simbolos in (",".join(cu.ACTIVOS), "NVDA", None):
            q = {"start": a.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": b.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 50, **({"symbols": simbolos} if simbolos else {})}
            try:
                d = reintentar(lambda q=q: _pedir("/v1beta1/news", q, 1.0))
                dice = f"{len(d.get('news') or [])} titulares, hay más: {bool(d.get('next_page_token'))}, claves {sorted(d)}"
            except Exception as err:  # noqa: BLE001 — es un diagnóstico: anota la falla y prueba el caso siguiente
                dice = f"falla {type(err).__name__} {getattr(getattr(err, 'response', None), 'status_code', '')}"
            lineas.append(f"- {n} [{'los 14' if simbolos and ',' in simbolos else simbolos or 'todas'}]: {dice}")
            print(lineas[-1], flush=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "prueba_noticias.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def ultimos(ahora: datetime | None = None) -> dict[str, float]:
    """Último precio negociado de cada activo, solo si es fresco."""
    d = reintentar(lambda: _pedir("/v2/stocks/trades/latest", {"symbols": ",".join(cu.ACTIVOS), "feed": "iex"}))
    ahora = ahora or datetime.now(UTC)
    return {a: float(q["p"]) for a, q in d.get("trades", {}).items() if ahora - pd.Timestamp(q["t"]) <= VIEJO}


def sesiones(desde: date, hasta: date) -> pd.DataFrame:
    return mcal.get_calendar("NYSE").schedule(desde, hasta, tz=ZONA)[["market_open", "market_close"]]


# ---------------------------------------------------------------- en vivo
def _json(ruta: Path, defecto):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def proxima(ahora: datetime, ultima: str | None) -> datetime | None:
    """Cierre de la próxima vela que toca mirar. Si se perdió alguna, solo se mira la última: nada se decide hacia atrás."""
    t = pd.Timestamp(ahora).tz_convert(ZONA)
    s = sesiones(t.date(), t.date())
    if s.empty:
        return None
    cierres = pd.date_range(s.market_open.iloc[0] + cu.VELA, s.market_close.iloc[0], freq="5min")
    if ultima:
        cierres = cierres[cierres > pd.Timestamp(ultima)]
    listas = cierres[cierres + ESPERA <= t]
    if len(listas) and t - listas[-1] < cu.VELA:
        return listas[-1].tz_convert("UTC").to_pydatetime()
    futuras = cierres[cierres + ESPERA > t]
    return futuras[0].tz_convert("UTC").to_pydatetime() if len(futuras) else None


def _cargar(corte: datetime) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Velas IEX de las últimas sesiones; dentro de un turno solo se pide lo nuevo (los datos no se versionan)."""
    hoy = pd.Timestamp(corte).tz_convert(ZONA).date()
    s = sesiones(hoy - timedelta(days=30), hoy).iloc[-(cu.PREVIAS + 2):]
    ruta = RAIZ / "datos" / "cuentas_vivo" / f"{hoy}.parquet"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if ruta.exists():
        v = pd.read_parquet(ruta)
        nueva = barras((v.timestamp.max() - timedelta(minutes=30)).to_pydatetime(), corte, "iex")
        v = pd.concat([v, nueva], ignore_index=True).drop_duplicates(["symbol", "timestamp"], keep="last")
    else:
        v = barras(s.market_open.iloc[0].tz_convert("UTC").to_pydatetime(), corte, "iex")
    v = v.loc[v.timestamp + cu.VELA <= pd.Timestamp(corte)].reset_index(drop=True)
    v.to_parquet(ruta, index=False)
    return v, s


def _cargar_diarias(corte: datetime) -> pd.DataFrame:
    hoy = pd.Timestamp(corte).tz_convert(ZONA).date()
    ruta = RAIZ / "datos" / "cuentas_vivo" / f"diarias_{hoy}.parquet"
    if ruta.exists():
        return pd.read_parquet(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    d = diarias(corte - timedelta(days=700), corte - timedelta(minutes=20))
    d = d.loc[d.fecha < hoy]
    d.to_parquet(ruta, index=False)
    return d


def sembrar(estado: dict) -> None:
    """Lo que las razones hicieron en 2022–2024 entra una sola vez a la memoria, y lo vivo se suma encima."""
    if estado.get("sembrada") or not MEMORIA.exists():
        return
    for clave, q in json.loads(MEMORIA.read_text(encoding="utf-8")).items():
        x = estado["memoria"].setdefault(clave, cu._celda())
        for n in ("dias", "suma", "suma2", "ops", "ganadas", "por_su_razon"):
            x[n] += q[n]
        x["de_historia"] = q["dias"]
    estado["sembrada"] = True


def _anotar(fecha: str, movs: list[dict]) -> None:
    with (SALIDA / f"movimientos_{fecha}.jsonl").open("a", encoding="utf-8") as f:
        for x in movs:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


def mirar(ahora: datetime | None = None) -> bool:
    load_dotenv(RAIZ / ".env")
    ahora = ahora or datetime.now(UTC)
    SALIDA.mkdir(parents=True, exist_ok=True)
    e = _json(ESTADO, None) or {"cuentas": {}, "memoria": {}, "ultima": None, "numero": 0, "sembrada": False, "sesiones": {}}
    sembrar(e)
    velas, s = _cargar(ahora)
    if velas.empty:
        print("Alpaca no devolvió velas.")
        return False
    try:
        ns = titulares(ahora - timedelta(minutes=60), ahora, todos=True)
        aviso_noticias = None
    except Exception as err:  # noqa: BLE001 — sin titulares las demás cuentas siguen; se avisa en el informe
        ns, aviso_noticias = [], f"Sin titulares en esta vuelta ({type(err).__name__}): la cuenta de noticias no abre."
    avisos = [aviso_noticias] if aviso_noticias else []
    try:
        dd = _cargar_diarias(ahora)
    except Exception as err:  # noqa: BLE001 — sin barras diarias las cuentas «-7t» no entran; las demás siguen
        dd = None
        avisos.append(f"Sin barras diarias ({type(err).__name__}): no se pudieron revisar todas las temporalidades.")
    m = cu.mercado(velas, s, ns, dd)
    hechas = np.flatnonzero(m.cierres <= pd.Timestamp(ahora))
    t = int(hechas[-1])
    fecha, hora, cierre = m.fecha(t), ahora.isoformat(timespec="seconds"), m.cierres[t]
    if e["ultima"] and cierre <= pd.Timestamp(e["ultima"]):
        return True
    fresco = np.isfinite(m.x["crudo"][t, 0]) and pd.Timestamp(ahora) - cierre < cu.VELA
    if not fresco:
        avisos.append("Datos vencidos: SPY no tiene la vela de ahora. Nadie abre nada nuevo.")
    for n, p in cu.FUNDADORAS.items():
        e["cuentas"].setdefault(n, cu.abrir(n, dict(p), hora))
    cu.cerrar_memoria(e["memoria"], fecha)
    # 1) Todas deciden con lo que se ve; 2) recién entonces se piden los precios a los que se ejecuta.
    planes = {}
    antes = {(n, a): (q.get("seguimiento") or {}).get("decision") for n, c in e["cuentas"].items() for a, q in c["pos"].items()}
    for c in e["cuentas"].values():
        planes[c["id"]] = cu.decidir(c, m, t, e["memoria"]) if fresco else []
        if c["estilo"] != "mantener":  # si una vuelta falló al cierre, lo que quedó de otro día se cierra primero
            viejas = [a for a, q in c["pos"].items() if q["fecha"] != fecha]
            if viejas:
                planes[c["id"]] = [{"activo": a, "dir": 0, "razon": "quedó abierta de otra sesión"} for a in viejas]
    decidido = datetime.now(UTC)
    # El seguimiento se anota cuando cambia de opinión; la tabla del informe lo muestra en cada vuelta.
    movs = [{"hora": hora, "cuenta": n, "que": "seguimiento", "activo": a, "razon": f"{q['seguimiento']['decision']}: {q['seguimiento']['porque']}", **q["seguimiento"]}
            for n, c in e["cuentas"].items() for a, q in c["pos"].items()
            if q.get("seguimiento") and c["estilo"] != "mantener" and q["seguimiento"]["decision"] != (antes.get((n, a)) or "mantener")]
    precios = ultimos()
    for n, ordenes in planes.items():
        c = e["cuentas"][n]
        for o in ordenes:
            a = o["activo"]
            if a not in precios or "SPY" not in precios:
                movs.append({"hora": hora, "cuenta": n, "que": "no pudo", "activo": a, "razon": "sin precio fresco"})
                continue
            movs += cu.ejecutar(c, o, precios[a], precios["SPY"], float(m.x["beta"][t, cu.ACTIVOS.index(a)]),
                                decidido.isoformat(timespec="seconds"), fecha, e["memoria"])
        cu.valorar(c, precios)
        if "SPY" in precios:
            c.setdefault("spy_nace", precios["SPY"])
    movs += cu.retirar(e["cuentas"], hora)
    vivas = [c for c in e["cuentas"].values() if c["madre"] and not c["retirada"]]
    if fresco and m.k[t] >= cu.DESDE and m.faltan[t] >= 12 and (m.k[t] + 1) % cu.NACE_CADA == 0 and len(vivas) < cu.MAX_HIJAS:
        e["numero"] += 1
        c, mov = cu.nacer(e["cuentas"], hora, e["numero"])
        if "SPY" in precios:
            c["spy_nace"] = precios["SPY"]
        e["cuentas"][c["id"]] = c
        movs.append(mov)
    # Las retiradas sin posición salen del estado y quedan en su propio archivo.
    for n in [n for n, c in e["cuentas"].items() if c["retirada"] and not c["pos"]]:
        with (SALIDA / "retiradas.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(e["cuentas"].pop(n), ensure_ascii=False) + "\n")
    dia = e["sesiones"].setdefault(fecha, {"vueltas": 0, "movs": 0})
    dia["vueltas"] += 1
    dia["movs"] += sum(x["que"] in ("entra", "sale", "voltea", "reduce") for x in movs)
    dia["valores"] = {n: round(c["valor"], 3) for n, c in e["cuentas"].items()}
    e["ultima"] = cierre.isoformat()
    _anotar(fecha, movs)
    recientes = [json.loads(x) for x in (SALIDA / f"movimientos_{fecha}.jsonl").read_text(encoding="utf-8").splitlines()]
    r = resumen(e, recientes, avisos, precios.get("SPY"), cierre, cu.situacion(m, t))
    r["temporalidades"] = {a: temporalidades.ficha(m.tf, t, i) for i, a in enumerate(cu.ACTIVOS)} if m.tf else {}
    r["titulares_ultima_hora"] = len(ns)
    mios = sorted((n for n in ns if n["simbolos"]), key=lambda n: n["publicado"], reverse=True)
    r["titulares_de_mis_activos"] = len(mios)
    r["ultimos_titulares"] = [{q: n[q] for q in ("publicado", "simbolos")} for n in mios[:6]]  # sin el texto: el repo es público
    ESTADO.write_text(json.dumps(e, ensure_ascii=False, default=float), encoding="utf-8")
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    INFORME.write_text(informe(r), encoding="utf-8")
    print(f"{r['hora_lima']} Lima: {r['frase']}", flush=True)
    return True


# ---------------------------------------------------------------- lo que se cuenta
def _lima(iso: str, formato: str = "%H:%M") -> str:
    return pd.Timestamp(iso).tz_convert(LIMA).strftime(formato)


def fila(c: dict, spy: float | None) -> dict:
    abierto = sum(q["dir"] * q["acciones"] * (q["ultimo"] - q["precio"]) for q in c["pos"].values())
    gana, bruto = c["valor"] - cu.CAPITAL, c["bruto"] + abierto
    contra = cu.CAPITAL * (spy / c["spy_nace"] - 1) if spy and c.get("spy_nace") else None
    return {"cuenta": c["id"], "estilo": c["estilo"], "madre": c["madre"], "nacio": c["nacio"], "usd": round(gana, 2),
            "bruto_usd": round(bruto, 2), "costo_usd": round(c["costos"], 2), "spy_usd": None if contra is None else round(contra, 2),
            "movimientos": c["movs"], "operaciones": c["ops"], "acierto": round(c["ganadas"] / c["ops"], 3) if c["ops"] else None,
            "neto_pb_op": round(cu.media_pb(c), 1) if c["ops"] else None,
            "abiertas": [{"activo": a, "dir": q["dir"], "entro": q["hora"], "precio": q["precio"], "razon": q["razon"], **(q.get("seguimiento") or {})}
                         for a, q in c["pos"].items() if c["estilo"] != "mantener"],
            "tiene": [f"{'compra' if q['dir'] > 0 else 'corto'} {a}" for a, q in c["pos"].items()]}


def razones(memoria: dict, minimo: int = 1) -> list[dict]:
    out = []
    for clave, q in memoria.items():
        dias = q["dias"] + (1 if q["hoy"] else 0)
        suma = q["suma"] + (q["hoy"]["suma"] / q["hoy"]["n"] if q["hoy"] else 0)
        if dias >= minimo:
            razon, _, sit = clave.partition(" | ")
            out.append({"razon": razon, "situacion": sit or "todas", "sesiones": dias, "sesiones_vivo": dias - q.get("de_historia", 0),
                        "operaciones": q["ops"], "acierto": q["ganadas"] / q["ops"],
                        "acierto_por_su_razon": q["por_su_razon"] / q["ops"], "neto_pb": suma / dias,
                        "espero_pb": cu.esperado(memoria, razon, sit) if sit else cu.esperado(memoria, razon, "")})
    return sorted(out, key=lambda x: -x["espero_pb"])


def comparar_7t(filas: list[dict]) -> dict:
    """Las cuentas que obedecen la revisión (y las que además obedecen el seguimiento) contra las mismas sin nada."""
    por = {f["cuenta"]: f for f in filas}
    pares = [(por[n], por[f"{n}-7t"], por[f"{n}-7s"]) for n in (*cu.ESTILOS, "cerebro")]
    return {k: {"usd": round(sum(p[j]["usd"] for p in pares), 2), "operaciones": sum(p[j]["operaciones"] for p in pares),
                "costo_usd": round(sum(p[j]["costo_usd"] for p in pares), 2)} for j, k in enumerate(("sin_revision", "con_revision", "con_seguimiento"))}


def resumen(e: dict, movs: list[dict], avisos: list[str], spy: float | None, cierre: pd.Timestamp, sit: str) -> dict:
    filas = sorted((fila(c, spy) for c in e["cuentas"].values()), key=lambda f: -f["usd"])
    activas = [f for f in filas if f["estilo"] not in ("azar", "mantener")]
    azar = [f for f in filas if f["estilo"] == "azar"]
    dia = e["sesiones"][max(e["sesiones"])]
    con = [f for f in activas if f["movimientos"]]
    en_verde, casi = [f for f in con if f["usd"] > 0], [f for f in con if f["usd"] <= 0]
    frase = (f"{len(filas)} cuentas, {dia['movs']} movimientos hoy. {len(en_verde)} de {len(con)} cuentas que ya operaron van sobre su break even."
             + (f" La mejor es «{con[0]['cuenta']}» (US$ {con[0]['usd']:+.2f} sobre 1.000)." if con else "")
             + (f" La que está más cerca de pasarlo es «{casi[0]['cuenta']}» (le faltan US$ {abs(casi[0]['usd']):.2f})." if casi else ""))
    cerradas = [x for x in movs if x["que"] in ("sale", "voltea", "reduce")]
    return {"cuando": datetime.now(UTC).isoformat(timespec="seconds"), "hora_lima": _lima(cierre.isoformat(), "%d-%m %H:%M"), "frase": frase,
            "limites": "Simulación con precios reales: no hay órdenes ni dinero. Pocas sesiones no prueban nada.", "avisos": avisos, "situacion": sit,
            "sesiones": len(e["sesiones"]), "hoy": {k: dia[k] for k in ("vueltas", "movs")}, "cuentas": filas,
            "azar_usd": round(float(np.mean([f["usd"] for f in azar])), 2) if azar else None,
            "total_activas": {k: round(sum(f[k] for f in activas), 2) for k in ("usd", "bruto_usd", "costo_usd")},
            "veredictos_hoy": pd.Series([x["veredicto"] for x in cerradas], dtype=object).value_counts().to_dict(),
            "comparacion_7t": comparar_7t(filas), "razones": razones(e["memoria"]), "ultimos": movs[-15:][::-1]}


def _mov(x: dict) -> str:
    h = _lima(x["hora"])
    lado = "compra" if x.get("dir", 0) > 0 else "vende en corto"
    if x["que"] == "entra":
        return (f"- {h} · **{x['cuenta']}** {lado} {x['activo']} a {x['precio']:.2f}. Razón: {x['razon_entrada']}."
                + (f" Revisión: {x['revision']['texto']}." if x.get("revision") else ""))
    if x["que"] in ("sale", "voltea", "reduce"):
        return (f"- {h} · **{x['cuenta']}** { {'voltea': 'se da la vuelta en', 'reduce': 'reduce a la mitad'}.get(x['que'], 'sale de')} {x['activo']} a {x['precio']:.2f}: "
                f"US$ {x['usd']:+.2f} tras costos, {x['veredicto']}. {x['razon_salida'][:1].upper() + x['razon_salida'][1:]}.")
    return f"- {h} · **{x['cuenta']}** {x['que']} {x.get('activo', '')}: {x['razon']}.".replace(" :", ":")


def informe(r: dict) -> str:
    def usd(v: float | None) -> str:
        return "–" if v is None else f"{v:+.2f}"
    t = r["total_activas"]
    L = [f"# Las cuentas de PROBABLE · {r['hora_lima']} de Lima (simulación)", "",
         ("Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios "
          "reales. No se manda ninguna orden."), "", *[f"- ⚠ {a}" for a in r["avisos"]], "", r["frase"], "",
         (f"Ahora mismo: {r['situacion']}. Todas las cuentas activas juntas: US$ {t['bruto_usd']:+.2f} antes de costos, US$ {t['costo_usd']:.2f} de "
          f"costos, **US$ {t['usd']:+.2f}** al final. Las que tiran una moneda van en promedio US$ {usd(r['azar_usd'])}."), "",
         "## Marcador", "", "| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |",
         "|---|---:|---:|---:|---:|---:|---:|---|"]
    for f in r["cuentas"]:
        ac = "–" if f["acierto"] is None else f"{100 * f['acierto']:.0f} % de {f['operaciones']}"
        L.append(f"| {f['cuenta']} | **{f['usd']:+.2f}** | {f['bruto_usd']:+.2f} | {f['costo_usd']:.2f} | {usd(f['spy_usd'])} | {f['movimientos']} | {ac} | "
                 f"{', '.join(f['tiene']) or 'nada'} |")
    v = r["comparacion_7t"]
    L += ["", "## ¿Sirve revisar todas las temporalidades antes de entrar?", "",
          (f"Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio "
           f"no está pegado al máximo o mínimo. Van US$ {v['con_revision']['usd']:+.2f} en {v['con_revision']['operaciones']} operaciones; las mismas "
           f"cuentas sin obedecerla, US$ {v['sin_revision']['usd']:+.2f} en {v['sin_revision']['operaciones']}. Las «-7s» además repiten el análisis con la operación abierta "
           f"y reducen, salen o se dan la vuelta: US$ {v['con_seguimiento']['usd']:+.2f} en {v['con_seguimiento']['operaciones']}.")]
    if r.get("titulares_ultima_hora"):
        L += ["", "## Noticias de la última hora", "", f"Leyó {r['titulares_ultima_hora']} titulares; {r['titulares_de_mis_activos']} tocan a los 14 activos."]
        L += [f"- {_lima(n['publicado'])} · {', '.join(n['simbolos'])}" for n in r["ultimos_titulares"]]
    ab = [(f["cuenta"], q) for f in r["cuentas"] for q in f["abiertas"]]
    if ab:
        L += ["", "## Seguimiento de lo que está abierto", "", "| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |",
              "|---|---|---|---:|:-:|---|"]
        for n, q in ab:
            L.append(f"| {n} | {'compra' if q['dir'] > 0 else 'corto'} {q['activo']} a {q['precio']:.2f} | {_lima(q['entro'])} | {q.get('va_pb', 0):+.0f} | "
                     f"{q.get('al_entrar', '–')} → {q.get('a_favor', '–')} | {(q.get('decision') or 'recién abierta')}{': ' + q['porque'] if q.get('porque') else ''} |")
        L += ["", "Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar."]
    fs = r.get("temporalidades") or {}
    if fs:
        flecha = {"sube": "↑", "baja": "↓", "lateral": "→", "sin datos": "–"}
        nombres = temporalidades.NOMBRES
        L += ["", "| activo | precio | " + " | ".join(nombres) + " | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |",
              "|---|---:|" + ":-:|" * len(nombres) + "---:|---:|---|---|"]
        for a, x in fs.items():
            q = x["temporalidades"]
            L.append(f"| {a} | {x['precio'] or 0:.2f} | " + " | ".join(flecha[q[n]["tendencia"]] for n in nombres)
                     + f" | {q['hoy']['minimo'] or 0:.2f} | {q['hoy']['maximo'] or 0:.2f} | "
                     + " | ".join("la revisión lo aprueba" if x[z]["aprueba"] else "no" for z in ("comprar", "vender")) + " |")
        L += ["", "«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen."]
    L += ["", "## Lo último que hicieron", "", *[_mov(x) for x in r["ultimos"]], "", "## ¿Sus razones eran ciertas? (hoy)", ""]
    L += [f"- {v[:1].upper() + v[1:]}: {n}" for v, n in r["veredictos_hoy"].items()] or ["- Aún no se cierra ninguna operación."]
    L += ["", "## Qué razón funciona en qué situación", "",
          ("Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con "
           "pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %)."), "",
          "| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |", "|---|---|---:|---:|---:|---:|---:|"]
    qs = r["razones"]
    for q in qs[:12] + [x for x in qs[-6:] if x not in qs[:12]]:
        L.append(f"| {q['razon']} | {q['situacion']} | {q['sesiones']} ({q['sesiones_vivo']}) | {q['operaciones']} | {100 * q['acierto']:.0f} % | {q['neto_pb']:+.1f} | {q['espero_pb']:+.1f} |")
    L += ["", "## Cuándo creerle a una cuenta (fijado antes de empezar)", "",
          ("Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, "
           f"y más que SPY y que las monedas. Van {r['sesiones']} sesiones.")]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- historia 2022–2024
def simular(m: cu.Mercado, dias: list[int], cs: dict[str, dict] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Las fundadoras sobre el pasado: deciden al cierre de cada vela y ejecutan en la apertura de la siguiente."""
    cs = cs or cu.fundar("historia")
    memoria: dict = {}
    valores, ops = [], []
    for d in dias:
        filas = np.flatnonzero(m.dia == d)
        fecha = m.fecha(filas[0])
        cu.cerrar_memoria(memoria, fecha)
        for t in filas[:-1]:
            pr = m.x["o"][t + 1]
            hora = m.cierres[t].isoformat()
            visto = dict(zip(cu.ACTIVOS, m.x["c"][t], strict=True))
            for c in cs.values():
                if c["pos"]:
                    cu.valorar(c, visto)  # como en vivo: el tamaño de lo nuevo sale del capital de ahora
                for o in cu.decidir(c, m, t, memoria):
                    a = cu.ACTIVOS.index(o["activo"])
                    ops += cu.ejecutar(c, o, float(pr[a]), float(pr[0]), float(m.x["beta"][t, a]), hora, fecha,
                                       memoria)
        cierre = dict(zip(cu.ACTIVOS, m.x["c"][filas[-1]], strict=True))
        valores.append({"fecha": fecha, **{n: cu.valorar(c, cierre) for n, c in cs.items()}})
    cu.cerrar_memoria(memoria, "9999")
    return pd.DataFrame(valores).set_index("fecha"), pd.DataFrame([x for x in ops if x["que"] != "entra"]), memoria


def _p(x: np.ndarray, rng: np.random.Generator, bloque: int = 5, n: int = 5000) -> tuple[float, float, float]:
    """p unilateral de media > 0 e intervalo de 90 %, bootstrap circular por bloques de sesiones."""
    T = len(x)
    ini = rng.integers(0, T, (n, T // bloque + 1))
    idx = ((ini[:, :, None] + np.arange(bloque)) % T).reshape(n, -1)[:, :T]
    b = x[idx].mean(axis=1)
    return float(((b - x.mean()) >= x.mean()).mean()), float(np.quantile(b, 0.05)), float(np.quantile(b, 0.95))


def bajar_velas(ruta: Path, desde: date, hasta: date, simbolos: tuple[str, ...] = cu.ACTIVOS) -> pd.DataFrame:
    """Velas SIP de 5 min, año por año y al ritmo lento para no estorbar a la cuenta paper."""
    if not ruta.exists():
        partes = []
        for y in range(desde.year, hasta.year + 1):
            partes.append(barras(max(datetime(y, 1, 1), datetime(desde.year, desde.month, desde.day)), min(datetime(y, 12, 31, 23), datetime(hasta.year, hasta.month, hasta.day, 23)), "sip", 1.0, simbolos))
            print(f"velas {y}: {len(partes[-1]):,}", flush=True)
        pd.concat(partes, ignore_index=True).to_parquet(ruta, index=False)
    return pd.read_parquet(ruta)


def historia(carpeta: Path) -> None:
    load_dotenv(RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    s = sesiones(INICIO - timedelta(days=25), FIN)
    rv, rn = carpeta / "cuentas_5m.parquet", carpeta / "cuentas_noticias.json"
    velas = bajar_velas(rv, date(2021, 12, 1), FIN)
    if not rn.exists():
        rn.write_text(json.dumps(titulares(datetime(2024, 1, 1), datetime(2024, 12, 31, 23), 1.0)), encoding="utf-8")
    ns = json.loads(rn.read_text(encoding="utf-8"))
    print(f"titulares 2024: {len(ns):,}", flush=True)
    m = cu.mercado(velas, s, ns, diarias(datetime(2019, 12, 1), datetime(2024, 12, 31, 23)))
    dias = [d for d in range(len(s)) if s.index[d].date() >= INICIO]
    v, ops, memoria = simular(m, dias)
    MEMORIA.write_text(json.dumps(memoria, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(tabla(v, ops, memoria), encoding="utf-8")
    RESULTADOS_7T.write_text(tabla_7t(v, ops), encoding="utf-8")
    RESULTADOS_7S.write_text(tabla_7s(v, ops), encoding="utf-8")
    exportar(v)
    print(RESULTADOS.read_text(encoding="utf-8"), RESULTADOS_7T.read_text(encoding="utf-8"), RESULTADOS_7S.read_text(encoding="utf-8"), sep="\n")


def exportar(v: pd.DataFrame) -> None:
    """Neto diario de 2022–2024 por cuenta (sin precios). `noticias` solo existe en 2024."""
    r = 1e4 * (v / v.shift(1).fillna(cu.CAPITAL) - 1)
    r["azar"] = r[[c for c in r if c.startswith("azar-")]].mean(axis=1)
    EXAMEN.mkdir(parents=True, exist_ok=True)
    for n in (*cu.ESTILOS, "cerebro", "azar", *(f"{q}-{z}" for z in ("7t", "7s") for q in (*cu.ESTILOS, "cerebro"))):
        x = r[n].loc[r.index >= "2024-01-01"] if n.startswith("noticias") else r[n]
        (EXAMEN / f"cuentas_{n}.json").write_text(json.dumps(
            {"pieza": f"cuentas_{n}", "unidad": "pb por día sobre el capital de la cuenta", "diario": x.round(3).to_dict()},
            ensure_ascii=False, indent=0), encoding="utf-8")


def tabla(v: pd.DataFrame, ops: pd.DataFrame, memoria: dict) -> str:
    rng = np.random.default_rng(SEMILLA)
    r = 1e4 * (v / v.shift(1).fillna(cu.CAPITAL) - 1)
    L = ["# LAB-CM1 · resultados con 2022–2024", "", "Generado por `herramientas/cuentas.py historia`. Cuentas de US$ 1.000; costos incluidos.", "",
         ("| cuenta | sesiones | operaciones por sesión | acierto | antes de costos (pb/op) | costo (pb/op) | neto (pb/op) | neto por sesión (pb) | IC 90 % | "
          "p | US$ 1.000 terminan en |"), "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|"]
    ps = {}
    for n in v.columns:
        x, g = r[n], ops.loc[ops.cuenta == n] if len(ops) else ops
        if n == "noticias":
            x = x.loc[x.index >= "2024-01-01"]
        p, lo, hi = _p(x.to_numpy(), rng)
        if n in cu.ESTILOS or n == "cerebro":
            ps[n] = p
        b, q = (g.bruto_pb.mean(), g.neto_pb.mean()) if len(g) else (np.nan, np.nan)
        ac = f"{100 * (g.neto_pb > 0).mean():.0f} %" if len(g) else "–"
        L.append(f"| {n} | {len(x)} | {len(g) / len(x):.1f} | {ac} | {b:+.2f} | {b - q:.2f} | {q:+.2f} | {x.mean():+.2f} | {lo:+.2f} a {hi:+.2f} | {p:.3f} | "
                 f"{v[n].iloc[-1]:,.0f} |")
    orden, pasa, sigue = sorted(ps, key=ps.get), [], True
    for i, n in enumerate(orden):
        sigue = sigue and ps[n] <= 0.05 / (len(orden) - i)
        if sigue:
            pasa.append(n)
    L += ["", f"**Veredicto (Holm, 7 cuentas al 5 %):** {'pasan ' + ', '.join(pasa) if pasa else 'ninguna gana dinero de forma demostrada después de costos'}.", "",
          "## Por año, neto por sesión (pb)", "", "| cuenta | 2022 | 2023 | 2024 |", "|---|---:|---:|---:|"]
    for n in v.columns:
        L.append(f"| {n} | " + " | ".join(f"{r[n].loc[r.index.str.startswith(y)].mean():+.1f}" for y in ("2022", "2023", "2024")) + " |")
    L += ["", "## Contraste de razones", "", "| cuenta | " + " | ".join(V := sorted(ops.veredicto.unique())) + " |", "|---|" + "---:|" * len(V)]
    for n, g in ops.groupby("cuenta", sort=False):
        L.append(f"| {n} | " + " | ".join(f"{100 * (g.veredicto == q).mean():.0f} %" for q in V) + " |")
    L += ["", "## Razones y situaciones con mejor y peor resultado (descriptivo, sin corregir)", "",
          "| razón | situación | sesiones | operaciones | neto por sesión (pb) | t | espera (pb) |", "|---|---|---:|---:|---:|---:|---:|"]
    qs = [q for q in razones(memoria, 30)]
    for q in qs[:10] + [x for x in qs[-8:] if x not in qs[:10]]:
        z = memoria[q["razon"] + ("" if q["situacion"] == "todas" else f" | {q['situacion']}")]
        sd = np.sqrt(max(z["suma2"] / z["dias"] - (z["suma"] / z["dias"]) ** 2, 1e-9) / z["dias"])
        L.append(f"| {q['razon']} | {q['situacion']} | {q['sesiones']} | {q['operaciones']} | {q['neto_pb']:+.1f} | {q['neto_pb'] / sd:+.1f} | {q['espero_pb']:+.1f} |")
    costo = np.mean([costo_ida_vuelta(a) for a in cu.ACTIVOS]) * 1e4
    L += ["", f"Costo medio de ida y vuelta supuesto en los 14 activos: {costo:.1f} pb."]
    return "\n".join(L) + "\n"


def tabla_7t(v: pd.DataFrame, ops: pd.DataFrame) -> str:
    """LAB-CM2. Sobre las operaciones de las 6 cuentas sin filtro: ¿a las que la revisión aprueba les va mejor?"""
    rng = np.random.default_rng(SEMILLA)
    x = ops.loc[ops.cuenta.isin(cu.ESTILOS) & ops.revision.map(lambda q: bool(q) and q.get("a_favor") is not None)].copy()
    x["si"], x["n"] = x.revision.map(lambda q: q["aprueba"]), x.revision.map(lambda q: q["a_favor"])
    x["fecha"] = x.hora.str[:10]
    g = x.groupby(["fecha", "si"]).neto_pb.agg(["sum", "size"]).unstack(fill_value=0.0)
    dias = sorted(set(x.fecha))
    S = {b: g["sum"].get(b, pd.Series(0.0, g.index)).reindex(dias).to_numpy() for b in (True, False)}
    N = {b: g["size"].get(b, pd.Series(0.0, g.index)).reindex(dias).to_numpy() for b in (True, False)}
    T, B = len(dias), 5
    idx = ((rng.integers(0, T, (5000, T // B + 1))[:, :, None] + np.arange(B)) % T).reshape(5000, -1)[:, :T]
    m = {b: S[b][idx].sum(1) / np.maximum(N[b][idx].sum(1), 1) for b in (True, False)}
    si, no = S[True].sum() / max(N[True].sum(), 1), S[False].sum() / max(N[False].sum(), 1)
    dif = m[True] - m[False]
    p1, p2 = float((dif - (si - no) >= si - no).mean()), float((m[True] - si >= si).mean())
    ps = sorted([("H1", p1), ("H2", p2)], key=lambda q: q[1])
    pasa = [ps[0][0]] if ps[0][1] <= 0.025 else []
    pasa += [ps[1][0]] if pasa and ps[1][1] <= 0.05 else []
    q = np.quantile(dif, [0.05, 0.95])
    L = ["# LAB-CM2 · ¿sirve revisar todas las temporalidades antes de entrar? (2022–2024)", "",
         "Generado por `herramientas/cuentas.py historia`. Costos incluidos.", "",
         (f"- **H1, la revisión separa buenas de malas:** aprobadas {si:+.2f} pb por operación ({int(N[True].sum()):,}), rechazadas {no:+.2f} pb "
          f"({int(N[False].sum()):,}). Diferencia {si - no:+.2f} pb, IC 90 % {q[0]:+.2f} a {q[1]:+.2f}, p {p1:.3f}."),
         f"- **H2, las aprobadas ganan dinero:** {si:+.2f} pb por operación tras costos, p {p2:.3f}.", "",
         f"**Veredicto (Holm, 2 pruebas al 5 %):** {'pasa ' + ' y '.join(pasa) if pasa else 'no pasa ninguna'}.", "",
         "## Según cuántas temporalidades iban a favor", "", "| a favor (de 7) | operaciones | acierto | antes de costos (pb) | neto (pb) |", "|---:|---:|---:|---:|---:|"]
    for n, z in x.groupby("n"):
        L.append(f"| {n} | {len(z):,} | {100 * (z.neto_pb > 0).mean():.0f} % | {z.bruto_pb.mean():+.2f} | {z.neto_pb.mean():+.2f} |")
    L += ["", "## Por estilo", "", "| estilo | aprobadas: operaciones | neto (pb) | rechazadas: operaciones | neto (pb) | US$ 1.000 sin revisión | con revisión |", "|---|---:|---:|---:|---:|---:|---:|"]
    for n in (*cu.ESTILOS, "cerebro"):
        z = x.loc[x.cuenta == n]
        a, b = z.loc[z.si].neto_pb, z.loc[~z.si].neto_pb
        c = [f"{len(a):,}", f"{a.mean():+.2f}", f"{len(b):,}", f"{b.mean():+.2f}"] if len(a) and len(b) else ["–"] * 4
        L.append(f"| {n} | " + " | ".join(c) + f" | {v[n].iloc[-1]:,.0f} | {v[n + '-7t'].iloc[-1]:,.0f} |")
    return "\n".join(L) + "\n"


def tabla_7s(v: pd.DataFrame, ops: pd.DataFrame) -> str:
    """LAB-CM3. Mismo filtro de entrada; una gemela sigue la operación con la revisión y la otra la deja a su regla."""
    rng = np.random.default_rng(SEMILLA)
    r = 1e4 * (v / v.shift(1).fillna(cu.CAPITAL) - 1)
    ns = (*cu.ESTILOS, "cerebro")
    con, sin = r[[f"{n}-7s" for n in ns]].mean(axis=1), r[[f"{n}-7t" for n in ns]].mean(axis=1)
    (p1, lo1, hi1), (p2, lo2, hi2) = _p((con - sin).to_numpy(), rng), _p(con.to_numpy(), rng)
    ps = sorted([("H1", p1), ("H2", p2)], key=lambda q: q[1])
    pasa = [ps[0][0]] if ps[0][1] <= 0.025 else []
    pasa += [ps[1][0]] if pasa and ps[1][1] <= 0.05 else []
    L = ["# LAB-CM3 · ¿sirve seguir revisando las temporalidades con la operación abierta? (2022–2024)", "",
         "Generado por `herramientas/cuentas.py historia`. Costos incluidos. Media de 7 cuentas por sesión.", "",
         f"- **H1, seguir mejora frente a dejar correr:** {(con - sin).mean():+.2f} pb por sesión, IC 90 % {lo1:+.2f} a {hi1:+.2f}, p {p1:.3f}.",
         f"- **H2, las que siguen ganan dinero:** {con.mean():+.2f} pb por sesión, IC 90 % {lo2:+.2f} a {hi2:+.2f}, p {p2:.3f}.", "",
         f"**Veredicto (Holm, 2 pruebas al 5 %):** {'pasa ' + ' y '.join(pasa) if pasa else 'no pasa ninguna'}.", "",
         "| cuenta | US$ 1.000 dejando correr (-7t) | siguiendo (-7s) | movimientos -7t | movimientos -7s | peor caída -7t | peor caída -7s |", "|---|---:|---:|---:|---:|---:|---:|"]
    for n in ns:
        a, b = f"{n}-7t", f"{n}-7s"
        cae = {q: 100 * (v[q] / np.maximum(v[q].cummax(), cu.CAPITAL) - 1).min() for q in (a, b)}
        L.append(f"| {n} | {v[a].iloc[-1]:,.0f} | {v[b].iloc[-1]:,.0f} | {(ops.cuenta == a).sum():,} | {(ops.cuenta == b).sum():,} | {cae[a]:.1f} % | {cae[b]:.1f} % |")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("que", choices=["esperar", "mirar", "historia", "noticias"])
    ap.add_argument("carpeta", nargs="?", default="datos")
    ap.add_argument("--minutos", type=float, default=330)
    a = ap.parse_args(argv)
    if a.que == "historia":
        historia(Path(a.carpeta))
        return 0
    if a.que == "noticias":
        probar_noticias()
        return 0
    if a.que == "mirar":
        return 0 if mirar() else 1
    ahora = datetime.now(UTC)
    cual = proxima(ahora, _json(ESTADO, {}).get("ultima"))
    if cual is None or cual - ahora > timedelta(minutes=a.minutos):
        print("No queda ninguna vela que mirar en este turno.")
        return 1
    time.sleep(max(0.0, (cual + ESPERA - datetime.now(UTC)).total_seconds()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
