"""Informe COT de la CFTC como indicador: el «índice COT» que muestran los indicadores de TradingView llamados smart money.

Mide dónde está la posición neta de un grupo frente a su rango de las últimas N semanas: 0 es lo más vendido y 100 lo más
comprado. Los comerciales (productores, bancos y empresas que se cubren) son el «dinero inteligente» de esos indicadores:
80 o más se lee como alcista y 20 o menos como bajista.

Las posiciones son del martes y se publican el viernes a las 15:30 de Nueva York. Aquí nada se usa antes de publicarse.
"""

from __future__ import annotations

import csv
import io
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

# Datos abiertos de la CFTC, hechos para programas: informe clásico (legacy), solo futuros, desde 1986
URL = "https://publicreporting.cftc.gov/resource/6dca-aqww.csv"
ALTO, BAJO = 80.0, 20.0
GRUPOS = {
    "comerciales": ("comm_positions_long_all", "comm_positions_short_all"),
    "especuladores": ("noncomm_positions_long_all", "noncomm_positions_short_all"),
    "pequeños": ("nonrept_positions_long_all", "nonrept_positions_short_all"),
}
FECHA, CODIGO = "report_date_as_yyyy_mm_dd", "cftc_contract_market_code"
COLUMNAS = [FECHA, CODIGO, *(c for g in GRUPOS.values() for c in g)]
SEMANAL = pd.Timestamp("2000-10-17")  # antes se publicaba cada dos semanas: se suma una semana de espera
# Informes que salieron con semanas de retraso: (primera posición, última posición, día en que ya estaban todos)
RETRASADOS = (("2013-10-01", "2013-11-05", "2013-11-15"),  # cierre del gobierno
              ("2018-12-24", "2019-03-05", "2019-03-15"),  # cierre del gobierno
              ("2023-01-31", "2023-03-14", "2023-03-24"),  # ataque a un proveedor de datos
              ("2025-09-30", "2025-12-23", "2026-01-09"))  # cierre del gobierno; fecha prudente
VIGENCIA = 21  # días sin informe nuevo tras los que la lectura caduca


def descargar(codigo: str, desde: str, hasta: str) -> pd.DataFrame:
    """Informes de un contrato entre dos fechas de posición (la segunda no entra)."""
    pedido = {"$select": ",".join(COLUMNAS), "$order": FECHA, "$limit": "5000",
              "$where": f"{CODIGO}='{codigo}' AND {FECHA}>='{desde}' AND {FECHA}<'{hasta}'"}
    time.sleep(1)
    with urllib.request.urlopen(f"{URL}?{urllib.parse.urlencode(pedido)}", timeout=120) as r:
        texto = r.read().decode("utf-8")
    if set(next(csv.reader(io.StringIO(texto)), [])) != set(COLUMNAS):
        raise ValueError(f"la CFTC respondió con otras columnas para {codigo}")
    t = pd.read_csv(io.StringIO(texto), dtype=str)
    if t.empty or len(t) >= 5000:
        raise ValueError(f"{len(t)} informes de {codigo}: vacío o cortado por el límite")
    return t


def guardados(codigos: list[str], desde: str, hasta: str, ruta: Path) -> pd.DataFrame:
    """Todos los contratos en una tabla, guardada para no volver a pedirla."""
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        pd.concat([descargar(c, desde, hasta) for c in codigos], ignore_index=True).to_csv(ruta, index=False)
    return pd.read_csv(ruta, dtype=str)


def netos(tabla: pd.DataFrame, codigos: tuple[str, ...]) -> pd.DataFrame:
    """Neto de cada grupo por fecha de posición. Con varios códigos (el mismo futuro en dos bolsas) se suman."""
    codigo = tabla[CODIGO].str.strip()
    partes = []
    for c in codigos:
        t = tabla.loc[codigo == c]
        x = pd.DataFrame({g: (pd.to_numeric(t[a]) - pd.to_numeric(t[b])).to_numpy()
                          for g, (a, b) in GRUPOS.items()}, index=pd.to_datetime(t[FECHA]))
        partes.append(x.groupby(level=0).last())
    d = partes[0]
    for x in partes[1:]:
        d = d.add(x, fill_value=0)
    return d.sort_index().astype(float)


