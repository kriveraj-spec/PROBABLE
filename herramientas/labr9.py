"""LAB-R9: el dólar y el yen en los días de pago de Japón (gotobi), minuto a minuto (protocolo en investigacion/LAB_R9.md).

G1 vender dólares a las 09:55 de Tokio y cerrar a las 10:30, con stop de 12 pips.
G2 comprar dólares a las 03:00 de Tokio y cerrar a las 09:55, de martes a viernes.
Deciden 2004–2015; el autor del video miró desde 2016. 2025+ sellado.
Uso: uv run python -m herramientas.labr9 CARPETA_DATOS (SONDEO=1: solo revisar formato y velocidad)"""

from __future__ import annotations

import json
import lzma
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labr4 import historico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R9_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr9_resumen.json"
FUENTE = "https://datafeed.dukascopy.com/datafeed/USDJPY/{:04d}/{:02d}/{:02d}/{}_candles_min_1.bi5"  # el mes empieza en 00
# (primera mitad, segunda mitad, años que el autor ya miró)
TRAMOS = ((date(2004, 1, 1), date(2010, 1, 1)), (date(2010, 1, 1), date(2016, 1, 1)), (date(2016, 1, 1), date(2025, 1, 1)))
# Minutos UTC. Tokio va nueve horas adelante todo el año.
FIJACION, CIERRE, MADRUGADA = 55, 90, 18 * 60
PIP, STOP, DESLIZ = 0.01, 0.12, 0.002  # 12 pips de stop; 0,2 pips de deslizamiento por operación completa
PRUEBAS_ACUMULADAS = 53
MINIMO = 0.95  # parte de los días hábiles que debe tener precio
G1, G2 = "G1 vender a las 09:55", "G2 comprar a las 03:00"
CAMPOS = np.dtype([("s", ">u4"), ("abre", ">u4"), ("cierra", ">u4"), ("bajo", ">u4"), ("alto", ">u4"), ("vol", ">f4")])


