"""Seguidor de movimientos públicos (pedido de Rivera, 27-dic-2026: «que PROBABLE haga lo mismo» que las apps que siguen
a grandes inversores y congresistas). Lee cada noche las fuentes oficiales gratis, anota lo nuevo y después lo califica.

    uv run --with pypdf python -m herramientas.movimientos seguir      # busca lo nuevo y lo anota
    uv run python -m herramientas.movimientos calificar                # pone nota a las compras que cumplieron plazo
    uv run python -m herramientas.movimientos contar [Buffett|NVDA]    # lo mismo que responde la mente

Fuentes: 13F (cartera trimestral de 20 inversores), 13D (activistas con más de 5 %), formulario 4 (compras de directivos
desde US$500.000), declaraciones de la Cámara de Representantes, informes 278-T del presidente Trump (oficina de ética, OGE) y
posiciones abiertas de 20 cuentas de cripto de Hyperliquid, con otras 20 al azar para comparar. Salidas, en la rama `movimientos`:
- `salidas/movimientos.jsonl`: un renglón por movimiento, con cuándo se publicó y cuándo lo vio PROBABLE.
- `salidas/movimientos_estado.json`: hasta dónde leyó. `salidas/movimientos_resumen.json`: para la mente.
- `coordinacion/Movimientos.md`: para leer.

No manda órdenes ni vota. Solo cuentan para la nota las compras vistas a tiempo (hasta 4 días después de publicarse)."""

from __future__ import annotations

import json
import os
import random
import sys
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

from herramientas import fuentes_publicas as fp
from probable import movimientos as mv

RAIZ = Path(__file__).resolve().parents[1]
DIARIO = RAIZ / "salidas" / "movimientos.jsonl"
ESTADO = RAIZ / "salidas" / "movimientos_estado.json"
RESUMEN = RAIZ / "salidas" / "movimientos_resumen.json"
INFORME = RAIZ / "coordinacion" / "Movimientos.md"
MIN_DIRECTIVO = 500_000  # US$ comprados en bolsa en una presentación
DIAS_ATRAS, A_TIEMPO = 10, 4  # cuánto mira hacia atrás la primera vez; días entre publicarse y verse para que cuente
PLAZOS, COSTO = (5, 21, 63), 0.003
# Cuentas de Hyperliquid (reglas fijadas el 29-dic-2026, antes de ver un solo resultado)
N_CUENTAS, MIN_CUENTA, PESO_CRIPTO, PLAZOS_CRIPTO, COSTO_CRIPTO = 20, 100_000, 0.25, (1, 5, 21), 0.002
TARDISIMO = 90  # días entre operar y publicar: más que eso es una declaración muy atrasada, se guarda pero no se muestra ni cuenta
GENERICAS = {"AMERICAN", "FIRST", "UNITED", "GENERAL", "NATIONAL", "NEW", "THE", "INTERNATIONAL", "GLOBAL", "ISHARES", "SPDR", "VANGUARD"}
COMPRAS = ("compra", "compra nueva", "entra con más de 5 %")


def leer() -> list[dict]:
    try:
        return [json.loads(x) for x in DIARIO.read_text(encoding="utf-8").splitlines() if x.strip()]
    except OSError:
        return []


def _json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def _escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def vieja(x: dict) -> bool:
    try:
        return (date.fromisoformat(x["publicado"]) - date.fromisoformat(x["operado"])).days > TARDISIMO
    except (KeyError, TypeError, ValueError):
        return False  # los 13F dicen «antes del …» y los 13D no traen fecha de operación


def _de(archivo: str) -> str:
    return fp.EDGAR + archivo


# ---------------- fuentes ----------------

def sin_renombres(cambios: list[dict]) -> list[dict]:
    """Quita el par «vende todo» + «compra nueva» de la misma empresa: solo le cambió el código, no hubo operación."""
    def raiz(c: dict) -> str:
        x = c["empresa"].upper().split()
        return x[0] if x and x[0] not in GENERICAS else c["empresa"].upper()
    lados = {que: {raiz(c) for c in cambios if c["que"] == que} for que in ("vende todo", "compra nueva")}
    ambos = lados["vende todo"] & lados["compra nueva"]
    return [c for c in cambios if c["que"] not in lados or raiz(c) not in ambos]


