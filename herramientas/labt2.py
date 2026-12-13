"""LAB-T2: la liquidez de la Fed y la semana siguiente (protocolo en investigacion/LAB_T2.md).
Idea de Druckenmiller («lo que mueve al mercado en conjunto es la liquidez, la Reserva Federal»).
Uso: uv run python -m herramientas.labt2 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import io
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from herramientas.lab45 import FIN, INICIO, cierres, holm, probar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_T2_resultados.md"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=2015-06-01&coed=2024-12-31"
INDICES = ("SPY", "QQQ", "IWM", "DIA")


def serie_fred(codigo: str, intentos: int = 2) -> pd.Series | None:
    pedido = urllib.request.Request(FRED.format(codigo), headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    for intento in range(intentos):  # FRED no suele responder a los servidores de GitHub: se prueba poco
        try:
            with urllib.request.urlopen(pedido, timeout=45) as r:
                df = pd.read_csv(io.StringIO(r.read().decode()))
            df.columns = ["fecha", "valor"]
            s = pd.to_numeric(df.valor, errors="coerce")
            s.index = pd.to_datetime(df.fecha).dt.date
            return s.dropna()
        except (TimeoutError, OSError, ValueError) as e:
            print(f"FRED {codigo}: intento {intento + 1} falló ({e})")
            time.sleep(5)
    return None


# Respaldo: paquete completo del H.4.1 en el programa de descarga de la propia Reserva Federal (SDMX en un zip).
DDP = "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip"
BUSCAR = {  # medida: (palabras que debe tener la descripción, palabras que no debe tener)
    "WALCL": (("total assets", "wednesday level"), ("change", "consolidated", "reserve bank of", "eliminations")),
    "WDTGAL": (("treasury, general account", "wednesday level"), ("change", "reserve bank of")),
    "RRPONTSYD": (("reverse repurchase agreements", "wednesday level"),
                  ("change", "foreign official", "others", "reserve bank of", "maturity", "within")),
}


def series_ddp(contenido: bytes) -> dict[str, tuple[str, pd.Series]]:
    """Lee todas las series semanales del zip (SDMX) con su descripción."""
    import xml.etree.ElementTree as ET
    import zipfile
    out = {}
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        for nombre in z.namelist():
            if not nombre.lower().endswith(".xml"):
                continue
            for _, el in ET.iterparse(z.open(nombre)):
                if not el.tag.endswith("Series"):
                    continue
                desc = " ".join(t.text or "" for t in el.iter() if t.tag.endswith(("AnnotationText", "Text"))).strip()
                obs = [(o.get("TIME_PERIOD"), o.get("OBS_VALUE")) for o in el.iter() if o.tag.endswith("Obs")]
                if el.get("SERIES_NAME") and obs:
                    s = pd.Series(pd.to_numeric([v for _, v in obs], errors="coerce"),
                                  index=[pd.Timestamp(t).date() for t, _ in obs]).dropna()
                    out[el.get("SERIES_NAME")] = (desc or el.get("SERIES_NAME"), s)
                el.clear()
    return out


def elegir(series: dict[str, tuple[str, pd.Series]], codigo: str) -> tuple[str, str, pd.Series]:
    si, no = BUSCAR[codigo]
    cand = [(n, d, s) for n, (d, s) in series.items()
            if all(w in d.lower() for w in si) and not any(w in d.lower() for w in no)]
    if not cand:
        raise SystemExit(f"H.4.1: ninguna serie para {codigo}. Ejemplos: " +
                         " | ".join(d[:120] for d, _ in list(series.values())[:40]))
    return min(cand, key=lambda x: len(x[1]))  # la descripción más corta = la medida total


def datos_liquidez() -> tuple[dict[str, pd.Series], list[str]]:
    datos = {c: serie_fred(c) for c in BUSCAR}
    fuentes = [f"FRED {c}" for c, s in datos.items() if s is not None]
    if any(s is None for s in datos.values()):
        pedido = urllib.request.Request(DDP, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
        with urllib.request.urlopen(pedido, timeout=180) as r:
            todas = series_ddp(r.read())
        for c, s in datos.items():
            if s is None:
                n, d, serie = elegir(todas, c)
                datos[c] = serie
                fuentes.append(f"H.4.1 {n} («{d[:100]}») en lugar de {c}")
    return datos, fuentes


def a_millones(s: pd.Series) -> pd.Series:
    """FRED da unas series en millones y otras en miles de millones: ninguna medida pasa de 10.000 miles de millones."""
    return s * 1000 if s.abs().max() < 1e4 else s


def liquidez(walcl: pd.Series, tga: pd.Series, rrp: pd.Series) -> pd.DataFrame:
    """Por cada miércoles (fecha del H.4.1): activos de la Fed y liquidez neta = activos − cuenta del Tesoro − repos
    inversos (en millones). Se publica el jueves 16:30 ET: se usa desde el cierre del viernes siguiente."""
    w, tga, rrp = a_millones(walcl), a_millones(tga), a_millones(rrp)
    rrp_mie = rrp.reindex(sorted(set(rrp.index) | set(w.index))).ffill().reindex(w.index).fillna(0.0)
    neta = w - tga.reindex(w.index) - rrp_mie
    return pd.DataFrame({"walcl": w, "neta": neta}).dropna()


def publicacion(miercoles: date) -> date:
    """Día del H.4.1: el jueves, o el viernes si el jueves es feriado federal (Acción de Gracias, Navidad…).
    Sale a las 16:30 ET, después del cierre: solo se puede usar desde la sesión siguiente."""
    from pandas.tseries.holiday import USFederalHolidayCalendar
    jue = miercoles + pd.Timedelta(days=1)
    feriados = set(USFederalHolidayCalendar().holidays(str(jue - pd.Timedelta(days=7)), str(jue + pd.Timedelta(days=7))).date)
    return jue + pd.Timedelta(days=1) if jue in feriados else jue


def semanas(cierre: pd.Series, liq: pd.DataFrame) -> pd.DataFrame:
    """Rendimiento de 5 sesiones desde el cierre de la primera sesión posterior al día de publicación de cada H.4.1,
    con el signo del cambio semanal de cada medida de liquidez (ya publicado al entrar)."""
    dias = list(cierre.index)
    filas = []
    for i, mie in enumerate(liq.index):
        if i == 0:
            continue
        pub = publicacion(mie)
        k = next((j for j, d in enumerate(dias) if d > pub), None)
        if k is None or k + 5 >= len(dias):
            continue
        filas.append({"entrada": dias[k], "r": cierre.iloc[k + 5] / cierre.iloc[k] - 1,
                      "walcl_sube": liq.walcl.iloc[i] > liq.walcl.iloc[i - 1],
                      "neta_sube": liq.neta.iloc[i] > liq.neta.iloc[i - 1]})
    return pd.DataFrame(filas).set_index("entrada")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    datos, fuentes = datos_liquidez()
    liq = liquidez(datos["WALCL"], datos["WDTGAL"], datos["RRPONTSYD"])
    liq = liq[(liq.index >= date(2015, 6, 1)) & (liq.index <= date(2024, 12, 31))]
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in (*INDICES, "TLT"):
            cc[b.symbol.iloc[0]] = cierres(b)
    precios = pd.DataFrame(cc).sort_index()
    ini, fin = date.fromisoformat(INICIO), date.fromisoformat(FIN)
    precios = precios[(precios.index >= ini) & (precios.index < fin)]
    sem = {a: semanas(precios[a].dropna(), liq) for a in (*INDICES, "TLT")}
    idx = pd.DataFrame({a: sem[a].r for a in INDICES}).dropna().mean(axis=1)
    base = sem["SPY"].reindex(idx.index)
    hip = {"H1 liquidez neta": "neta_sube", "H2 activos de la Fed": "walcl_sube"}
    res = {h: probar(idx, base[c].astype(bool), 1) for h, c in hip.items()}
    pasa = holm({h: x["p"] for h, x in res.items()})
    texto = ["# LAB-T2 · resultados", "",
             "Generado por `herramientas/labt2.py` con el protocolo de `investigacion/LAB_T2.md` (fusionado antes de la corrida).",
             "Fuentes: " + "; ".join(fuentes) + ".",
             f"Semanas de 5 sesiones desde la primera sesión tras cada H.4.1, 2016–2024, promedio de {', '.join(INDICES)}. Holm sobre 2.", "",
             "| hipótesis | semanas tras subida | media tras subida (pb) | media tras bajada (pb) | diferencia (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |",
             "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    bloques = (("2016-01-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01"))
    for h, c in hip.items():
        x, m = res[h], base[c].astype(bool)
        por = []
        for i, f in bloques:
            sel = (idx.index >= date.fromisoformat(i)) & (idx.index < date.fromisoformat(f))
            por.append(f"{1e4 * (idx[sel & m.to_numpy()].mean() - idx[sel & ~m.to_numpy()].mean()):+.1f}")
        texto.append(f"| {h} | {x['n']} | {x['evento_pb']:+.1f} | {x['resto_pb']:+.1f} | {x['dif_pb']:+.1f} | "
                     f"{x['sube_%']:.0f} % | {x['p']:.4f} | {'sí' if pasa[h] else 'no'} | {' | '.join(por)} |")
    tlt = sem["TLT"]
    d = {c: 1e4 * (tlt.r[tlt[c]].mean() - tlt.r[~tlt[c]].mean()) for c in ("neta_sube", "walcl_sube")}
    texto += ["", (f"Descriptivo TLT (diferencia tras subida − tras bajada): liquidez neta {d['neta_sube']:+.1f} pb, "
                   f"activos {d['walcl_sube']:+.1f} pb."), ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