def leer(crudo: bytes) -> pd.DataFrame:
    """Velas de un minuto de un día UTC, solo los minutos con negociación."""
    if not crudo:
        return pd.DataFrame(columns=["abre", "alto"], dtype=float)
    v = np.frombuffer(lzma.decompress(crudo), CAMPOS)
    if len(v) > 1440 or (v["s"] % 60).any() or (v["alto"] < v["bajo"]).any() or not ((v["abre"] > 50_000) & (v["abre"] < 250_000)).all():
        raise ValueError("el archivo no tiene el formato esperado")
    d = pd.DataFrame({"abre": v["abre"] / 1000, "alto": v["alto"] / 1000}, index=(v["s"] // 60).astype(int))
    return d[v["vol"] > 0]


def bajar(dia: date, lado: str, carpeta: Path) -> pd.DataFrame:
    ruta = carpeta / f"usdjpy_{dia:%Y%m%d}_{lado}.bi5"
    for intento in range(6):
        if ruta.exists():
            break
        try:
            with urllib.request.urlopen(FUENTE.format(dia.year, dia.month - 1, dia.day, lado), timeout=60) as f:
                ruta.write_bytes(f.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                ruta.write_bytes(b"")
            elif e.code not in (429, 500, 502, 503, 504) or intento == 5:
                raise
            else:
                time.sleep(5 * 2**intento)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if intento == 5:
                raise
            time.sleep(5 * 2**intento)
    return leer(ruta.read_bytes())


def habiles() -> pd.DatetimeIndex:
    """Días hábiles de Japón según el calendario de su bolsa."""
    import pandas_market_calendars as mcal
    return mcal.get_calendar("JPX").schedule(f"{TRAMOS[0][0]}", "2024-12-31").index


def gotobi(h: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Días que terminan en 5 o 0; si no es hábil, el hábil anterior. Un ajuste que cae antes del primer día se descarta."""
    d = pd.date_range(h[0], "2024-12-31")
    pos = h.searchsorted(d[d.day % 5 == 0], side="right") - 1
    return h[pos[pos >= 0]].unique()


def vender(v: pd.DataFrame) -> tuple[float, bool]:
    """Yenes por dólar ganados (sin costo) y si saltó el stop. El stop se paga a su precio, o peor si el minuto ya abrió más allá."""
    if not {FIJACION, CIERRE} <= set(v.index):
        return np.nan, False
    entra = v.abre[FIJACION]
    m = v[(v.index >= FIJACION) & (v.index < CIERRE)]
    toca = m[m.alto >= entra + STOP]
    if len(toca):
        return entra - max(entra + STOP, toca.abre.iloc[0]), True
    return entra - v.abre[CIERRE], False


def tabla(h: pd.DatetimeIndex, compra: dict, venta: dict) -> pd.DataFrame:
    """Una fila por día hábil: rendimiento bruto de G1 y G2 y, en los gotobi, lo que cuesta de verdad (compra − venta)."""
    es, filas = set(gotobi(h)), []
    for d in h:
        v = compra[d.date()]
        ayer = compra.get((d - pd.Timedelta(days=1)).date())
        g1, stop = vender(v)
        base = v.abre.get(FIJACION, np.nan)
        g2 = base - ayer.abre.get(MADRUGADA, np.nan) if ayer is not None and d.day_of_week else np.nan
        c1 = c2 = np.nan
        if d in es:
            a = venta[d.date()]
            c1, c2 = (a.abre.get(m, np.nan) - v.abre.get(m, np.nan) for m in (CIERRE, FIJACION))
        filas.append((d.date(), d.day_of_week, d in es, stop, *(x / base for x in (g1, g2, c1 + DESLIZ, c2 + DESLIZ))))
    return pd.DataFrame(filas, columns=["fecha", "dia", "gotobi", "stop", "g1", "g2", "c1", "c2"])


def operaciones(t: pd.DataFrame, regla: str, costo: str) -> pd.DataFrame:
    """Una fila por gotobi. Exceso: además del costo, resta lo que da el mismo día de la semana sin gotobi, en el mismo tramo."""
    partes = []
    for a, b in TRAMOS:
        s = t[(t.fecha >= a) & (t.fecha < b)]
        control = s[~s.gotobi].groupby("dia")[regla].mean()
        g = s[s.gotobi].dropna(subset=[regla, costo])
        partes.append(pd.DataFrame({"fecha": g.fecha, "neto": g[regla] - g[costo], "x": g[regla] - g.dia.map(control) - g[costo],
                                    "costo": g[costo], "bruto": g[regla], "stop": g.stop}))
    return pd.concat(partes, ignore_index=True)


def veredicto(res: dict[str, dict]) -> dict[str, bool]:
    """Holm al 5 % sobre dos; la que no cumple sus condiciones entra con p = 1."""
    def bien(v: dict) -> bool:
        return v["mitad1"]["x"] > 0 and v["mitad2"]["x"] > 0 and v["juicio"]["neto"] > 0
    return holm({k: v["juicio"]["p"] if bien(v) else 1.0 for k, v in res.items()})


def describir(ops: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """Bruto, costo y stops por tramo: solo describe."""
    r = {}
    for k, ev in ops.items():
        for n, (a, b) in zip(("2004–2009", "2010–2015", "2016–2024"), TRAMOS, strict=True):
            e = ev[(ev.fecha >= a) & (ev.fecha < b)]
            r[f"{k} · {n}"] = {"n": len(e), "bruto": 1e4 * e.bruto.mean(), "costo": 1e4 * e.costo.mean(), "stop": 100 * e.stop.mean() if k == G1 else 0.0}
    return r


def informe(res: dict[str, dict], desc: dict[str, dict], pasa: dict[str, bool]) -> str:
    t = ["# LAB-R9 · resultados: dólar y yen en los días de pago de Japón", "",
         ("Generado por `herramientas/labr9.py` con el protocolo de `investigacion/LAB_R9.md` (subido antes de la corrida). En pb por "
          "operación, con costos. «Exceso» resta además lo que da el mismo día de la semana sin pagos."), "",
         "| idea | años | casos | exceso | neto | gana | p |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, v in res.items():
        for c, tramo in (("mitad1", "2004–2009"), ("mitad2", "2010–2015"), ("juicio", "**2004–2015, decide**"), ("autor", "2016–2024, ya visto por el autor")):
            a = v[c]
            t.append(f"| {k} | {tramo} | {a['n']} | {a['x']:+.2f} | {a['neto']:+.2f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    t += ["", "## Veredicto (Holm al 5 % sobre dos)", ""]
    for k, v in res.items():
        t.append(f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**"
                 + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[k] else ""))
    t += ["", "## Antes de costos (pb; solo describe)", "", "| idea y años | casos | bruto | costo | salta el stop |", "|---|---:|---:|---:|---:|"]
    t += [f"| {c} | {a['n']} | {a['bruto']:+.2f} | {a['costo']:.2f} | {a['stop']:.1f} % |" for c, a in desc.items()]
    return "\n".join([*t, "", "## Datos", "", "- USD/JPY por minuto, compra y venta (Dukascopy); días hábiles de la bolsa de Japón", ""])


def cargar(h: pd.DatetimeIndex, carpeta: Path) -> tuple[dict, dict]:
    carpeta.mkdir(parents=True, exist_ok=True)
    dias = sorted({x.date() for d in h for x in (d, d - pd.Timedelta(days=1)) if x.day_of_week < 5})
    pagos = [d.date() for d in gotobi(h)]
    with ThreadPoolExecutor(3) as ex:
        compra = dict(zip(dias, ex.map(lambda d: bajar(d, "BID", carpeta), dias), strict=True))
        venta = dict(zip(pagos, ex.map(lambda d: bajar(d, "ASK", carpeta), pagos), strict=True))
    return compra, venta


def sondeo(carpeta: Path) -> None:
    """Formato, cobertura y margen entre compra y venta en unos días sueltos. No calcula ningún resultado."""
    carpeta.mkdir(parents=True, exist_ok=True)
    pagos = gotobi(habiles())
    for d in (x.date() for x in pagos[::18]):  # uno por trimestre
        b, a = bajar(d, "BID", carpeta), bajar(d, "ASK", carpeta)
        m = (a.abre - b.abre).loc[FIJACION:CIERRE] / PIP
        dia = (a.abre - b.abre) / PIP
        print(f"{d} minutos {len(b)} {len(a)} ventana {len(m.dropna())} margen {m.median():.2f} (de {m.min():.2f} a {m.max():.2f}); "
              f"día {dia.median():.2f}, cruzado {100 * (dia < 0).mean():.0f} %")


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(carpeta) / "labr9"
    if os.environ.get("SONDEO"):
        return sondeo(datos)
    h = habiles()
    t = tabla(h, *cargar(h, datos))
    for a, b in TRAMOS:
        s = t[(t.fecha >= a) & (t.fecha < b)]
        falta = {"g1": s.g1.notna().mean(), "g2": s[s.dia > 0].g2.notna().mean(), "costo": s[s.gotobi].c1.notna().mean()}
        print(a, {k: round(v, 3) for k, v in falta.items()})
        if min(falta.values()) < MINIMO:
            raise SystemExit(f"Faltan demasiados días desde {a}: no se juzga")
    ops = {G1: operaciones(t, "g1", "c1"), G2: operaciones(t, "g2", "c2")}
    res = {k: historico(v, TRAMOS) for k, v in ops.items()}
    pasa, desc = veredicto(res), describir(ops)
    txt = informe(res, desc, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "antes_de_costos": desc}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
