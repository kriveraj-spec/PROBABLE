"""cerebro-v1 (LAB-59) y cerebro-v2 autocalibrado (LAB-60) en vivo: en cada corrida intradía vuelve a recorrer las velas vigiladas desde lo aprendido en
2016–2024, aprende de cada plazo vencido y anota las decisiones nuevas (esperar o sube/baja con plazo, ventaja
esperada, inclinación y porqué). No manda órdenes ni toca la cuenta paper.

  uv run python -m herramientas.cerebro_vivo [--registrar]"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

from herramientas.autoaprendiz_vivo import RASGOS_NOTICIAS, _leer, rasgos
from herramientas.lab4 import RAIZ
from probable import cerebro_integrado as cb
from probable import errores, intradia

PESOS = RAIZ / "calibraciones" / "lab59_cerebro.json"
PESOS2 = RAIZ / "calibraciones" / "lab60_cerebro.json"
PESOS3 = RAIZ / "calibraciones" / "lab61_cerebro.json"
VERSIONES = {cb.VERSION: PESOS, cb.VERSION2: PESOS2, cb.VERSION3: PESOS3}
LABS = {cb.VERSION: "LAB-59", cb.VERSION2: "LAB-60", cb.VERSION3: "LAB-61"}
DECISIONES = RAIZ / "salidas" / "cerebro_decisiones.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Cerebro.md"
ENTRADA = "2026-12-17"
TOLERANCIA = pd.Timedelta(minutes=30)
MIN_VOL = 3


def inicial(version: str = cb.VERSION) -> tuple[cb.Cerebro, str]:
    ruta = VERSIONES[version]
    if ruta.exists():
        d = json.loads(ruta.read_text(encoding="utf-8"))
        if d.get("nombres") == cb.RASGOS:
            return cb.Cerebro.de_dict(d), "lo aprendido en 2016–2024"
    return cb.Cerebro(version=version), "sin experiencia previa"


def correr(x: pd.DataFrame, c: cb.Cerebro, previas: list[dict], ahora: pd.Timestamp) -> tuple[pd.DataFrame, list[dict]]:
    if x.empty:
        return x, []
    d = cb.recorrer(x, c)
    x = pd.concat([x, d], axis=1)
    hechas = {(v["activo"], pd.Timestamp(v["inicio"]).value) for v in previas}
    plazo = (x.decision <= ahora) & (ahora <= x.decision + TOLERANCIA) & (x.fecha.astype(str) >= ENTRADA)
    nuevas = []
    for _, f in x.loc[plazo].iterrows():
        if (f.activo, f.inicio.value) in hechas:
            continue
        nuevas.append({"autor": c.version, "activo": f.activo, "inicio": f.inicio.isoformat(), "plazo": f.plazo,
                       "dir": int(f.dir), "explora": bool(f.explora), "esperado_pb": round(float(f.esperado_pb), 2),
                       "p_sube_2h": round(float(f.p_sube_2h), 4), "porque": f.porque, "hecho_en": ahora.isoformat()})
    return x, nuevas


def calificar(decisiones: list[dict], x: pd.DataFrame) -> pd.DataFrame:
    if not decisiones or x.empty:
        return pd.DataFrame()
    v = pd.DataFrame(decisiones)
    v["inicio"] = pd.to_datetime(v.inicio, utc=True).dt.tz_convert(intradia.ZONA)
    v = v.loc[pd.to_datetime(v.hecho_en, utc=True) <= v.inicio + intradia.VELA + TOLERANCIA]
    cols = ["fecha", "spy_ap"] + [f"R_{k}" for k in cb.PLAZOS]
    v = v.join(x.set_index(["activo", "inicio"])[cols], on=["activo", "inicio"])
    v["R"] = np.nan
    for k in cb.PLAZOS:
        m = v.plazo == k
        v.loc[m, "R"] = v.loc[m, f"R_{k}"]
    v["R2"] = v["R_2 h"]
    v["costo"] = v.activo.map(intradia.costo_ida_vuelta)
    return v


def informe(v: pd.DataFrame, c: cb.Cerebro, origen: str, ahora: pd.Timestamp) -> str:
    hora = ahora.tz_convert(intradia.ZONA)
    v = v.loc[v.autor == c.version] if "autor" in v else v
    extra = []
    if c.autocalibra:
        extra = [("Se autocalibra: solo entra en un plazo cuando ya demostró que su predicción se cumple (β, parte de la "
                 "predicción que se cumple de verdad; límite bajo > 0)."), "",
                 "| Plazo | β | Límite bajo |", "|---|---|---|",
                 *[f"| {k} | {c.calibracion(k)[1]:+.3f} | {c.calibracion(k)[2]:+.3f} |" for k in cb.PLAZOS], ""]
    if c.jurado:
        extra += ["Jurado de rasgos: solo votan los que ya demostraron acertar en ese plazo.", "",
                  *[f"- {k}: " + ("; ".join(cb.nombre(c.nombres[j]) for j in np.flatnonzero(c.veredicto(k)[1] > 0)) or "nadie")
                    for k in cb.PLAZOS], ""]
    lin = [f"## {c.version} ({LABS[c.version]})", "",
           (f"Generado {hora:%Y-%m-%d %H:%M} NY por `herramientas/cerebro_vivo.py`. Mira {len(cb.RASGOS)} cosas a la vez "
            "(gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o "
            "sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con " + origen + " y sigue aprendiendo "
            "de cada plazo que vence. Solo simulación: no opera."), "", *extra]
    if v.empty:
        return "\n".join([*lin, "Sin decisiones todavía."])
    hoy = v.loc[v.inicio.dt.date == hora.date()].sort_values("inicio").tail(40)
    lin += ["### Últimas decisiones", "", "| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |",
            "|---|---|---|---|---|---|---|"]
    for f in hoy.itertuples():
        que = "esperar" if f.dir == 0 else ("SUBE" if f.dir > 0 else "BAJA") + (" (explora)" if f.explora else "")
        lin.append(f"| {(f.inicio + intradia.VELA):%H:%M} | {f.activo} | {que} | {f.plazo} | {f.esperado_pb:+.1f} | "
                   f"{100 * f.p_sube_2h:.0f} % | {f.porque} |")
    a = v.loc[(v.dir != 0) & v.R.notna()]
    lin += ["", f"### Resultado de lo que ya venció ({len(v)} decisiones; esperó el {100 * (v.dir == 0).mean():.0f} %)", ""]
    if a.empty:
        lin.append("Todavía no vence ninguna apuesta.")
    else:
        a = a.assign(neto=a.dir * a.R - a.costo, bien=a.dir * a.R > 0)
        lin += ["| Plazo | Apuestas | Acierto | Neto (pb) |", "|---|---|---|---|",
                *[f"| {k} | {len(g)} | {100 * g.bien.mean():.0f} % | {1e4 * g.neto.mean():+.1f} |" for k, g in a.groupby("plazo")], ""]
        q = a.assign(r=a.R, contexto=np.where(a.spy_ap > 0, "SPY sube en el día", "SPY baja en el día"))
        lin.append(errores.texto(errores.diagnosticar(q), "Diagnóstico automático"))
    i = v.loc[v.R2.notna()]
    if len(i):
        lin += ["", (f"Inclinación a 2 h (siempre la da, aunque espere): acierta {100 * ((i.p_sube_2h > 0.5) == (i.R2 > 0)).mean():.0f} % "
                     f"en {len(i)} casos.")]
    return "\n".join(lin) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    registrar = "--registrar" in sys.argv
    from herramientas.intradia_vivo import ACCIONES, descargar
    ahora = pd.Timestamp.now(tz="UTC")
    try:
        barras = descargar()
    except ValueError:
        barras = pd.DataFrame()
    previas = _leer(DECISIONES)
    base = pd.DataFrame()
    if not barras.empty:
        barras = barras.loc[barras.symbol.isin(ACCIONES)]
        r = rasgos(barras, _leer(RASGOS_NOTICIAS))
        if not r.empty:
            base = cb.preparar(r, cb.diario(barras), MIN_VOL)
    partes = ["# Cerebro integrado", "", ("Un solo cerebro que junta el gráfico y todo lo demás y decide esperar o entrar "
              "con plazo. Dos versiones compiten: v1 (LAB-59) y v2, que se autocalibra (LAB-60)."), ""]
    for version in VERSIONES:
        c, origen = inicial(version)
        mias = [p for p in previas if p.get("autor", cb.VERSION) == version]
        x, nuevas = correr(base, c, mias, ahora)
        if registrar and nuevas:
            DECISIONES.parent.mkdir(exist_ok=True)
            with DECISIONES.open("a", encoding="utf-8") as h:
                for n in nuevas:
                    h.write(json.dumps(n, ensure_ascii=False, allow_nan=False) + "\n")
                h.flush()
                os.fsync(h.fileno())
        partes.append(informe(calificar(mias + nuevas, x), c, origen, ahora))
        print(f"{version}: {len(nuevas)} decisiones {'guardadas' if registrar else 'propuestas'} "
              f"({sum(n['dir'] != 0 for n in nuevas)} apuestas)")
    RESUMEN.write_text("\n".join(partes), encoding="utf-8")


if __name__ == "__main__":
    main()
