"""Revisión de Claude de LAB-2 y LAB-3 (PR #19) sobre las salidas de diseño. Uso:
    uv run python -m herramientas.revision_impulso

Requiere haber corrido antes `herramientas.impulso --datos datos --activo X` para los 10 ETF.
Añade lo que Codex dejó pendiente: contraste conjunto de las 36 variantes con el Reality Check
de LAB-1 (bootstrap por sesiones), análisis de costos y paso por el comparador de carteras.
Solo diseño 2016–2021. Escribe salidas/impulso_contraste.md.
"""

import sys
import warnings
from datetime import date
from decimal import Decimal

import pandas as pd

from probable import adaptador_comparador as ad
from probable import laboratorio as lab
from probable.comparador import comparar
from probable.control_mensual import control_mensual

warnings.filterwarnings("ignore", category=FutureWarning)
SIMBOLOS = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV", "TLT", "GLD"]
CAPITAL = Decimal(1000)
FIN_DISENO = date(2021, 12, 31)


def cargar() -> pd.DataFrame:
    s = pd.concat([pd.read_parquet(f"salidas/impulso/diseno/{a}/sesiones.parquet")
                   for a in SIMBOLOS], ignore_index=True)
    if not s["sesion"].between(date(2016, 1, 4), FIN_DISENO).all():
        raise ValueError("LAB-2/3 solo en diseño")
    deriva = s.groupby(["activo", "estrategia"])["referencia"].transform("mean")
    s["x"] = s["r"] - deriva  # diferencia frente a la ventana neta
    return s


def precios_ejecucion(ops: pd.DataFrame) -> pd.DataFrame:
    """Recupera los precios de apertura de entrada y salida desde las barras SIP."""
    out = []
    for a, g in ops.groupby("activo"):
        b = pd.read_parquet(f"datos/{a.lower()}_15m_sip_20160101_20250101.parquet",
                            columns=["timestamp", "open"])
        ap = b.set_index(pd.to_datetime(b["timestamp"], utc=True))["open"]
        g = g.copy()
        g["entrada"] = ap.reindex(g["entrada_t"]).to_numpy()
        g["salida"] = ap.reindex(g["salida_t"]).to_numpy()
        out.append(g)
    res = pd.concat(out)
    assert res[["entrada", "salida"]].notna().all().all()
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    s = cargar()
    mensual = control_mensual(s, capital=float(CAPITAL))
    ops = s[s["operar"]].copy()
    rc = lab.bootstrap_max_t(ops[["estrategia", "sesion", "x"]]).set_index("estrategia")

    c = ops["activo"].map(lab.costo_lado)
    # r y referencia de Codex ya son netos; el bruto se recupera deshaciendo el costo por lado
    ops["bruto"] = (1 + ops["r"]) * (1 + c) / (1 - c) - 1
    g = ops.groupby("estrategia")
    c2 = ops["bruto"] - ops["r"]
    tabla = pd.DataFrame({
        "oper.": g.size(),
        "bruto %": 100 * g["bruto"].mean(),
        "costo %": 100 * c2.groupby(ops["estrategia"]).mean(),
        "neto %": 100 * g["r"].mean(),
        "neto 2x costo %": 100 * g["r_doble"].mean(),
        "exceso %": 100 * rc["media"],
        "t": rc["t"], "p ajustado": rc["p_ajustado"],
    }).sort_values("t", ascending=False)

    ops["familia"] = ops["estrategia"].str.extract(r"^(L\d_[a-z]+)")[0]
    ops["horizonte"] = ops["estrategia"].str[-2:]
    ops["con_vol"] = ops["estrategia"].str.contains("vol")
    grupos = []
    for col in ("familia", "horizonte", "con_vol"):
        for k, gg in ops.groupby(col):
            grupos.append((f"{col}={k}", len(gg), 100 * gg["bruto"].mean(),
                           100 * gg["r"].mean(), 100 * gg["x"].mean()))
    por_etf = 100 * ops.pivot_table(index="estrategia", columns="activo", values="x",
                                    aggfunc="mean")

    # Comparador: cartera de 10 ETF por variante frente a entrar todos los días en la misma ventana
    cal = ad.calendario_nyse(date(2016, 1, 4), FIN_DISENO)
    precios = ad.Precios({}, cal)
    con_px = precios_ejecucion(ops)
    base = s[s["estrategia"].isin(["L2_persistencia_4_1h", "L2_persistencia_4_2h"])]
    todas = precios_ejecucion(base)
    ref = {h: ad.jornadas(todas[todas["estrategia"].str.endswith(h)], precios, CAPITAL)
           for h in ("1h", "2h")}
    comp = []
    for est, gg in con_px.groupby("estrategia"):
        r = comparar(cal, ad.jornadas(gg, precios, CAPITAL), ref[est[-2:]])
        assert abs(r.neto_a - ad.neto_por_operaciones(gg, CAPITAL)) < Decimal("1e-6")
        comp.append((est, len(gg), r.neto_a, r.neto_b, r.diferencia,
                     r.diferencia_sin_mejor_fecha, r.mejor_fecha_relativa_a, r.caida_maxima_a))

    lineas = ["# LAB-2 y LAB-3 · revisión de Claude (diseño 2016–2021, 10 ETF)", "",
              (f"{len(ops)} operaciones de {ops['estrategia'].nunique()} variantes. Exceso = "
              "neto − neto medio de entrar todos los días en la misma ventana del ETF (los "
              "costos se cancelan: mide solo la selección de días)."), "",
              "## Costos, exceso y contraste conjunto (Reality Check max-t, 36 variantes)", "",
              "```", tabla.round(4).to_string(), "```", "",
              "## Por grupo", "", "| Grupo | oper. | bruto % | neto % | exceso % |",
              "|---|---|---|---|---|",
              *[f"| {n} | {k} | {b:.4f} | {r:.4f} | {x:.4f} |" for n, k, b, r, x in grupos],
              "", "## Exceso medio por ETF (%)", "", "```", por_etf.round(3).to_string(), "```",
              "", "## Comparador (USD ficticios, US$1.000 por ETF y operación)", "",
              "B = entrar todos los días a las 12:00 con la misma duración en los 10 ETF.", "",
              ("| Variante | oper. | neto A | neto B | A − B | A − B sin mejor día | mejor día | "
               "caída máx. A |"), "|---|---|---|---|---|---|---|---|"]
    for est, n, na, nb, dif, sin, dia, cai in sorted(comp, key=lambda x: x[4], reverse=True):
        lineas.append(f"| {est} | {n} | {na:,.0f} | {nb:,.0f} | {dif:,.0f} | {sin:,.0f} | "
                      f"{dia} | {cai:,.0f} |")
    lineas += ["", "## Control de frecuencia mensual en dólares simulados", "",
               ("Mil permutaciones conjuntas por mes y cobertura con semilla 20261208. "
               "P05 y P95 son percentiles del control. El contraste oficial se conserva arriba."),
               "", "```", mensual.round(2).to_string(index=False), "```"]
    with open("salidas/impulso_contraste.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
