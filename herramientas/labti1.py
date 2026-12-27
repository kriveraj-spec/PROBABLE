"""LAB-TI1 · todo integrado: gráfico más noticias, miedo, crédito, empleo, posiciones y fechas, y actuar solo con convicción.

Protocolo: investigacion/LAB_TI1.md. Corre en la nube (laboratorio.yml, opción `labti1`). No opera.
Uso: uv run python -m herramientas.labti1 datos   (con SONDEO=1 solo dice qué datos llegaron, sin resultados)
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from statistics import NormalDist
from xml.etree import ElementTree

import numpy as np
import pandas as pd

from herramientas.lab39 import bootstrap
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labti1_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_TI1_resultados.md"
H, SEMILLA, COSTO_PATA = 5, 20261228, 4e-4
APRENDE, JUICIO, MITAD, FIN = (pd.Timestamp(x) for x in ("1994-01-01", "2005-01-01", "2015-01-01", "2025-01-01"))
R2_PREVIA, CUANTIL, MIN_SEMANAS = 0.01, 0.75, 104
GRUPOS = {
    "gráfico": ["r5", "r20", "r60", "r250", "maximo", "medias", "vol_rel", "bono20", "bono60", "chicas20", "tecno20", "corr60"],
    "noticias": ["animo", "animo_d", "epu", "epu_d"],
    "miedo": ["vix", "vix_d", "prima_vol"],
    "crédito y tasas": ["baa", "baa_d", "curva", "dos_d", "diez_d"],
    "empleo semanal": ["solicitudes", "solicitudes_d"],
    "posiciones": ["cot_sp", "cot_bono"],
    "fechas": ["fed", "empleo", "subasta", "fin_mes"],
}
FUERA = [x for g, xs in GRUPOS.items() if g != "gráfico" for x in xs]
APUESTAS = ("acciones contra efectivo", "acciones contra bonos")
COT = "https://publicreporting.cftc.gov/resource/6dca-aqww.csv"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd={}&coed=2024-12-31"
ANIMO = "https://www.frbsf.org/wp-content/uploads/news_sentiment_data.xlsx"


# ---------------------------------------------------------------- datos
def fred(codigo: str, carpeta: Path, desde: str = "1985-01-01") -> pd.Series:
    """FRED no contesta desde la nube a quien dice ser un navegador; al cliente de Python sin disfraz, sí (LAB-COT1)."""
    ruta = carpeta / f"{codigo}.csv"
    if not ruta.exists():
        time.sleep(2)
        with urllib.request.urlopen(urllib.request.Request(FRED.format(codigo, desde), headers={"Accept": "*/*"}), timeout=120) as r:
            ruta.write_bytes(r.read())
    d = pd.read_csv(ruta)
    return pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(d.iloc[:, 0])).dropna()


def leer_xlsx(contenido: bytes) -> pd.Series:
    """Fecha y número de la hoja más larga de un Excel, sin instalar nada más."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    mejor: dict[float, float] = {}
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        for n in z.namelist():
            if not n.startswith("xl/worksheets/sheet"):
                continue
            filas = {}
            for f in ElementTree.fromstring(z.read(n)).iter(f"{ns}row"):
                v = [c.findtext(f"{ns}v") for c in f.iter(f"{ns}c") if c.get("t") not in ("s", "str", "inlineStr")]
                v = [float(x) for x in v if x]
                if len(v) == 2 and 25000 < v[0] < 60000:
                    filas[v[0]] = v[1]
            mejor = max(mejor, filas, key=len)
    if len(mejor) < 5000:
        raise ValueError(f"el Excel de sentimiento trae {len(mejor)} días")
    s = pd.Series(mejor).sort_index()
    return pd.Series(s.to_numpy(), pd.Timestamp("1899-12-30") + pd.to_timedelta(s.index, unit="D"))