def carteras(filas: list[tuple], conocidas: set[str], cod: Callable[[], fp.Codigos], estado: dict | None = None) -> list[dict]:
    """13F nuevos de la lista, comparados con la foto del trimestre anterior. En `estado` queda la última cartera de cada uno,
    también si no trajo cambios grandes."""
    por_quien: dict[str, dict[str, tuple]] = {}
    for forma, nombre, _cik, dia, archivo in filas:
        if forma == "13F-HR" and (q := mv.persona(nombre, mv.FONDOS)):
            por_quien.setdefault(q, {})[archivo] = (dia, archivo)
    out = []
    for quien, x in por_quien.items():
        ultimas = sorted(x.values(), reverse=True)[:3]
        if len(ultimas) < 2 or ultimas[0][1] in conocidas:
            continue
        fotos = {p: (dia, a, c) for dia, a in ultimas for p, c in [mv.cartera_13f(fp.documento(_de(a)))] if p and c}
        periodos = sorted(fotos, reverse=True)
        if len(periodos) < 2 or not 80 <= (periodos[0] - periodos[1]).days <= 100:
            print(f"13F de {quien}: sin dos trimestres seguidos, no se compara", flush=True)
            continue
        dia, archivo, ahora = fotos[periodos[0]]
        cambios = sin_renombres(mv.cambios_13f(fotos[periodos[1]][2], ahora))
        if estado is not None:
            estado[quien] = {"publicado": str(dia), "cierre": str(periodos[0]), "cambios": len(cambios)}
        for c in cambios:
            s = cod().simbolo(c["cusip"])
            out.append({"id": f"{archivo}#{c['cusip']}", "fuente": "13F", "quien": quien, "que": c["que"],
                        "activo": fp.en_alpaca(s) if s else None, "empresa": c["empresa"].title(), "peso": round(c["peso"], 4),
                        "operado": f"antes del {periodos[0]}", "publicado": str(dia), "enlace": _de(archivo)})
        conocidas.add(ultimas[0][1])
    return out


def activistas(filas: list[tuple], cod: Callable[[], fp.Codigos]) -> list[dict]:
    vistos, out = set(), []
    for forma, nombre, _cik, dia, archivo in filas:
        acceso = archivo.rsplit("/", 1)[1]
        if forma not in mv.FORMAS_13D or acceso in vistos or not (q := mv.persona(nombre, mv.ACTIVISTAS)):
            continue
        vistos.add(acceso)
        c = mv.cusip_13d(fp.documento(_de(archivo), 400_000))
        s = cod().simbolo(c) if c else None
        empresa = next((n for f, n, _, _, a in filas if a.endswith(acceso) and not mv.persona(n, mv.ACTIVISTAS)), "")
        out.append({"id": acceso, "fuente": "13D", "quien": q, "que": "entra con más de 5 %",
                    "activo": fp.en_alpaca(s) if s else None, "empresa": empresa.title(), "publicado": str(dia), "enlace": _de(archivo)})
    return out


def directivos(filas: list[tuple]) -> list[dict]:
    unicos = {a.rsplit("/", 1)[1]: (dia, a) for forma, _n, _c, dia, a in filas if forma == "4"}
    out = []
    for (acceso, (dia, a)), x in zip(unicos.items(), fp.en_paralelo(
            lambda y: mv.compra_directivo(fp.documento(_de(y[1]))), unicos.values()), strict=True):
        if x and x["monto"] >= MIN_DIRECTIVO:
            out.append({"id": acceso, "fuente": "directivo", "quien": x["quien"], "puesto": x["puesto"], "que": "compra",
                        "activo": None if (x["simbolo"] or "NONE").upper() in ("NONE", "N/A", "NA") else x["simbolo"],
                        "empresa": x["empresa"].title(), "monto": round(x["monto"]),
                        "operado": x["operado"], "publicado": str(dia), "enlace": _de(a)})
    return out


