"""LAB-71: más eventos con fecha conocida (protocolo en investigacion/LAB71.md).

H1 IEF baja los 5 días que terminan en subastas de notas cortas (2, 3, 5 y 7 años).
H2 TLT sube los 3 últimos días de bolsa de cada mes (extensión de duración de los índices de bonos).
H3 SPY sube más en las semanas pares del ciclo de la Fed (Cieslak, Morse y Vissing-Jorgensen 2019).
Uso: uv run python -m herramientas.lab71 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab50
from herramientas.lab45 import holm, probar
from probable.calendario import FOMC

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB71_resultados.md"
FECHAS = RAIZ / "calibraciones" / "subastas_cortas.json"
PLAZOS_CORTOS = ("2-Year", "3-Year", "5-Year", "7-Year")
ANTES = 5
FIN_MES = 3
SEMANAS_PARES = ((-1, 3), (9, 13), (19, 23), (29, 33))
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
HIPOTESIS = {
    "H1 subastas cortas": ("IEF", -1),
    "H2 fin de mes bonos": ("TLT", 1),
    "H3 ciclo Fed pares": ("SPY", 1),
}


def filtrar_cortas(filas: list[dict]) -> list[date]:
    """Subastas de notas a 2, 3, 5 y 7 años (reaperturas incluidas; el plazo original lo dice)."""
    return sorted({date.fromisoformat(f["auction_date"]) for f in filas
                   if any(str(f.get("original_security_term", "")).startswith(p) for p in PLAZOS_CORTOS)
                   and f.get("security_type") == "Note"})


def descargar_cortas() -> list[date]:
    import urllib.parse
    import urllib.request

    q = urllib.parse.urlencode({"fields": "auction_date,original_security_term,security_type",
                                "filter": "auction_date:gte:2015-11-01,auction_date:lte:2025-01-31",
                                "page[size]": 10000, "sort": "auction_date"}, safe=":,[]")
    pedido = urllib.request.Request(f"{lab50.API}?{q}", headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        return filtrar_cortas(json.loads(r.read())["data"])


def marca_subastas(ses: list[date], subastas: list[date], antes: int = ANTES) -> pd.Series:
    idx = {d: i for i, d in enumerate(ses)}
    marcados: set[date] = set()
    for s in subastas:
        i = idx.get(s)
        if i is not None:
            marcados.update(ses[max(0, i - antes + 1): i + 1])
    return pd.Series([d in marcados for d in ses], index=ses)


def marca_fin_mes(ses: list[date], n: int = FIN_MES) -> pd.Series:
    s = pd.Series(ses, index=ses)
    mes = s.map(lambda d: (d.year, d.month))
    desde_fin = mes.groupby(mes).cumcount(ascending=False)
    return desde_fin < n


def dia_ciclo(ses: list[date], fomc: list[date]) -> pd.Series:
    """Días de bolsa desde el último anuncio (0 = día del anuncio); la víspera de uno cuenta como −1."""
    idx = {d: i for i, d in enumerate(ses)}
    pos = sorted(idx[f] for f in fomc if f in idx)
    out = np.full(len(ses), np.nan)
    for i in range(len(ses)):
        prev = [p for p in pos if p <= i]
        nxt = [p for p in pos if p == i + 1]
        if nxt:
            out[i] = -1
        elif prev:
            out[i] = i - prev[-1]
    return pd.Series(out, index=ses)


def marca_pares(t: pd.Series) -> pd.Series:
    return t.apply(lambda v: any(a <= v <= b for a, b in SEMANAS_PARES) if pd.notna(v) else False)


def rendimientos(b: pd.DataFrame, simbolos: list[str]) -> pd.DataFrame:
    b = b.loc[b.symbol.isin(simbolos)].copy()
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    return c.pct_change()


def tramo(r: pd.Series, m: pd.Series, signo: int, rango: tuple[str, str]) -> dict:
    a, z = date.fromisoformat(rango[0]), date.fromisoformat(rango[1])
    rr = r[(r.index >= a) & (r.index < z)].dropna()
    return probar(rr, m.reindex(rr.index).fillna(False).astype(bool), signo)


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import lab65

    cortas = descargar_cortas()
    FECHAS.parent.mkdir(exist_ok=True)
    FECHAS.write_text(json.dumps({"fuente": lab50.API, "plazos": PLAZOS_CORTOS, "fechas": [str(d) for d in cortas]},
                                 indent=1), encoding="utf-8")
    if len(cortas) < 400:
        raise SystemExit(f"Solo {len(cortas)} subastas cortas: no se corre (protocolo).")
    r = rendimientos(lab65.barras(Path(carpeta)), ["IEF", "TLT", "SPY"])
    ses = list(r.index)
    t = dia_ciclo(ses, list(FOMC))
    marcas = {"H1 subastas cortas": marca_subastas(ses, cortas), "H2 fin de mes bonos": marca_fin_mes(ses),
              "H3 ciclo Fed pares": marca_pares(t)}
    res = {h: {"diseno": tramo(r[a], marcas[h], s, DISENO), "juicio": tramo(r[a], marcas[h], s, JUICIO)}
           for h, (a, s) in HIPOTESIS.items()}
    pasa_holm = holm({h: v["juicio"]["p"] for h, v in res.items()})
    pasa = {h: pasa_holm[h] and res[h]["diseno"]["dif_pb"] > 0 for h in res}
    texto = ["# LAB-71 · resultados", "",
             "Generado por `herramientas/lab71.py` con el protocolo de `investigacion/LAB71.md` (fusionado antes de la corrida).",
             (f"{len(cortas)} subastas de notas a 2, 3, 5 y 7 años (fiscaldata.treasury.gov). Rendimientos diarios cierre a cierre "
             "(barras SIP ajustadas). Juicio 2022–2024 con Holm sobre 3; además 2016–2021 debe ir en la misma dirección."), "",
             "| hipótesis | activo | tramo | días evento | evento (pb/día) | resto (pb/día) | diferencia esperada (pb) | sube % | p |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for h, (a, _) in HIPOTESIS.items():
        for k, nombre in (("diseno", "2016–21"), ("juicio", "2022–24")):
            v = res[h][k]
            texto.append(f"| {h} | {a} | {nombre} | {v['n']} | {v['evento_pb']:+.2f} | {v['resto_pb']:+.2f} | "
                         f"{v['dif_pb']:+.2f} | {v['sube_%']:.1f} | {v['p']:.3f} |")
    texto += ["", "## Veredicto", ""]
    texto += [f"- **{h}**: {'PASA' if pasa[h] else 'no pasa'} (p 2022–24 {res[h]['juicio']['p']:.3f}, "
              f"Holm {'sí' if pasa_holm[h] else 'no'}, 2016–21 {res[h]['diseno']['dif_pb']:+.2f} pb)" for h in res]
    # Descriptivo: lo mismo en otros activos y H3 sin la víspera ni el día de la Fed (ya cubiertos por LAB-44)
    texto += ["", "## Descriptivo (no decide)", "", "| marca | activo | 2016–21 dif (pb) | 2022–24 dif (pb) | p 2022–24 |", "|---|---|---:|---:|---:|"]
    sin_fed = marcas["H3 ciclo Fed pares"] & ~t.isin([-1, 0])
    extra = [("H1 subastas cortas", "TLT", -1, marcas["H1 subastas cortas"]),
             ("H2 fin de mes bonos", "IEF", 1, marcas["H2 fin de mes bonos"]),
             ("H3 sin víspera ni día Fed", "SPY", 1, sin_fed)]
    for nombre, a, s, m in extra:
        d, j = tramo(r[a], m, s, DISENO), tramo(r[a], m, s, JUICIO)
        texto.append(f"| {nombre} | {a} | {d['dif_pb']:+.2f} | {j['dif_pb']:+.2f} | {j['p']:.3f} |")
    RESULTADOS.write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main(sys.argv[1])
