"""Valida el pronóstico a dos horas (probable/intradia.py): calibra en 2016–2021 y prueba en 2022–2024.
Uso: uv run python -m herramientas.intradia_validacion"""

import sys

import pandas as pd

from herramientas import activos, descargar_cripto
from herramientas import intradia_vivo as iv
from herramientas import pronostico_diario as pdx
from herramientas.lab4 import RAIZ
from probable import intradia, stooq
from probable import pronostico as pn
from probable.lab7 import fred

FIN_CAL, INICIO, FIN = "2021-12-31", "2022-01-01", "2024-12-31"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filas = ["| Activo | Ventanas | Cobertura 5–95 % (fija) | Apertura / media mañana / mediodía | Fija por tramo | Brier caída > 1 % (fija) |",
             "|---|---:|---|---|---|---|"]
    vix = fred("VIXCLS")
    for a in pdx.ACTIVOS + iv.EXTRA:
        ruta = RAIZ / "datos" / f"{a.lower()}_15m_sip_20160101_20250101.parquet"
        if not ruta.exists():
            continue
        s = intradia.sesion(pd.read_parquet(ruta, columns=["timestamp", "close"]))
        prf = intradia.perfil(s.loc[s["fecha"] <= FIN_CAL])
        diarios = stooq.leer(a)["cierre"] if a in pdx.ACTIVOS else activos.cierres(a)
        t = intradia.tabla(s, intradia.sigma_diaria(a, diarios, vix, iv.VOL_PROPIA), prf)
        v = intradia.validar(t, FIN_CAL, INICIO, FIN)
        pt, pf = v["por_tramo"], v["por_tramo_fija"]
        filas.append(f"| {a} | {v['ventanas']} | {100 * v['cobertura']:.1f} % ({100 * v['cobertura_fija']:.1f} %) | "
                     f"{' / '.join(f'{100 * pt[k]:.0f}' for k in pt)} % | {' / '.join(f'{100 * pf[k]:.0f}' for k in pf)} % | "
                     f"{v['brier']:.5f} ({v['brier_fijo']:.5f}) |")
        print(filas[-1], flush=True)
    for a in ("BTC/USD", "ETH/USD"):  # cripto: calibra 2021–2022, prueba 2023–2024
        s = intradia.sesion(pd.read_parquet(descargar_cripto.ruta(a), columns=["timestamp", "close"]), cripto=True)
        prf = intradia.perfil(s.loc[s["fecha"] <= "2022-12-31"])
        t = intradia.tabla(s, pn.vol_propia(activos.cierres(a)) / 100, prf)
        v = intradia.validar(t, "2022-12-31", "2023-01-01", FIN)
        pt, pf = v["por_tramo"], v["por_tramo_fija"]
        filas.append(f"| {a} | {v['ventanas']} | {100 * v['cobertura']:.1f} % ({100 * v['cobertura_fija']:.1f} %) | "
                     f"{' / '.join(f'{100 * pt[k]:.0f}' for k in pt)} % | {' / '.join(f'{100 * pf[k]:.0f}' for k in pf)} % | "
                     f"{v['brier']:.5f} ({v['brier_fijo']:.5f}) |")
        print(filas[-1], flush=True)
    (RAIZ / "salidas" / "intradia_validacion.md").write_text("\n".join(filas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