def congreso(hoy: date, desde: date, conocidas: set[str]) -> list[dict]:
    out = []
    for anio in sorted({desde.year, hoy.year}):
        for d in fp.camara(anio):
            if d["publicado"] < desde or d["doc"] in conocidas or not d["doc"].startswith("2"):
                continue
            url = fp.url_camara(d | {"anio": anio})
            juntas: dict[tuple, dict] = {}
            for o in mv.operaciones_camara(fp.texto_pdf(url)):
                if (d["publicado"] - o["operado"]).days > TARDISIMO:
                    continue  # operaciones de hace años en una corrección tardía: no son un movimiento de ahora
                k = (o["simbolo"], o["que"])
                x = juntas.setdefault(k, {"monto": 0, "operado": o["operado"]})
                x["monto"] += o["monto_min"]
                x["operado"] = min(x["operado"], o["operado"])
            out += [{"id": f"{d['doc']}#{s}#{que}", "fuente": "congreso", "quien": d["quien"], "puesto": d["distrito"], "que": que,
                     "activo": s, "empresa": "", "monto": x["monto"], "operado": str(x["operado"]),
                     "publicado": str(d["publicado"]), "enlace": url} for (s, que), x in juntas.items()]
            conocidas.add(d["doc"])
    return out


def presidente(hoy: date, conocidas: set[str], estado: dict) -> list[dict]:
    """Operaciones de Trump según sus informes 278-T, que salen más o menos una vez al mes. La primera vez, solo el último."""
    informes = fp.informes_oge("Trump, Donald J")
    if not informes:
        raise ValueError("el buscador de la OGE no devolvió ningún informe")
    nuevos = [d for d in informes if d["doc"] not in conocidas and (d is informes[0] or (hoy - d["publicado"]).days <= DIAS_ATRAS)]
    out = []
    nombres = fp.nombres() if nuevos else None
    for d in reversed(nuevos):
        ops, sin_leer = mv.operaciones_oge(fp.texto_pdf(d["enlace"]), d["publicado"])
        if not ops and not sin_leer:
            raise ValueError(f"no se pudo leer {d['enlace']}")
        juntas, sin_nombre = mv.juntar_oge(ops, nombres.simbolo)
        out += [{"id": f"{d['doc']}#{x['activo']}", "fuente": "presidente", "quien": mv.TRUMP, "que": x["que"],
                 "activo": fp.en_alpaca(x["activo"].replace("-", ".")), "empresa": "", "monto": x["monto"], "veces": x["veces"],
                 "publicado": str(d["publicado"]), "enlace": d["enlace"]} | ({"operado": str(x["operado"])} if x["operado"] else {}) for x in juntas]
        estado.update(publicado=str(d["publicado"]), enlace=d["enlace"], leidas=len(ops), sin_nombre=sin_nombre, sin_leer=sin_leer)
        conocidas.add(d["doc"])
    return out


def elegir_cuentas(filas: list[dict], hoy: date) -> dict:
    """La lista de Hyperliquid se fija una sola vez: las 20 que más ganaron desde siempre y 20 al azar de la misma tabla."""
    def dato(f: dict, ventana: str, cual: str) -> float:
        return float(dict(f["windowPerformances"]).get(ventana, {}).get(cual, 0))
    aptas = sorted((f for f in filas if float(f["accountValue"]) >= MIN_CUENTA and dato(f, "month", "vlm") > 0), key=lambda f: -dato(f, "allTime", "pnl"))
    corta = [{"cuenta": f["ethAddress"], "nombre": f.get("displayName") or f"{f['ethAddress'][:6]}…{f['ethAddress'][-4:]}"} for f in aptas]
    if len(corta) < 2 * N_CUENTAS:
        raise ValueError("la tabla de Hyperliquid llegó incompleta")
    return {"fijada": str(hoy), "cripto": corta[:N_CUENTAS], "cripto_azar": random.Random(1).sample(corta[N_CUENTAS:], N_CUENTAS)}


def traders_cripto(ahora: datetime, estado: dict) -> list[dict]:
    """Apuestas nuevas de esas cuentas: lo que hoy tienen abierto y ayer no. El primer día solo se guarda la foto."""
    if "fijada" not in estado:
        estado.update(elegir_cuentas(fp.hyperliquid()["leaderboardRows"], ahora.date()))
    antes, fotos, out = estado.get("fotos", {}), {}, []
    for f in ("cripto", "cripto_azar"):
        for c in estado[f]:
            r = fp.hyperliquid({"type": "clearinghouseState", "user": c["cuenta"]})
            total = float(r["marginSummary"]["accountValue"])
            foto = {}
            for p in (x["position"] for x in r["assetPositions"]):
                valor = float(p["positionValue"])
                if total > 0 and valor >= PESO_CRIPTO * total:
                    foto[p["coin"]] = mv.SUBE if float(p["szi"]) > 0 else mv.BAJA
                    if c["cuenta"] in antes and antes[c["cuenta"]].get(p["coin"]) != foto[p["coin"]]:
                        out.append({"id": f"{c['cuenta']}#{p['coin']}#{ahora:%Y%m%d}", "fuente": f, "quien": c["nombre"], "que": foto[p["coin"]],
                                    "activo": f"{p['coin']}/USD", "empresa": "", "monto": round(valor), "publicado": str(ahora.date()),
                                    "enlace": f"https://app.hyperliquid.xyz/explorer/address/{c['cuenta']}"})
            fotos[c["cuenta"]] = foto
    estado["fotos"] = fotos
    return out