def cot(codigos: tuple[str, ...], carpeta: Path) -> pd.Series:
    """Lugar (0 a 1) del neto de los especuladores en su rango de 52 informes, fechado el día en que ya era público."""
    netos = []
    for c in codigos:
        pedido = {"$select": "report_date_as_yyyy_mm_dd,noncomm_positions_long_all,noncomm_positions_short_all",
                  "$where": f"cftc_contract_market_code='{c}' AND report_date_as_yyyy_mm_dd<'2025-01-01'",
                  "$order": "report_date_as_yyyy_mm_dd", "$limit": "5000"}
        t = pd.read_csv(io.BytesIO(ml._bajar(f"{COT}?{urllib.parse.urlencode(pedido)}", carpeta / f"cot_{c}.csv")))
        time.sleep(1)
        netos.append(pd.Series((t.iloc[:, 1] - t.iloc[:, 2]).to_numpy(float), pd.to_datetime(t.iloc[:, 0])).groupby(level=0).last())
    n = netos[0]
    for x in netos[1:]:
        n = n.combine_first(x)
    lo, hi = n.rolling(52).min(), n.rolling(52).max()
    s = ((n - lo) / (hi - lo).where(hi > lo)).dropna()
    # Martes → viernes; hasta octubre de 2000 salía cada dos semanas. En cierres del gobierno tardó semanas: se esperan 80 días.
    espera = np.where(s.index < pd.Timestamp("2000-10-17"), 10, 3)
    for a, b in (("2013-10-01", "2013-11-05"), ("2018-12-24", "2019-03-05"), ("2023-01-31", "2023-03-14")):
        espera = np.where((s.index >= a) & (s.index <= b), 80, espera)
    s.index = s.index + pd.to_timedelta(espera, unit="D")
    return s[~s.index.duplicated(keep="last")].sort_index()


def tasas(carpeta: Path) -> pd.DataFrame:
    """Curva del Tesoro: 3 meses, 2 y 10 años (los mismos archivos del bono)."""
    p = []
    for y in range(ml.INICIO.year, ml.CORTE.year + 1):
        t = pd.read_csv(io.BytesIO(ml._bajar(ml._TESORO.format(y=y), carpeta / f"tesoro_{y}.csv")))
        p.append(t.assign(Date=pd.to_datetime(t["Date"])).set_index("Date")[["3 Mo", "2 Yr", "10 Yr"]].astype(float))
    return pd.concat(p).sort_index()


def descargar(carpeta: Path) -> dict:
    m = ml.mercado(carpeta)
    c = m.cierres[["SPY", "TLT", "IWM", "XLK"]].copy()
    c.index = pd.DatetimeIndex(c.index)
    rf = ml._french(carpeta, "MKT")["RF"].reindex(c.index).fillna(0)
    return {"cierres": c, "rf": rf, "tasas": tasas(carpeta), "eventos": m.eventos,
            "animo": leer_xlsx(ml._bajar(ANIMO, carpeta / "animo.xlsx")),
            **{k: fred(v, carpeta) for k, v in {"epu": "USEPUINDXD", "vix": "VIXCLS", "baa": "BAA10Y", "solicitudes": "ICNSA"}.items()},
            "cot_sp": cot(("13874A", "138741"), carpeta), "cot_bono": cot(("043602",), carpeta)}


# ---------------------------------------------------------------- lo que se sabe en cada cierre
def conocido(s: pd.Series, ses: pd.DatetimeIndex, dias: int = 0, caduca: int = 45) -> pd.Series:
    """Último valor publicado al cierre de cada sesión, si cada dato tarda `dias` en salir."""
    s = s.sort_index()
    x = pd.Series(s.to_numpy(), s.index + pd.Timedelta(days=dias))
    return x[~x.index.duplicated(keep="last")].reindex(ses, method="ffill", tolerance=pd.Timedelta(days=caduca))


