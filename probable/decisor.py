"""Decisor explicado del cerebro (B3 de coordinacion/Plan_cerebro.md).

Junta el registro de hipótesis, el contexto de mercado y el simulador de escenarios, y produce
decisiones con su porqué: contexto, evidencia, probabilidad, incertidumbre, razones y qué la
cambiaría. Separa predicción, decisión simulada y resultado económico (guía de Codex, PR #39).
Nunca produce órdenes: el agente de riesgo (C4) veta todo lo que no esté validado."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from probable import cerebro, contexto, escenarios, riesgo_aprendido

VERSION = "decisor-1"
DECISIONES = Path(__file__).resolve().parents[1] / "coordinacion" / "contexto" / "decisiones.jsonl"


@dataclass
class Decision:
    datos_hasta: str
    asunto: str
    decision: str
    contexto: dict
    evidencia: dict
    probabilidad: float | None
    incertidumbre: dict
    razones: list[str] = field(default_factory=list)
    que_la_cambiaria: list[str] = field(default_factory=list)
    # Separación pedida por Codex (Guia_cerebro_LAB12.md): qué se predice, qué se decide en la
    # simulación y qué resultado económico respalda o no la decisión. Nunca se mezclan.
    prediccion: str = ""
    decision_simulada: str = ""
    resultado_economico: str = ""
    horizonte: str = ""
    version: str = VERSION
    cobertura: str = ""
    motivo_abstencion: str = ""
    proxima_revision: str = ""


def _contexto(ind: pd.DataFrame, reg: pd.DataFrame, t: pd.Period) -> dict:
    return {"régimen": reg.at[t, "regimen"], "volatilidad anual %": round(100 * ind.at[t, "vol"], 1),
            "distancia a la media de 10 meses %": round(100 * ind.at[t, "tendencia_dist"], 1),
            "curva 10a−3m (pp)": round(float(ind.at[t, "term"]), 2),
            "caída desde el máximo %": round(100 * ind.at[t, "caida"], 1)}


def riesgo_de_mercado(ind: pd.DataFrame, reg: pd.DataFrame, t: pd.Period) -> Decision:
    pasado = ind.loc[ind.index <= t - 1]
    sim = escenarios.simular(pasado["sig_1m"], pasado["vol"], float(ind.at[t, "vol"]), semilla=t.ordinal)
    base = escenarios.simular(pasado["sig_1m"], pasado["vol"], None, semilla=t.ordinal)
    r, rb = escenarios.resumen(sim), escenarios.resumen(base)
    ctx = _contexto(ind, reg, t)
    alto = r["P(caída) %"] > 1.25 * rb["P(caída) %"]
    razones = [(f"Con la volatilidad de este mes ({ctx['volatilidad anual %']} % anual), {escenarios.N_SIM:,} escenarios "
               f"dan un intervalo 5–95 % de {r['p5 %']:.1f} % a {r['p95 %']:.1f} % para el exceso del próximo mes."),
               f"Probabilidad de caer más de 5 %: {r['P(caída) %']:.1f} % (en un mes típico: {rb['P(caída) %']:.1f} %).",
               ("El centro de los escenarios es la media histórica: el contexto no anticipa la dirección (lección L6), "
               "así que P(sube) no es una señal.")]
    segunda = riesgo_aprendido.evidencia(ind, t)
    if segunda.get("estado") == "experimental":
        razones.append(f"Segunda opinión (logística progresiva de Codex): P(caída) {100 * segunda['probabilidad de caída']:.1f} %. "
                       "Ambos modelos superan a la frecuencia histórica en 1970–2024 (coordinacion/Revision_PR49.md).")
    return Decision(
        datos_hasta=str(t), asunto="Riesgo del mercado de EE. UU. el próximo mes",
        decision="riesgo elevado: reducir el tamaño de cualquier exposición simulada" if alto
        else "riesgo normal o bajo: tamaño habitual", contexto=ctx,
        evidencia={"validación del simulador": "cobertura 5–95 % de 91 % (1970–2024)",
                   "documento": "coordinacion/contexto/escenarios_validacion.md",
                   "modelo progresivo de caída": segunda},
        probabilidad=None, incertidumbre={k: round(v, 2) for k, v in r.items()}, razones=razones,
        que_la_cambiaria=["Un cambio de volatilidad del mes", "Que la cobertura del simulador se degrade en la vigilancia"])


def hipotesis(h: cerebro.Hipotesis, t: pd.Period) -> Decision:
    fases = {f: {"p": round(e.p, 4), "supera": e.supera(), "variantes": e.variantes} for f, e in h.fases.items()}
    p = cerebro.probabilidad(h)
    d = cerebro.decision(h)
    estado = h.estado
    razones = [f"Estado: {estado}."]
    if estado.startswith("descartada"):
        f = estado.removeprefix("descartada_")
        razones.append(f"No superó la fase de {f} (p = {h.fases[f].p:.3g} frente al umbral {h.fases[f].umbral:.3g}).")
        cambia = ["Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos",
                  "Solo una hipótesis nueva, pre-registrada con otra información o mecanismo"]
    elif estado == "validada":
        razones.append("Superó todas las fases pre-registradas.")
        cambia = ["Una degradación en la vigilancia en vivo simulada"]
    else:
        razones.append("Falta evidencia de las fases siguientes.")
        cambia = ["El resultado de la siguiente fase pre-registrada"]
    razones.append(f"Probabilidad prudente de ventaja real tras costos: {100 * p:.1f} % (previa escéptica {100 * cerebro.PREVIA:.0f} %).")
    return Decision(datos_hasta=str(t), asunto=f"{h.id}: {h.descripcion}", decision=d,
                    contexto={"familia": h.familia, "información": h.informacion, "frecuencia": h.frecuencia},
                    evidencia={"fases": fases, "documento": h.documento}, probabilidad=round(p, 4),
                    incertidumbre={"fases completadas": len(h.fases)}, razones=razones, que_la_cambiaria=cambia)


def operar(registro: cerebro.Registro, t: pd.Period) -> Decision:
    validas = [h.id for h in registro.hipotesis.values() if cerebro.decision(h) == "vigilar en simulación"]
    return Decision(
        datos_hasta=str(t), asunto="¿Operar alguna señal propia (en simulación)?",
        decision=f"vigilar en simulación: {', '.join(validas)}" if validas else "no operar",
        contexto={"hipótesis registradas": len(registro.hipotesis), "variantes probadas": registro.variantes_totales()},
        evidencia={"veredicto del registro": registro.veredicto()}, probabilidad=None,
        incertidumbre={"umbral de la próxima prueba final": round(registro.umbral_siguiente_final(), 4)},
        razones=["Ninguna hipótesis superó diseño y validación fuera de muestra." if not validas
                 else "Hay hipótesis validadas; solo se vigilan en simulación.",
                 "El agente de riesgo (C4) veta cualquier orden sin ventaja validada (regla L9)."],
        que_la_cambiaria=["Una hipótesis que pase validación y prueba final pre-registradas"])


def _separar(d: Decision, h: cerebro.Hipotesis | None = None) -> Decision:
    """Rellena predicción, decisión simulada y resultado económico sin mezclarlos."""
    siguiente = pd.Period(d.datos_hasta, "M") + 1
    d.proxima_revision = (f"al cierre de {siguiente} o cuando cambie el registro" if siguiente < pd.Period("2025-01", "M")
                          else "con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), "
                               "o cuando cambie el registro")
    if h is None and d.asunto.startswith("Riesgo"):
        d.prediccion = (f"Distribución del exceso del próximo mes: intervalo 5–95 % de {d.incertidumbre['p5 %']} % "
                        f"a {d.incertidumbre['p95 %']} %; P(caída > 5 %) {d.incertidumbre['P(caída) %']} %. "
                        "No predice dirección.")
        d.decision_simulada = d.decision
        d.resultado_economico = "No aplica: es una medida de riesgo, no una estrategia con P&L."
        d.horizonte, d.cobertura = "1 mes", "mercado de EE. UU. (French), 1927–2024; intervalo validado al 91 % en 1970–2024"
    elif h is None:
        d.prediccion = "Ninguna señal propia tiene predicción validada."
        d.decision_simulada = d.decision
        d.resultado_economico = "Sin P&L: no hay posiciones simuladas abiertas."
        d.horizonte, d.cobertura = "todas las hipótesis", f"{d.contexto['hipótesis registradas']} hipótesis registradas"
        d.motivo_abstencion = "sin ventaja demostrada" if d.decision == "no operar" else ""
    else:
        ult = list(h.fases.values())[-1] if h.fases else None
        d.prediccion = f"t de la última fase {ult.t[0]:.2f}" if ult and ult.t else "sin evaluación"
        d.decision_simulada = "ninguna posición: el agente de riesgo la veta" if d.decision != "vigilar en simulación"             else "posiciones solo en simulación, vigiladas"
        d.resultado_economico = (f"exceso medio a igual riesgo frente al mercado: {ult.exceso:.5f} por periodo "
                                 f"(p = {ult.p:.3g})") if ult else "sin resultado"
        d.horizonte, d.cobertura = h.frecuencia, h.informacion
        d.motivo_abstencion = "" if d.decision == "vigilar en simulación" else f"estado {h.estado}"
    return d


def decidir(registro: cerebro.Registro | None = None, ind: pd.DataFrame | None = None) -> list[Decision]:
    registro = registro or cerebro.Registro.cargar()
    ind = contexto.indicadores() if ind is None else ind
    reg = contexto.regimenes(ind)
    t = reg["regimen"].dropna().index[-1]
    return [_separar(operar(registro, t)), _separar(riesgo_de_mercado(ind, reg, t)),
            *[_separar(hipotesis(h, t), h) for h in registro.hipotesis.values()]]


def guardar(decisiones: list[Decision], ruta: Path = DECISIONES) -> int:
    """Agrega al registro de decisiones (solo agregar) las que cambian respecto a la última de su asunto."""
    previas: dict[str, dict] = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if linea.strip():
                d = json.loads(linea)
                previas[d["asunto"]] = d
    nuevas = [d for d in decisiones
              if previas.get(d.asunto, {}).get("decision") != d.decision
              or previas.get(d.asunto, {}).get("datos_hasta") != d.datos_hasta]
    with ruta.open("a", encoding="utf-8") as f:
        for d in nuevas:
            f.write(json.dumps(asdict(d), ensure_ascii=False, default=str) + "\n")
    return len(nuevas)


def explicar(decisiones: list[Decision]) -> str:
    lineas = [f"# Decisiones del cerebro (datos hasta {decisiones[0].datos_hasta})", "",
              ("Generado por `herramientas/decidir.py`. Cada decisión dice qué se decidió, con qué contexto y evidencia, "
              "con qué probabilidad e incertidumbre, por qué, y qué la cambiaría. Historial completo en `decisiones.jsonl`."), ""]
    for d in decisiones:
        lineas += [f"## {d.asunto}", "", f"**Decisión: {d.decision}.**", "",
                   f"- Predicción: {d.prediccion}", f"- Decisión simulada: {d.decision_simulada}",
                   f"- Resultado económico: {d.resultado_economico}",
                   f"- Horizonte: {d.horizonte}. Cobertura: {d.cobertura}. Versión: {d.version}."
                   + (f" Motivo de abstención: {d.motivo_abstencion}." if d.motivo_abstencion else "")
                   + f" Próxima revisión: {d.proxima_revision}.", ""]
        lineas += [f"- {r}" for r in d.razones]
        if d.incertidumbre:
            lineas.append("- Incertidumbre: " + "; ".join(f"{k} {v}" for k, v in d.incertidumbre.items()) + ".")
        lineas.append("- Contexto: " + "; ".join(f"{k} {v}" for k, v in d.contexto.items()) + ".")
        lineas.append("- Qué la cambiaría: " + "; ".join(d.que_la_cambiaria) + ".")
        lineas.append("")
    return "\n".join(lineas)
