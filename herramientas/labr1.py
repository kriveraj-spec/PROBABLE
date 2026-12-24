"""LAB-R1: cuatro ideas que enseñan en YouTube y blogs de trading, con precio diario (protocolo en investigacion/LAB_R1.md).

R1 cierre pegado al mínimo del día (IBS), R2 «martes de rebote», R3 barrido de liquidez (CRT / Turtle Soup) y R4 «Oops»
de Larry Williams. Diseño 2016–21, juicio 2022–24 con Holm sobre cuatro. 2025+ sellado.
Uso: uv run python -m herramientas.labr1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab39, lab65
from herramientas.lab76 import DISENO, JUICIO
from herramientas.labfd1 import PRESTAMO, juzgar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R1_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr1_resumen.json"
FONDOS = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "GDX", "SMH",
          "KRE", "XBI", "VNQ", "EEM", "EFA", "FXI", "EWZ"]  # fondos de acciones del universo de 79
IBS_BAJO = 0.10
PRUEBAS_ACUMULADAS = 34  # las 30 de fechas de LAB-FD1 + estas cuatro (la familia «reversión» ya gastó 130 más)


def paneles(b: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Precio de apertura, máximo, mínimo y cierre: sesiones × activos."""
    f = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date
    return {k: b.assign(fecha=f).pivot_table(index="fecha", columns="symbol", values=k).sort_index()
            for k in ("open", "high", "low", "close")}


