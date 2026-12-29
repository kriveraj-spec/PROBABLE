"""LAB-AN2: ¿el rango que se ensancha (altos más altos y bajos más bajos a la vez) avisa de caídas, y venir bajando avisa de
rebote? (protocolo en investigacion/LAB_AN2.md). Las dos pistas salieron de LAB-AN1 y LAB-DB2, en 2022–2024 y con 79 activos;
aquí se miran en otros años y otros precios: 49 industrias de Kenneth French, 1926–2015. No opera.
Uso: uv run python -m herramientas.laban2 CARPETA_DATOS"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from herramientas.laboj1 import holm
from probable import analisis as an
from probable import memoria_larga as ml
from probable import plan as pn
from probable import serpiente as sp

RESULTADOS = RAIZ / "investigacion" / "LAB_AN2_resultados.md"
DESDE, HASTA, MITAD = pd.Timestamp("1926-07-01"), pd.Timestamp("2015-12-31"), "1971-01-01"
SEMILLA = 81230
TANDA, BLOQUE = 20, 3  # promedios de 20 sesiones; el sorteo mueve bloques de tres (60 sesiones)


def leer(c: pd.Series) -> pd.DataFrame:
    """La forma de la serpiente al cierre de cada sesión y lo que hizo la industria en las `PLAZO` siguientes."""
    c = c.dropna()
    p = pn.preparar(pd.DataFrame(dict.fromkeys(("open", "high", "low", "close"), c)))  # solo hay cierres
    x = np.log(c.to_numpy(float))
    f = sp.serpiente(x, an.escala(p))
    real = np.r_[x[an.PLAZO:] - x[:-an.PLAZO], np.full(an.PLAZO, np.nan)]
    t = pd.DataFrame({"fecha": c.index, "forma": [an.forma(a, b) for a, b in f[:, [an.ALTOS, an.BAJOS]]], "real": real})
    return t.loc[(t.forma != "") & t.real.notna()]


def contraste(t: pd.DataFrame, peso: np.ndarray) -> dict:
    """¿Rinde más donde `peso` es alto? Cada sesión vale una observación y las industrias de ese día se promedian."""
    x = 1e4 * (peso - peso.mean()) * (t.real - t.real.mean()).to_numpy()
    dia = pd.Series(x, index=t.fecha.to_numpy()).groupby(level=0).mean().sort_index().to_numpy()
    n = len(dia) // TANDA * TANDA
    return bootstrap(dia[:n].reshape(-1, TANDA).mean(axis=1), bloque=BLOQUE, semilla=SEMILLA)


def juzgar(t: pd.DataFrame) -> dict:
    ancho, sube, baja = (t.forma == an.FORMAS[k] for k in ((1, -1), (1, 1), (-1, -1)))
    dos = t.loc[sube | baja]
    h = {"H1": contraste(t, -ancho.to_numpy(float)), "H2": contraste(dos, (dos.forma == an.FORMAS[-1, -1]).to_numpy(float))}
    return {"h": h, "pasa": holm({k: x["p"] for k, x in h.items()})}


def brechas(t: pd.DataFrame) -> dict[str, float]:
    """Diferencias en pb a `PLAZO` sesiones: la pista de H1 y la de H2 (positivas = como se vieron en 2022–2024)."""
    m = 1e4 * t.groupby("forma").real.mean()
    ancho = t.forma == an.FORMAS[1, -1]
    return {"H1": float(1e4 * (t.real[~ancho].mean() - t.real[ancho].mean())), "H2": float(m[an.FORMAS[-1, -1]] - m[an.FORMAS[1, 1]])}


def escribir(t: pd.DataFrame) -> list[str]:
    r = juzgar(t)
    partes = {"1926–2015": t, "1926–1970": t.loc[t.fecha < MITAD], "1971–2015": t.loc[t.fecha >= MITAD]}
    b = {n: brechas(x) for n, x in partes.items()}
    L = ["# LAB-AN2 · ¿El rango que se ensancha avisa de caídas? (resultados)", "",
         f"49 industrias, {t.fecha.nunique():,} cierres, {len(t):,} lecturas a {an.PLAZO} sesiones.", "",
         "| prueba | diferencia 1926–2015 | 1926–1970 | 1971–2015 | p | Holm |", "|---|---|---|---|---|---|"]
    for k, n in (("H1", "tras ensancharse rinde menos que el resto"), ("H2", "tras altos y bajos bajando rinde más que tras subiendo")):
        dos = all(b[x][k] > 0 for x in list(partes)[1:])
        L.append(f"| {k} {n} | " + " | ".join(f"{b[x][k]:+.1f} pb" for x in partes) + f" | {r['h'][k]['p']:.4f} | {'pasa' if r['pasa'][k] and dos else 'no pasa'} |")
    L += ["", "| el gráfico venía | veces | terminó arriba | movimiento medio | 1926–1970 | 1971–2015 |", "|---|---|---|---|---|---|"]
    for n in (*an.FORMAS.values(), None):
        xs = [x if n is None else x.loc[x.forma == n] for x in partes.values()]
        L.append(f"| {n or 'cualquier día'} | {len(xs[0]):,} | {100 * (xs[0].real > 0).mean():.1f} % | " + " | ".join(f"{100 * x.real.mean():+.2f} %" for x in xs) + " |")
    return [*L, "", "Fuente: Kenneth R. French Data Library. Sin costos. Es simulación."]


def main(carpeta: Path) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = ml._french(carpeta / "memoria_larga", "I49", DESDE).loc[:HASTA]
    c = (1 + d.fillna(0)).cumprod().where(d.notna())
    with ProcessPoolExecutor(4) as ej:
        t = pd.concat(ej.map(leer, [c[k] for k in c]), ignore_index=True)
    L = escribir(t)
    RESULTADOS.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
