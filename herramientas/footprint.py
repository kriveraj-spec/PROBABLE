"""Footprint en vivo: arma, lee y dibuja quién compró y quién vendió con apuro en cada precio. Solo lee operaciones;
no manda órdenes ni toca la cuenta paper.

    uv run python -m herramientas.footprint mirar                      # Bitcoin, Ether, SPY, QQQ y NVDA
    uv run python -m herramientas.footprint esperar                    # duerme hasta la próxima vela; 1 si la bolsa cerró
    uv run python -m herramientas.footprint dibujar SPY [--fecha 2024-06-05] [--velas 12] [--minutos 15]
    uv run python -m herramientas.footprint convertir operaciones.csv  # tus propias operaciones: hora,precio,cantidad[,lado]
    uv run python -m herramientas.footprint contar [ACTIVO]

Cripto sale completa y al momento (Binance). Las acciones salen completas pero 16 minutos tarde (SIP gratuito) y su
lado es estimado. `mirar` escribe en la rama `footprint` de la nube:
- `coordinacion/Footprint.md` y `salidas/footprint_resumen.json`: lo que ve, para leer y para la mente.
- `salidas/footprint/AAAA-MM-DD.jsonl`: lecturas de cada vela cerrada. `salidas/footprint_notas.json`: qué pasó después
  de cada patrón.
- rama `footprint-dibujos`: solo el último dibujo de Bitcoin y Ether. Los de acciones se quedan en `datos/` por licencia."""

from __future__ import annotations

import argparse
import json
import sys
import time as dormir
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import requests
from dotenv import load_dotenv

from herramientas import operaciones as op
from herramientas.lab4 import RAIZ
from probable import footprint as fp

CRIPTO = {"BTCUSDT": "Bitcoin", "ETHUSDT": "Ether"}
ACCIONES = ["SPY", "QQQ", "NVDA"]
HORAS = 8  # historia de cripto en cada mirada
DIBUJOS = "https://raw.githubusercontent.com/kriveraj-spec/PROBABLE/footprint-dibujos"
RETRASO = timedelta(minutes=16)
RESERVADO = timedelta(minutes=35)  # tramo final de la sesión en que no se pide nada a Alpaca
ZONA, LIMA = "America/New_York", "America/Lima"
INFORME = RAIZ / "coordinacion" / "Footprint.md"
RESUMEN = RAIZ / "salidas" / "footprint_resumen.json"
DIARIO = RAIZ / "salidas" / "footprint"
NOTAS = RAIZ / "salidas" / "footprint_notas.json"
PRIVADO = RAIZ / "datos" / "footprint"
RESULTADOS = RAIZ / "investigacion" / "LAB_FP1_resultados.md"
VELA = timedelta(minutes=15)
REGLA = "patrones del diario"
GUARDA = ["delta_rel", "cvd_corta", "cvd_larga", "vuelta", "absorcion", "deseq", "apilados", "divergencia", "poc_pos",
          "sin_terminar", "grandes", "cierre_pos"]
# Sentido que se le atribuye a cada patrón (+1: esperan subida). Se cuenta qué pasó una hora después.
PATRONES = {"absorcion": "absorción", "apilados": "zona de desequilibrios", "divergencia": "divergencia"}