def ibs(p: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Dónde cerró dentro del rango del día: 0 = en el mínimo, 1 = en el máximo. Sin rango, vacío."""
    rango = p["high"] - p["low"]
    return ((p["close"] - p["low"]) / rango).where(rango > 0)


# ---------------- reglas: +1 compra, −1 vende, 0 nada ----------------

def r1_ibs(p: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return (ibs(p)[[c for c in FONDOS if c in p["close"]]] < IBS_BAJO).astype(int)


def r2_martes(p: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Lunes que cierra más abajo que la sesión anterior → comprar al cierre del lunes."""
    c = p["close"][[x for x in FONDOS if x in p["close"]]]
    lunes = np.array([d.weekday() == 0 for d in c.index])
    return (c < c.shift(1)).mul(lunes, axis=0).astype(int)


def r3_barrido(p: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Rompe un solo extremo de la vela anterior y cierra de nuevo dentro de ella → contra la ruptura."""
    h, lo, c, h1, l1 = p["high"], p["low"], p["close"], p["high"].shift(1), p["low"].shift(1)
    dentro = (c > l1) & (c < h1)
    return ((lo < l1) & (h <= h1) & dentro).astype(int) - ((h > h1) & (lo >= l1) & dentro).astype(int)


def r4_oops(p: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Abre más allá del extremo de ayer y vuelve a tocarlo → entra en ese precio y sale al cierre. Devuelve señal y
    rendimiento desde la entrada (sin signo)."""
    o, h, lo, c, h1, l1 = p["open"], p["high"], p["low"], p["close"], p["high"].shift(1), p["low"].shift(1)
    compra, venta = (o < l1) & (h >= l1), (o > h1) & (lo <= h1)
    s = compra.astype(int) - venta.astype(int)
    return s, c / l1.where(compra, h1) - 1


# ---------------- medir ----------------

def medir(s: pd.DataFrame, bruto: pd.DataFrame, base: pd.DataFrame, dias_corto: int = 1) -> pd.DataFrame:
    """Una fila por operación. `bruto`: rendimiento de la operación comprada, en la fila de la señal. `base`: rendimiento
    del mismo tramo del día todos los días; su media en días sin señal, por activo y periodo, es lo que daría entrar sin
    mirar nada. La fecha es la de la señal."""
    filas = []
    f = np.array(s.index)
    for a in s.columns:
        x, g, m = s[a].to_numpy(), bruto[a].to_numpy(float), base[a].to_numpy(float)
        for t0, t1 in (DISENO, JUICIO):
            t = (f >= t0) & (f < t1)
            resto = m[t & (x == 0) & np.isfinite(m)]
            media = resto.mean() if len(resto) else 0.0
            sube = (resto > 0).mean() if len(resto) else 0.5
            for i in np.flatnonzero(t & (x != 0) & np.isfinite(g)):
                cst = lab39.costo(a) + (PRESTAMO * dias_corto / 365 if x[i] < 0 else 0.0)
                filas.append((f[i], a, x[i], x[i] * g[i] - cst, x[i] * (g[i] - media) - cst, cst,
                              x[i] * g[i] > 0, sube if x[i] > 0 else 1 - sube))
    return pd.DataFrame(filas, columns=["fecha", "activo", "s", "neto", "x", "costo", "acierto", "esperado"])


def por_dia(ops: pd.DataFrame) -> pd.DataFrame:
    """Los activos se mueven juntos: el promedio del día es una sola observación."""
    return ops.groupby("fecha", as_index=False)[["neto", "x", "costo"]].mean()


def pruebas(p: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    c, o = p["close"], p["open"]
    noche = c.shift(-1) / c - 1  # del cierre de la señal al cierre siguiente
    s4, g4 = r4_oops(p)
    return {"R1 cierre en el mínimo (IBS)": medir(r1_ibs(p), noche, noche),
            "R2 martes de rebote": medir(r2_martes(p), noche, noche),
            "R3 barrido de liquidez (CRT)": medir(r3_barrido(p), noche, noche),
            "R4 Oops de Larry Williams": medir(s4, g4, c / o - 1, 0)}


def tarde(p: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Descriptivo: R1–R3 entrando en la apertura siguiente en vez del cierre de la señal."""
    dia = (p["close"] / p["open"] - 1).shift(-1)
    return {"R1": medir(r1_ibs(p), dia, dia), "R2": medir(r2_martes(p), dia, dia), "R3": medir(r3_barrido(p), dia, dia)}


def informe(ops: dict[str, pd.DataFrame], res: dict, pasa: dict[str, bool], despues: dict[str, pd.DataFrame],
            notas: list[str]) -> str:
    txt = ["# LAB-R1 · resultados", "",
           ("Generado por `herramientas/labr1.py` con el protocolo de `investigacion/LAB_R1.md` (subido antes de la "
            "corrida). En pb por día con señal (promedio de los activos de ese día). «Exceso» resta lo que da entrar un día "
            "cualquiera en el mismo activo, y el costo; «neto» solo el costo."), "",
           "| idea | tramo | operaciones | días | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    aciertos = ["", "## Acierto por operación (antes de costos)", "", "| idea | tramo | acierta | entrar cualquier día |",
                "|---|---|---:|---:|"]
    for h, v in res.items():
        for k, tramo, r in (("diseno", "2016–21", DISENO), ("juicio", "2022–24", JUICIO)):
            a, y = v[k], ops[h]
            y = y.loc[(y.fecha >= r[0]) & (y.fecha < r[1])]
            txt.append(f"| {h} | {tramo} | {len(y)} | {a['n']} | {a['x']:+.1f} | {a['neto']:+.1f} | {a['doble']:+.1f} | "
                       f"{a['sin_mejor']:+.1f} | {a['p']:.4f} |")
            aciertos.append(f"| {h} | {tramo} | {100 * y.acierto.mean():.1f} % | {100 * y.esperado.mean():.1f} % |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    txt += [*aciertos, "", "## Veredicto (Holm al 5 % sobre cuatro)", ""]
    for h, v in res.items():
        extra = f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[h] else ""
        txt.append(f"- {h}: **{'PASA' if pasa[h] else 'no pasa'}**{extra}")
    txt += ["", "## Exceso medio por año (descriptivo)", ""]
    txt += [f"- {h}: " + " · ".join(f"{a}: {x:+.0f}" for a, x in v["anios"].items()) for h, v in res.items()]
    txt += ["", "## Si se entra en la apertura siguiente (descriptivo, exceso en pb por día)", ""]
    for h, y in despues.items():
        d = por_dia(y)
        t = [1e4 * d.loc[(d.fecha >= r[0]) & (d.fecha < r[1]), "x"].mean() for r in (DISENO, JUICIO)]
        txt.append(f"- {h}: 2016–21 {t[0]:+.1f} · 2022–24 {t[1]:+.1f}")
    return "\n".join([*txt, "", "## Datos", "", *[f"- {n}" for n in notas]]) + "\n"


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = paneles(lab65.barras(Path(carpeta)))
    ops = pruebas(p)
    res, pasa = juzgar({h: (por_dia(y), True) for h, y in ops.items()})
    dentro = [d for d in p["close"].index if d >= DISENO[0]]
    notas = [f"{p['close'].shape[1]} activos, {len(dentro)} sesiones de {dentro[0]} a {dentro[-1]}, barras diarias SIP ajustadas"]
    txt = informe(ops, res, pasa, tarde(p), notas)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res}, ensure_ascii=False, indent=1, default=float),
                       encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
