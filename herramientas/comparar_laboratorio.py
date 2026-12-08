"""Pasa la tanda 1 del laboratorio por el comparador de carteras de Codex. Uso:
    uv run python -m herramientas.comparar_laboratorio

Fijado antes de ver resultados (Comparador.md §1): capital ficticio de US$1.000 por ETF
(US$10.000 por cartera), moneda USD, valoración al cierre regular NYSE, calendario NYSE de
pandas-market-calendars. Referencia B: comprar los 10 ETF en la apertura de la primera sesión
del periodo y mantenerlos. Periodos: diseño 2016–2021, validación 2022–2024 y ambos juntos.
Las operaciones que cruzan el borde de un periodo solo cuentan en «completo».

Escribe salidas/laboratorio_1_comparador.md. Descriptivo: no elige ganadores.
"""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from decimal import Decimal

import pandas as pd

from herramientas.laboratorio import DATOS, RAIZ, SIMBOLOS, simular_activo
from probable import adaptador_comparador as ad
from probable import g01
from probable import laboratorio as lab
from probable.comparador import comparar

CAPITAL = Decimal(1000)
PERIODOS = {"diseno": (date(2016, 1, 4), date(2021, 12, 31)),
            "validacion": (date(2022, 1, 3), date(2024, 12, 31)),
            "completo": (date(2016, 1, 4), date(2024, 12, 31))}


def precios_activo(simbolo: str) -> tuple[str, pd.Series, pd.Series]:
    warnings.filterwarnings("ignore", category=FutureWarning)
    b = g01.sesion_regular(pd.read_parquet(DATOS / f"{simbolo.lower()}_15m_sip_20160101_20250101.parquet"))
    d = lab.diario(b)
    return simbolo, d["cierre"], d["apertura"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(max_workers=len(SIMBOLOS)) as pool:
        ops = pd.concat(pool.map(simular_activo, SIMBOLOS), ignore_index=True)
        px = list(pool.map(precios_activo, SIMBOLOS))
    cierres = {s: c for s, c, _ in px}
    aperturas = {s: a for s, _, a in px}
    ops["d0"] = ops["entrada_t"].map(ad._fecha)
    ops["d1"] = ops["salida_t"].map(ad._fecha)

    lineas = ["# Laboratorio tanda 1 · comparador de carteras", "",
              ("Importes en USD ficticios. Cartera = US$1.000 por ETF en cada operación, sin "
              "reinvertir. B = comprar y mantener los 10 ETF (US$10.000). Diferencia = A − B. "
              "Descriptivo: no elige ganadores."), ""]
    descuadre_max = Decimal(0)
    for nombre, (ini, fin) in PERIODOS.items():
        cal = ad.calendario_nyse(ini, fin)
        precios = ad.Precios({s: c[(c.index >= ini) & (c.index <= fin)] for s, c in cierres.items()}, cal)
        try:
            ref = ad.jornadas_referencia(SIMBOLOS, aperturas, precios, CAPITAL)
        except ValueError as e:
            lineas += [f"## {nombre}: PENDIENTE ({e})", ""]
            continue
        lineas += [f"## {nombre} ({ini} a {fin}, {len(cal)} sesiones)", "",
                   ("| Estrategia | oper. | neto A | neto B | A − B | A − B sin mejor día | "
                   "mejor día | caída máx. A | caída máx. B | Σr·capital − neto |"),
                   "|---|---|---|---|---|---|---|---|---|---|"]
        dentro = ops[(ops["d0"] >= ini) & (ops["d1"] <= fin)]
        filas = []
        for est, g in dentro.groupby("estrategia"):
            try:
                j = ad.jornadas(g, precios, CAPITAL)
            except ValueError as e:
                filas.append((Decimal(-10**9), f"| {est} | {len(g)} | PENDIENTE: {e} |"))
                continue
            r = comparar(cal, j, ref)
            neto_ops = ad.neto_por_operaciones(g, CAPITAL)
            assert abs(r.neto_a - neto_ops) < Decimal("1e-6"), (est, r.neto_a, neto_ops)
            descuadre = Decimal(repr(float(g["r"].sum()))) * CAPITAL - r.neto_a
            descuadre_max = max(descuadre_max, abs(descuadre))
            filas.append((r.diferencia, (f"| {est} | {len(g)} | {r.neto_a:,.0f} | {r.neto_b:,.0f} | "
                          f"{r.diferencia:,.0f} | {r.diferencia_sin_mejor_fecha:,.0f} | "
                          f"{r.mejor_fecha_relativa_a} | {r.caida_maxima_a:,.0f} | "
                          f"{r.caida_maxima_b:,.0f} | {descuadre:,.2f} |")))
        lineas += [f for _, f in sorted(filas, key=lambda x: x[0], reverse=True)]
        lineas += ["", (f"Operaciones que cruzan el borde del periodo y se omiten: "
                   f"{int(((ops['d0'] >= ini) & (ops['d0'] <= fin)).sum() - len(dentro))}."), ""]
    lineas += [(f"Descuadre máximo entre Σ r del laboratorio × capital y el neto del comparador: "
               f"US${descuadre_max:,.2f} (ver discrepancia 1 en coordinacion/Comparador_revision.md).")]
    salida = RAIZ / "salidas" / "laboratorio_1_comparador.md"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
