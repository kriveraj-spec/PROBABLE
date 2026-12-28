"""LAB-R9: el dólar y el yen en los días de pago de Japón (gotobi), minuto a minuto (protocolo en investigacion/LAB_R9.md).

G1 vender dólares a las 09:55 de Tokio y cerrar a las 10:30, con stop de 12 pips.
G2 comprar dólares a las 03:00 de Tokio y cerrar a las 09:55, de martes a viernes.
Deciden 2004–2015; el autor del video miró desde 2016. 2025+ sellado.
Uso: uv run python -m herramientas.labr9 CARPETA_DATOS (SONDEO=1: solo revisar formato y cobertura)"""

from __future__ import annotations

import io
import json
import lzma
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labr4 import historico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R9_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr9_resumen.json"
PAGINA = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/usdjpy/{}"
CONTROL = "https://datafeed.dukascopy.com/datafeed/USDJPY/{:04d}/{:02d}/{:02d}/BID_candles_min_1.bi5"  # el mes empieza en 00
BAJADA = "https://www.histdata.com/get.php"
# (primera mitad, segunda mitad, años que el autor ya miró)
TRAMOS = ((date(2004, 1, 1), date(2010, 1, 1)), (date(2010, 1, 1), date(2016, 1, 1)), (date(2016, 1, 1), date(2025, 1, 1)))
# Minutos del día en Tokio: 09:55, 10:30 y 03:00. La fuente viene en UTC−5 fijo, catorce horas detrás de Tokio todo el año.
FIJACION, CIERRE, MADRUGADA, TOKIO = 595, 630, 180, pd.Timedelta(hours=14)
ESPERA = 5  # si en ese minuto no hubo precio vale el primero de los cinco siguientes
STOP = 0.12  # 12 pips
# Yenes por operación completa: margen entre compra y venta de cada tramo (2, 1 y 0,4 pips) más 0,2 de deslizamiento.
COSTOS = (0.022, 0.012, 0.006)
PRUEBAS_ACUMULADAS = 53
MINIMO = 0.95  # parte de los días hábiles que debe tener precio
G1, G2 = "G1 vender a las 09:55", "G2 comprar a las 03:00"


