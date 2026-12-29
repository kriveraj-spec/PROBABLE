"""LAB-R12b: ataque a «comprar la cripto que cae 15 % en 24 horas» (criterio escrito antes en investigacion/LAB_R12b.md).

Uso: uv run python -m herramientas.labr12b CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labfd1 import resumir
from herramientas.labr1 import por_dia
from herramientas.labr12 import MONEDAS, moneda

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R12b_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr12b_resumen.json"
# No usadas en LAB-R12. LUNA y FTT se hundieron; el resto eran grandes a comienzos de 2021, hayan ido bien o mal después
NUEVAS = ("LINK", "DOGE", "ATOM", "ALGO", "BCH", "DOT", "UNI", "SOL", "AVAX", "FIL", "AAVE", "MATIC", "THETA", "LUNA", "FTT", "XTZ", "DASH", "ZEC")
FIN, HORAS, PLACEBOS, SEMILLA = date(2025, 1, 1), 24, 20, 2026
BASE = {"caida": 0.15, "tarda": 0, "costo": 0.003, "horas": 24}


def operar(s: pd.Series, activo: str, btc: pd.Series, rng: np.random.Generator, caida: float = 0.15, tarda: int = 0, costo: float = 0.003, horas: int = 24) -> pd.DataFrame:
    """Como LAB-R12, con entrada `tarda` horas después. Si la moneda deja de cotizar, se sale en su último precio: nada se borra."""
    s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="h"))
    vista = s.ffill(limit=3).to_numpy()
    c = s.ffill().to_numpy()
    n = len(c)
    antes, luego = np.full(n, np.nan), np.full(n, np.nan)
    antes[HORAS:] = vista[HORAS:] / vista[:-HORAS] - 1
    fin = np.minimum(np.arange(n) + horas, n - 1)
    luego[:] = c[fin] / c - 1
    luego[~np.isfinite(vista)] = np.nan
    b = btc.reindex(s.index).ffill(limit=3).to_numpy()
    cae = np.full(n, np.nan)
    cae[HORAS:] = b[HORAS:] / b[:-HORAS] - 1
    filas, libre = [], -1
    for i in np.flatnonzero(antes <= -caida):
        j, f = i + tarda, s.index[i].date()
        if i < libre or j >= n - 1 or not np.isfinite(luego[j]) or f >= FIN:
            continue
        libre = j + horas
        cerca = luego[max(0, i - 720):i + 721]
        g, azar = luego[j], rng.choice(cerca[np.isfinite(cerca)], PLACEBOS)
        filas.append((f, activo, g - costo, g - azar.mean() - costo, costo, g > 0, (azar > 0).mean(), cae[i], s.index[j] + pd.Timedelta(hours=horas)))
    return pd.DataFrame(filas, columns=["fecha", "activo", "neto", "x", "costo", "acierto", "esperado", "btc", "sale"])


def cuenta(ops: pd.DataFrame, partes: int) -> dict:
    """Una cuenta partida en `partes` iguales, una por moneda, sin reinvertir. Ganancia total y peor caída desde el máximo, en % del capital."""
    g = (ops.neto / partes).groupby(ops.sale).sum().sort_index().cumsum()
    return {"total": 100 * float(g.iloc[-1]), "caida": 100 * float((g - np.maximum(g.cummax(), 0)).min()), "peor": 100 * float(ops.neto.min())}


def pruebas(viejas: dict[str, pd.Series], nuevas: dict[str, pd.Series], btc: pd.Series) -> dict[str, dict]:
    def todas(m: dict[str, pd.Series], **k) -> pd.DataFrame:
        rng = np.random.default_rng(SEMILLA)
        partes = [operar(s, x, btc, rng, **(BASE | k)) for x, s in m.items()]
        return pd.concat([p for p in partes if len(p)], ignore_index=True)

    base = todas(viejas)
    mes = pd.PeriodIndex(pd.to_datetime(base.fecha), freq="M")
    mejores = base.groupby(mes).x.sum().nlargest(3).index
    casos = {"base (repite LAB-R12)": base, "A1 entra 1 hora tarde": todas(viejas, tarda=1), "A2 costo de 1 %": todas(viejas, costo=0.01),
             "A3 sin sus tres mejores meses": base[~mes.isin(mejores)], "A4 días en que bitcoin no cayó 10 %": base[base.btc > -0.10],
             "A5 dieciocho monedas nuevas": todas(nuevas), "A6 con caída de 12 %": todas(viejas, caida=0.12), "A7 con caída de 18 %": todas(viejas, caida=0.18),
             "describe: entra 3 horas tarde": todas(viejas, tarda=3), "describe: sale a las 12 horas": todas(viejas, horas=12), "describe: sale a las 48 horas": todas(viejas, horas=48),
             "describe: monedas nuevas, costo de 1 %": todas(nuevas, costo=0.01), "describe: solo ETH, LTC, XRP, BCH, LINK, DOGE, SOL y AVAX, costo de 1 %":
             todas({k: v for k, v in (viejas | nuevas).items() if k in ("ETH", "LTC", "XRP", "BCH", "LINK", "DOGE", "SOL", "AVAX")}, costo=0.01)}
    out = {}
    for k, o in casos.items():
        out[k] = {**resumir(por_dia(o)), "operaciones": len(o), "acierto": 100 * o.acierto.mean(), "esperado": 100 * o.esperado.mean(),
                  **{f"cuenta_{a}": v for a, v in cuenta(o, o.activo.nunique()).items()}}
    n = casos["A5 dieciocho monedas nuevas"]
    out["A5 dieciocho monedas nuevas"]["activos"] = {a: [len(g), 1e4 * g.x.mean(), 1e4 * g.neto.min()] for a, g in n.groupby("activo")}
    return out


def aguanta(res: dict[str, dict]) -> dict[str, bool]:
    """A1 a A5: exceso y neto positivos y p < 0,05. A6 y A7: exceso y neto positivos."""
    return {k: v["x"] > 0 and v["neto"] > 0 and (v["p"] < 0.05 or k[:2] in ("A6", "A7")) for k, v in res.items() if k.startswith("A")}


def informe(res: dict[str, dict], ok: dict[str, bool]) -> str:
    t = ["# LAB-R12b · ataque a comprar la cripto que cae 15 % en 24 horas", "",
         "Generado por `herramientas/labr12b.py`; el criterio se subió antes en `investigacion/LAB_R12b.md`. En pb por día con operaciones (100 pb = 1 %).", "",
         "| prueba | operaciones | días | acierta | al azar | exceso | neto | p | cuenta partida: total | peor caída | peor operación | aguanta |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    t += [f"| {k} | {v['operaciones']} | {v['n']} | {v['acierto']:.1f} % | {v['esperado']:.1f} % | {v['x']:+.0f} | {v['neto']:+.0f} | {v['p']:.4f} | {v['cuenta_total']:+.0f} % | "
          f"{v['cuenta_caida']:.0f} % | {v['cuenta_peor']:.0f} % | {('sí' if ok[k] else '**no**') if k in ok else ''} |" for k, v in res.items()]
    t += ["", f"**{'AGUANTA' if all(ok.values()) else 'NO AGUANTA'}** ({sum(ok.values())} de {len(ok)}).", "", "Monedas nuevas, exceso en pb (operaciones; peor operación en pb): " +
          " · ".join(f"{a}: {x:+.0f} ({n}; {p:.0f})" for a, (n, x, p) in res["A5 dieciocho monedas nuevas"]["activos"].items()), "",
          "La cuenta partida reparte el capital por igual entre las monedas y no reinvierte. Se mide al cerrar cada operación: dentro de una operación la caída puede ser mayor.", ""]
    return "\n".join(t)


def main(_: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(8) as ej:
        m = dict(zip(("BTC", *MONEDAS, *NUEVAS), ej.map(moneda, ("BTC", *MONEDAS, *NUEVAS)), strict=True))
    for x in NUEVAS:
        print("datos", x, m[x].index[0], m[x].index[-1], len(m[x]), flush=True)
    btc = m.pop("BTC")
    res = pruebas({x: m[x] for x in MONEDAS}, {x: m[x] for x in NUEVAS}, btc)
    ok = aguanta(res)
    txt = informe(res, ok)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"aguanta": ok, "detalle": res}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
