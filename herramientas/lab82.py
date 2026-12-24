"""LAB-82 · resultado de las subastas del Tesoro (cobertura y parte de los operadores primarios) como dato fuera del
precio. Protocolo en investigacion/LAB82.md.

A las 13:00 de Nueva York el Tesoro publica cuánta demanda tuvo cada subasta. Si salió floja (poca cobertura y los
operadores primarios se quedan con mucho), esos operadores venden los bonos en los días siguientes (Lou, Yan y Zhang
2013; Fleming y Rosenberg 2008). Se apuesta contra el bono (TLT para 10 años o más, IEF para 2–7 años) si salió floja y a
favor si salió fuerte, de la apertura de la vela de 13:15 hasta el cierre del mismo día o del siguiente. El plazo se
elige con 2016–2021; 2022–2024 verifica una vez; 2025+ sellado.

Uso: uv run python -m herramientas.lab82 datos
"""

from __future__ import annotations

import json
import re
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab76

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB82_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab82_resumen.json"
API = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
VENTANA = 12  # subastas previas del mismo plazo para medir «floja» o «fuerte»
PLAZOS = ("mismo_dia", "dia_siguiente")
ELEGIR = (date(2016, 1, 1), date(2021, 12, 31))
VERIFICAR = (date(2022, 1, 1), date(2024, 12, 31))
ZONA = "America/New_York"


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.replace({"null": np.nan, "": np.nan}), errors="coerce")


def anios(plazo: str) -> float:
    """'10-Year' → 10; '9-Year 10-Month' → 9,83; '29-Year 11-Month' → 29,92."""
    a = re.search(r"(\d+)-Year", plazo or "")
    m = re.search(r"(\d+)-Month", plazo or "")
    return (int(a.group(1)) if a else 0) + (int(m.group(1)) / 12 if m else 0)


def subastas(carpeta: Path) -> pd.DataFrame:
    destino = carpeta / "tesoro_subastas_2016_2024.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    import requests

    filas, pagina = [], 1
    while True:
        r = requests.get(API, params={"filter": "auction_date:gte:2015-01-01,auction_date:lte:2024-12-31",
                                      "page[size]": 1000, "page[number]": pagina}, timeout=60)
        r.raise_for_status()
        j = r.json()
        filas += j["data"]
        if pagina >= j["meta"]["total-pages"]:
            break
        pagina += 1
    df = pd.DataFrame(filas)
    print(f"{len(df)} subastas; columnas: {sorted(df.columns)}", flush=True)
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destino, index=False)
    return df


def senales(df: pd.DataFrame) -> pd.DataFrame:
    """Notas y bonos nominales a tasa fija. Debilidad = z(parte de operadores primarios) − z(cobertura), cada z frente
    a las VENTANA subastas anteriores del mismo plazo original (solo pasado)."""
    d = df.copy()
    nominal = d.security_type.isin(["Note", "Bond"])
    for col in ("inflation_index_security", "floating_rate"):
        if col in d:
            nominal &= d[col].fillna("N").str.upper().str.startswith("N")
    d = d.loc[nominal].copy()
    original = d["original_security_term"] if "original_security_term" in d else d["security_term"]
    d["plazo"] = original.map(anios).round()
    d["fecha"] = pd.to_datetime(d.auction_date).dt.date
    d["cobertura"] = _num(d.bid_to_cover_ratio)
    d["operadores"] = _num(d.primary_dealer_accepted) / _num(d.comp_accepted)
    d = d.dropna(subset=["cobertura", "operadores"]).loc[d.plazo >= 2].sort_values("fecha")

    def z(g: pd.Series) -> pd.Series:
        prev = g.shift(1).rolling(VENTANA, min_periods=6)
        return (g - prev.mean()) / prev.std()

    d["debilidad"] = d.groupby("plazo").operadores.transform(z) - d.groupby("plazo").cobertura.transform(z)
    d["activo"] = np.where(d.plazo >= 10, "TLT", "IEF")
    return d.dropna(subset=["debilidad"])[["fecha", "plazo", "activo", "cobertura", "operadores", "debilidad"]]


def velas(carpeta: Path, simbolo: str) -> pd.DataFrame:
    ruta = next(iter(sorted(carpeta.glob(f"{simbolo.lower()}_15m_sip_*.parquet"))), None)
    if ruta is None:
        from herramientas.descargar_barras import descargar

        ruta = descargar(simbolo, "sip", datetime(2016, 1, 1, tzinfo=UTC), datetime(2025, 1, 1, tzinfo=UTC))
    b = pd.read_parquet(ruta)
    t = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(ZONA)
    return b.assign(fecha=t.dt.date, hm=t.dt.hour * 100 + t.dt.minute).loc[lambda x: (x.hm >= 930) & (x.hm < 1600)]


