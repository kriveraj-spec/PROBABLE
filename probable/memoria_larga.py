"""Memoria larga de la mente (LAB-ML1, 25-dic-2026): 1994–2015 para comprobar lo que encontró en 2016–24.

La mente comprobaba con tres años (2022–24), unos 20–36 eventos por idea: con tan pocos, un efecto real y la suerte se
ven igual. Aquí cada activo se cambia por su industria en los datos de Kenneth French y los bonos por un bono a la par a
10 años, y la misma regla se mide en 22 años que nunca vio. El criterio no se relaja: las dos muestras se juntan en una
sola p (Fisher) y se comparan con el mismo LORD++ al 5 %. Protocolo: investigacion/LAB_ML1.md. No opera.
"""

from __future__ import annotations

import copy
import http.client
import io
import json
import math
import re
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from probable import canastas
from probable import experimentador as ex

RAIZ = Path(__file__).resolve().parents[1]
FECHAS = RAIZ / "calibraciones" / "fechas_1994_2015.json"
VIEJO = (date(1994, 1, 1), date(2016, 1, 1))
MEDIO_VIEJO = date(2005, 1, 1)
RECIENTE = (date(2016, 1, 1), date(2025, 1, 1))
INICIO, CORTE = pd.Timestamp("1993-01-01"), pd.Timestamp("2024-12-31")  # 2025+ sellado
N_MIN = 40
CORR_MIN = 0.6
SORTEOS = 40000

# activo → (archivo, columna) de Kenneth French. «I12»/«I49»: 12 y 49 industrias; «ME»: por tamaño; «BONO»: Tesoro.
APODOS: dict[str, tuple[str, str]] = {
    "SPY": ("MKT", ""), "DIA": ("MKT", ""), "IWM": ("ME", "Lo 30"), "QQQ": ("I12", "BusEq"), "TLT": ("BONO", ""),
    "IEF": ("BONO", ""), "XLK": ("I12", "BusEq"), "XLE": ("I12", "Enrgy"), "XLF": ("I12", "Money"),
    "XLV": ("I12", "Hlth"), "XLP": ("I12", "NoDur"), "XLU": ("I12", "Utils"), "XLB": ("I12", "Chems"),
    "XLI": ("I12", "Manuf"), "XLY": ("I12", "Shops"), "SMH": ("I49", "Chips"), "KRE": ("I49", "Banks"),
    "XBI": ("I49", "Drugs"), "GDX": ("I49", "Gold"), "VNQ": ("I49", "RlEst"),
    **dict.fromkeys(("AAPL", "CSCO"), ("I49", "Hardw")), **dict.fromkeys(("NVDA", "INTC", "AMD"), ("I49", "Chips")),
    **dict.fromkeys(("MSFT", "ORCL", "IBM", "GOOGL"), ("I49", "Softw")),
    **dict.fromkeys(("JPM", "BAC", "WFC", "C"), ("I49", "Banks")), **dict.fromkeys(("GS", "MS"), ("I49", "Fin")),
    **dict.fromkeys(("V", "MA"), ("I12", "Money")), **dict.fromkeys(("XOM", "CVX"), ("I49", "Oil")),
    **dict.fromkeys(("JNJ", "PFE", "MRK"), ("I49", "Drugs")), "UNH": ("I49", "Insur"), "PG": ("I49", "Hshld"),
    **dict.fromkeys(("KO", "PEP"), ("I49", "Soda")), **dict.fromkeys(("WMT", "HD", "COST", "AMZN"), ("I49", "Rtail")),
    **dict.fromkeys(("MCD", "SBUX"), ("I49", "Meals")), "NKE": ("I49", "Clths"),
    **dict.fromkeys(("DIS", "NFLX"), ("I49", "Fun")), **dict.fromkeys(("T", "VZ"), ("I49", "Telcm")),
    **dict.fromkeys(("CAT", "DE"), ("I49", "Mach")), "BA": ("I49", "Aero"),
    **dict.fromkeys(("GE", "MMM"), ("I12", "Manuf")), **dict.fromkeys(("F", "GM", "TSLA"), ("I49", "Autos")),
    **dict.fromkeys(("FCX", "SCCO"), ("I49", "Mines")), "NEM": ("I49", "Gold"),
}
_FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
ARCHIVOS = {"MKT": "F-F_Research_Data_Factors_daily_CSV.zip", "ME": "Portfolios_Formed_on_ME_Daily_CSV.zip",
            "I12": "12_Industry_Portfolios_daily_CSV.zip", "I49": "49_Industry_Portfolios_daily_CSV.zip"}