def leer(crudo: bytes) -> pd.DataFrame:
    """Zip anual de HistData, «20040102 000000;abre;alto;bajo;cierra;0» en UTC−5, pasado a hora de Tokio."""
    with zipfile.ZipFile(io.BytesIO(crudo)) as z:
        nombre = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        d = pd.read_csv(io.BytesIO(z.read(nombre)), sep=";", header=None, names=["t", "abre", "alto", "bajo", "cierra", "vol"])
    d.index = pd.DatetimeIndex(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S")) + TOKIO
    if d.empty or not d.abre.between(50, 250).all() or (d.alto < d.bajo).any():
        raise ValueError("el archivo no tiene el formato esperado")
    return d.loc[~d.index.duplicated(), ["abre", "alto"]].sort_index()


def bajar(anio: int, carpeta: Path) -> pd.DataFrame:
    """Un zip por año, como lo ofrece la página: se abre la página, se envía su formulario y se espera entre años."""
    ruta = carpeta / f"usdjpy_{anio}.zip"
    if not ruta.exists():
        url = PAGINA.format(anio)
        with urllib.request.urlopen(url, timeout=60) as f:
            pagina = f.read().decode("utf-8", "replace")
        campos = {k: m[1] for k in ("tk", "date", "datemonth", "platform", "timeframe", "fxpair")
                  if (m := re.search(rf'<input[^>]*name="{k}"[^>]*value="([^"]*)"', pagina))}
        if len(campos) < 6:
            raise ValueError(f"la página de {anio} no trae el formulario esperado")
        time.sleep(5)
        pedido = urllib.request.Request(BAJADA, urllib.parse.urlencode(campos).encode(), {"Referer": url})
        with urllib.request.urlopen(pedido, timeout=180) as f:
            ruta.write_bytes(f.read())
        time.sleep(5)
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


def precio(v: pd.DataFrame, minuto: int) -> float:
    m = v.abre[(v.index >= minuto) & (v.index < minuto + ESPERA)]
    return float(m.iloc[0]) if len(m) else np.nan


def vender(v: pd.DataFrame) -> tuple[float, bool]:
    """Yenes por dólar ganados (sin costo) y si saltó el stop. El stop se paga a su precio, o peor si el minuto ya abrió más allá."""
    entra, sale = precio(v, FIJACION), precio(v, CIERRE)
    if np.isnan(entra + sale):
        return np.nan, False
    m = v[(v.index >= FIJACION) & (v.index < CIERRE)]
    toca = m[m.alto >= entra + STOP]
    if len(toca):
        return entra - max(entra + STOP, toca.abre.iloc[0]), True
    return entra - sale, False


def tabla(h: pd.DatetimeIndex, velas: pd.DataFrame) -> pd.DataFrame:
    """Una fila por día hábil de Japón: rendimiento bruto de G1 y G2 y costo de su tramo, todo en hora de Tokio."""
    minuto = velas.index.hour * 60 + velas.index.minute
    velas = velas.assign(minuto=minuto)[(minuto >= MADRUGADA) & (minuto < CIERRE + ESPERA)]
    dias = {d: g.set_index("minuto") for d, g in velas.groupby(velas.index.normalize())}
    es, vacio, filas = set(gotobi(h)), pd.DataFrame({"abre": [], "alto": []}), []
    for d in h:
        v = dias.get(d, vacio)
        g1, stop = vender(v)
        base = precio(v, FIJACION)
        g2 = base - precio(v, MADRUGADA) if d.day_of_week else np.nan  # el lunes a las 03:00 no hay mercado
        costo = COSTOS[next(i for i, (a, b) in enumerate(TRAMOS) if a <= d.date() < b)]
        filas.append((d.date(), d.day_of_week, d in es, stop, g1 / base, g2 / base, costo / base))
    return pd.DataFrame(filas, columns=["fecha", "dia", "gotobi", "stop", "g1", "g2", "costo"])


def operaciones(t: pd.DataFrame, regla: str) -> pd.DataFrame:
    """Una fila por gotobi. Exceso: además del costo, resta lo que da el mismo día de la semana sin gotobi, en el mismo tramo."""
    partes = []
    for a, b in TRAMOS:
        s = t[(t.fecha >= a) & (t.fecha < b)]
        control = s[~s.gotobi].groupby("dia")[regla].mean()
        g = s[s.gotobi].dropna(subset=[regla, "costo"])
        partes.append(pd.DataFrame({"fecha": g.fecha, "neto": g[regla] - g.costo, "x": g[regla] - g.dia.map(control) - g.costo,
                                    "costo": g.costo, "bruto": g[regla], "stop": g.stop}))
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
    return "\n".join([*t, "", "## Datos", "", "- USD/JPY por minuto, precio de venta (HistData); días hábiles de la bolsa de Japón", ""])


def cargar(carpeta: Path, anios: range) -> pd.DataFrame:
    carpeta.mkdir(parents=True, exist_ok=True)
    return pd.concat([bajar(a, carpeta) for a in anios]).sort_index()


def cobertura(t: pd.DataFrame) -> dict[str, dict]:
    r = {}
    for a, b in TRAMOS:
        s = t[(t.fecha >= a) & (t.fecha < b)]
        if len(s):
            r[str(a)] = {"dias": len(s), "g1": s.g1.notna().mean(), "g2": s[s.dia > 0].g2.notna().mean()}
    return r


def cierre_semanal(v: pd.DataFrame) -> dict[int, str]:
    """Hora mediana del último precio del sábado en Tokio, en enero y julio: confirma que la fuente no cambia de hora."""
    s = v.index[v.index.day_of_week == 5].to_series()
    fin = s.groupby(s.dt.normalize()).max()
    m = fin.dt.hour * 60 + fin.dt.minute
    return {k: "{:02d}:{:02d}".format(*divmod(int(m[fin.dt.month == k].median()), 60)) for k in (1, 7)}


REVISAR = tuple(date(a, m, 14) for a in (2004, 2009, 2010, 2014, 2018, 2023) for m in (1, 7))


def desfase(v: pd.DataFrame, dia: date, carpeta: Path) -> str:
    """Minutos que hay que sumar a la fuente para que calce con Dukascopy, que está en UTC. Un solo archivo por fecha."""
    ruta = carpeta / f"control_{dia}.bi5"
    if not ruta.exists():
        time.sleep(10)
        with urllib.request.urlopen(CONTROL.format(dia.year, dia.month - 1, dia.day), timeout=60) as f:
            ruta.write_bytes(f.read())
    c = np.frombuffer(lzma.decompress(ruta.read_bytes()), ">u4").reshape(-1, 6)
    otro = pd.Series(c[:, 1] / 1000, pd.Timestamp(dia) + pd.to_timedelta(c[:, 0].astype(int), unit="s") + pd.Timedelta(hours=9))
    error = {k: (otro - v.abre.shift(freq=f"{k}min")).abs().median() for k in range(-120, 121, 15)}
    mejor = min(error, key=error.get)
    return f"{mejor} min (error {error[mejor]:.3f}; sin mover {error[0]:.3f})"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos, h = Path(carpeta) / "labr9", habiles()
    if os.environ.get("SONDEO"):  # la hora de la fuente, año por año; no enseña ningún resultado
        for anio in range(2004, 2025):
            v = cargar(datos, range(anio, anio + 1))
            print("reloj", anio, "cierre semanal", cierre_semanal(v), {str(d): desfase(v, d, datos) for d in REVISAR if d.year == anio}, flush=True)
        return
    t = tabla(h, cargar(datos, range(2004, 2025)))
    cob = cobertura(t)
    print(cob)
    if min(min(c["g1"], c["g2"]) for c in cob.values()) < MINIMO:
        raise SystemExit("Faltan demasiados días: no se juzga")
    ops = {G1: operaciones(t, "g1"), G2: operaciones(t, "g2")}
    res = {k: historico(v, TRAMOS) for k, v in ops.items()}
    pasa, desc = veredicto(res), describir(ops)
    txt = informe(res, desc, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "antes_de_costos": desc, "cobertura": cob}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