def operaciones(s: pd.DataFrame, b: dict[str, pd.DataFrame], plazo: str) -> pd.DataFrame:
    """Entra en la apertura de la vela de 13:15 del día de la subasta (resultado publicado a las 13:00) y sale al cierre
    de la última vela de ese día o del siguiente. Signo: −1 si salió floja (debilidad > 0), +1 si salió fuerte."""
    filas = []
    for activo, g in s.groupby("activo"):
        v = b[activo]
        dias = sorted(v.fecha.unique())
        apertura = v.loc[v.hm == 1315].set_index("fecha").open
        cierre = v.groupby("fecha").close.last()
        for f in g.itertuples():
            if f.fecha not in apertura.index:
                continue
            k = dias.index(f.fecha) + (1 if plazo == "dia_siguiente" else 0)
            if k >= len(dias):
                continue
            r = cierre[dias[k]] / apertura[f.fecha] - 1
            signo = -1.0 if f.debilidad > 0 else 1.0
            filas.append({"fecha": f.fecha, "activo": activo, "plazo_bono": f.plazo, "debilidad": f.debilidad,
                          "signo": signo, "r": r, "neto": signo * r - lab39.costo(activo)})
    return pd.DataFrame(filas).sort_values("fecha").reset_index(drop=True)


def resumen(t: pd.DataFrame, tramo: tuple[date, date]) -> dict:
    x = t.loc[(t.fecha >= tramo[0]) & (t.fecha <= tramo[1])]
    if x.empty:
        return {"subastas": 0}
    return {"subastas": len(x), "neto_pb": 1e4 * float(x.neto.mean()),
            "acierto_%": 100 * float((x.signo * x.r > 0).mean()), "flojas_%": 100 * float((x.signo < 0).mean()),
            "p": lab76.permutacion(list(x.fecha), x.neto.to_numpy())}


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(carpeta)
    s = senales(subastas(d))
    print(f"{len(s)} subastas nominales con señal", flush=True)
    b = {a: velas(d, a) for a in ("TLT", "IEF")}
    tablas = {p: operaciones(s, b, p) for p in PLAZOS}
    elegir = {p: resumen(t, ELEGIR) for p, t in tablas.items()}
    for p, r in elegir.items():
        print(f"{p}: {r}", flush=True)
    plazo = max(elegir, key=lambda p: elegir[p].get("neto_pb", -1e9))
    ver = resumen(tablas[plazo], VERIFICAR)
    pasa = ver["subastas"] > 0 and ver["neto_pb"] > 0 and ver["p"] < 0.05
    anual = {y: resumen(tablas[plazo], (date(y, 1, 1), date(y, 12, 31))) for y in range(2016, 2025)}
    por_activo = {a: resumen(tablas[plazo].loc[tablas[plazo].activo == a], VERIFICAR) for a in ("TLT", "IEF")}
    out = {"plazo": plazo, "elegir": elegir, "verificar": ver, "por_activo_2022_24": por_activo, "por_anio": anual,
           "pasa": bool(pasa)}
    RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    RESUMEN.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    L = ["# LAB-82 · resultados (demanda en las subastas del Tesoro)", "",
         (f"{len(s)} subastas de notas y bonos nominales 2016–2024. Floja = los operadores primarios se quedan con más y la "
          "cobertura es menor que en las 12 anteriores del mismo plazo. Contra el bono si salió floja, a favor si salió "
          "fuerte, desde la vela de 13:15."), "",
         "| salida | subastas 2016–21 | neto pb | acierto % | flojas % |", "|---|---|---|---|---|"]
    for p, r in elegir.items():
        L.append(f"| {p.replace('_', ' ')} | {r['subastas']} | {r['neto_pb']:+.1f} | {r['acierto_%']:.1f} | {r['flojas_%']:.0f} |")
    L += ["", (f"Elegida con 2016–21: {plazo.replace('_', ' ')}. **Verificación 2022–24 (una vez):** {ver['subastas']} subastas, "
               f"neto {ver['neto_pb']:+.1f} pb (p {ver['p']:.3f}), acierto {ver['acierto_%']:.1f} %. "
               f"**{'PASA' if pasa else 'NO PASA'}**. TLT {por_activo['TLT'].get('neto_pb', 0):+.1f} pb, IEF "
               f"{por_activo['IEF'].get('neto_pb', 0):+.1f} pb."), "",
          "| año | subastas | neto pb | acierto % |", "|---|---|---|---|"]
    for y, r in anual.items():
        if r["subastas"]:
            L.append(f"| {y} | {r['subastas']} | {r['neto_pb']:+.1f} | {r['acierto_%']:.1f} |")
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