_TESORO = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
           "{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")


# ---------------------------------------------------------------- datos
def _bajar(url: str, ruta: Path, esperas: tuple[int, ...] = (5, 20, 60)) -> bytes:
    """Baja una vez y guarda. Un corte de red se reintenta; un rechazo del servidor (HTTPError) se respeta."""
    if not ruta.exists():
        for espera in (*esperas, None):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
                    datos = r.read()
                break
            except urllib.error.HTTPError:
                raise
            except (OSError, http.client.IncompleteRead):
                if espera is None:
                    raise
                time.sleep(espera)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(datos)
    return ruta.read_bytes()


def tabla_french(texto: str, desde: pd.Timestamp = INICIO) -> pd.DataFrame:
    """Primera tabla del CSV (retornos ponderados por valor), en fracción. −99,99 y −999 son huecos."""
    lineas = texto.splitlines()
    ini = next(i for i, x in enumerate(lineas[:-1]) if x.strip().startswith(",")
               and re.match(r"\s*\d{8}\s*,", lineas[i + 1]))
    fin = next((i for i in range(ini + 1, len(lineas)) if not re.match(r"\s*\d{8}\s*,", lineas[i])), len(lineas))
    d = pd.read_csv(io.StringIO("\n".join(lineas[ini:fin])), index_col=0)
    d.index = pd.to_datetime(d.index.astype(str).str.strip(), format="%Y%m%d")
    d.columns = d.columns.str.strip()
    d = d.astype(float)
    return (d.where(d > -99) / 100).loc[desde:CORTE]


def _french(carpeta: Path, cual: str, desde: pd.Timestamp = INICIO) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(_bajar(_FRENCH + ARCHIVOS[cual], carpeta / f"{cual}.zip"))) as z:
        return tabla_french(z.read(z.namelist()[0]).decode("latin-1"), desde)


def bono_10a(carpeta: Path) -> pd.Series:
    """Retorno diario de un bono a la par a 10 años renovado cada día (igual que LAB-E1)."""
    partes = []
    for y in range(INICIO.year, CORTE.year + 1):
        t = pd.read_csv(io.BytesIO(_bajar(_TESORO.format(y=y), carpeta / f"tesoro_{y}.csv")))
        partes.append(pd.Series(t["10 Yr"].to_numpy(dtype=float) / 100, index=pd.to_datetime(t["Date"])))
    s = pd.concat(partes).sort_index()
    y1 = s.loc[~s.index.duplicated() & (s.index <= CORTE)].dropna()
    y0 = y1.shift(1)
    v = (1 + y1 / 2) ** -20
    return (y0 / y1) * (1 - v) + v - 1 + y0 / 252


def cierres(carpeta: Path) -> pd.DataFrame:
    """Índices acumulados diarios 1993–2024, una columna por activo del que hay sustituto."""
    t = {k: _french(carpeta, k) for k in ARCHIVOS}
    mkt = t["MKT"]["Mkt-RF"] + t["MKT"]["RF"]
    # El bono se acumula en sus propios días y se lee en las sesiones de bolsa (el Tesoro cierra algún día más).
    bono = (1 + bono_10a(carpeta).fillna(0)).cumprod().reindex(mkt.index, method="ffill", limit=3)
    out = {}
    for a, (arch, col) in APODOS.items():
        out[a] = bono if arch == "BONO" else (1 + (mkt if arch == "MKT" else t[arch][col]).reindex(mkt.index)).cumprod()
    # Las industrias enteras, para las ideas de canasta: a diferencia de las empresas de hoy, no se eligieron sabiendo cuáles crecieron.
    grupos = {f"{k}_{col}": (1 + t[k][col].reindex(mkt.index)).cumprod() for k in ("I12", "I49") for col in t[k].columns}
    c = pd.DataFrame(out).dropna()
    c = c.join(pd.DataFrame(grupos))
    c.index = [x.date() for x in c.index]
    return c


