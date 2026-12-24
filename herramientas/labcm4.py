"""LAB-CM4: ¿«comprar los más fuertes del día» aguanta en 2016–2021, años que no se usaron para encontrarla? (protocolo en investigacion/LAB_CM4.md).
Uso: uv run python -m herramientas.labcm4 CARPETA"""

import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas import cuentas as h
from probable import cuentas as cu

INICIO, FIN = date(2016, 2, 1), date(2021, 12, 31)
RESULTADOS = h.RAIZ / "investigacion" / "LAB_CM4_resultados.md"


def cuentas() -> dict[str, dict]:
    p = cu.FUNDADORAS["fuerza"]
    return {"fuerza-alza": cu.abrir("fuerza-alza", {**p, "solo": 1}, "historia"), "mantener-spy": cu.abrir("mantener-spy", dict(cu.FUNDADORAS["mantener-spy"]), "historia")}


def medir(m: cu.Mercado, dias: list[int]) -> pd.DataFrame:
    """Por sesión: neto de la cuenta (pb), ventaja de elegir (pb sobre su capital, frente a la media de los 14 en las mismas horas) y SPY."""
    v, ops, _ = h.simular(m, dias, cuentas())
    r = 1e4 * (v / v.shift(1).fillna(cu.CAPITAL) - 1)
    o = ops.loc[ops.cuenta == "fuerza-alza"].copy()
    cierres = [c.isoformat() for c in m.cierres]
    fila = {c: i for i, c in enumerate(cierres)}
    x = m.x["o"]
    a, b = o.entro.map(fila).to_numpy() + 1, o.hora.map(fila).to_numpy() + 1  # se ejecuta en la apertura de la vela siguiente
    canasta = 1e4 * np.nanmean(x[b] / x[a] - 1, axis=1)
    o["elegir"] = (o.bruto_pb - canasta) / cu.PUESTOS
    o["fecha"] = [m.fecha(i) for i in a]
    d = pd.DataFrame({"neto": r["fuerza-alza"], "spy": r["mantener-spy"]})
    d["elegir"] = o.groupby("fecha").elegir.sum().reindex(d.index).fillna(0.0)
    d["ops"] = o.groupby("fecha").size().reindex(d.index).fillna(0).astype(int)
    return d


def tabla(d: pd.DataFrame) -> str:
    rng = np.random.default_rng(h.SEMILLA)
    (p1, l1, h1), (p2, l2, h2) = h._p(d.neto.to_numpy(), rng), h._p(d.elegir.to_numpy(), rng)
    pasa = max(p1, p2) <= 0.05
    fin = cu.CAPITAL * (1 + d[["neto", "spy"]] / 1e4).prod()
    L = ["# LAB-CM4 · «comprar los más fuertes del día» en 2016–2021", "", "Generado por `herramientas/labcm4.py`. Costos incluidos en el neto.", "",
         f"- **H1, gana dinero:** {d.neto.mean():+.2f} pb por sesión, IC 90 % {l1:+.2f} a {h1:+.2f}, p {p1:.3f}.",
         f"- **H2, elegir bien suma** (antes de costos, frente a la media de los 14 en las mismas horas): {d.elegir.mean():+.2f} pb por sesión, IC 90 % {l2:+.2f} a {h2:+.2f}, p {p2:.3f}.", "",
         f"**Veredicto (tienen que cumplirse las dos al 5 %):** {'pasa' if pasa else 'no pasa'}.", "",
         f"US$ 1.000 terminan en {fin.neto:,.0f}; SPY sin tocar, en {fin.spy:,.0f}. {int(d.ops.sum()):,} operaciones en {len(d):,} sesiones.", "",
         "| año | neto por sesión (pb) | elegir (pb) | SPY (pb) | operaciones |", "|---|---:|---:|---:|---:|"]
    for y, g in d.groupby(d.index.str[:4]):
        L.append(f"| {y} | {g.neto.mean():+.1f} | {g.elegir.mean():+.1f} | {g.spy.mean():+.1f} | {g.ops.sum():,} |")
    return "\n".join(L) + "\n"


def main(carpeta: Path) -> None:
    load_dotenv(h.RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    s = h.sesiones(INICIO - timedelta(days=25), FIN)
    m = cu.mercado(h.bajar_velas(carpeta / "cuentas_5m_2016_2021.parquet", date(2016, 1, 4), FIN), s)
    d = medir(m, [i for i in range(len(s)) if s.index[i].date() >= INICIO])
    RESULTADOS.write_text(tabla(d), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1]))