# ---------------------------------------------------------------- datos
def _piso15(t: datetime) -> datetime:
    return t.replace(minute=t.minute // 15 * 15, second=0, microsecond=0)


def sesion(dia: date) -> tuple[datetime, datetime] | None:
    s = mcal.get_calendar("NYSE").schedule(dia, dia)
    return None if s.empty else (s.market_open.iloc[0].to_pydatetime(), s.market_close.iloc[0].to_pydatetime())


def armar(d: pd.DataFrame, inicio: datetime, velas: int, minutos: int = 15, filas: int = 0) -> fp.Huella:
    """Huella con el alto de nivel según la vela típica. `filas`: tope de filas en total, para que el dibujo se lea."""
    ini = pd.Timestamp(inicio).tz_convert("UTC").tz_localize(None)
    dentro = d.loc[(d.t >= ini) & (d.t < ini + pd.Timedelta(minutes=minutos * velas))]
    if dentro.empty:
        raise ValueError("no hay operaciones en ese rato")
    g = dentro.precio.groupby((dentro.t - ini) // pd.Timedelta(minutes=minutos))
    x = float((g.max() - g.min()).median())
    if filas:
        x = max(x, fp.NIVELES * (dentro.precio.max() - dentro.precio.min()) / filas)
    paso = fp.paso_redondo(x, minimo=0.01)
    grande = float((dentro.precio * dentro.cantidad).quantile(0.99))
    return fp.construir(dentro.t.to_numpy(), dentro.precio.to_numpy(), dentro.cantidad.to_numpy(), dentro.lado.to_numpy(),
                        paso, ini.to_datetime64(), velas, minutos, grande)


def _traer(simbolo: str, clave: str, desde: datetime, fin: datetime, bajar) -> pd.DataFrame:
    """Operaciones de [desde, fin). Dentro de una misma máquina guarda lo bajado en `datos/` y pide solo lo nuevo."""
    ruta = PRIVADO / f"{simbolo}_{clave}.parquet"
    previo = pd.read_parquet(ruta) if ruta.exists() else None
    if previo is not None and pd.Timestamp(previo.attrs["hasta"]) < desde:
        previo = None
    tengo = desde if previo is None else pd.Timestamp(previo.attrs["hasta"]).to_pydatetime()
    if tengo < fin:
        nuevo = bajar(simbolo, tengo, fin)
        previo = nuevo if previo is None else pd.concat([previo, nuevo], ignore_index=True)
        previo = previo.loc[previo.t >= pd.Timestamp(desde).tz_convert("UTC").tz_localize(None)].reset_index(drop=True)
        previo.attrs["hasta"] = fin.isoformat()
        PRIVADO.mkdir(parents=True, exist_ok=True)
        previo.to_parquet(ruta, index=False)
    return previo


def cripto(simbolo: str, ahora: datetime) -> tuple[pd.DataFrame, datetime, int]:
    fin = _piso15(ahora)
    ini = fin - timedelta(hours=HORAS)
    return _traer(simbolo, "vivo", ini, fin, op.binance_vivo), ini, HORAS * 4


def accion(simbolo: str, ahora: datetime) -> tuple[pd.DataFrame, datetime, int] | None:
    """La sesión de hoy hasta la última vela que el SIP gratuito ya deja ver."""
    s = sesion(pd.Timestamp(ahora).tz_convert(ZONA).date())
    # Pasada una hora del cierre ya no hay nada nuevo que pedir: queda lo que se vio en la sesión.
    if s is None or ahora > s[1] + timedelta(hours=1):
        return None
    fin = min(_piso15(ahora - RETRASO), s[1])
    if s[1] - RESERVADO <= ahora < s[1] + timedelta(minutes=5):
        # La cuenta paper manda órdenes con esta misma clave al final de la sesión: no se le quita ni un pedido.
        rutas = PRIVADO / f"{simbolo}_{s[0]:%Y-%m-%d}.parquet"
        if not rutas.exists():
            return None
        fin = min(fin, pd.Timestamp(pd.read_parquet(rutas).attrs["hasta"]).to_pydatetime())
    velas = int((fin - s[0]) / VELA)
    if velas < 1:
        return None

    def bajar(a: str, desde: datetime, hasta: datetime) -> pd.DataFrame:
        return op.acciones(a, desde, hasta - timedelta(microseconds=1))
    return _traer(simbolo, f"{s[0]:%Y-%m-%d}", s[0], fin, bajar), s[0], velas


def espera(ahora: datetime) -> float | None:
    """Segundos hasta la próxima vela con datos si la bolsa está abierta; None si ya no toca quedarse mirando."""
    s = sesion(pd.Timestamp(ahora).tz_convert(ZONA).date())
    if s is None or not s[0] <= ahora < s[1] + RETRASO:
        return None
    return (_piso15(ahora - RETRASO) + VELA + RETRASO + timedelta(seconds=30) - ahora).total_seconds()


# ---------------------------------------------------------------- una mirada
def _titular(frases: list[str], largo: int = 165) -> str:
    """Las primeras frases que caben enteras bajo el título del dibujo."""
    out = frases[0]
    for f in frases[1:]:
        if len(out) + len(f) + 1 > largo:
            break
        out += " " + f
    return out


def _precio(activo: str):
    return (lambda x: f"US$ {x:,.0f}") if activo == "BTCUSDT" else (lambda x: f"US$ {x:,.2f}")


def mirada(activo: str, h: fp.Huella, minutos: int = 15) -> dict:
    l = fp.lecturas(h)
    u, p = l.iloc[-1], fp.perfil(h)
    es_cripto = activo in CRIPTO
    fr = fp.frases(l, _precio(activo))
    cierre = l.index[-1] + pd.Timedelta(minutes=minutos)
    return {"nombre": CRIPTO.get(activo, activo), "cierre_vela": cierre.isoformat(), "precio": float(u.close),
            "frase": " ".join(fr[:3]), "frases": fr, "completo": True,
            "retraso_min": 0 if es_cripto else 16, "lado": "exacto" if es_cripto else "estimado (regla del tick, cerca de 80 % de acierto)",
            "lecturas": {c: round(float(u[c]), 4) for c in GUARDA if np.isfinite(u[c])},
            "punto_control": p["poc"], "valor": [p["valor_bajo"], p["valor_alto"]], "delta_total_%": round(100 * p["delta"] / p["volumen"], 1)}


def anotar(activo: str, l: pd.DataFrame, visto: datetime) -> int:
    """Lecturas de cada vela cerrada que falte en el diario. Son proporciones: no permiten reconstruir los datos."""
    DIARIO.mkdir(parents=True, exist_ok=True)
    nuevas = 0
    for dia, g in l.loc[l.volumen > 0].groupby(l.loc[l.volumen > 0].index.strftime("%Y-%m-%d")):
        ruta = DIARIO / f"{dia}.jsonl"
        hay = {(x["activo"], x["vela"]) for x in _filas(ruta)}
        with ruta.open("a", encoding="utf-8") as f:
            # Las 16 primeras velas de la ventana todavía no tienen la historia que piden las lecturas largas.
            for t, x in g.iterrows():
                if l.index.get_loc(t) < fp.LARGA or (activo, t.isoformat()) in hay:
                    continue
                f.write(json.dumps({"activo": activo, "vela": t.isoformat(), "visto": visto.isoformat(), "hasta": l.index[-1].isoformat(),
                                    **{c: round(float(x[c]), 4) for c in GUARDA},
                                    "absorbe": int(x.absorbe_ventas) - int(x.absorbe_compras)}, ensure_ascii=False) + "\n")
                nuevas += 1
    return nuevas


def _filas(ruta: Path) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def seguir(activo: str, l: pd.DataFrame, notas: dict) -> None:
    """Qué hizo el precio en la hora siguiente a ver cada patrón, en el sentido que se le atribuye.

    Usa el patrón tal como quedó en el diario, no el que se vería hoy: el alto de nivel cambia con las velas nuevas.
    Cuenta desde la última vela cerrada al anotarlo (`hasta`) y deja fuera lo que se anotó con una hora o más de atraso.
    """
    luego = 1e4 * np.log(l.close.shift(-4) / l.close)
    for dia in sorted(set(l.index.strftime("%Y-%m-%d"))):
        for x in _filas(DIARIO / f"{dia}.jsonl"):
            hasta = pd.Timestamp(x["hasta"]) if x["activo"] == activo and "hasta" in x else None
            if hasta is None or hasta not in luego.index or not np.isfinite(luego[hasta]) or hasta - pd.Timestamp(x["vela"]) >= 4 * VELA:
                continue
            for k, c in {"absorcion": "absorbe", "apilados": "apilados", "divergencia": "divergencia"}.items():
                if x[c]:
                    notas.setdefault(k, {}).setdefault(f"{activo} {x['vela']}", round(float(np.sign(x[c]) * luego[hasta]), 1))


def marcador(notas: dict) -> str:
    partes = []
    for k, nombre in PATRONES.items():
        x = np.array(list(notas.get(k, {}).values()), float)
        if len(x):
            partes.append(f"{nombre}: {len(x)} veces, {100 * (x > 0).mean():.0f} % a favor, {x.mean():+.1f} pb de media")
    return ("Una hora después de ver cada patrón: " + "; ".join(partes) + ". Sin descontar costes."
            if partes else "Todavía no hay patrones con una hora de resultado.")


def veredicto() -> str:
    from probable.cerebro import Registro
    h = Registro.cargar().hipotesis.get("LAB-FP1")
    if h is None or not h.fases or not RESULTADOS.exists():
        return "Todavía se está midiendo si estas lecturas anticipan algo (LAB-FP1). Hasta entonces solo describen."
    return next(iter(h.fases.values())).nota


def mirar(ahora: datetime) -> dict:
    from herramientas.dibujo_footprint import dibujar, recortar
    notas = json.loads(NOTAS.read_text(encoding="utf-8")) if NOTAS.exists() else {}
    if notas.get("regla") != REGLA:
        notas = {"regla": REGLA}  # las notas de antes recalculaban los patrones con velas posteriores
    antes = json.loads(RESUMEN.read_text(encoding="utf-8"))["miradas"] if RESUMEN.exists() else {}
    r = {"version": "footprint-v1", "generado": ahora.isoformat(), "vota": False, "veredicto": veredicto(), "miradas": {}, "avisos": []}
    for a in [*CRIPTO, *ACCIONES]:
        try:
            x = cripto(a, ahora) if a in CRIPTO else accion(a, ahora)
            if x is None:
                if a in antes:
                    r["miradas"][a] = antes[a]  # la bolsa no da velas nuevas: vale lo último, con su hora
                continue
            print(f"{a}: {len(x[0]):,} operaciones, {datetime.now(UTC):%H:%M:%S} UTC", flush=True)
            h = armar(*x)
            l = fp.lecturas(h)
            r["miradas"][a] = mirada(a, h)
            anotar(a, l, ahora)
            seguir(a, l, notas)
            ver = min(12, x[2])
            chico = armar(x[0], x[1] + (x[2] - ver) * VELA, ver, filas=48)
            dibujar(recortar(chico, 0), f"{CRIPTO.get(a, a)}: footprint de 15 minutos", _titular(r["miradas"][a]["frases"]),
                    (DIARIO if a in CRIPTO else PRIVADO) / f"{a}.png", LIMA, _fuente(a))
        except (requests.RequestException, ValueError, KeyError, RuntimeError) as e:
            r["avisos"].append(f"{a}: no pude armar el footprint ({type(e).__name__})")
            print(f"{a}: {e!r}", file=sys.stderr, flush=True)
    if not r["miradas"]:
        raise SystemExit("No se pudo mirar ningún activo.")
    r["marcador_frase"] = marcador(notas)
    r["frase"] = " ".join(f"{m['nombre']}: {m['frases'][0]}" for m in list(r["miradas"].values())[:3])
    for ruta, texto in ((RESUMEN, json.dumps(r, ensure_ascii=False, indent=1)), (NOTAS, json.dumps(notas, ensure_ascii=False)),
                        (INFORME, informe(r))):
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")
    return r


def _fuente(a: str) -> str:
    return ("Hora de Lima. Fuente: Binance Vision (CC BY-NC-SA 4.0), solo ese mercado. Simulación." if a in CRIPTO else
            "Hora de Lima. Fuente: Alpaca SIP, 15 min de retraso; el lado de cada operación es estimado. Simulación.")


def informe(r: dict) -> str:
    L = ["# Footprint: quién compra y quién vende con apuro", "",
         f"Mirada de las {pd.Timestamp(r['generado']).tz_convert(LIMA):%H:%M} de Lima del {pd.Timestamp(r['generado']).tz_convert(LIMA):%d-%m-%Y}. Es simulación y no manda órdenes.", "",
         f"**¿Sirve para anticipar?** {r['veredicto']}", "", r["marcador_frase"], ""]
    for a, m in r["miradas"].items():
        L += [f"## {m['nombre']}", "", (f"Vela cerrada a las {pd.Timestamp(m['cierre_vela']).tz_convert(LIMA):%H:%M} de Lima del {pd.Timestamp(m['cierre_vela']).tz_convert(LIMA):%d-%m}, precio {_precio(a)(m['precio'])}. "
              f"{'Datos al momento, solo de Binance.' if a in CRIPTO else 'Datos completos con 16 minutos de retraso; el lado es estimado.'}"), ""]
        L += [f"- {f}" for f in m["frases"]]
        L += [f"- En todo lo que veo, el precio con más volumen es {_precio(a)(m['punto_control'])} y el 70 % del volumen está entre {_precio(a)(m['valor'][0])} y {_precio(a)(m['valor'][1])}.", ""]
        if a in CRIPTO:
            L += [f"![Footprint de {m['nombre']}]({DIBUJOS}/{a}.png)", ""]
    if r["avisos"]:
        L += ["## Avisos", "", *[f"- {x}" for x in r["avisos"]], ""]
    L += ["Cripto: datos de Binance Vision, CC BY-NC-SA 4.0. Los dibujos de acciones no se publican por licencia; se hacen en la laptop con `uv run python -m herramientas.footprint dibujar SPY`."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- a pedido
def a_pedido(activo: str, fecha: date | None, velas: int, minutos: int, ahora: datetime) -> Path:
    from herramientas.dibujo_footprint import dibujar
    activo = {"BTC": "BTCUSDT", "ETH": "ETHUSDT"}.get(activo.upper(), activo.upper())
    es_cripto = activo.endswith("USDT")
    if fecha is None:
        x = cripto(activo, ahora) if es_cripto else accion(activo, ahora)
        if x is None:
            raise SystemExit("La bolsa no da velas nuevas ahora; usa --fecha AAAA-MM-DD.")
        d, ini, n = x
        fin = ini + n * VELA
    elif es_cripto:
        d = op.binance_dia(activo, fecha)
        if d is None:
            raise SystemExit("Binance no publica ese día todavía.")
        fin = datetime.combine(fecha, time(), UTC) + timedelta(days=1)
    else:
        s = sesion(fecha)
        if s is None:
            raise SystemExit("Ese día la bolsa no abrió.")
        fin = s[1]
        d = op.acciones(activo, fin - timedelta(minutes=velas * minutos), fin - timedelta(microseconds=1))
    h = armar(d, fin - timedelta(minutes=velas * minutos), velas, minutos, filas=48)
    l = fp.lecturas(h)
    print("\n".join(fp.frases(l, _precio(activo))))
    return dibujar(h, f"{CRIPTO.get(activo, activo)}: footprint de {minutos} minutos", _titular(fp.frases(l, _precio(activo))),
                   PRIVADO / f"{activo}_{fin:%Y%m%d_%H%M}_{minutos}m.png", LIMA, _fuente(activo))


LADOS = {"buy": 1, "b": 1, "compra": 1, "c": 1, "1": 1, "sell": -1, "s": -1, "venta": -1, "v": -1, "-1": -1}


def leer_csv(ruta: Path) -> pd.DataFrame:
    """hora,precio,cantidad[,lado], también con nombres en inglés. Sin lado, se estima con la regla del tick."""
    d = pd.read_csv(ruta)
    d.columns = [str(c).strip().lower() for c in d.columns]
    alias = {"t": ("hora", "time", "timestamp", "date", "fecha"), "precio": ("precio", "price", "p"),
             "cantidad": ("cantidad", "size", "qty", "quantity", "volume", "volumen", "amount"), "lado": ("lado", "side")}
    col = {k: next((c for c in v if c in d.columns), None) for k, v in alias.items()}
    if not all(col[k] for k in ("t", "precio", "cantidad")):
        raise ValueError("el archivo necesita las columnas hora, precio y cantidad (lado es opcional)")
    hora = d[col["t"]]
    if pd.api.types.is_numeric_dtype(hora):
        cifras = len(str(int(hora.iloc[0])))
        hora = pd.to_datetime(hora, unit={10: "s", 13: "ms", 16: "us", 19: "ns"}[cifras], utc=True)
    else:
        hora = pd.to_datetime(hora, utc=True, format="ISO8601")
    x = pd.DataFrame({"t": hora.dt.tz_localize(None).to_numpy("datetime64[ns]"), "precio": d[col["precio"]].astype(float),
                      "cantidad": d[col["cantidad"]].astype(float)})
    if col["lado"]:
        x["lado"] = d[col["lado"]].astype(str).str.strip().str.lower().map(LADOS)
        if x.lado.isna().any():
            raise ValueError("la columna lado debe decir compra/venta o buy/sell")
        x["lado"] = x.lado.astype(int)
    x = x.sort_values("t", kind="stable", ignore_index=True)
    return x if col["lado"] else x.assign(lado=fp.regla_tick(x.precio.to_numpy()))


def convertir(ruta: Path, minutos: int, velas: int) -> tuple[Path, Path]:
    """De un archivo de operaciones a un footprint: el dibujo y una tabla con cada casilla."""
    from herramientas.dibujo_footprint import dibujar, recortar
    d = leer_csv(ruta)
    ini = d.t.iloc[0].floor(f"{minutos}min")
    n = int((d.t.iloc[-1] - ini) / pd.Timedelta(minutes=minutos)) + 1
    h = armar(d, ini.tz_localize("UTC"), n, minutos)
    i, j = np.nonzero(h.compra + h.venta)
    tabla = ruta.with_name(f"{ruta.stem}_footprint_{minutos}m.csv")
    pd.DataFrame({"vela_utc": h.inicio[i], "precio": np.round(h.piso[j], 8), "venta": h.venta[i, j], "compra": h.compra[i, j],
                  "delta": h.compra[i, j] - h.venta[i, j]}).to_csv(tabla, index=False)
    l = fp.lecturas(h)
    ver = armar(d, (ini + pd.Timedelta(minutes=minutos * max(0, n - velas))).tz_localize("UTC"), min(n, velas), minutos, filas=48)
    dib = dibujar(recortar(ver, 0), f"{ruta.stem}: footprint de {minutos} minutos", _titular(fp.frases(l)),
                  tabla.with_suffix(".png"), LIMA, "Hora de Lima. Fuente: archivo propio.")
    print("\n".join(fp.frases(l)))
    return tabla, dib


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="que", required=True)
    s.add_parser("mirar")
    s.add_parser("esperar")
    c = s.add_parser("contar")
    c.add_argument("activo", nargs="?")
    b = s.add_parser("dibujar")
    b.add_argument("activo")
    b.add_argument("--fecha", type=date.fromisoformat)
    v = s.add_parser("convertir")
    v.add_argument("archivo", type=Path)
    for x in (b, v):
        x.add_argument("--velas", type=int, default=12)
        x.add_argument("--minutos", type=int, default=15)
    a = p.parse_args(argv)
    load_dotenv(RAIZ / ".env")
    ahora = datetime.now(UTC)
    if a.que == "mirar":
        r = mirar(ahora)
        print(r["frase"], *r["avisos"], sep="\n")
    elif a.que == "esperar":
        seg = espera(ahora)
        if seg is None:
            return 1
        dormir.sleep(seg)
    elif a.que == "contar":
        if not RESUMEN.exists():
            raise SystemExit("Todavía no hay ninguna mirada.")
        r = json.loads(RESUMEN.read_text(encoding="utf-8"))
        ms = {k: m for k, m in r["miradas"].items() if not a.activo or k.startswith(a.activo.upper())}
        print(*[f"{m['nombre']}: {' '.join(m['frases'])}" for m in ms.values()], r["veredicto"], sep="\n")
    elif a.que == "dibujar":
        print(a_pedido(a.activo, a.fecha, a.velas, a.minutos, ahora))
    else:
        print(*convertir(a.archivo, a.minutos, a.velas), sep="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
