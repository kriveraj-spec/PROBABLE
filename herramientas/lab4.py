"""LAB-4 en el periodo de diseño (investigacion/LAB4.md). Uso:
    uv run python -m herramientas.lab4

Lee las barras SIP de datos/, simula las 12 variantes y escribe salidas/lab4_diseno.md y
salidas/lab4_diseno.parquet (carpeta ignorada). Nunca usa la validación ni la prueba final."""

import warnings
from pathlib import Path

import pandas as pd

from probable import g01, lab4
from probable import laboratorio as lab

RAIZ = Path(__file__).resolve().parents[1]
SIMBOLOS = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV", "TLT", "GLD"]


def cargar() -> tuple[pd.DataFrame, pd.DataFrame]:
    diarios = {}
    for s in SIMBOLOS:
        b = g01.sesion_regular(pd.read_parquet(RAIZ / "datos" / f"{s.lower()}_15m_sip_20160101_20250101.parquet"))
        b = b[b["sesion"] < lab4.INICIO_PRUEBA]
        diarios[s] = lab.diario(b)
    return lab4.panel(diarios)


def main() -> None:
    warnings.filterwarnings("ignore", category=FutureWarning)
    ap, ci = cargar()
    ops = []
    for v in lab4.catalogo():
        op = lab4.operaciones(v, ap, ci)
        op = op[op["periodo"] == "diseno"].copy()
        op["x"] = lab4.excesos(v, op, ap, "diseno")
        op["familia"] = v.familia
        ops.append(op)
    ops = pd.concat(ops, ignore_index=True)
    ops["sesion"] = ops["mes"].map(lambda m: m[0] * 12 + m[1])
    rc = lab.bootstrap_max_t(ops[["estrategia", "sesion", "x"]], bloque=3.0)
    g = ops.groupby("estrategia")
    tabla = pd.DataFrame({
        "oper.": g.size(), "meses": g["sesion"].nunique(),
        "bruto %": 100 * g["bruto"].mean(), "neto %": 100 * g["neto"].mean(),
        "exceso %": 100 * g["x"].mean(), "% positivas": 100 * g["x"].apply(lambda s: (s > 0).mean()),
    }).join(rc.set_index("estrategia")[["t", "p_bruto", "p_ajustado"]]).sort_values("t", ascending=False)
    rot = ops[ops["familia"] == "R"]
    eleccion = rot.assign(a=rot["activo"].str.split(",")).explode("a").groupby(["estrategia", "a"]).size().unstack(fill_value=0)
    por_activo = ops[ops["familia"] != "R"].pivot_table(index="estrategia", columns="activo", values="x", aggfunc="mean") * 100
    texto = [
        "# LAB-4 · diseño (operaciones con salida antes de 2022)", "",
        f"Sesiones comunes: {len(ap)} ({ap.index[0]} a {ap.index[-1]}). Unidad de remuestreo: mes.", "",
        "## Resultado y Reality Check (12 variantes)", "", "```", tabla.round(4).to_string(), "```", "",
        "## Rotación: meses en que se eligió cada ETF", "", "```", eleccion.to_string(), "```", "",
        "## Tendencia y calendario: exceso medio por ETF (%)", "", "```", por_activo.round(3).to_string(), "```",
    ]
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "lab4_diseno.md").write_text("\n".join(texto), encoding="utf-8")
    ops.drop(columns=["mes"]).to_parquet(RAIZ / "salidas" / "lab4_diseno.parquet")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
