"""LAB-44b: rango de 2 horas en días de la Fed con cuantiles que aprenden reunión a reunión (protocolo en
investigacion/LAB44b.md). Uso: uv run python -m herramientas.lab44b CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango
from herramientas.lab24 import winkler
from herramientas.lab44 import FIN, FIN_CAL, REPLICAS, SEMILLA, fechas_fomc, ventanas

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB44b_resultados.md"
CALIBRACION = RAIZ / "calibraciones" / "fomc_rango_2h.json"
MIN_PREVIAS = 16


def caminar(t: pd.DataFrame) -> pd.DataFrame:
    """Ventanas FOMC desde la reunión 17: cuantiles 5–95 % de z de TODAS las reuniones anteriores (todos los activos).
    Rango A (normal, por activo, 2016–2021) como referencia."""
    qn = t.loc[(t.fecha < FIN_CAL) & ~t.evento].groupby("activo").z.quantile([0.05, 0.95]).unstack()
    ev = t.loc[t.evento].sort_values("fecha")
    reuniones = sorted(ev.fecha.unique())
    partes = []
    for k, f in enumerate(reuniones):
        if k < MIN_PREVIAS:
            continue
        previas = ev.loc[ev.fecha < f, "z"]
        lo, hi = np.quantile(previas, [0.05, 0.95])
        x = ev.loc[ev.fecha == f].copy()
        x["lo_w"], x["hi_w"] = lo * x.s, hi * x.s
        x["lo_a"], x["hi_a"] = x.activo.map(qn[0.05]) * x.s, x.activo.map(qn[0.95]) * x.s
        partes.append(x)
    d = pd.concat(partes)
    return d.assign(ww=winkler(d.lo_w, d.hi_w, d.r), wa=winkler(d.lo_a, d.hi_a, d.r),
                    dentro_w=d.r.between(d.lo_w, d.hi_w), dentro_a=d.r.between(d.lo_a, d.hi_a))


def prueba(d: pd.DataFrame) -> dict:
    g = d.assign(dif=d.wa - d.ww).groupby("fecha").dif.agg(["sum", "count"])
    rng = np.random.default_rng(SEMILLA)
    idx = rng.integers(0, len(g), (REPLICAS, len(g)))
    bs = g["sum"].to_numpy()[idx].sum(1) / g["count"].to_numpy()[idx].sum(1)
    return {"reuniones": len(g), "ventanas": len(d), "cob_w": float(d.dentro_w.mean()), "cob_a": float(d.dentro_a.mean()),
            "dif_pb": float(1e4 * (d.wa - d.ww).mean()), "p": float(np.mean(bs <= 0))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    fomc = fechas_fomc()
    if len(fomc) < 60:
        raise SystemExit(f"Solo {len(fomc)} fechas FOMC confirmadas: no se corre (protocolo).")
    t = pd.concat([ventanas(leer_rango(f, FIN), fomc) for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet"))],
                  ignore_index=True)
    d = caminar(t)
    r = prueba(d)
    pasa = r["p"] < 0.05 and r["dif_pb"] > 0 and 0.85 <= r["cob_w"] <= 0.95
    ev = t.loc[t.evento]
    q = np.quantile(ev.z, [0.05, 0.95]).tolist()
    CALIBRACION.parent.mkdir(exist_ok=True)
    CALIBRACION.write_text(json.dumps({"protocolo": "investigacion/LAB44b.md", "reuniones": int(ev.fecha.nunique()),
                                       "hasta": str(ev.fecha.max().date()), "q05_q95_z": q, "adoptar": pasa}, indent=1),
                           encoding="utf-8")
    anio = d.groupby(d.fecha.dt.year)[["dentro_w", "dentro_a"]].mean()
    texto = ["# LAB-44b · resultados", "",
             "Generado por `herramientas/lab44b.py` con el protocolo de `investigacion/LAB44b.md` (fusionado antes de la corrida).", "",
             (f"Ventanas FOMC desde la reunión {MIN_PREVIAS + 1} ({r['reuniones']} reuniones, {r['ventanas']} ventanas): cobertura del "
              f"rango que aprende {100 * r['cob_w']:.1f} %, del rango normal {100 * r['cob_a']:.1f} %. Puntaje normal − aprende "
              f"{r['dif_pb']:+.2f} pb (positivo: aprende mejor), p {r['p']:.4f}."),
             f"- **{'Pasa' if pasa else 'No pasa'}.** Cuantiles de z con todas las reuniones hasta {q}: guardados en `calibraciones/fomc_rango_2h.json`.", "",
             "Cobertura por año: " + "; ".join(f"{y}: aprende {100 * x.dentro_w:.0f} %, normal {100 * x.dentro_a:.0f} %"
                                              for y, x in anio.iterrows()) + ".", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