def armar(c: pd.DataFrame, costos: dict[str, float], raiz: Path = RAIZ) -> ex.Mercado:
    """Mercado con las fechas oficiales de 1994–2015 sumadas a las de 2016–24."""
    m = ex.Mercado(c, costos)

    def leer(nombre: str, clave: str) -> list[date]:
        d = json.loads((raiz / "calibraciones" / nombre).read_text(encoding="utf-8"))
        return [date.fromisoformat(x) for x in d[clave]]
    m.eventos["empleo"] = ex._exactas([*leer("empleo_1994_2015.json", "empleo"), *m.eventos["empleo"]], m.ses)
    m.eventos["ipc"] = ex._exactas([*leer("ipc_1994_2015.json", "ipc"), *m.eventos["ipc"]], m.ses)
    for k in ("fomc", "subasta_larga"):
        m.eventos[k] = ex._en_sesion(sorted({*leer(FECHAS.name, k), *m.eventos[k]}), m.ses)
    for k in ("reembolso", "russell"):  # sin fechas oficiales antes de 2016: no se inventan
        m.eventos.pop(k, None)
    return m


def mercado(carpeta: Path) -> ex.Mercado:
    from herramientas.lab39 import costo
    c = cierres(carpeta)
    return armar(c, {a: costo(a) for a in c.columns})


def parecido(viejo: ex.Mercado, real: ex.Mercado) -> dict[str, float]:
    """Correlación diaria 2016–24 entre cada activo y su sustituto."""
    out = {}
    for a in viejo.cierres.columns:
        if a in real.cierres:
            x = pd.concat([viejo.cierres[a].pct_change(), real.cierres[a].pct_change()], axis=1).dropna()
            out[a] = round(float(x.corr().iloc[0, 1]), 3) if len(x) > 250 else 0.0
    return out


# ---------------------------------------------------------------- parte A: volver a juzgar
def fisher(p1: float, p2: float) -> float:
    """p conjunta de dos muestras independientes (Fisher, 4 grados de libertad)."""
    q = max(p1, 1e-300) * max(p2, 1e-300)
    return min(1.0, q * (1 - math.log(q)))


def _patas(e: ex.Espec) -> list[str]:
    if canastas.es(e.activo):  # se mide en todas las industrias, no en el sustituto de un activo
        return []
    return [e.activo, *([e.modo[3:]] if e.modo.startswith("vs_") else [])]


def _sustituto(e: ex.Espec) -> str:
    if canastas.es(e.activo):
        return "49 industrias" if e.activo.startswith("@acciones") else "12 industrias"
    return " ".join(APODOS.get(e.activo, ("—", ""))).strip()


def medir_viejo(m: ex.Mercado, e: ex.Espec, parec: dict[str, float], rng: np.random.Generator) -> dict | None:
    """La misma regla en 1994–2015, o None si no hay con qué juzgarla."""
    if not m.tiene(e.evento) or any(parec.get(a, 0.0) < CORR_MIN for a in _patas(e)):
        return None
    d = ex.medir(m, e, VIEJO, rng, SORTEOS)
    if d.get("n", 0) < N_MIN:
        return None
    return {k: v for k, v in d.items() if k != "g"}


def _gana(d: dict) -> bool:
    return d["media_pb"] > 0 and d["acierto"] > d["acierto_base"]


CAUSAS_CONOCIDAS = ("fomc", "empleo")  # días que ya se sabe que mueven: una idea nueva no puede vivir solo de ellos


def anuncios_subasta(raiz: Path = RAIZ) -> dict[str, str]:
    """Fecha de cada subasta larga → el día en que el Tesoro la anunció."""
    try:
        return json.loads((raiz / "calibraciones" / FECHAS.name).read_text(encoding="utf-8")).get("anuncio_subasta", {})
    except (OSError, ValueError):
        return {}


