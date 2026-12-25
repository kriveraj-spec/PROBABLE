"""LAB-E1 · robustez de la pista del informe de empleo fuera de muestra (1994–2015). Pre-registro y adenda 1:
investigacion/LAB-E1_preregistro.md. Corre en la nube: `.github/workflows/laboratorio.yml`, opción `labe1`.

    uv run python -m herramientas.labe1 datos

Acciones = mercado total de EE. UU. (Kenneth French, diario); bonos = bono a la par a 10 años reconstruido con la
curva diaria del Tesoro. Ambos gratis y oficiales; no se versionan. Solo se usa hasta 2015-12-31. Escribe
investigacion/LAB-E1_resultado.{json,md}. No opera ni toca el libro paper.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from probable import experimentador as ex

RAIZ = Path(__file__).resolve().parents[1]
ACC, BONO = "MERCADO", "TLT"  # la pata de bonos se llama TLT para reusar el modo «contra TLT»; es un bono a 10 años
TRAMO = (date(1994, 1, 1), date(2016, 1, 1))
MITADES = ((date(1994, 1, 1), date(2004, 1, 1)), (date(2004, 1, 1), date(2016, 1, 1)))
INICIO, CORTE = pd.Timestamp("1993-01-01"), pd.Timestamp("2015-12-31")
SORTEOS = 20000
RETRASO = 0  # como se corrió: el filtro usa el mismo cierre al que se entra. `labaud1` lo repite con 1, como en vivo
N_MIN, MARGEN, P_H1, P_H2 = 40, 0.03, 0.01, 0.05
FRENCH = ("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
          "F-F_Research_Data_Factors_daily_CSV.zip")
TESORO = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
          "{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")


def _bajar(url: str, ruta: Path) -> bytes:
    if not ruta.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                                    timeout=90) as r:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(r.read())
    return ruta.read_bytes()


def mercado_french(carpeta: Path, inicio: pd.Timestamp = INICIO) -> pd.Series:
    """Índice acumulado del mercado total (Mkt−RF + RF), cierres diarios."""
    with zipfile.ZipFile(io.BytesIO(_bajar(FRENCH, carpeta / "french_diario.zip"))) as z:
        texto = z.read(z.namelist()[0]).decode("latin-1")
    lineas = texto.splitlines()
    ini = next(i for i, x in enumerate(lineas) if x.replace(" ", "").startswith(",Mkt-RF"))
    fin = next((i for i in range(ini + 1, len(lineas)) if not lineas[i].strip()[:1].isdigit()), len(lineas))
    d = pd.read_csv(io.StringIO("\n".join(lineas[ini:fin])), index_col=0)
    d.index = pd.to_datetime(d.index.astype(str).str.strip(), format="%Y%m%d")
    d.columns = d.columns.str.strip()
    r = (d["Mkt-RF"] + d["RF"]) / 100
    r = r.loc[(r.index >= inicio) & (r.index <= CORTE)]
    return 100 * (1 + r).cumprod()


def tasas_10a(carpeta: Path) -> pd.Series:
    partes = []
    for y in range(INICIO.year, CORTE.year + 1):
        t = pd.read_csv(io.BytesIO(_bajar(TESORO.format(y=y), carpeta / f"tesoro_{y}.csv")))
        partes.append(pd.Series(t["10 Yr"].to_numpy(dtype=float) / 100, index=pd.to_datetime(t["Date"])))
    s = pd.concat(partes).sort_index()
    return s.loc[~s.index.duplicated() & (s.index <= CORTE)].dropna()


def bono_par(y: pd.Series, anios: int = 10) -> pd.Series:
    """Índice de un bono a la par renovado cada día: cupón y(t−1), valuado a y(t), más el devengo de un día."""
    y0, y1 = y.shift(1), y
    v = (1 + y1 / 2) ** (-2 * anios)
    precio = (y0 / y1) * (1 - v) + v
    r = (precio - 1 + y0 / 252).fillna(0.0)
    return 100 * (1 + r).cumprod()


def mercado(carpeta: Path) -> ex.Mercado:
    from herramientas.lab39 import costo
    acc = mercado_french(carpeta)
    bono = bono_par(tasas_10a(carpeta))
    c = pd.concat({ACC: acc, BONO: bono}, axis=1).dropna()
    c.index = [t.date() for t in c.index]
    return ex.Mercado(c, {ACC: costo("SPY"), BONO: costo("IEF")})


# Informes que no se publicaron a las 8:30 (la regla supone conocerlos recién ese día): 1998-11-05 salió a las 13:30
# tras una filtración del día 4 (auditoría de Codex, PR 243).
EXCLUIR = {date(1998, 11, 5)}


def fechas(m: ex.Mercado, archivo: str = "empleo_1994_2015.json", clave: str = "empleo") -> list[date]:
    """Fechas de publicación que son sesión bursátil. Un informe en feriado (Viernes Santo) no se lleva al lunes."""
    d = json.loads((RAIZ / "calibraciones" / archivo).read_text(encoding="utf-8"))[clave]
    return ex._exactas({date.fromisoformat(x) for x in d} - EXCLUIR, m.ses)


def jobs(m: ex.Mercado) -> list[date]:
    return fechas(m)


def serie(m: ex.Mercado, anclas: list[date], filtro: str = "tend_arriba", dias: int = 1,
          tramo: tuple[date, date] = TRAMO) -> pd.Series:
    e = ex.Espec("empleo", ACC, 0, dias, "vs_TLT", filtro)
    return ex._tramo(ex.ganancias(m, e, anclas=anclas, retraso=RETRASO), tramo, m, e)


def contraste(ev: pd.Series, base: pd.Series, rng: np.random.Generator) -> dict:
    n = len(ev)
    if n == 0 or len(base) < 2:
        return {"n": n}
    b = base.to_numpy()
    medias = b[rng.integers(0, len(b), (SORTEOS, n))].mean(1)
    return {"n": n, "media_pb": round(1e4 * float(ev.mean()), 2), "acierto": round(float((ev > 0).mean()), 4),
            "acierto_base": round(float((b > 0).mean()), 4), "media_base_pb": round(1e4 * float(b.mean()), 2),
            "p": round(float((1 + np.sum(medias >= ev.mean())) / (SORTEOS + 1)), 5)}


def pasa(r: dict, p_max: float) -> bool:
    return (r.get("n", 0) >= N_MIN and r["media_pb"] > 0 and r["acierto"] >= r["acierto_base"] + MARGEN
            and r["p"] < p_max)


def estudio(m: ex.Mercado, semilla: int = 20261222, ev: list[date] | None = None, control: str = "viernes") -> dict:
    """H2 = `viernes` (placebo de viernes sin evento, LAB-E1) o `sin_empleo` (eventos lejos del informe de empleo,
    contra cualquier día: LAB-E2)."""
    rng = np.random.default_rng(semilla)
    ev = jobs(m) if ev is None else ev
    evs = set(ev)
    todos = [d for d in m.ses if TRAMO[0] <= d < TRAMO[1]]
    h1 = contraste(serie(m, ev), serie(m, todos), rng)
    if control == "viernes":
        viernes = [d for d in todos if d.weekday() == 4 and d not in evs]
        h2 = contraste(serie(m, ev), serie(m, viernes), rng)
    else:
        pos = {d: i for i, d in enumerate(m.ses)}
        cerca = {pos[d] + k for d in jobs(m) for k in (-1, 0, 1)}
        lejos = [d for d in ev if pos[d] not in cerca]
        h2 = contraste(serie(m, lejos), serie(m, todos), rng)
    desc = {
        "sin_filtro": contraste(serie(m, ev, "ninguno"), serie(m, todos, "ninguno"), rng),
        "tendencia_bajista": contraste(serie(m, ev, "tend_abajo"), serie(m, todos, "tend_abajo"), rng),
        "mantener_2": contraste(serie(m, ev, dias=2), serie(m, todos, dias=2), rng),
    }
    for a, b in MITADES:
        desc[f"{a.year}-{b.year - 1}"] = contraste(serie(m, ev, tramo=(a, b)), serie(m, todos, tramo=(a, b)), rng)
    c = serie(m, ev)
    anios = {str(y): {"n": len(x), "acierto": round(100 * float((x > 0).mean()), 1),
                      "media_pb": round(1e4 * float(x.mean()), 1)}
             for y, x in c.groupby([d.year for d in c.index])}
    h2_pasa = bool(h2.get("n", 0) > 0 and h2["media_pb"] > 0 and h2["p"] < P_H2)
    return {"h1": h1, "h1_pasa": pasa(h1, P_H1), "h2": h2, "h2_pasa": h2_pasa,
            "robusta": bool(pasa(h1, P_H1) and h2_pasa), "descriptivo": desc, "anios": anios,
            "eventos": len([d for d in ev if TRAMO[0] <= d < TRAMO[1]]),
            "a_favor": sum(1 for x in anios.values() if x["media_pb"] > 0)}


def informe(r: dict, titulo: str = "# LAB-E1 · Pista del informe de empleo fuera de muestra (1994–2015)",
            prereg: str = "LAB-E1", h2: str = "H2 vs viernes sin informe") -> str:
    def fila(nombre, x):
        if not x.get("n"):
            return f"| {nombre} | 0 | — | — | — |"
        return (f"| {nombre} | {x['n']} | {100 * x['acierto']:.0f} % vs {100 * x['acierto_base']:.0f} % | "
                f"{x['media_pb']:+.1f} pb | {x['p']:.4f} |")
    v = "ROBUSTA (H1 y H2 pasan)" if r["robusta"] else "NO PASA"
    t = [titulo, "",
         (f"Pre-registro: `investigacion/{prereg}_preregistro.md`. Acciones: mercado total (Kenneth French). "
         "Bonos: bono a la par a 10 años con la curva del Tesoro. Fechas: archivo de la BLS."), "",
         f"**Veredicto: {v}.** Años con neto positivo: {r['a_favor']} de {len(r['anios'])}.", "",
         "| prueba | eventos | acierto vs base | neto medio | p |", "|---|---:|---|---:|---:|",
         fila("H1 vs cualquier día (tendencia alcista)", r["h1"]), fila(h2, r["h2"])]
    t += ["", "## Descriptivo", "", "| variante | eventos | acierto vs base | neto medio | p |", "|---|---:|---|---:|---:|"]
    t += [fila(k, x) for k, x in r["descriptivo"].items()]
    t += ["", "## Año por año (H1)", "", "| año | eventos | acierto | neto medio |", "|---|---:|---:|---:|"]
    t += [f"| {y} | {x['n']} | {x['acierto']:.0f} % | {x['media_pb']:+.1f} pb |" for y, x in r["anios"].items()]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "datos") / "labe1"
    r = estudio(mercado(carpeta))
    out = RAIZ / "investigacion"
    (out / "LAB-E1_resultado.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "LAB-E1_resultado.md").write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main()
