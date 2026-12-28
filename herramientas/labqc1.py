"""LAB-QC1 · qué comprar: mezcla fija de empresas grandes baratas, rentables, prudentes y con impulso contra el índice.

Protocolo: investigacion/LAB_QC1.md. Corre en la nube (laboratorio.yml, opción `labqc1`). No opera.
Uso: uv run python -m herramientas.labqc1 datos   (con SONDEO=1 solo dice qué llegó, sin resultados)
"""

from __future__ import annotations

import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
RESUMEN = RAIZ / "calibraciones" / "labqc1_resumen.json"
RESULTADOS = RAIZ / "investigacion" / "LAB_QC1_resultados.md"
# Archivo de French (sin prefijo de región), columna que se compra y costo mensual del grupo.
GRUPOS = {"baratas": ("6_Portfolios_2x3", "6_Portfolios_ME_BE-ME", 5, 0.0002),
          "rentables": ("6_Portfolios_ME_OP_2x3", "6_Portfolios_ME_OP", 5, 0.0002),
          "prudentes": ("6_Portfolios_ME_INV_2x3", "6_Portfolios_ME_INV", 3, 0.0002),
          "con impulso": ("6_Portfolios_ME_Prior_12_2", "6_Portfolios_ME_Prior_12_2", 5, 0.0008)}
MARCA = {"baratas": "HiBM", "rentables": "HiOP", "prudentes": "LoINV", "con impulso": "HiPRIOR"}
REGIONES = {"EE. UU.": "", "Europa": "Europe_", "Japón": "Japan_", "Asia-Pacífico": "Asia_Pacific_ex_Japan_"}
EXAMEN, RECIENTE, ANTES = ("1994-01", "2024-12"), ("2010-01", "2024-12"), ("1963-07", "1993-12")
BLOQUE, SORTEOS, SEMILLA = 12, 5000, 20261228


def leer(texto: str) -> pd.DataFrame:
    """Primera tabla mensual de un archivo de French, en tanto por uno; −99,99 y −999 son huecos. Corta en 2024."""
    filas, columnas = [], None
    for linea in texto.splitlines():
        partes = [p.strip() for p in linea.split(",")]
        if columnas is None:
            if partes[0] == "" and len(partes) > 1 and any(partes[1:]):
                columnas = partes[1:]
        elif re.fullmatch(r"\d{6}", partes[0]):
            filas.append([partes[0], *map(float, partes[1:len(columnas) + 1])])
        elif filas:
            break
    d = pd.DataFrame(filas, columns=["mes", *columnas]).set_index("mes")
    d.index = pd.PeriodIndex([f"{m[:4]}-{m[4:]}" for m in d.index], freq="M")
    return d.where(d > -99).loc[: EXAMEN[1]] / 100


def descargar(carpeta: Path) -> dict[str, pd.DataFrame]:
    """Por región: el mercado y los cuatro grupos, sin costos."""
    def tabla(nombre: str) -> pd.DataFrame:
        archivo = f"{nombre}_CSV.zip"
        with zipfile.ZipFile(io.BytesIO(ml._bajar(ml._FRENCH + archivo, carpeta / archivo))) as z:
            return leer(z.read(z.namelist()[0]).decode("latin-1"))
    out = {}
    for region, pre in REGIONES.items():
        f = tabla(f"{pre}3_Factors" if pre else "F-F_Research_Data_Factors")
        d = {"mercado": f["Mkt-RF"] + f["RF"]}
        for g, (eeuu, fuera, col, _) in GRUPOS.items():
            t = tabla(f"{pre}{fuera}" if pre else eeuu)
            nombre = str(t.columns[col])
            if not nombre.upper().startswith("BIG") or MARCA[g].upper() not in nombre.upper().replace(" ", ""):
                raise ValueError(f"{region}, {g}: columna inesperada {nombre!r} en {list(t.columns)}")
            d[g] = t.iloc[:, col]
        out[region] = pd.DataFrame(d).dropna()
    return out


def mezcla(d: pd.DataFrame, veces: float = 1.0) -> pd.Series:
    return sum(d[g] - veces * GRUPOS[g][3] for g in GRUPOS) / len(GRUPOS)


def azar(x: np.ndarray, rng: np.random.Generator, sorteos: int = SORTEOS) -> float:
    """p a una cola de que la media sea cero o menos, con bloques circulares de 12 meses."""
    n = len(x)
    k = int(np.ceil(n / BLOQUE))
    ini = rng.integers(0, n, (sorteos, k, 1))
    m = (x - x.mean())[((ini + np.arange(BLOQUE)) % n).reshape(sorteos, -1)[:, :n]].mean(axis=1)
    return float((1 + (m >= x.mean()).sum()) / (1 + sorteos))


def caida(r: np.ndarray) -> float:
    c = np.concatenate([[1.0], np.cumprod(1 + r)])
    return float((c / np.maximum.accumulate(c) - 1).min())


def medir(y: pd.Series, m: pd.Series) -> dict:
    """Mezcla contra mercado: ventaja al año, beta, ventaja sin beta, caídas y veces que gana."""
    e, a, b = (y - m).to_numpy(), y.to_numpy(), m.to_numpy()
    beta = float(np.cov(a, b)[0, 1] / b.var(ddof=1))
    out = {"meses": len(e), "ventaja": 12 * float(e.mean()), "beta": beta, "sin_beta": 12 * float(a.mean() - beta * b.mean()),
           "rinde": float(np.prod(1 + a) ** (12 / len(a)) - 1), "mercado": float(np.prod(1 + b) ** (12 / len(b)) - 1),
           "cae": caida(a), "cae_mercado": caida(b), "peor_racha": caida((1 + a) / (1 + b) - 1)}
    la, lb = np.log1p(a), np.log1p(b)
    for anios in (1, 3, 5):
        v = np.ones(12 * anios)
        out[f"gana_{anios}"] = float((np.convolve(la - lb, v, "valid") > 0).mean()) if len(e) >= len(v) else None
    return out


