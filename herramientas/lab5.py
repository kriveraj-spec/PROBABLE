"""LAB-5 (investigacion/LAB5.md). Uso:
    uv run python -m herramientas.lab5

Diseño con Reality Check y SPA; validación solo para las variantes que pasan, según el
protocolo. Escribe salidas/lab5.md. Nunca lee nada posterior al 2024-12-31."""

from pathlib import Path

import pandas as pd

from probable import french, lab5
from probable import laboratorio as lab

RAIZ = Path(__file__).resolve().parents[1]


def operaciones() -> pd.DataFrame:
    mercado, ind = french.mercado(), french.industrias(10)
    ops = []
    for v in lab5.catalogo():
        ops.append(lab5.tom(v, mercado) if v.familia == "TOM" else lab5.industria(v, ind))
    ops = pd.concat(ops, ignore_index=True)
    ops["sesion"] = ops["fecha"].dt.year * 12 + ops["fecha"].dt.month
    return ops


def tabla(ops: pd.DataFrame) -> pd.DataFrame:
    g = ops.groupby("estrategia")
    return pd.DataFrame({"meses": g.size(), "bruto %": 100 * g["bruto"].mean(),
                         "neto %": 100 * g["neto"].mean(), "exceso %": 100 * g["x"].mean(),
                         "% positivo": 100 * g["x"].apply(lambda s: (s > 0).mean())})


def main() -> None:
    ops = operaciones()
    texto = ["# LAB-5 · resultados", ""]
    d = ops[ops["periodo"] == "diseno"]
    rc = lab.bootstrap_max_t(d[["estrategia", "sesion", "x"]], bloque=3.0).set_index("estrategia")
    t = tabla(d).join(rc[["t", "p_bruto", "p_ajustado", "p_spa"]])
    texto += ["## Diseño 1926–1987", "", "```", t.round(4).to_string(), "```", ""]

    # robustez descriptiva
    d2 = d.assign(x2=d["x"] - (d["bruto"] - d["neto"]))  # costo doble
    texto += ["## Robustez en diseño", "", "Exceso con costo doble (%):", "```",
              (100 * d2.groupby("estrategia")["x2"].mean()).round(4).to_string(), "```", ""]
    dec = ops.assign(decada=(ops["fecha"].dt.year // 10) * 10)
    texto += ["Exceso medio por década, todos los periodos (%):", "```",
              (100 * dec.pivot_table(index="decada", columns="estrategia", values="x", aggfunc="mean")).round(3).to_string(),
              "```", ""]
    texto += ["Exceso por periodo (%):", "```",
              (100 * ops.pivot_table(index="periodo", columns="estrategia", values="x", aggfunc="mean")).round(3).to_string(),
              "```", ""]
    ind = ops[ops["estrategia"].str.startswith("IND") & (ops["periodo"] == "diseno")]
    texto += ["Meses en que se eligió cada industria (diseño):", "```",
              ind.assign(i=ind["elegidas"].str.split(",")).explode("i").groupby(["estrategia", "i"]).size().unstack(fill_value=0).to_string(),
              "```", ""]

    pasan = [e for e in rc.index if rc.loc[e, "p_ajustado"] < 0.05 and rc.loc[e, "media"] > 0]
    texto += [f"## Validación (2006–2015 y 2022–2024): {len(pasan)} variante(s) habilitada(s)", ""]
    if pasan:
        val = ops[(ops["periodo"] == "validacion") & ops["estrategia"].isin(pasan)]
        filas = []
        for e in pasan:
            r = lab.bootstrap_max_t(val[val["estrategia"] == e][["estrategia", "sesion", "x"]], bloque=3.0).iloc[0]
            filas.append({"estrategia": e, "meses": int(r["operaciones"]), "exceso %": 100 * r["media"],
                          "t": r["t"], "p unilateral": r["p_bruto"], "umbral": 0.05 / len(pasan),
                          "supera": r["p_bruto"] < 0.05 / len(pasan) and r["media"] > 0})
        texto += ["```", pd.DataFrame(filas).set_index("estrategia").round(4).to_string(), "```"]
    else:
        texto += ["Ninguna variante pasa el diseño: la validación no se abre."]
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "lab5.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