def indice(neto: pd.Series, semanas: int) -> pd.Series:
    """0–100: lugar del neto en su rango de las últimas `semanas`, con la actual incluida."""
    lo, hi = neto.rolling(semanas, min_periods=semanas).min(), neto.rolling(semanas, min_periods=semanas).max()
    return (100 * (neto - lo) / (hi - lo)).where(hi > lo)


def publicado(posicion: pd.Timestamp) -> pd.Timestamp:
    """Día en que se conoce la posición de esa fecha: el viernes de su semana, o más tarde en los casos conocidos."""
    for a, b, listo in RETRASADOS:
        if pd.Timestamp(a) <= posicion <= pd.Timestamp(b):
            return pd.Timestamp(listo)
    viernes = posicion + pd.Timedelta(days=(4 - posicion.day_of_week) % 7)
    return viernes + pd.Timedelta(days=7 if posicion < SEMANAL else 0)


def lado(ind: pd.Series) -> pd.Series:
    """+1 en 80 o más, −1 en 20 o menos, 0 en medio."""
    return pd.Series(np.select([ind >= ALTO, ind <= BAJO], [1, -1], 0), index=ind.index)


def en_sesiones(valor: pd.Series, sesiones: pd.DatetimeIndex) -> pd.Series:
    """Último valor publicado ANTES de cada sesión; sin dato si ya caducó. El valor del viernes se usa desde el lunes."""
    v = valor.dropna()
    d = pd.DataFrame({"conocido": pd.DatetimeIndex([publicado(t) for t in v.index]), "valor": v.to_numpy()})
    d = d.drop_duplicates("conocido", keep="last").sort_values("conocido")
    k = np.searchsorted(d.conocido.to_numpy(), sesiones.to_numpy(), side="left") - 1
    out = np.full(len(sesiones), np.nan)
    ok = k >= 0
    edad = (sesiones[ok] - pd.DatetimeIndex(d.conocido.to_numpy()[k[ok]])).days
    out[ok] = np.where(edad <= VIGENCIA, d.valor.to_numpy(float)[k[ok]], np.nan)
    return pd.Series(out, index=sesiones)


# ---------------- lectura de hoy, siempre con su historial ----------------
DICE = {1: "leen que sube", -1: "leen que baja", 0: "no dan aviso"}


def vigente(x: dict, hoy: date) -> bool:
    """El informe del martes sirve hasta que caduca, contando desde que se publicó."""
    return (hoy - date.fromisoformat(x["publicado"])).days <= VIGENCIA


def historial(d: dict) -> str:
    h = d["historia"]
    if h["pasa"]:
        return "En mis pruebas pasó en 1993–2015 y en 2016–2024."
    return (f"En mis pruebas no pasó: con costos, Sharpe {h['diseño']:+.2f} en 1993–2015 y {h['juicio']:+.2f} en 2016–2024 "
            "(hace falta algo claro y repetido). No es motivo para entrar.")


def contar(d: dict, activo: str, hoy: date) -> str | None:
    """Una línea sobre un activo, o None si no hay informe de su futuro."""
    x = (d.get("lectura") or {}).get(activo)
    if not x:
        return None
    if not vigente(x, hoy):
        return f"Informe COT («smart money»): el último es del {x['posicion']} y ya caducó; no lo uso."
    return (f"Informe COT («smart money»), posiciones del {x['posicion']}: los comerciales están en {x['indice']:.0f} de 100 en su "
            f"rango de {d['semanas']} semanas; los indicadores de este tipo {DICE[x['lado']]}. {historial(d)}")


def extremos(d: dict, hoy: date) -> list[str]:
    """Todos los mercados que hoy están en zona de aviso."""
    v = {a: x for a, x in (d.get("lectura") or {}).items() if vigente(x, hoy)}
    if not v:
        return ["No tengo un informe COT al día."]
    out = [f"Es el informe semanal de quién tiene los futuros. Miro a los comerciales, el «smart money», en su rango de {d['semanas']} semanas."]
    for lado_, nombre in ((1, f"{ALTO:.0f} o más (se lee como que sube)"), (-1, f"{BAJO:.0f} o menos (se lee como que baja)")):
        x = sorted((a for a in v if v[a]["lado"] == lado_), key=lambda a: -lado_ * v[a]["indice"])
        out.append(f"En {nombre}: " + (", ".join(f"{a} ({v[a]['indice']:.0f})" for a in x) or "ninguno") + ".")
    return [*out, historial(d)]
