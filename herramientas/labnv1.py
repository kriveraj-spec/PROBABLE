"""LAB-NV1: qué publicaciones avisan de un día fuerte (protocolo en investigacion/LAB_NV1.md). 2025+ sellado. No opera.
Uso: uv run python -m herramientas.labnv1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab27 import CIK as CIK_27
from herramientas.lab76 import permutacion
from probable import calendario, dias, mente
from probable import novedades as nv

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_NV1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "novedades.json"
DISENO, PRUEBA = (date(2017, 1, 1), date(2022, 1, 1)), (date(2022, 1, 1), date(2025, 1, 1))
AGENTE = "PROBABLE investigacion research@probable.invalid"  # la SEC pide identificarse; sin datos personales
CIK = {**{a: k for a, k in CIK_27.items() if a in dias.EMPRESAS},
       "TSLA": 1318605, "AMD": 2488, "MS": 895421, "GE": 40545, "F": 37996, "GM": 1467858, "FCX": 831259, "SCCO": 1001838, "NEM": 1164727}
P_MAX, DESFASE_MAX = 0.025, 0.05


def edgar(nombre: str, intentos: int = 3) -> dict:
    """JSON de data.sec.gov, sin pasar de 7 pedidos por segundo (la SEC permite 10)."""
    pedido = urllib.request.Request(f"https://data.sec.gov/submissions/{nombre}", headers={"User-Agent": AGENTE})
    for i in range(intentos):
        time.sleep(0.15 if not i else 5 * i)
        try:
            with urllib.request.urlopen(pedido, timeout=30) as f:
                return json.loads(f.read())
        except OSError:
            if i == intentos - 1:
                raise
    raise AssertionError


def documentos(carpeta: Path) -> pd.DataFrame:
    """Todo lo presentado por las empresas hasta 2024: activo, acepta (tal como lo da EDGAR), forma, items."""
    destino = carpeta / "edgar_labnv1.parquet"
    if destino.exists():
        return pd.read_parquet(destino)
    partes = []
    for a, k in CIK.items():
        d = edgar(f"CIK{k:010d}.json")
        if a not in d.get("tickers", []):
            print(f"{a}: la SEC no asocia ese símbolo al número {k}; se descarta", flush=True)
            continue
        bloques = [d["filings"]["recent"]] + [edgar(f["name"]) for f in d["filings"].get("files", []) if f["filingTo"] >= "2016-01-01"]
        partes += [pd.DataFrame({"activo": a, "acepta": b["acceptanceDateTime"], "forma": b["form"], "items": b["items"]}) for b in bloques]
    x = pd.concat(partes, ignore_index=True)
    x = x.loc[(x.acepta >= "2016-06-01") & (x.acepta < "2025-01-01")]
    carpeta.mkdir(parents=True, exist_ok=True)
    x.to_parquet(destino, index=False)
    return x


def horas_ny(acepta: pd.Series) -> tuple[pd.Series, str]:
    """EDGAR recibe de 6:00 a 22:00 de Nueva York. Si las horas solo caben ahí leídas como UTC, son UTC; si no, ya son de allá."""
    crudas = pd.to_datetime(acepta.str.slice(0, 19))
    utc = crudas.dt.tz_localize("UTC").dt.tz_convert(mente.NY).dt.tz_localize(None)
    dentro = {n: float(((s.dt.hour >= 6) & (s.dt.hour < 22)).mean()) for n, s in (("utc", utc), ("ny", crudas))}
    print(f"Horas dentro del horario de EDGAR: {dentro}", flush=True)
    modo = max(dentro, key=dentro.get)
    return (utc if modo == "utc" else crudas), modo


def casos(c: pd.DataFrame, docs: pd.DataFrame, horas: pd.Series) -> pd.DataFrame:
    """Una fila por activo, sesión y clase (sin repetir), con si el día fue fuerte y la vara de antes."""
    ses, filas = list(c.index), set()
    for a, cuando, forma, items in zip(docs.activo, horas, docs.forma, docs["items"], strict=True):
        cl = nv.clases_sec(forma, items or "")
        d = nv.sesion_que_juzga(datetime.fromisoformat(cuando.isoformat()), ses) if cl else None
        if d:
            filas |= {(d, a, k) for k in cl}
    juego = set(ses)
    for k, fechas in (("fed", calendario.FOMC), ("empleo", calendario.EMPLEO), ("ipc", calendario.IPC)):
        filas |= {(d, a, k) for d in fechas if d in juego for a in c.columns}
    f, v = nv.fuertes(c)
    x = pd.DataFrame(sorted(filas), columns=["fecha", "activo", "clase"])
    x["clave"] = [nv.clave(k, a) for k, a in zip(x.clase, x.activo, strict=True)]
    x["fuerte"] = [f.at[d, a] for d, a in zip(x.fecha, x.activo, strict=True)]
    x["vara"] = [v.at[d, a] for d, a in zip(x.fecha, x.activo, strict=True)]
    return x.dropna()


def juzgar(p: pd.DataFrame) -> dict:
    """p: una fila por activo y sesión con fuerte, vara y prob."""
    g = ((p.fuerte - p.vara) ** 2 - (p.fuerte - p.prob) ** 2).groupby(p.fecha).mean()
    base = ((p.fuerte - p.vara) ** 2).groupby(p.fecha).mean()
    r = {"casos": len(p), "dias": len(g), "prometido": round(float(p.prob.mean()), 4), "paso": round(float(p.fuerte.mean()), 4),
         "vara": round(float(p.vara.mean()), 4), "mejora_%": round(100 * float(g.mean() / base.mean()), 2),
         "p": round(permutacion(list(g.index), g.to_numpy()), 5)}
    r["pasa"] = r["mejora_%"] > 0 and r["p"] < P_MAX and abs(r["prometido"] - r["paso"]) <= DESFASE_MAX
    return r


def estudio(c: pd.DataFrame, docs: pd.DataFrame, horas: pd.Series) -> dict:
    x = casos(c, docs, horas)
    antes, prueba = (x.loc[[t[0] <= d < t[1] for d in x.fecha]] for t in (DISENO, PRUEBA))
    medidas = nv.aprender(antes)
    g = prueba.groupby(["fecha", "activo"]).agg(claves=("clave", list), fuerte=("fuerte", "first"), vara=("vara", "first")).reset_index()
    g[["prob", "manda"]] = [nv.expectativa(v, k, medidas) for v, k in zip(g.vara, g.claves, strict=True)]
    sin = g.loc[["resultados" not in k for k in g.claves]]
    por_clase = {}
    for k, m in sorted(medidas.items(), key=lambda z: -nv.efecto(z[1])):
        y = prueba.loc[prueba.clave == k]
        por_clase[k] = {"n_antes": m["n"], "suma": round(nv.efecto(m), 4), "n": len(y),
                        "paso": round(float(y.fuerte.mean()), 4) if len(y) else None, "vara": round(float(y.vara.mean()), 4) if len(y) else None}
    r = {"todas": juzgar(g), "sin_resultados": juzgar(sin), "por_clase": por_clase, "medidas": medidas}
    cortes = [(0, .2), (.2, .25), (.25, .3), (.3, .4), (.4, .5), (.5, 1.01)]
    r["escalera"] = [{"de": a, "a": b, "n": int(z.sum()), "prometido": round(float(g.prob[z].mean()), 4), "paso": round(float(g.fuerte[z].mean()), 4)}
                     for a, b in cortes if (z := (g.prob >= a) & (g.prob < b)).sum() >= 50]
    return r


def informe(r: dict) -> str:
    pc = lambda v: "–" if v is None or not np.isfinite(v) else f"{100 * v:.1f} %"
    t = ["# LAB-NV1 · resultados: qué publicaciones avisan de un día fuerte", "",
         "Protocolo: `investigacion/LAB_NV1.md`. Generado por `herramientas/labnv1.py`. Prueba: 2022–2024.", "",
         f"Documentos de la SEC leídos: {r['documentos']:,} de {r['empresas']} empresas. Hora de EDGAR leída como {'UTC' if r['hora_edgar'] == 'utc' else 'Nueva York'}.", "",
         "| prueba | casos | días | sin leer nada | prometido | pasó | mejora del error | p | ¿pasa? |", "|---|---|---|---|---|---|---|---|---|"]
    for n, k in (("todas las publicaciones", "todas"), ("sin días de resultados", "sin_resultados")):
        x = r[k]
        t.append(f"| {n} | {x['casos']:,} | {x['dias']} | {pc(x['vara'])} | {pc(x['prometido'])} | {pc(x['paso'])} | {x['mejora_%']:+.2f} % | {x['p']} | {'sí' if x['pasa'] else 'no'} |")
    t += ["", "## Por clase (descriptivo)", "", "| clase | casos 2017–2021 | le suma | casos 2022–2024 | lo normal | pasó |", "|---|---|---|---|---|---|"]
    t += [f"| {k} | {x['n_antes']} | {100 * x['suma']:+.1f} | {x['n']} | {pc(x['vara'])} | {pc(x['paso'])} |" for k, x in r["por_clase"].items()]
    t += ["", "## ¿Se cumplen las probabilidades?", "", "| prometido entre | casos | prometido | pasó |", "|---|---|---|---|"]
    t += [f"| {100 * x['de']:.0f} y {min(100 * x['a'], 100):.0f} % | {x['n']:,} | {pc(x['prometido'])} | {pc(x['paso'])} |" for x in r["escalera"]]
    return "\n".join(t) + "\n"


def main() -> None:
    from herramientas import lab65
    from herramientas.labrg1 import cierres
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    c, docs = cierres(lab65.barras(carpeta)), documentos(carpeta)
    horas, modo = horas_ny(docs.acepta)
    r = {**estudio(c, docs, horas), "hora_edgar": modo, "documentos": len(docs), "empresas": int(docs.activo.nunique())}
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