def rasgos(d: dict) -> pd.DataFrame:
    c, ses = d["cierres"], d["cierres"].index
    p, b, r = c.SPY, c.TLT, c.pct_change()
    f = pd.DataFrame(index=ses)
    for n in (5, 20, 60, 250):
        f[f"r{n}"] = p.pct_change(n)
    f["maximo"] = p / p.rolling(250).max() - 1
    f["medias"] = p.rolling(50).mean() / p.rolling(200).mean() - 1
    vol = r.SPY.rolling(20).std()
    f["vol_rel"] = np.log(vol / r.SPY.rolling(250).std())
    f["bono20"], f["bono60"] = b.pct_change(20), b.pct_change(60)
    f["chicas20"], f["tecno20"] = c.IWM.pct_change(20) - f.r20, c.XLK.pct_change(20) - f.r20
    f["corr60"] = r.SPY.rolling(60).corr(r.TLT)
    animo, epu = conocido(d["animo"], ses, 7), np.log(conocido(d["epu"].rolling(28).mean().dropna(), ses, 7))
    f["animo"], f["animo_d"], f["epu"], f["epu_d"] = animo, animo.diff(20), epu, epu.diff(20)
    # Los precios de otros mercados se fijan un día antes: los cierres oficiales salen por la tarde.
    vix = np.log(conocido(d["vix"], ses, 1, 10))
    f["vix"], f["vix_d"], f["prima_vol"] = vix, vix.diff(20), vix - np.log(100 * vol * np.sqrt(252))
    baa = conocido(d["baa"], ses, 1, 10)
    f["baa"], f["baa_d"] = baa, baa.diff(20)
    t = d["tasas"]
    f["curva"] = conocido((t["10 Yr"] - t["3 Mo"]).dropna(), ses, 1, 10)
    f["dos_d"], f["diez_d"] = (conocido(t[k].dropna(), ses, 1, 10).diff(20) for k in ("2 Yr", "10 Yr"))
    s = np.log(d["solicitudes"].rolling(4).mean())
    s = (s - s.shift(52)).dropna()  # la semana cierra el sábado y sale el jueves
    f["solicitudes"], f["solicitudes_d"] = conocido(s, ses, 6), conocido(s.diff(8).dropna(), ses, 6)
    f["cot_sp"], f["cot_bono"] = conocido(d["cot_sp"], ses, 0, 100), conocido(d["cot_bono"], ses, 0, 100)
    # Fechas dentro de la tenencia: entra al cierre de t+1 y cubre las sesiones t+2 a t+1+H.
    pos = {x: i for i, x in enumerate(ses.date)}
    n = len(ses)
    mes = ses.year * 100 + ses.month
    previo = np.searchsorted(mes, mes, side="left") - 1
    gana = np.sign(p.to_numpy() / p.to_numpy()[previo] - b.to_numpy() / b.to_numpy()[previo])
    for k, ev in (("fed", "fomc"), ("empleo", "empleo"), ("subasta", "subasta_larga"), ("fin_mes", "fin_mes")):
        x = np.zeros(n)
        for e in d["eventos"].get(ev, []):
            i = pos.get(e)
            if i is not None:
                x[max(i - 1 - H, 0):max(i - 1, 0)] = 1
        f[k] = -x * np.where(previo >= 0, gana, 0) if k == "fin_mes" else x
    return f[[x for g in GRUPOS.values() for x in g]]


