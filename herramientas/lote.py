"""Laboratorio automático por lotes: corre un catálogo de la fábrica ya pre-registrado y deja el
resultado en el cerebro sin pasos a mano. Uso:
    uv run python -m herramientas.lote LAB-15 reversion

Requisitos (si falta uno, no corre nada):
1. El protocolo investigacion/<ID>.md está etiquetado con `herramientas/etiquetar.py` (etiqueta git <ID>).
2. La hipótesis <ID> está en el registro, con esa etiqueta y sin fases.
Hace: diseño 1995–2009 con Reality Check global → registra el diseño → valida solo las reglas que
pasan (2010–2024, p < 0,05/k) → registra la validación → escribe investigacion/<ID>_resultados.md
→ regenera Estado_cerebro.md y las decisiones. Nunca toca 2025 en adelante."""

import subprocess
import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab13 import DISENO, VALIDACION, tabla
from probable import cerebro, explicador, fabrica, french, lab11


def comprobar(id_: str, registro: cerebro.Registro) -> cerebro.Hipotesis:
    h = registro.hipotesis.get(id_)
    if h is None or h.etiqueta != id_:
        raise SystemExit(f"{id_} no está pre-registrada en el cerebro con su etiqueta")
    if h.fases:
        raise SystemExit(f"{id_} ya tiene resultados: un lote no se repite")
    if subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/{id_}"], check=False, cwd=RAIZ,
                      capture_output=True).returncode:
        raise SystemExit(f"falta la etiqueta git {id_}: corre herramientas.etiquetar primero")
    return h


def correr(id_: str, catalogo: str, potencia: float = 0.2) -> str:
    assert VALIDACION[1] <= pd.Timestamp("2024-12-31"), "prueba final sellada"
    registro = cerebro.Registro.cargar()
    h = comprobar(id_, registro)
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    p = fabrica.precios(r)
    reglas = fabrica.CATALOGOS[catalogo]()
    series = {g.nombre: fabrica.cartera(r, p, clase, costo, g, f["RF"]).loc[:VALIDACION[1]] for g in reglas}
    d = tabla(series, f["Mkt-RF"], DISENO)
    pasan = [k for k in d.index if d.at[k, "p ajustado"] < 0.05 and d.at[k, "neto anual %"] > 0]
    mejor = d.index[0]
    registro.registrar(id_, "diseno", cerebro.Evidencia(
        p=float(d["p ajustado"].min()), exceso=max(float(d.at[mejor, "neto anual %"]) / 25200, 1e-9),
        variantes=len(reglas), potencia=potencia, t=[float(x) for x in d["t"]],
        nota=f"lote {catalogo}: {len(pasan)} de {len(reglas)} reglas pasan el diseño (mejor t {d['t'].max():.2f})"))
    meta = pd.DataFrame([{"regla": g.nombre, "familia": g.familia, "rebalanceo": g.rebalanceo,
                          "ponderacion": g.ponderacion, "universo": g.universo} for g in reglas]).set_index("regla")
    dd = d.join(meta)
    texto = [f"# {id_} · resultados (lote automático «{catalogo}»)", "",
             f"Generado por `herramientas/lote.py` con el protocolo de la etiqueta `{id_}`.", "",
             f"## Diseño ({DISENO[0].year}–{DISENO[1].year}): 15 mejores de {len(reglas)} por t", "",
             md(d.head(15)), "", f"Pasan el diseño: {', '.join(pasan) or 'ninguna'}.", "",
             "### Promedios por dimensión (descriptivo)", ""]
    for c in ("familia", "rebalanceo", "ponderacion", "universo"):
        texto += [f"Por {c}:", "", md(dd.groupby(c)[["Sharpe", "t", "neto anual %", "costo anual %"]].mean()), ""]
    if pasan:
        k = len(pasan)
        v = tabla({n: series[n] for n in pasan}, f["Mkt-RF"], VALIDACION)
        v["pasa"] = [bool(v.at[n, "p bruto"] < 0.05 / k and v.at[n, "neto anual %"] > 0) for n in v.index]
        registro.registrar(id_, "validacion", cerebro.Evidencia(
            p=min(1.0, float(v["p bruto"].min()) * k), exceso=max(float(v["neto anual %"].max()) / 25200, 1e-9),
            variantes=k, potencia=potencia, t=[float(x) for x in v["t"]],
            nota=f"{int(v['pasa'].sum())} de {k} reglas pasan la validación"))
        texto += [f"## Validación ({VALIDACION[0].year}–{VALIDACION[1].year}), umbral p < {0.05 / k:.4f}", "", md(v), ""]
    else:
        texto += ["La validación no se abre: ninguna regla pasó el diseño.", ""]
    h.documento = f"investigacion/{id_.replace('-', '')}_resultados.md"
    registro.guardar()
    (RAIZ / h.documento).write_text("\n".join(texto), encoding="utf-8")
    explicador.SALIDA.write_text(explicador.explicar(registro), encoding="utf-8")
    try:
        from herramientas import decidir
        decidir.main()
    except FileNotFoundError:
        pass
    return f"{id_}: {h.estado}, probabilidad {100 * cerebro.probabilidad(h):.1f} %, mejor t {np.max(d['t']):.2f}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(correr(sys.argv[1], sys.argv[2]))
