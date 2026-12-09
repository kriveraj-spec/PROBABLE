"""Pruebas de estrés: ¿cuánto perdería la cuenta del agente si se repitiera una crisis?

Para cada crisis, el pronóstico de SPY se calibra **solo con datos anteriores** a la crisis (fuera de
muestra). El agente decide cada día como en vivo: tamaño por riesgo y freno por colas, que arranca
sin memoria. Se compara con mantener SPY. Simulación, sin dinero real.
Uso: uv run python -m herramientas.estres"""

import sys

import pandas as pd

from herramientas.lab4 import RAIZ
from probable import cuenta, freno, stooq
from probable import pronostico as pn
from probable.lab7 import fred

CRISIS = {"Crisis financiera 2008": ("2008-09-01", "2009-03-31"),
          "Covid 2020": ("2020-02-01", "2020-06-30"),
          "Inflación y tasas 2022": ("2022-01-01", "2022-12-31")}
H = pn.H


def diario_crisis(cierre: pd.Series, vix: pd.Series, inicio: str, fin: str, con_freno: bool) -> list[dict]:
    t = pn.tabla_z(cierre, vix, H)
    z = t.loc[: pd.Timestamp(inicio) - pd.Timedelta(days=1), "z"].to_numpy()
    dias = [d for d in cierre.loc[inicio:fin].index if d in vix.index]
    diario: list[dict] = []
    for i, d in enumerate(dias):
        for q in diario:  # califica lo que ya venció (5 sesiones)
            j = dias.index(pd.Timestamp(q["fecha"]))
            if "resultado" not in q and j + H <= i:
                q["resultado"] = pn.calificar(q, float(cierre.at[dias[j + H]]))
        p = pn.pronosticar(z, float(vix.at[d]), float(cierre.at[d]), str(d.date()), "SPY").dict()
        if con_freno:
            p["tamano"] *= freno.estado([q for q in diario if "resultado" in q])["factor"]
        diario.append(p)
    return diario


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cierre, vix = stooq.leer("SPY")["cierre"], fred("VIXCLS")
    filas = []
    for nombre, (a, b) in CRISIS.items():
        cierres = cierre.loc[a:b].to_frame("SPY")
        for etiqueta, diario, politica in (
                ("mantener SPY", [], cuenta.politica_mantener),
                ("agente: tamaño por riesgo", diario_crisis(cierre, vix, a, b, False), cuenta.politica_tamano),
                ("agente: tamaño + freno", diario_crisis(cierre, vix, a, b, True), cuenta.politica_tamano)):
            if not diario:  # mantener: un pronóstico ficticio por día para que la política se ejecute
                diario = [{"fecha": str(d.date()), "activo": "SPY"} for d in cierres.index]
            r = cuenta.simular(cierres, diario, politica)
            semana = r["valor"].pct_change(H).min()
            filas.append({"crisis": nombre, "cuenta": etiqueta, "resultado": r["valor"].iloc[-1] / cuenta.CAPITAL - 1,
                          "peor_caida": float((r["valor"] / r["valor"].cummax() - 1).min()),
                          "peor_semana": float(semana), "exposicion": float(r["exposicion"].mean())})
    t = pd.DataFrame(filas)
    pct = lambda x: f"{100 * x:+.1f} %"
    texto = ["# Pruebas de estrés del agente", "",
             ("Generado por `herramientas/estres.py`. SPY con 10 000 USD simulados; pronóstico calibrado solo con datos "
             "anteriores a cada crisis; decisión al cierre y ejecución al cierre siguiente, costo 0,05 %."), "",
             "| Crisis | Cuenta | Resultado | Peor caída | Peor semana | Exposición media |", "|---|---|---:|---:|---:|---:|"]
    texto += [f"| {x.crisis} | {x.cuenta} | {pct(x.resultado)} | {pct(x.peor_caida)} | {pct(x.peor_semana)} | "
              f"{100 * x.exposicion:.0f} % |" for x in t.itertuples()]
    (RAIZ / "coordinacion" / "contexto" / "estres.md").write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("\n".join(texto))
    return t


if __name__ == "__main__":
    main()
