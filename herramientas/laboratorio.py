"""Laboratorio de simulaciones, tanda 1 (investigacion/Laboratorio.md). Uso:
    uv run python -m herramientas.laboratorio

Simula las 24 estrategias en los 10 ETF en paralelo (un proceso por ETF), con barras SIP de
datos/. Escribe salidas/laboratorio_1.md (carpeta ignorada). Nunca usa la prueba final.
"""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import pandas as pd

from probable import g01
from probable import laboratorio as lab

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"
SIMBOLOS = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV", "TLT", "GLD"]
INICIO_VALIDACION, INICIO_PRUEBA = date(2022, 1, 1), date(2025, 1, 2)


def periodo(s: date) -> str:
    if s >= INICIO_PRUEBA:
        raise ValueError("prueba final: prohibido en la tanda 1")
    return "diseno" if s < INICIO_VALIDACION else "validacion"


def clasificar(op: pd.DataFrame) -> pd.Series:
    """Separa las operaciones cuya señal y salida pertenecen a periodos distintos."""
    senal = op["sesion"].map(periodo)
    entrada = op["entrada_t"].dt.tz_convert(g01.ET).dt.date
    salida = op["salida_t"].dt.tz_convert(g01.ET).dt.date
    if (op["sesion"].isna().any() or entrada.isna().any() or salida.isna().any()
            or (entrada < op["sesion"]).any() or (op["salida_t"] <= op["entrada_t"]).any()):
        raise ValueError("cronología inválida en el laboratorio")
    return senal.where(senal == salida.map(periodo), "cruce")


def simular_activo(simbolo: str) -> pd.DataFrame:
    warnings.filterwarnings("ignore", category=FutureWarning)
    b = g01.sesion_regular(pd.read_parquet(DATOS / f"{simbolo.lower()}_15m_sip_20160101_20250101.parquet"))
    if b["sesion"].max() >= INICIO_PRUEBA:
        raise ValueError("prueba final: fuera del laboratorio")
    d = lab.diario(b)
    per = pd.Series([periodo(s) for s in d.index], index=d.index)
    salida = []
    for est in lab.catalogo():
        op = lab.operaciones(est, b, d, simbolo)
        if op.empty:
            continue
        op["periodo"] = clasificar(op)
        refs = {p: lab.referencia(est, d[per == p]) for p in ("diseno", "validacion")}
        op["x"] = op["r"] - op["periodo"].map(refs)
        salida.append(op)
    return pd.concat(salida, ignore_index=True)


def tabla(res: pd.DataFrame, ops: pd.DataFrame) -> list[str]:
    g = ops.groupby("estrategia")
    extra = pd.DataFrame({"r neto %": 100 * g["r"].mean(), "aciertos %": 100 * g["r"].apply(
        lambda r: (r > 0).mean()), "ETF": g["activo"].nunique()})
    t = res.set_index("estrategia").join(extra).sort_values("t", ascending=False)
    out = ["| Estrategia | oper. | exceso % | r neto % | aciertos % | t | p bruto | p ajustado |",
           "|---|---|---|---|---|---|---|---|"]
    for n, f in t.iterrows():
        out.append(f"| {n} | {f['operaciones']} | {100 * f['media']:.3f} | {f['r neto %']:.3f} | "
                   f"{f['aciertos %']:.1f} | {f['t']:.2f} | {f['p_bruto']:.3f} | "
                   f"{f['p_ajustado']:.3f} |")
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(max_workers=len(SIMBOLOS)) as pool:
        ops = pd.concat(pool.map(simular_activo, SIMBOLOS), ignore_index=True)
    dis, val = ops[ops["periodo"] == "diseno"], ops[ops["periodo"] == "validacion"]

    cruces = int((ops["periodo"] == "cruce").sum())
    res_d = lab.bootstrap_max_t(dis[["estrategia", "sesion", "x"]])
    vivas = res_d[(res_d["media"] > 0) & (res_d["p_ajustado"] < 0.10)]["estrategia"].tolist()
    lineas = ["# Laboratorio · tanda 1", "",
              ("Exceso = rendimiento neto − deriva del ETF en una ventana igual. Costos "
              "conservadores. Protocolo: investigacion/Laboratorio.md."), "",
              f"Operaciones excluidas por cruzar de diseño a validación: {cruces}.", "",
              f"## Diseño 2016–2021 (24 estrategias, {len(dis)} operaciones)", "",
              *tabla(res_d, dis), "",
              f"**Pasan a validación ({len(vivas)}):** {', '.join(vivas) or 'ninguna'}", ""]
    ganadoras = []
    if vivas:
        v = val[val["estrategia"].isin(vivas)]
        res_v = lab.bootstrap_max_t(v[["estrategia", "sesion", "x"]])
        rn = v.groupby("estrategia")["r"].mean()
        ganadoras = res_v[(res_v["p_ajustado"] < 0.05) & (res_v["media"] > 0)
                          & res_v["estrategia"].map(rn).gt(0)]["estrategia"].tolist()
        lineas += ["## Validación 2022–2024 (solo supervivientes)", "", *tabla(res_v, v), ""]
    lineas += [f"**Superan validación:** {', '.join(ganadoras) or 'ninguna'}", "",
               "## Todas las estrategias en validación (descriptivo, sin peso)", "",
               *tabla(lab.bootstrap_max_t(val[["estrategia", "sesion", "x"]], n_rep=500), val)]
    por_etf = dis.pivot_table(index="estrategia", columns="activo", values="x", aggfunc="mean")
    lineas += ["", "## Exceso medio por ETF en diseño (%)", "", "```",
               (100 * por_etf).round(3).to_string(), "```"]
    salida = RAIZ / "salidas" / "laboratorio_1.md"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
