"""LAB-73: «hasta dónde toca»: figuras de gráfico con objetivo y stop (protocolo en investigacion/LAB73.md).
Uso: uv run python -m herramientas.lab73 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab72
from herramientas.lab45 import holm
from probable import intradia, lineas
from probable import minutos as mn

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB73_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "lab73_resumen.json"
DISENO, JUICIO = ("2016-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01")
PLACEBOS = 10
LIMITE_DIARIO = 20
MIN_OPERACIONES = 100
SEMILLA = 73


def _costo_intradia(simbolo: str, precio: float) -> float:
    medio = intradia.MEDIO_SPREAD.get(simbolo, max(0.005 / precio, 0.3e-4))
    return 2 * (medio + intradia.DESLIZAMIENTO)


def operar_serie(rng, filas: list, plazo: str, simbolo: str, fecha_de, o, h, lo, c, vwap, limite_de, costo_de, vrel=None):
    """Señales de una serie, su resultado real y el de entradas al azar en la misma serie con el mismo objetivo y stop."""
    ops = lineas.senales(o, h, lo, c, vwap)
    n = len(c)
    for op in ops:
        r = lineas.ejecutar(o, h, lo, c, op.k, op.dir, op.objetivo, op.stop, limite_de(op.k))
        if r is None:
            continue
        ganancia, motivo = r
        po, ps = op.objetivo / c[op.k] - 1, op.stop / c[op.k] - 1
        cst = costo_de(op.k)
        pl = []
        for _ in range(PLACEBOS):
            k2 = int(rng.integers(20, n - 1))
            r2 = lineas.ejecutar(o, h, lo, c, k2, op.dir, c[k2] * (1 + po), c[k2] * (1 + ps), limite_de(k2))
            if r2 is not None:
                pl.append(r2[0] - costo_de(k2))
        filas.append({"plazo": plazo, "figura": op.figura, "activo": simbolo, "fecha": fecha_de(op.k), "dir": op.dir,
                      "bruto": ganancia, "neto": ganancia - cst, "motivo": motivo,
                      "equilibrio": abs(ps) / (abs(ps) + abs(po)), "placebo": float(np.mean(pl)) if pl else np.nan,
                      "volumen": bool(vrel[op.k] > np.log(1.5)) if vrel is not None and np.isfinite(vrel[op.k]) else None})


def intradia_figuras(carpeta: Path, rng, filas: list) -> None:
    for s in lab72.SIMBOLOS:
        p = mn.panel(lab72.descargar(s, carpeta), s)
        f = mn.rasgos(p)
        tp = (p.h + p.lo + p.c) / 3
        vol = np.cumsum(p.v, 1)
        vwap = np.cumsum(tp * p.v, 1) / np.where(vol > 0, vol, np.nan)
        for d in range(len(p.fechas)):
            fecha = p.fechas[d]
            o, h, lo, c, vw = p.o[d], p.h[d], p.lo[d], p.c[d], vwap[d]
            precio = float(c[0])
            operar_serie(rng, filas, "1 min", s, lambda k, f_=fecha: f_, o, h, lo, c, vw,
                         lambda k: mn.MINUTOS - 1, lambda k, pr=precio, s=s: _costo_intradia(s, pr), f["vrel"][d])
            # 5 minutos: 78 velas por día
            o5, c5 = o[::5], c[4::5]
            h5, l5 = h.reshape(78, 5).max(1), lo.reshape(78, 5).min(1)
            v5 = p.v[d].reshape(78, 5).sum(1)
            tp5 = (h5 + l5 + c5) / 3
            vw5 = np.cumsum(tp5 * v5) / np.where(np.cumsum(v5) > 0, np.cumsum(v5), np.nan)
            operar_serie(rng, filas, "5 min", s, lambda k, f_=fecha: f_, o5, h5, l5, c5, vw5,
                         lambda k: 77, lambda k, pr=precio, s=s: _costo_intradia(s, pr))
        print(f"{s}: intradía listo ({len(filas)} operaciones)", flush=True)


def diarias_figuras(carpeta: Path, rng, filas: list) -> None:
    from herramientas import lab65

    b = lab65.barras(carpeta)
    b["fecha"] = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    for s, g in b.groupby("symbol"):
        g = g.sort_values("fecha")
        fechas = g.fecha.to_numpy()
        o, h, lo, c = (g[x].to_numpy(float) for x in ("open", "high", "low", "close"))
        cst = lab39.costo(s)
        operar_serie(rng, filas, "diario", s, lambda k, f_=fechas: f_[k], o, h, lo, c, None,
                     lambda k: k + LIMITE_DIARIO, lambda k, cst=cst: cst)
    print(f"diario listo ({len(filas)} operaciones)", flush=True)


def _tramo(x: pd.DataFrame, rango: tuple[str, str]) -> pd.DataFrame:
    a, z = date.fromisoformat(rango[0]), date.fromisoformat(rango[1])
    return x.loc[(x.fecha >= a) & (x.fecha < z)]


def main(carpeta_txt: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = Path(carpeta_txt)
    rng = np.random.default_rng(SEMILLA)
    filas: list = []
    diarias_figuras(carpeta, rng, filas)
    intradia_figuras(carpeta, rng, filas)
    x = pd.DataFrame(filas)
    res = {}
    for (plazo, fig), g in x.groupby(["plazo", "figura"]):
        dis, jui = _tramo(g, DISENO), _tramo(g, JUICIO)
        if len(jui) < MIN_OPERACIONES:
            continue
        dn = jui.groupby("fecha").neto.mean().to_numpy()
        dd = jui.dropna(subset=["placebo"]).assign(d=lambda t: t.neto - t.placebo).groupby("fecha").d.mean().to_numpy()
        b1, b2 = lab39.bootstrap(dn, semilla=SEMILLA), lab39.bootstrap(dd, semilla=SEMILLA)
        res[(plazo, fig)] = {
            "n_dis": len(dis), "neto_dis": 1e4 * dis.neto.mean(), "n": len(jui), "neto": 1e4 * jui.neto.mean(),
            "bruto": 1e4 * jui.bruto.mean(), "placebo": 1e4 * jui.placebo.mean(), "p_neto": b1["p"], "p_placebo": b2["p"],
            "objetivo_%": 100 * (jui.motivo == "objetivo").mean(), "stop_%": 100 * (jui.motivo == "stop").mean(),
            "equilibrio_%": 100 * jui.equilibrio.mean(),
            "p": max(b1["p"], b2["p"]) if b1["media"] > 0 and b2["media"] > 0 else 1.0}
    pasa_holm = holm({f"{k[0]}|{k[1]}": v["p"] for k, v in res.items()})
    pasa = {k: pasa_holm[f"{k[0]}|{k[1]}"] and v["neto_dis"] > 0 for k, v in res.items()}
    txt = ["# LAB-73 · resultados", "",
           "Generado por `herramientas/lab73.py` con el protocolo de `investigacion/LAB73.md` (fusionado antes de la corrida).",
           ("Cada figura marca entrada, objetivo («hasta dónde toca») y stop; se entra en la vela siguiente. Netos de costos. "
           f"Placebo: entradas al azar en la misma serie con el mismo objetivo y stop en % ({PLACEBOS} sorteos). "
           f"Holm sobre {len(res)} pruebas (plazo × figura) en 2022–2024; además 2016–2021 neto > 0."), "",
           ("| plazo | figura | ops 2016–21 | neto 2016–21 (pb) | ops 2022–24 | neto (pb) | bruto (pb) | placebo neto (pb) | "
           "llega al objetivo % | toca stop % | % necesario | p neto | p vs placebo | ¿pasa? |"),
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for k, v in sorted(res.items(), key=lambda t: -t[1]["neto"]):
        txt.append(f"| {k[0]} | {k[1]} | {v['n_dis']} | {v['neto_dis']:+.2f} | {v['n']} | {v['neto']:+.2f} | {v['bruto']:+.2f} | "
                   f"{v['placebo']:+.2f} | {v['objetivo_%']:.1f} | {v['stop_%']:.1f} | {v['equilibrio_%']:.1f} | "
                   f"{v['p_neto']:.3f} | {v['p_placebo']:.3f} | {'**PASA**' if pasa[k] else 'no'} |")
    txt += ["", "«% necesario»: con ese objetivo y ese stop, cuántas veces hay que llegar al objetivo para no perder (sin costos).",
            "", "## Con volumen alto en la ruptura (1 min, descriptivo)", "", "| figura | ops 2022–24 | neto (pb) | placebo (pb) |",
            "|---|---:|---:|---:|"]
    jv = _tramo(x.loc[(x.plazo == "1 min") & (x.volumen == True)], JUICIO)
    for fig, g in jv.groupby("figura"):
        txt.append(f"| {fig} | {len(g)} | {1e4 * g.neto.mean():+.2f} | {1e4 * g.placebo.mean():+.2f} |")
    txt += ["", "## Veredicto", "", f"Pasan: {', '.join(f'{k[1]} ({k[0]})' for k, v in pasa.items() if v) or 'ninguna'}."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.parent.mkdir(exist_ok=True)
    RESUMEN.write_text(json.dumps({f"{k[0]}|{k[1]}": {**v, "pasa": pasa[k]} for k, v in res.items()}, indent=1, default=float),
                       encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1])
