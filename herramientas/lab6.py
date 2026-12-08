"""LAB-6 (investigacion/LAB6.md): TOM_-4_+3 en mercados internacionales y en ETF reales. Uso:
    uv run python -m herramientas.lab6"""

import pandas as pd

from herramientas.lab4 import RAIZ
from probable import french, lab5, stooq
from probable import laboratorio as lab

V = lab5.Variante("TOM_-4_+3", "TOM", 4, 3)
REGIONES = ["Developed_ex_US", "Europe", "Japan", "Asia_Pacific_ex_Japan"]
ACCIONES = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV"]
PLACEBO = ["TLT", "GLD"]


def per_internacional(f: pd.Timestamp) -> str:
    if f > pd.Timestamp("2024-12-31"):
        raise ValueError("prueba final sellada")
    return "validacion" if f >= pd.Timestamp("2006-01-01") else "descriptivo"


def per_etf(f: pd.Timestamp) -> str:
    if f > pd.Timestamp("2024-12-31"):
        raise ValueError("prueba final sellada")
    if f < pd.Timestamp("2005-03-01"):
        return "descriptivo"  # solo QQQ tiene datos antes: fuera del periodo del protocolo
    if pd.Timestamp("2016-01-01") <= f <= pd.Timestamp("2021-12-31"):
        return "visto_en_lab4"
    return "validacion"


def contraste(op: pd.DataFrame, nombre: str) -> pd.Series:
    op = op.assign(sesion=op["fecha"].dt.year * 12 + op["fecha"].dt.month, estrategia=nombre)
    r = lab.bootstrap_max_t(op[["estrategia", "sesion", "x"]], bloque=3.0).iloc[0]
    return pd.Series({"meses": op["sesion"].nunique(), "obs.": len(op), "exceso %": 100 * r["media"],
                      "t": r["t"], "p unilateral": r["p_bruto"]}, name=nombre)


def main() -> None:
    filas, texto = [], ["# LAB-6 · resultados", ""]
    for reg in REGIONES:
        op = lab5.tom(V, french.mercado_region(reg), per_internacional, costo=lab5.COSTO_MERCADO)
        for p in ("validacion", "descriptivo"):
            filas.append(contraste(op[op["periodo"] == p], f"{reg} · {p}"))
    etf = {}
    for s in ACCIONES + PLACEBO:
        op = lab5.tom(V, stooq.leer(s)["cierre"].pct_change().dropna(), per_etf, costo=lab.costo_lado(s))
        etf[s] = op.assign(activo=s)
    todos = pd.concat(etf.values(), ignore_index=True)
    acc = todos[todos["activo"].isin(ACCIONES)]
    for p in ("validacion", "visto_en_lab4"):
        filas.append(contraste(acc[acc["periodo"] == p], f"ETF acciones · {p}"))
    pla = todos[todos["activo"].isin(PLACEBO)]
    filas.append(contraste(pla[pla["periodo"] == "validacion"], "Placebo TLT+GLD · validacion"))
    t = pd.DataFrame(filas)
    por_etf = 100 * todos[todos["periodo"] == "validacion"].groupby("activo")["x"].mean()
    dec = todos.assign(decada=(todos["fecha"].dt.year // 5) * 5)
    quinq = 100 * dec[dec["activo"].isin(ACCIONES)].groupby("decada")["x"].mean()
    principal = t.loc[t.index[0]]
    oper = t.loc[next(i for i in t.index if i == "ETF acciones · validacion")]
    pasa = (principal["exceso %"] > 0 and principal["p unilateral"] < 0.05
            and oper["exceso %"] > 0 and oper["p unilateral"] < 0.05)
    texto += ["```", t.round(4).to_string(), "```", "", "Exceso medio por ETF en validación (%):", "```",
              por_etf.round(3).to_string(), "```", "", "ETF de acciones, exceso por quinquenio (%):", "```",
              quinq.round(3).to_string(), "```", "",
              (f"**Criterio 1 (Developed ex US):** p = {principal['p unilateral']:.3f}. "
              f"**Criterio 2 (ETF):** p = {oper['p unilateral']:.3f}. **Supera LAB-6: {'sí' if pasa else 'no'}.**")]
    (RAIZ / "salidas" / "lab6.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