def semanas(d: dict, f: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Una fila por semana (última sesión): lecturas, y resultado de cada apuesta en bruto y en unidades de su volatilidad."""
    c = d["cierres"]
    efectivo = (1 + d["rf"]).cumprod()
    filas = np.flatnonzero(np.r_[np.diff(c.index.to_period("W").astype("int64")) != 0, False])
    filas = filas[(c.index[filas] >= APRENDE) & (filas + 1 + H < len(c))]
    brutos, unidades = [], []
    for otro in (efectivo, c.TLT):
        dif = c.SPY.pct_change() - otro.pct_change()
        s = dif.rolling(60).std().to_numpy()[filas] * np.sqrt(H)
        a, b = c.SPY.to_numpy(), otro.to_numpy()
        r = a[filas + 1 + H] / a[filas + 1] - b[filas + 1 + H] / b[filas + 1]
        brutos.append(r)
        unidades.append(s)
    return f.iloc[filas], np.column_stack(brutos), np.column_stack(unidades)


# ---------------------------------------------------------------- modelo
def contra_su_pasado(f: pd.DataFrame) -> np.ndarray:
    """Cada lectura menos su media y entre su desviación, las dos solo con semanas anteriores o la actual."""
    e = f.expanding(min_periods=52)
    return ((f - e.mean()) / e.std().replace(0, np.nan)).clip(-3, 3).fillna(0.0).to_numpy()


def predecir(X: np.ndarray, y: np.ndarray, espera: int = 2) -> tuple[np.ndarray, np.ndarray]:
    """Para cada semana, media y desviación previstas con los resultados cerrados hasta entonces (`espera` semanas)."""
    k = X.shape[1]
    Z = np.column_stack([np.ones(len(X)), X])
    previa = np.r_[1 / 0.1**2, np.full(k, k / R2_PREVIA)]
    A, v = np.diag(previa), np.zeros(k + 1)
    media, sd = np.zeros(len(X)), np.ones(len(X))
    for t in range(len(X)):
        j = t - espera
        if j >= 0:
            A += np.outer(Z[j], Z[j])
            v += Z[j] * y[j]
        w = np.linalg.solve(A, np.column_stack([v, Z[t]]))
        media[t], sd[t] = Z[t] @ w[:, 0], np.sqrt(1 + Z[t] @ w[:, 1])
    return media, sd


def actuar(media: np.ndarray, sd: np.ndarray) -> np.ndarray:
    """Lado (+1, −1) solo cuando la convicción supera el cuantil de sus propias semanas anteriores; si no, 0."""
    conv = pd.Series(np.abs(media) / sd)
    corte = conv.shift(1).expanding(min_periods=MIN_SEMANAS).quantile(CUANTIL)
    return np.where((conv > corte).to_numpy(), np.sign(media), 0.0)


def correr(X: np.ndarray, bruto: np.ndarray, sigma: np.ndarray, juicio: np.ndarray) -> dict:
    """Las dos apuestas de un modelo: por semana juzgada, neto y neto sobre una semana cualquiera, en volatilidades."""
    y = bruto / sigma
    out = {"lado": [], "neto": [], "extra": [], "p": []}
    for j in range(y.shape[1]):
        m, sd = predecir(X, np.clip(y[:, j], -4, 4))
        lado = actuar(m, sd)[juicio]
        c = COSTO_PATA * (1 + j) / sigma[juicio, j]
        r = y[juicio, j]
        out["lado"].append(lado)
        out["neto"].append(lado * r - np.abs(lado) * c)
        out["extra"].append(lado * (r - r.mean()) - np.abs(lado) * c)
        out["p"].append([NormalDist().cdf(x) for x in np.abs(m / sd)[juicio]])
    return {k: np.column_stack(v) for k, v in out.items()}


def resumir(o: dict, y: np.ndarray) -> dict:
    act = o["lado"] != 0
    n = int(act.sum())
    bien = (o["lado"] * y > 0)[act]
    igual = np.where(o["lado"] > 0, (y > 0).mean(0), (y < 0).mean(0))[act]  # acierto de tomar ese lado cualquier semana
    b = {k: bootstrap(o[k].mean(1), bloque=13, replicas=10000, semilla=SEMILLA) for k in ("neto", "extra")}
    return {"actua": n, "acierto_%": 100 * float(bien.mean()) if n else None, "acierto_cualquier_semana_%": 100 * float(igual.mean()) if n else None,
            "compra_%": 100 * float((o["lado"][act] > 0).mean()) if n else None,
            "neto": b["neto"]["media"], "p_neto": b["neto"]["p"], "extra": b["extra"]["media"], "p_extra": b["extra"]["p"]}


def estudio(d: dict) -> dict:
    f, bruto, sigma = semanas(d, rasgos(d))
    X = contra_su_pasado(f)
    col = {x: i for i, x in enumerate(f.columns)}
    juicio = np.flatnonzero((f.index >= JUICIO) & (f.index < FIN))
    y, ses = (bruto / sigma)[juicio], f.index[juicio]

    def modelo(nombres: list[str]) -> dict:
        return correr(X[:, [col[x] for x in nombres]], bruto, sigma, juicio)
    todo = [*GRUPOS["gráfico"], *FUERA]
    o = {"todo": modelo(todo), "solo gráfico": modelo(GRUPOS["gráfico"]), "solo lo de fuera": modelo(FUERA)}
    a = o["todo"]
    dif = bootstrap((a["neto"] - o["solo gráfico"]["neto"]).mean(1), bloque=13, replicas=10000, semilla=SEMILLA)
    res = {"semanas": len(juicio), "desde": str(ses[0].date()), "hasta": str(ses[-1].date()), "modelos": {k: resumir(v, y) for k, v in o.items()}}
    res["contra_grafico"] = {"media": dif["media"], "p": dif["p"]}
    mitad = ses < MITAD
    res["mitades"] = {n: float(a["neto"][m].mean()) for n, m in (("2005–2014", mitad), ("2015–2024", ~mitad))}
    p = {"H1": res["modelos"]["todo"]["p_extra"], "H2": dif["p"]}
    x, z = sorted(p, key=p.get)
    ok = {x: p[x] < 0.025}
    ok[z] = ok[x] and p[z] < 0.05
    ok["H1"] = ok["H1"] and res["modelos"]["todo"]["neto"] > 0
    res["veredicto"] = {"H1": ok["H1"], "H2": ok["H2"], "pasa": ok["H1"] and ok["H2"] and min(res["mitades"].values()) > 0}
    res["grupos"] = {g: {"solo": resumir(modelo(xs), y), "sin": resumir(modelo([n for n in todo if n not in xs]), y)} for g, xs in GRUPOS.items()}
    res["apuestas"] = {n: resumir({k: v[:, [j]] for k, v in a.items()}, y[:, [j]]) for j, n in enumerate(APUESTAS)}
    prob, lado = a["p"].ravel(), a["lado"].ravel() != 0
    acierta = np.where(lado, a["lado"].ravel() * y.ravel() > 0, False)
    res["conviccion"] = [{"desde_%": 100 * lo, "hasta_%": 100 * hi, "n": int(q.sum()), "dijo_%": 100 * float(prob[q].mean()), "acierto_%": 100 * float(acierta[q].mean())}
                         for lo, hi in ((0.5, 0.55), (0.55, 0.6), (0.6, 1.0)) if (q := lado & (prob >= lo) & (prob < hi)).any()]
    res["años"] = {str(k): {"actua": int((a["lado"][ses.year == k] != 0).sum()), "neto": float(a["neto"][ses.year == k].mean())} for k in sorted(set(ses.year))}
    return res


def informe(r: dict) -> str:
    v = r["veredicto"]
    t = ["# LAB-TI1 · Todo integrado, con lo que no sale del gráfico (resultados)", "",
         "Generado por `herramientas/labti1.py` con el protocolo de `investigacion/LAB_TI1.md`, escrito antes de la corrida.", "",
         f"{r['semanas']:,} semanas juzgadas, de {r['desde']} a {r['hasta']}. Neto y ventaja en volatilidades semanales; las semanas sin actuar valen cero.", "",
         "| modelo | actúa | acierta | ese lado cualquier semana | compra | neto | p | sobre cualquier semana | p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]

    def fila(n: str, m: dict) -> str:
        if not m["actua"]:
            return f"| {n} | 0 | | | | | | | |"
        return (f"| {n} | {m['actua']:,} | {m['acierto_%']:.1f} % | {m['acierto_cualquier_semana_%']:.1f} % | {m['compra_%']:.0f} % | {m['neto']:+.4f} | {m['p_neto']:.3f} "
                f"| {m['extra']:+.4f} | {m['p_extra']:.3f} |")
    cab = t[-2:]
    t += [fila(k, m) for k, m in r["modelos"].items()]
    t += ["", (f"Con todo menos solo gráfico: {r['contra_grafico']['media']:+.4f} por semana (p {r['contra_grafico']['p']:.3f}). "
              f"Neto por mitades: {', '.join(f'{k} {x:+.4f}' for k, x in r['mitades'].items())}."), "",
          (f"**H1 (gana más que una semana cualquiera): {'pasa' if v['H1'] else 'no pasa'}. H2 (lo de fuera del gráfico suma): {'pasa' if v['H2'] else 'no pasa'}. "
          f"Veredicto: {'PASA' if v['pasa'] else 'NO PASA'}.**"), "", "## Descriptivo, no decide", "", *cab]
    t += [fila(k, m) for k, m in r["apuestas"].items()]
    t += [fila(f"solo {g}", m["solo"]) for g, m in r["grupos"].items()] + [fila(f"todo menos {g}", m["sin"]) for g, m in r["grupos"].items()]
    t += ["", "| convicción | veces | dijo | acertó |", "|---|---:|---:|---:|"]
    t += [f"| {c['desde_%']:.0f} a {c['hasta_%']:.0f} % | {c['n']:,} | {c['dijo_%']:.1f} % | {c['acierto_%']:.1f} % |" for c in r["conviccion"]]
    t += ["", "| año | actúa | neto por semana |", "|---|---:|---:|"] + [f"| {k} | {x['actua']} | {x['neto']:+.3f} |" for k, x in r["años"].items()]
    t += ["", "Fuentes: Kenneth French, Tesoro de EE. UU., FRED, Fed de San Francisco y CFTC. Solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = descargar(Path(carpeta) / "labti1")
    f = rasgos(d).loc[APRENDE:]
    for k in ("cierres", "tasas", "animo", "epu", "vix", "baa", "solicitudes", "cot_sp", "cot_bono"):
        print(f"{k}: {len(d[k]):,} filas, {d[k].index[0]:%Y-%m-%d} a {d[k].index[-1]:%Y-%m-%d}")
    print("Huecos por lectura (%):", (100 * f.isna().mean()).round(1).to_dict(), flush=True)
    if os.getenv("SONDEO"):
        return
    r = estudio(d)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
