"""LAB-44: días de la Reserva Federal (FOMC) — rango a 2 horas y deriva previa al anuncio (protocolo en
investigacion/LAB44.md). Uso: uv run python -m herramientas.lab44 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.integridad_sip import leer_rango, sesion_historica
from herramientas.lab24 import winkler
from herramientas.lab25 import realizada
from herramientas.lab39 import costo
from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB44_resultados.md"
VERIFICADAS = RAIZ / "salidas" / "fomc_verificadas.json"
FIN_CAL, FIN = "2022-01-01", "2025-01-01"
FRANJAS_EVENTO = range(10, 18)  # ventanas de 2 h cuyo horizonte incluye la vela de las 14:00 (franja 18)
INDICES = ("SPY", "QQQ", "IWM", "DIA")
REPLICAS, SEMILLA = 4000, 20261213


def fechas_fomc() -> set[pd.Timestamp]:
    """Solo las fechas confirmadas en federalreserve.gov (si no hay verificación, ninguna: el estudio no corre a ciegas)."""
    if not VERIFICADAS.exists():
        return set()
    return {pd.Timestamp(d) for d in json.loads(VERIFICADAS.read_text(encoding="utf-8"))["confirmadas"]}


def ventanas(barras: pd.DataFrame, fomc: set[pd.Timestamp]) -> pd.DataFrame:
    """Ventanas de 2 h con la escala en vivo (LAB-38, sesión en curso), z = r / s y marca de evento."""
    s = sesion_historica(barras, FIN).reset_index(drop=True)
    s = s.loc[s.fecha < FIN]
    prf = intradia.perfil(s.loc[s.fecha < FIN_CAL])
    sigma = realizada(s)[1] / 100
    t = intradia.tabla(s, sigma, prf, en_curso=True).dropna(subset=["s", "r"])
    t = t.loc[t.s > 0, ["fecha", "franja", "s", "r"]].copy()
    t["z"] = t.r / t.s
    t["evento"] = t.fecha.isin(fomc) & t.franja.isin(FRANJAS_EVENTO)
    t["activo"] = str(barras.symbol.iloc[0])
    return t


def h1(t: pd.DataFrame) -> dict:
    """Rango A (cuantiles normales por activo) frente a B (en ventanas FOMC, cuantiles FOMC de todos los activos)."""
    cal, pr = t.loc[t.fecha < FIN_CAL], t.loc[t.fecha >= FIN_CAL].copy()
    qe = np.quantile(cal.loc[cal.evento, "z"], [0.05, 0.95])
    qn = cal.loc[~cal.evento].groupby("activo").z.quantile([0.05, 0.95]).unstack()
    lo_a, hi_a = pr.activo.map(qn[0.05]) * pr.s, pr.activo.map(qn[0.95]) * pr.s
    lo_b = np.where(pr.evento, qe[0] * pr.s, lo_a)
    hi_b = np.where(pr.evento, qe[1] * pr.s, hi_a)
    pr = pr.assign(wa=winkler(lo_a, hi_a, pr.r), wb=winkler(lo_b, hi_b, pr.r),
                   dentro_a=pr.r.between(lo_a, hi_a), dentro_b=(pr.r >= lo_b) & (pr.r <= hi_b))
    ev = pr.loc[pr.evento]
    g = ev.assign(dif=ev.wa - ev.wb).groupby("fecha").dif.agg(["sum", "count"])
    rng = np.random.default_rng(SEMILLA)
    idx = rng.integers(0, len(g), (REPLICAS, len(g))) if len(g) else np.zeros((REPLICAS, 0), int)
    bs = g["sum"].to_numpy()[idx].sum(1) / np.maximum(g["count"].to_numpy()[idx].sum(1), 1)
    cal_ev = cal.loc[cal.evento]
    return {"reuniones_prueba": len(g), "ventanas_evento": len(ev), "qe": qe.tolist(),
            "ancho_evento_vs_normal": float((qe[1] - qe[0]) / (cal.loc[~cal.evento].z.quantile(0.95)
                                                               - cal.loc[~cal.evento].z.quantile(0.05))),
            "cob_cal_evento_normal": float(cal_ev.z.between(*np.quantile(cal.loc[~cal.evento, "z"], [0.05, 0.95])).mean()),
            "cob_a_evento": float(ev.dentro_a.mean()), "cob_b_evento": float(ev.dentro_b.mean()),
            "cob_a_resto": float(pr.loc[~pr.evento].dentro_a.mean()),
            "dif_pb": float(1e4 * (ev.wa - ev.wb).mean()), "p": float(np.mean(bs <= 0)) if len(g) else 1.0}


def previa(barras: pd.DataFrame) -> pd.DataFrame:
    """Rendimiento de 14:00 de la sesión anterior (cierre de la vela 17) a 13:45 del día (cierre de la vela 16)."""
    s = intradia.sesion(barras).sort_values("inicio")
    s = s.loc[s.fecha < FIN]
    a = s.loc[s.franja == 17].set_index("fecha").close
    b = s.loc[s.franja == 16].set_index("fecha").close
    fechas = sorted(set(a.index) & set(b.index))
    filas = [{"fecha": f, "r": b[f] / a[p] - 1} for p, f in itertools.pairwise(fechas)]
    return pd.DataFrame(filas).assign(activo=str(barras.symbol.iloc[0]))


def h2(p: pd.DataFrame, fomc: set[pd.Timestamp]) -> dict:
    """Media de los 4 índices por fecha. Neto en días FOMC y diferencia con el resto; bootstrap por reunión."""
    m = p.groupby("fecha").r.mean()
    c = float(np.mean([costo(a) for a in INDICES]))
    ev, resto = m[m.index.isin(fomc)], m[~m.index.isin(fomc)]
    rng = np.random.default_rng(SEMILLA)
    bs = ev.to_numpy()[rng.integers(0, len(ev), (REPLICAS, len(ev)))].mean(1) if len(ev) else np.zeros(REPLICAS)
    por_bloque = {n: float(1e4 * ev[(ev.index >= i) & (ev.index < f)].mean())
                  for n, i, f in (("2016–2019", "2016", "2020"), ("2020–2021", "2020", "2022"), ("2022–2024", "2022", "2025"))}
    return {"reuniones": len(ev), "fomc_pb": float(1e4 * ev.mean()), "resto_pb": float(1e4 * resto.mean()),
            "costo_pb": 1e4 * c, "p_neto": float(np.mean(bs - c <= 0)), "p_sobre_resto": float(np.mean(bs - resto.mean() <= 0)),
            "acierto_%": float(100 * (ev > 0).mean()) if len(ev) else float("nan"), "por_bloque": por_bloque}


def informe(r1: dict, r2: dict, n_fomc: int, por_activo: pd.DataFrame) -> str:
    pasa1 = r1["p"] < 0.05 and r1["dif_pb"] > 0 and 0.85 <= r1["cob_b_evento"] <= 0.95
    pasa2 = r2["p_neto"] < 0.05 and r2["p_sobre_resto"] < 0.05
    return "\n".join([
        "# LAB-44 · resultados", "",
        "Generado por `herramientas/lab44.py` con el protocolo de `investigacion/LAB44.md` (fusionado antes de la corrida).",
        f"Fechas FOMC confirmadas en federalreserve.gov: {n_fomc}.", "",
        "## H1 · ¿El rango de 2 horas se queda corto con el anuncio de las 14:00?", "",
        (f"- En calibración (2016–2021), el rango normal cubrió {100 * r1['cob_cal_evento_normal']:.1f} % de las ventanas "
         f"FOMC (se promete 90 %). El rango FOMC es {r1['ancho_evento_vs_normal']:.2f} veces el normal."),
        (f"- Prueba 2022–2024 ({r1['reuniones_prueba']} reuniones, {r1['ventanas_evento']} ventanas): cobertura en ventanas FOMC "
         f"A {100 * r1['cob_a_evento']:.1f} %, B {100 * r1['cob_b_evento']:.1f} % (resto de ventanas A "
         f"{100 * r1['cob_a_resto']:.1f} %). Puntaje A − B {r1['dif_pb']:+.2f} pb (positivo: B mejor), p {r1['p']:.4f}."),
        f"- **H1: {'pasa' if pasa1 else 'no pasa'}.**", "",
        "## H2 · ¿Sube el mercado antes del anuncio (deriva previa al FOMC)?", "",
        (f"- {r2['reuniones']} reuniones 2016–2024. Media de SPY, QQQ, IWM y DIA de 14:00 de la víspera a 13:45 del día: "
         f"{r2['fomc_pb']:+.1f} pb frente a {r2['resto_pb']:+.1f} pb en los demás días (costo {r2['costo_pb']:.1f} pb). "
         f"Sube {r2['acierto_%']:.0f} % de las veces."),
        "- Por bloque: " + "; ".join(f"{k} {v:+.1f} pb" for k, v in r2["por_bloque"].items()) + ".",
        f"- p neto {r2['p_neto']:.3f}; p frente al resto {r2['p_sobre_resto']:.3f}. **H2: {'pasa' if pasa2 else 'no pasa'}.**", "",
        "## Cobertura del rango A en ventanas FOMC por activo (2022–2024)", "",
        "| activo | ventanas | cobertura A | cobertura B |", "|---|---:|---:|---:|",
        *[f"| {a} | {int(r.n)} | {100 * r.a:.1f} % | {100 * r.b:.1f} % |" for a, r in por_activo.iterrows()], ""])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    fomc = fechas_fomc()
    if len(fomc) < 60:
        raise SystemExit(f"Solo {len(fomc)} fechas FOMC confirmadas: no se corre (protocolo).")
    t, p = [], []
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = leer_rango(f, FIN)
        t.append(ventanas(b, fomc))
        if b.symbol.iloc[0] in INDICES:
            p.append(previa(b))
    t = pd.concat(t, ignore_index=True)
    r1, r2 = h1(t), h2(pd.concat(p, ignore_index=True), fomc)
    ev = t.loc[(t.fecha >= FIN_CAL) & t.evento]
    qe = np.quantile(t.loc[(t.fecha < FIN_CAL) & t.evento, "z"], [0.05, 0.95])
    qn = t.loc[(t.fecha < FIN_CAL) & ~t.evento].groupby("activo").z.quantile([0.05, 0.95]).unstack()
    por = ev.assign(a=ev.z.between(ev.activo.map(qn[0.05]), ev.activo.map(qn[0.95])) if len(ev) else [],
                    b=ev.z.between(*qe)).groupby("activo").agg(n=("z", "size"), a=("a", "mean"), b=("b", "mean"))
    RESULTADOS.write_text(informe(r1, r2, len(fomc), por), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
