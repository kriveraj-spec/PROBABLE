"""LAB-40: cuando el precio rompe el rango de 2 horas, ¿revierte o sigue? (protocolo en investigacion/LAB40.md).
Uso: uv run python -m herramientas.lab40 CARPETA_PARQUETS"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab25 import realizada
from herramientas.lab39 import bootstrap, costo
from probable import intradia

FIN_CAL, PRUEBA, FIN = "2022-01-01", "2022-01-01", "2025-01-01"
SEMILLA = 40


def eventos(t: pd.DataFrame, q: tuple[float, float]) -> pd.DataFrame:
    """Primera ruptura por día (la ventana que empieza en `franja` cierra fuera del rango al cierre de `franja_fin`)
    y el rendimiento de las 2 horas que empiezan justo cuando se confirma. Solo usa barras ya cerradas."""
    t = t.sort_values(["fecha", "franja"])
    fuera = (t.r < q[0] * t.s) | (t.r > q[1] * t.s)
    siguiente = t.set_index(["fecha", "franja"])["r"]
    e = t.loc[fuera].copy()
    clave = pd.MultiIndex.from_arrays([e.fecha, e.franja_fin.astype(int)])
    e["r_sig"] = siguiente.reindex(clave).to_numpy()
    e = e.dropna(subset=["r_sig"]).groupby("fecha").head(1)
    return e.assign(signo=np.sign(e.r), firmado=-np.sign(e.r) * e.r_sig)


def del_activo(barras: pd.DataFrame) -> pd.DataFrame:
    s = intradia.sesion(barras).sort_values("inicio").reset_index(drop=True)
    s = s.loc[s.fecha < FIN]
    prf = intradia.perfil(s.loc[s.fecha < FIN_CAL])
    sigma = realizada(s)[1] / 100
    t = intradia.tabla(s, sigma, prf, en_curso=True)
    t = t.loc[t.s > 0]
    cal = t.loc[t.fecha < FIN_CAL]
    q = tuple(np.quantile(cal.r / cal.s, [0.05, 0.95]))
    a = barras.symbol.iloc[0]
    e = eventos(t, q)
    return e.assign(activo=a, neto=e.firmado - costo(a))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    d = pd.concat([del_activo(pd.read_parquet(f, columns=["symbol", "timestamp", "close"]))
                   for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet"))])
    d["fecha"] = pd.to_datetime(d.fecha)
    pr, ds = d.loc[d.fecha >= PRUEBA], d.loc[d.fecha < PRUEBA]
    dia_neto, dia_bruto = pr.groupby("fecha").neto.mean(), pr.groupby("fecha").firmado.mean()
    h1 = bootstrap(dia_neto.to_numpy(), semilla=SEMILLA)
    h2 = bootstrap(dia_bruto.to_numpy(), semilla=SEMILLA)
    p2 = 2 * min(h2["p"], 1 - h2["p"])
    pasa1, pasa2 = h1["p"] < 0.05, p2 < 0.05

    def pb(x: float) -> str:
        return f"{1e4 * x:+.2f}"

    def fila(nombre: str, x: pd.DataFrame) -> str:
        return (f"| {nombre} | {len(x)} | {pb(x.firmado.mean())} | {pb(x.neto.mean())} | "
                f"{100 * (x.firmado > 0).mean():.1f} % |")

    cab = ["| Grupo | Eventos | Firmado bruto (pb) | Neto (pb) | Revierte |", "|---|---|---|---|---|"]
    texto = ["# LAB-40 · resultados", "", "Generado por `herramientas/lab40.py` con el protocolo de la etiqueta `LAB-40`.", "",
             (f"Prueba 2022–2024: {len(pr)} rupturas en {h1['n']} fechas, {pr.activo.nunique()} activos. "
             "«Firmado» > 0 significa que el precio revirtió en las 2 horas siguientes."), "",
             (f"- **H1 (revertir, neto):** {pb(h1['media'])} pb por fecha, IC 90 % {pb(h1['ic90'][0])} a "
              f"{pb(h1['ic90'][1])}, p {h1['p']:.4f} → **{'PASA' if pasa1 else 'no pasa'}**."),
             (f"- **H2 (bruto distinto de 0, bilateral):** {pb(h2['media'])} pb por fecha, IC 90 % {pb(h2['ic90'][0])} a "
              f"{pb(h2['ic90'][1])}, p {p2:.4f} → **{'PASA' if pasa2 else 'no pasa'}**"
              f"{' (' + ('revierte' if h2['media'] > 0 else 'sigue') + ')' if pasa2 else ''}."), "",
             "## Por periodo y año", ""] + cab
    texto += [fila("2016–2021 (descriptivo)", ds), fila("2022–2024 (prueba)", pr)]
    texto += [fila(str(y), d.loc[d.fecha.dt.year == y]) for y in sorted(d.fecha.dt.year.unique())]
    texto += ["", "## Prueba 2022–2024 por dirección y tramo", ""] + cab
    texto += [fila("Ruptura al alza", pr.loc[pr.signo > 0]), fila("Ruptura a la baja", pr.loc[pr.signo < 0])]
    tramo = np.where(pr.franja_fin < 10, "confirmada antes de 12:00", "confirmada desde 12:00")
    texto += [fila(k, pr.loc[tramo == k]) for k in sorted(set(tramo))]
    texto += ["", "## Prueba 2022–2024 por activo", ""] + cab
    texto += [fila(a, x) for a, x in pr.groupby("activo")]
    texto += [""]
    salida = RAIZ / "investigacion" / "LAB40_resultados.md"
    salida.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