def sin_ecos(m: ex.Mercado, e: ex.Espec, anuncios: dict[str, str]) -> list[date]:
    """Las fechas de la idea sin las que caen encima de otra causa conocida ni las que aún no eran públicas al entrar."""
    pos = {d: i for i, d in enumerate(m.ses)}
    otras = {pos[d] for k in CAUSAS_CONOCIDAS if k != e.evento for d in m.eventos.get(k, []) if d in pos}
    out = []
    for d in m.anclas(e.evento, e.activo):
        ent = pos.get(d, -1) + e.desfase - 1
        if d not in pos or ent < 0 or otras & set(range(ent + 1, ent + e.dias + 1)):
            continue
        if e.evento == "subasta_larga" and anuncios.get(d.isoformat(), "9999") > m.ses[ent].isoformat():
            continue
        out.append(d)
    return out


def prueba_eco(e: ex.Espec, viejo: ex.Mercado, real: ex.Mercado, anuncios: dict[str, str],
               rng: np.random.Generator) -> dict:
    """¿La idea sigue ganando cuando se le quitan los días de la Fed y del empleo? (LAB-ML1, adenda 1)"""
    partes = {}
    for nombre, m, tramo in (("viejo", viejo, VIEJO), ("reciente", real, ex.VERIFICACION)):
        m2 = copy.copy(m)
        m2.eventos = {**m.eventos, e.evento: sin_ecos(m, e, anuncios)}
        partes[nombre] = {k: v for k, v in ex.medir(m2, e, tramo, rng, SORTEOS).items() if k != "g"}
    hay = all(x.get("n", 0) >= 6 for x in partes.values())
    p = fisher(partes["viejo"]["p"], partes["reciente"]["p"]) if hay else 1.0
    return {**partes, "p_conjunta": p,
            "propia": bool(hay and p < 0.05 and all(x["media_pb"] > 0 for x in partes.values()))}


def juzgar(viejo: dict | None, reciente: dict, t: int, rechazos: list[int], eco=None) -> dict:
    """Veredicto de la prueba número t. Mismo nivel LORD++ que la mente usa siempre; agrega a `rechazos` si pasa.
    `eco()` se llama solo si iba a pasar, y puede quitarle la confirmación."""
    p = fisher(viejo["p"], reciente["p"]) if viejo else reciente["p"]
    nivel = ex.nivel_lord(t, rechazos)
    ok = bool(viejo and _gana(viejo) and reciente.get("n", 0) >= 6 and _gana(reciente) and p <= nivel)
    x = eco() if ok and eco else None
    es_eco = bool(x and not x["propia"])
    if ok and not es_eco:
        rechazos.append(t)
    return {"viejo": viejo, "p_conjunta": p, "nivel": nivel, "prueba": t, "eco": x,
            "veredicto": "eco" if es_eco else "confirmada" if ok else "sin sustituto" if viejo is None else
            "se cae" if viejo["p"] > 0.5 else "no alcanza"}


def pendientes(libro: list[dict]) -> list[dict]:
    """Lo que pasó el diseño, en el orden en que se probó."""
    x = [r for r in libro if r.get("verificacion") and r.get("tipo") != "amplio" and "espec" in r
         and r["verificacion"].get("n")]
    return sorted(x, key=lambda r: r["verificacion"]["prueba"])


def revisar(libro: list[dict], estado: dict, m: ex.Mercado, parec: dict[str, float], semilla: int,
            real: ex.Mercado | None = None, anuncios: dict[str, str] | None = None) -> list[dict]:
    """Juzga con memoria larga lo que todavía no se juzgó. Guarda en `estado['larga']` y devuelve lo nuevo."""
    larga = estado.setdefault("larga", {"pruebas": 0, "rechazos": [], "ideas": {}})
    nuevas = []
    for r in pendientes(libro):
        if r["id"] in larga["ideas"]:
            continue
        e = ex.Espec(**r["espec"])
        rng = np.random.default_rng([semilla, int(e.id.split("-")[1], 16)])
        larga["pruebas"] += 1  # la que cae al corregir la regla también gasta su prueba: no abarata a las demás
        if r.get("veredicto") == ex.CAE:
            j = {"viejo": None, "p_conjunta": 1.0, "nivel": 0.0, "prueba": larga["pruebas"], "eco": None,
                 "veredicto": "regla vieja", "descripcion": r["descripcion"], "sustituto": ""}
            larga["ideas"][r["id"]] = j
            nuevas.append({"id": r["id"], **j})
            continue
        j = juzgar(medir_viejo(m, e, parec, rng), r["verificacion"], larga["pruebas"], larga["rechazos"],
                   None if real is None else
                   lambda e=e, rng=rng: prueba_eco(e, m, real, anuncios_subasta() if anuncios is None else anuncios, rng))
        j["descripcion"], j["sustituto"] = r["descripcion"], _sustituto(e)
        larga["ideas"][r["id"]] = j
        nuevas.append({"id": r["id"], **j})
    return nuevas