def estudio(datos: dict[str, pd.DataFrame]) -> dict:
    rng = np.random.default_rng(SEMILLA)
    ex = {k: d.loc[EXAMEN[0]:EXAMEN[1]] for k, d in datos.items()}
    n = len(pd.period_range(*EXAMEN, freq="M"))
    if any(len(d) != n for d in ex.values()):
        raise ValueError(f"faltan meses del examen: { {k: len(d) for k, d in ex.items()} }")
    y = pd.DataFrame({k: mezcla(d) for k, d in ex.items()}).mean(axis=1)
    m = pd.DataFrame({k: d["mercado"] for k, d in ex.items()}).mean(axis=1)
    doble = pd.DataFrame({k: mezcla(d, 2) for k, d in ex.items()}).mean(axis=1)
    r = {"examen": medir(y, m) | {"p": azar((y - m).to_numpy(), rng)},
         "reciente": medir(y.loc[RECIENTE[0]:], m.loc[RECIENTE[0]:]) | {"p": azar((y - m).loc[RECIENTE[0]:].to_numpy(), rng)},
         "costo_doble": 12 * float((doble - m).mean()),
         "regiones": {k: medir(mezcla(d), d["mercado"]) | {"p": azar((mezcla(d) - d["mercado"]).to_numpy(), rng),
                      "reciente": 12 * float((mezcla(d) - d["mercado"]).loc[RECIENTE[0]:].mean())} for k, d in ex.items()},
         "grupos": {g: {t: 12 * float(np.mean([(d[g] - GRUPOS[g][3] - d["mercado"]).loc[a:b].mean() for d in ex.values()]))
                        for t, (a, b) in (("examen", EXAMEN), ("reciente", RECIENTE))} for g in GRUPOS}}
    a = datos["EE. UU."].loc[ANTES[0]:ANTES[1]]
    r["antes"] = medir(mezcla(a), a["mercado"])
    e = r["examen"]
    r["condiciones"] = {"p < 0,05": e["p"] < 0.05, "gana en 2010–2024": r["reciente"]["ventaja"] > 0,
                        "gana en tres de cuatro regiones": sum(x["ventaja"] > 0 for x in r["regiones"].values()) >= 3,
                        "gana sin contar la beta": e["sin_beta"] > 0}
    r["pasa"] = all(r["condiciones"].values())
    return r


def informe(r: dict) -> str:
    def pc(x: float) -> str:
        return f"{100 * x:+.2f} %"

    def fila(nombre: str, x: dict) -> str:
        p = f"{x['p']:.4f}" if "p" in x else "—"
        veces = " / ".join("—" if x[f"gana_{a}"] is None else f"{100 * x[f'gana_{a}']:.0f} %" for a in (1, 3, 5))
        return (f"| {nombre} | {pc(x['rinde'])} | {pc(x['mercado'])} | {pc(x['ventaja'])} | {p} | {x['beta']:.2f} | {pc(x['sin_beta'])} | "
                f"{100 * x['cae']:.0f} % | {100 * x['cae_mercado']:.0f} % | {100 * x['peor_racha']:.0f} % | {veces} |")
    t = ["# LAB-QC1 · Qué comprar: mezcla de empresas grandes contra el índice (resultados)", "",
         "Generado por `herramientas/labqc1.py` con el protocolo de `investigacion/LAB_QC1.md`, escrito antes de bajar los datos.", "",
         f"**Veredicto: {'PASA' if r['pasa'] else 'NO PASA'}.** " + "; ".join(f"{k}: {'sí' if v else 'no'}" for k, v in r["condiciones"].items()) + ".", "",
         "Cifras al año y con costos. «Peor racha» es lo máximo que la mezcla llegó a perder contra el índice.", "",
         "| tramo | mezcla | índice | ventaja media | p | beta | ventaja sin beta | peor caída | la del índice | peor racha | gana en 1 / 3 / 5 años |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
         fila("Cuatro regiones, 1994–2024", r["examen"]), fila("Cuatro regiones, 2010–2024", r["reciente"]),
         *[fila(f"{k}, 1994–2024", x) for k, x in r["regiones"].items()], fila("EE. UU., 1963–1993 (no decide)", r["antes"]), "",
         f"Con el costo doble la ventaja de 1994–2024 queda en {pc(r['costo_doble'])} al año.", "",
         "| región | ventaja en 2010–2024 |", "|---|---:|", *[f"| {k} | {pc(x['reciente'])} |" for k, x in r["regiones"].items()], "",
         "## Cada grupo por separado, promedio de las cuatro regiones (describe, no decide)", "",
         "| grupo | 1994–2024 | 2010–2024 |", "|---|---:|---:|", *[f"| {g} | {pc(x['examen'])} | {pc(x['reciente'])} |" for g, x in r["grupos"].items()], "",
         "Fuente: biblioteca de datos de Kenneth French, en dólares y con dividendos. Solo se publican agregados."]
    return "\n".join(t) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    destino = Path(carpeta) / "labqc1"
    destino.mkdir(parents=True, exist_ok=True)
    datos = descargar(destino)
    print({k: (str(d.index[0]), str(d.index[-1]), len(d)) for k, d in datos.items()}, flush=True)
    if os.getenv("SONDEO"):
        return
    r = estudio(datos)
    RESUMEN.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULTADOS.write_text(informe(r), encoding="utf-8")
    print(informe(r))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