def seguir(ahora: datetime) -> list[dict]:
    """Lee lo publicado desde la última vez. Si una fuente falla, las demás se guardan y esa se reintenta mañana."""
    est, diario = _json(ESTADO), leer()
    hoy = ahora.date()
    conocidas = set(est.get("documentos", []))
    guardado: dict[str, fp.Codigos] = {}

    def cod() -> fp.Codigos:  # solo se baja si hay algo que traducir
        if "c" not in guardado:
            guardado["c"] = fp.codigos(hoy - timedelta(days=150), hoy)
        return guardado["c"]

    ultimo = date.fromisoformat(est["sec_hasta"]) if est.get("sec_hasta") else hoy - timedelta(days=DIAS_ATRAS)
    fallas, nuevos = [], []

    def intentar(nombre: str, f: Callable[[], list[dict]]) -> bool:
        try:
            x = f()
        except Exception as e:  # noqa: BLE001 — una fuente caída no debe tapar a las otras
            fallas.append(nombre)
            print(f"::warning::{nombre}: {type(e).__name__}: {e}", flush=True)
            return False
        print(f"{nombre}: {len(x)} movimientos", flush=True)
        nuevos.extend(x)
        return True

    diarias: list[tuple] = []
    dias: list[date] = []

    def indices() -> list[dict]:
        for n in range(1, (hoy - ultimo).days + 1):
            if x := fp.indice_diario(ultimo + timedelta(days=n)):
                diarias.extend(x)
                dias.append(ultimo + timedelta(days=n))
        return []

    if intentar("índice diario de la SEC", indices) and dias:
        ok = [intentar("activistas (13D)", lambda: activistas(diarias, cod)), intentar("directivos (formulario 4)", lambda: directivos(diarias))]
        if all(ok):
            est["sec_hasta"] = str(max(dias))

    def trece_f() -> list[dict]:
        t = hoy.year * 4 + (hoy.month - 1) // 3
        filas = [f for k in range(t - 2, t + 1) for f in fp.indice_trimestral(k // 4, k % 4 + 1)]
        if not filas:
            raise ValueError("los índices trimestrales llegaron vacíos")
        leidos, fotos = set(conocidas), dict(est.get("carteras", {}))
        x = carteras([*filas, *diarias], leidos, cod, fotos)
        conocidas.update(leidos)  # solo si terminó: si falla a la mitad, se vuelve a leer todo
        est["carteras"] = fotos
        return x

    def camara() -> list[dict]:
        leidos = set(conocidas)
        x = congreso(hoy, hoy - timedelta(days=30), leidos)
        conocidas.update(leidos)
        return x

    if est.get("pendiente_13f", True) or any(f[0] == "13F-HR" and mv.persona(f[1], mv.FONDOS) for f in diarias):
        est["pendiente_13f"] = not intentar("grandes fondos (13F)", trece_f)  # si falla, se reintenta aunque nadie más presente
    intentar("Cámara de Representantes", camara)

    def oge() -> list[dict]:
        leidos, p = set(conocidas), dict(est.get("presidente", {}))
        x = presidente(hoy, leidos, p)
        conocidas.update(leidos)
        est["presidente"] = p
        return x

    def hyper() -> list[dict]:
        c = dict(est.get("cripto", {}))
        x = traders_cripto(ahora, c)
        est["cripto"] = c
        return x

    intentar("Presidente Trump (OGE)", oge)
    intentar("traders de cripto (Hyperliquid)", hyper)

    ya = {x["id"] for x in diario}
    agregados = []
    for x in nuevos:
        if x["id"] not in ya:
            ya.add(x["id"])
            tarde = (hoy - date.fromisoformat(x["publicado"])).days
            agregados.append(x | {"visto": ahora.isoformat(timespec="seconds"), "a_tiempo": tarde <= A_TIEMPO and not vieja(x)})
    _escribir(DIARIO, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in [*diario, *agregados]))
    _escribir(ESTADO, json.dumps(est | {"documentos": sorted(conocidas), "fallas": fallas, "corrida": ahora.isoformat()},
                                 ensure_ascii=False, indent=1))
    return agregados


# ---------------- notas ----------------

def velas(simbolos: list[str], desde: date):
    import pandas as pd
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from herramientas import lab81
    cli = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    partes = []

    def pedir(lote: list[str]) -> None:
        try:
            df = cli.get_stock_bars(StockBarsRequest(
                symbol_or_symbols=lote, timeframe=TimeFrame.Day, start=datetime(desde.year, desde.month, desde.day, tzinfo=UTC),
                end=datetime.now(UTC) - timedelta(minutes=20), feed=DataFeed.SIP, adjustment=Adjustment.ALL)).df
            if len(df):
                partes.append(df.reset_index()[["symbol", "timestamp", "open", "close", "volume"]])
        except Exception as e:  # noqa: BLE001 — un símbolo raro no debe tumbar el lote: se parte en dos
            if len(lote) > 1:
                pedir(lote[:len(lote) // 2])
                pedir(lote[len(lote) // 2:])
            else:
                print(f"sin precios para {lote}: {type(e).__name__}", flush=True)
    for i in range(0, len(simbolos), 100):
        pedir(simbolos[i:i + 100])
    o, c, _ = lab81.matrices(pd.concat(partes, ignore_index=True))
    return o, c


def calificar(diario: list[dict], o, c, cerradas: date) -> int:
    """Nota de cada compra vista a tiempo: apertura de la sesión siguiente a verla → cierre a 5, 21 y 63 sesiones, contra
    SPY y con costo. `cerradas`: última sesión ya terminada."""
    fechas = [f for f in c.index if f <= cerradas]
    puestas = 0
    for x in diario:
        a = x.get("activo")
        if not x.get("a_tiempo") or x["que"] not in COMPRAS or a not in c.columns:
            continue
        i = int(np.searchsorted(np.array(fechas), datetime.fromisoformat(x["visto"]).date(), side="right"))
        for p in PLAZOS:
            j = i + p - 1
            if j >= len(fechas) or str(p) in x.get("notas", {}):
                continue
            d0, d1 = fechas[i], fechas[j]
            r = c.at[d1, a] / o.at[d0, a] - c.at[d1, "SPY"] / o.at[d0, "SPY"] - COSTO
            if np.isfinite(r):
                x.setdefault("notas", {})[str(p)] = round(100 * float(r), 2)
                puestas += 1
    return puestas


def calificar_cripto(diario: list[dict], ahora: datetime) -> int:
    """Nota de cada apuesta de cripto: apertura del día (UTC) siguiente a verla → cierre a 1, 5 y 21 días, a favor o en
    contra según su lado, con costo. Se compara con las cuentas al azar, no con SPY."""
    pendientes: dict[str, list[dict]] = {}
    for x in diario:
        if x["fuente"].startswith("cripto") and len(x.get("notas", {})) < len(PLAZOS_CRIPTO):
            pendientes.setdefault(x["activo"].removesuffix("/USD"), []).append(x)
    puestas = 0
    for moneda, xs in pendientes.items():
        desde = min(datetime.fromisoformat(x["visto"]) for x in xs)
        velas_ = fp.hyperliquid({"type": "candleSnapshot", "req": {"coin": moneda, "interval": "1d", "startTime": int(desde.timestamp() * 1000),
                                                                   "endTime": int(ahora.timestamp() * 1000)}}) or []
        dias = {datetime.fromtimestamp(v["t"] / 1000, UTC).date(): (float(v["o"]), float(v["c"])) for v in velas_ if v["T"] < ahora.timestamp() * 1000}
        for x in xs:
            d0 = datetime.fromisoformat(x["visto"]).date() + timedelta(days=1)
            for p in PLAZOS_CRIPTO:
                d1 = d0 + timedelta(days=p - 1)
                if str(p) not in x.get("notas", {}) and d0 in dias and d1 in dias:
                    r = (dias[d1][1] / dias[d0][0] - 1) * (1 if x["que"] == mv.SUBE else -1) - COSTO_CRIPTO
                    x.setdefault("notas", {})[str(p)] = round(100 * r, 2)
                    puestas += 1
    return puestas


def marcador(diario: list[dict]) -> dict:
    out = {}
    for f in ("13F", "13D", "directivo", "congreso", "presidente", "cripto", "cripto_azar"):
        for p in PLAZOS_CRIPTO if f.startswith("cripto") else PLAZOS:
            # la misma compra declarada por varios (socios, un fondo y su consejero) cuenta una vez
            n = list({(x["activo"], x["visto"][:10], x["que"] == mv.BAJA): x["notas"][str(p)] for x in diario
                      if x["fuente"] == f and str(p) in x.get("notas", {})}.values())
            if n:
                out.setdefault(f, {})[str(p)] = {"compras": len(n), "media_%": round(float(np.mean(n)), 2),
                                                 "ganan_%": round(100 * float(np.mean(np.array(n) > 0)))}
    return out


def publicar(diario: list[dict], ahora: datetime) -> None:
    est = _json(ESTADO)
    corte = str(ahora.date() - timedelta(days=30))
    recientes = [x for x in diario if x["publicado"] >= corte and x["fuente"] not in ("13F", "presidente", "cripto_azar") and not vieja(x)]
    del_presidente = est.get("presidente", {})  # sale una vez al mes: manda el último informe, tenga la fecha que tenga
    recientes += [x for x in diario if x["fuente"] == "presidente" and x["publicado"] == del_presidente.get("publicado") and not vieja(x)]
    # la última cartera leída manda, aunque no trajera cambios: si no, seguiría contando los del trimestre anterior
    ultimo13f = {q: c["publicado"] for q, c in est.get("carteras", {}).items()}
    for x in diario:
        if x["fuente"] == "13F":
            ultimo13f[x["quien"]] = max(ultimo13f.get(x["quien"], ""), x["publicado"])
    recientes += [x for x in diario if x["fuente"] == "13F" and x["publicado"] == ultimo13f[x["quien"]]]
    r = {"generado": ahora.isoformat(timespec="seconds"), "vota": False, "fallas": est.get("fallas", []),
         "sec_hasta": est.get("sec_hasta"), "carteras": est.get("carteras", {}), "presidente": del_presidente, "marcador": marcador(diario),
         "recientes": sorted(recientes, key=lambda x: (x["publicado"], x.get("monto") or 0), reverse=True)}
    _escribir(RESUMEN, json.dumps(r, ensure_ascii=False))
    _escribir(INFORME, mv.informe(r))


def main(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    orden = args[0] if args else "seguir"
    if orden == "contar":
        print("\n".join(mv.contar(_json(RESUMEN), " ".join(args[1:]), ahora)))
        return 0
    if orden == "seguir":
        print(f"{len(seguir(ahora))} movimientos nuevos anotados", flush=True)
        diario = leer()
    else:
        from zoneinfo import ZoneInfo
        diario = leer()
        pendientes = [x for x in diario if x.get("a_tiempo") and x.get("activo") and x["que"] in COMPRAS and not x["fuente"].startswith("cripto")
                      and len(x.get("notas", {})) < len(PLAZOS) and (ahora.date() - date.fromisoformat(x["publicado"])).days < 200]
        if pendientes:
            ny = ahora.astimezone(ZoneInfo("America/New_York"))
            cerradas = ny.date() if ny.hour >= 17 else ny.date() - timedelta(days=1)
            desde = min(date.fromisoformat(x["publicado"]) for x in pendientes)
            o, c = velas(sorted({x["activo"] for x in pendientes} | {"SPY"}), desde)
            print(f"{calificar(diario, o, c, cerradas)} notas nuevas en {len(pendientes)} compras pendientes", flush=True)
        try:
            print(f"{calificar_cripto(diario, ahora)} notas nuevas de cripto", flush=True)
        except Exception as e:  # noqa: BLE001 — sin esa fuente, las demás notas se guardan igual
            print(f"::warning::notas de cripto: {type(e).__name__}: {e}", flush=True)
        _escribir(DIARIO, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in diario))
    publicar(diario, ahora)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
