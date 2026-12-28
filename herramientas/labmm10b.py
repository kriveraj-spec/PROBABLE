"""LAB-MM10B: cinco ataques a comprar los fondos cerrados más baratos de lo normal (protocolo en investigacion/LAB_MM10B.md).

Uso: uv run python -m herramientas.labmm10b CARPETA_DATOS"""

from __future__ import annotations

import itertools
import json
import sys
from datetime import date

import pandas as pd

from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo
from herramientas.labmm9 import CORTE, LISTA, REFERENCIA, fondos, yahoo
from herramientas.labmm10 import MITADES, periodos, tablas
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM10B_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm10b_resumen.json"
SEMANA, SALTO, MESES_BETA = 6, 0.05, 12
A1, A2, A3 = "A1 costo doble", "A2 sin eneros ni crisis", "A3 entrar una semana después"
A4, A5 = "A4 sin valores raros", "A5 contra MUB, descontando el riesgo"


def limpiar(valor: pd.DataFrame) -> pd.DataFrame:
    """Quita el valor que se aleja más de 5 % de la mediana de las 5 sesiones que terminan ese día."""
    return valor.where((valor / valor.rolling(5, min_periods=1).median() - 1).abs() <= SALTO)


def tranquilo(d: date) -> bool:
    """Meses que no son enero, ni 2009, ni de febrero a abril de 2020. `d` es la entrada, al empezar el mes."""
    return d.month != 1 and d.year != 2009 and not date(2020, 2, 1) <= d < date(2020, 5, 1)


def contra_mub(k: pd.DataFrame, mub: pd.Series) -> pd.Series:
    """Ganancia de los baratos menos MUB por lo que el grupo se movió con él en los 12 meses anteriores (con menos de 12, 1)."""
    entradas = [*k.fecha, k.salida.iloc[-1]]
    m = pd.Series([mub[b] / mub[a] - 1 for a, b in itertools.pairwise(entradas)], index=k.index)
    beta = (k.media.rolling(MESES_BETA).cov(m) / m.rolling(MESES_BETA).var()).shift(1).fillna(1.0)
    return k.bajos - beta * m


def ataques(a: pd.DataFrame, p: pd.DataFrame, v: pd.DataFrame, mub: pd.Series, ses: list[date]) -> dict[str, pd.DataFrame]:
    def ev(k: pd.DataFrame, x: pd.Series, veces: float = 1.0) -> pd.DataFrame:
        neto = x - veces * k.costo_bajos
        return pd.DataFrame({"fecha": k.fecha, "neto": neto, "x": neto, "costo": veces * k.costo_bajos})
    k, tarde, limpio = periodos(a, p, v, ses), periodos(a, p, v, ses, SEMANA), periodos(a, p, limpiar(v), ses)
    base = ev(k, k.bajos - k.media)
    return {A1: ev(k, k.bajos - k.media, 2.0), A2: base[[tranquilo(d) for d in base.fecha]].reset_index(drop=True),
            A3: ev(tarde, tarde.bajos - tarde.media), A4: ev(limpio, limpio.bajos - limpio.media), A5: ev(k, contra_mub(k, mub))}


def juzgar(ev: dict[str, pd.DataFrame]) -> tuple[dict, dict[str, bool]]:
    """Cada uno pide ganar en total y en las dos mitades, y p < 0,05 en total."""
    res = {h: {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
           for h, e in ev.items()}
    return res, {h: bool(min(r[t]["neto"] for t in r) > 0 and r["total"]["p"] < 0.05) for h, r in res.items()}


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    a, p, v = tablas(fondos(archivo(LISTA)), ses)
    mub = yahoo(REFERENCIA)
    res, bien = juzgar(ataques(a, p, v, mub, ses))
    txt = ["# LAB-MM10B · resultados", "",
           ("Generado por `herramientas/labmm10b.py` con el protocolo de `investigacion/LAB_MM10B.md` (subido antes de la corrida). "
            "Compra del 20 % más barato, en pb por mes y después de costos."), "",
           "| ataque | meses | neto | error | peor | gana % | p | hasta jun 2017 | desde jul 2017 | aguanta |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    txt += [(f"| {h} | {r['total']['n']} | {r['total']['neto']:+.1f} | {r['total']['error']:.1f} | {r['total']['peor']:+.0f} | "
             f"{r['total']['gana']:.0f} | {r['total']['p']:.4f} | {r['mitad1']['neto']:+.1f} | {r['mitad2']['neto']:+.1f} | "
             f"{'sí' if bien[h] else 'no'} |") for h, r in res.items()]
    txt += ["", f"**{'Aguanta los cinco' if all(bien.values()) else 'No aguanta'}.**"]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"aguanta": all(bien.values()), "ataques": res, "cumple": bien}, ensure_ascii=False, indent=1,
                                  default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