# ---------------------------------------------------------------- parte B: buscar en lo viejo, comprobar en 2016–24
REPRESENTANTES = ("SPY", "IWM", "XLK", "XLE", "XLF", "XLV", "XLP", "XLU", "XLB", "XLI", "XLY", "TLT")
FILTROS_B = ("ninguno", "tend_arriba", "tend_abajo")
YA_CONOCIDOS = ("fomc", "empleo", "subasta_larga", "fin_mes")


def mejor_por_evento(m: ex.Mercado, eventos: list[str] | None = None) -> dict[str, tuple[ex.Espec, float, int]]:
    """Solo con 1994–2015: por cada fecha, la jugada con z más alto que gana neto en las dos mitades."""
    todos = [d for d in m.ses if VIEJO[0] <= d < VIEJO[1]]
    out: dict[str, tuple[ex.Espec, float, int]] = {}
    for a in REPRESENTANTES:
        for h in ex.DIAS:
            for modo in ex.MODOS:
                if modo == f"vs_{a}":
                    continue
                for f in FILTROS_B:
                    # Con desfase 1 la entrada es el cierre del ancla: una tabla sirve para todos los eventos y desfases.
                    e0 = ex.Espec("fin_mes", a, 1, h, modo, f)
                    g = ex._tramo(ex.ganancias(m, e0, anclas=todos), VIEJO, m, e0)
                    if len(g) < 250:
                        continue
                    mu, sd = float(g.mean()), float(g.std())
                    tabla = g.reindex(todos).to_numpy(dtype=float)
                    lugar = {d: i for i, d in enumerate(todos)}
                    for ev in eventos or m.eventos:
                        i = np.array([lugar[d] for d in m.eventos[ev] if d in lugar], dtype=int)
                        anio = np.array([d >= MEDIO_VIEJO for d in m.eventos[ev] if d in lugar], dtype=bool)
                        for o in ex.DESFASES:
                            j = i + o - 1
                            ok = (j >= 0) & (j < len(tabla))
                            x, mitad = tabla[j[ok]], anio[ok]
                            vale = np.isfinite(x)
                            x, mitad = x[vale], mitad[vale]
                            if len(x) < 20 or mitad.all() or not mitad.any():
                                continue
                            if x[~mitad].mean() <= 0 or x[mitad].mean() <= 0:
                                continue
                            z = (x.mean() - mu) / (sd / math.sqrt(len(x)))
                            if ev not in out or z > out[ev][1]:
                                out[ev] = (ex.Espec(ev, a, o, h, modo, f), float(z), len(x))
    return out


def holm(p: list[float], alfa: float = 0.05) -> list[bool]:
    pasa, sigue = [False] * len(p), True
    for k, i in enumerate(sorted(range(len(p)), key=lambda i: p[i])):
        sigue = sigue and p[i] <= alfa / (len(p) - k)
        pasa[i] = sigue
    return pasa


def descubrir(m: ex.Mercado, semilla: int) -> list[dict]:
    rng = np.random.default_rng(semilla)
    out = []
    for ev, (e, z, n) in mejor_por_evento(m).items():
        v = ex.medir(m, e, RECIENTE, rng, SORTEOS)
        v = {k: x for k, x in v.items() if k != "g"}
        out.append({"evento": ev, "espec": ex.asdict(e), "id": e.id, "descripcion": e.describir(), "z_viejo": round(z, 2),
                    "n_viejo": n, "reciente": v, "ya_conocido": ev in YA_CONOCIDOS})
    for r, ok in zip(out, holm([r["reciente"].get("p", 1.0) for r in out]), strict=True):
        v = r["reciente"]
        r["pasa"] = bool(ok and v.get("n", 0) >= 6 and _gana(v))
    return sorted(out, key=lambda r: r["reciente"].get("p", 1.0))
