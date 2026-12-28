"""LAB-R9b: ataque a G2 de LAB-R9, comprar dólares a las 03:00 de Tokio y cerrar a las 09:55 en días de pago (adenda en investigacion/LAB_R9.md).

Uso: uv run python -m herramientas.labr9b CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.labr4 import historico
from herramientas.labr9 import COSTOS, FIJACION, MADRUGADA, RAIZ, TRAMOS, cargar, gotobi, habiles

RESULTADOS = RAIZ / "investigacion" / "LAB_R9b_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr9b_resumen.json"
ENTRADAS = (120, 180, 240, 300, 360, 420, 480, 540)
SALIDAS = (585, 590, 595, 600, 605)
VECINAS = (120, 240, 300)  # entradas a menos de dos horas de la original


def precios(h: pd.DatetimeIndex, velas: pd.DataFrame, minutos: list[int]) -> pd.DataFrame:
    """Primer precio en cada minuto pedido (o en los cinco siguientes), una fila por día hábil."""
    minuto = velas.index.hour * 60 + velas.index.minute
    r = {}
    for m in minutos:
        s = velas.abre[(minuto >= m) & (minuto < m + 5)]
        r[m] = s.groupby(s.index.normalize()).first().reindex(h)
    return pd.DataFrame(r)


def operar(p: pd.DataFrame, casos: pd.DatetimeIndex, pagos: pd.DatetimeIndex, entra: int = MADRUGADA, sale: int = FIJACION, veces: float = 1.0) -> pd.DataFrame:
    """Igual que G2: de martes a viernes, exceso contra el mismo día de la semana sin pagos y en el mismo tramo.

    El control nunca incluye los días que se están midiendo."""
    p = p[p.index.day_of_week > 0]
    bruto, f, partes = (p[sale] - p[entra]) / p[FIJACION], np.array([d.date() for d in p.index]), []
    for (a, b), costo in zip(TRAMOS, COSTOS, strict=True):
        d = (f >= a) & (f < b)
        libre = d & ~p.index.isin(pagos) & ~p.index.isin(casos)
        control = bruto[libre].groupby(p.index[libre].day_of_week).mean()
        g = bruto[d & p.index.isin(casos)].dropna()
        c = veces * costo / p[FIJACION].reindex(g.index)
        partes.append(pd.DataFrame({"fecha": [x.date() for x in g.index], "neto": (g - c).to_numpy(), "costo": c.to_numpy(),
                                    "x": (g - c).to_numpy() - control.reindex(g.index.day_of_week).to_numpy()}))
    return pd.concat(partes, ignore_index=True)


def vecinos(h: pd.DatetimeIndex, pagos: pd.DatetimeIndex, paso: int) -> pd.DatetimeIndex:
    """El día hábil anterior (−1) o siguiente (+1) a cada pago, si no es otro día de pago."""
    pos = h.get_indexer(pagos) + paso
    return h[pos[(pos >= 0) & (pos < len(h))]].difference(pagos)


def recortar(ev: pd.DataFrame) -> pd.DataFrame:
    """Sin el 5 % de operaciones que más ganaron, en cada tramo."""
    f = ev.fecha.to_numpy()
    return pd.concat([e[e.x < e.x.quantile(0.95)] for a, b in TRAMOS for e in [ev[(f >= a) & (f < b)]]], ignore_index=True)


def atacar(h: pd.DatetimeIndex, velas: pd.DataFrame) -> tuple[dict, dict, dict]:
    pagos = gotobi(h)
    p = precios(h, velas, sorted({*ENTRADAS, *SALIDAS, MADRUGADA + 5}))
    base = operar(p, pagos, pagos)
    ev = {"como en LAB-R9": base, "costo doble": operar(p, pagos, pagos, veces=2), "sin el mejor 5 %": recortar(base),
          "entra y sale 5 minutos tarde": operar(p, pagos, pagos, MADRUGADA + 5, FIJACION + 5),
          "día hábil anterior al pago": operar(p, vecinos(h, pagos, -1), pagos), "día hábil siguiente al pago": operar(p, vecinos(h, pagos, 1), pagos)}
    ev |= {f"entra a las {m // 60:02d}:00": operar(p, pagos, pagos, m) for m in ENTRADAS if m != MADRUGADA}
    ev |= {f"sale a las {m // 60:02d}:{m % 60:02d}": operar(p, pagos, pagos, sale=m) for m in SALIDAS if m != FIJACION}
    res = {k: historico(v, TRAMOS) for k, v in ev.items()}
    anio = pd.Series(1e4 * base.x.to_numpy()).groupby([d.year for d in base.fecha]).mean()
    dia = pd.Series(1e4 * base.x.to_numpy()).groupby([min(5 * -(-d.day // 5), 30) for d in base.fecha]).mean()
    return res, anio.to_dict(), dia.to_dict()


def aguanta(res: dict, anio: dict) -> dict[str, bool]:
    def dos(k: str) -> bool:
        return res[k]["mitad1"]["x"] > 0 and res[k]["mitad2"]["x"] > 0
    propio = res["como en LAB-R9"]["juicio"]["x"]
    return {"costo doble: gana en las dos mitades, y neto": dos("costo doble") and res["costo doble"]["juicio"]["neto"] > 0,
            "sin el mejor 5 % sigue ganando": res["sin el mejor 5 %"]["juicio"]["x"] > 0,
            "5 minutos tarde gana en las dos mitades": dos("entra y sale 5 minutos tarde"),
            "entrar a las 02:00, 04:00 o 05:00 gana en las dos mitades": all(dos(f"entra a las {m // 60:02d}:00") for m in VECINAS),
            "los días vecinos dan menos de la mitad": all(res[f"día hábil {k} al pago"]["juicio"]["x"] < propio / 2 for k in ("anterior", "siguiente")),
            "gana en 8 o más de los 12 años": sum(v > 0 for a, v in anio.items() if a < 2016) >= 8}


def informe(res: dict, anio: dict, dia: dict, ok: dict[str, bool]) -> str:
    t = ["# LAB-R9b · ataque a «comprar dólares a las 03:00 de Tokio en días de pago»", "",
         "Generado por `herramientas/labr9b.py` con la adenda de `investigacion/LAB_R9.md`. Exceso en pb por operación, con costos.", "",
         "| ataque | 2004–2009 | 2010–2015 | 2004–2015 | neto | p | 2016–2024 |", "|---|---:|---:|---:|---:|---:|---:|"]
    t += [f"| {k} | {v['mitad1']['x']:+.2f} | {v['mitad2']['x']:+.2f} | {v['juicio']['x']:+.2f} | {v['juicio']['neto']:+.2f} | {v['juicio']['p']:.4f} | {v['autor']['x']:+.2f} |"
          for k, v in res.items()]
    t += ["", f"## {'AGUANTA' if all(ok.values()) else 'NO AGUANTA'}", "", *[f"- {'sí' if v else '**no**'}: {k}" for k, v in ok.items()]]
    t += ["", "## Por año y por día de pago (exceso, pb; solo describe)", "", " · ".join(f"{a}: {v:+.1f}" for a, v in anio.items()), "",
          " · ".join(f"día {a}: {v:+.1f}" for a, v in dia.items()), ""]
    return "\n".join(t)


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    res, anio, dia = atacar(habiles(), cargar(Path(carpeta) / "labr9", range(2004, 2025)))
    ok = aguanta(res, anio)
    txt = informe(res, anio, dia, ok)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"aguanta": ok, "detalle": res, "anio": anio, "dia": dia}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
