"""Autoaprendiz en vivo (LAB-54): el modelo propio de PROBABLE dice «sube» o «baja» en cada decisión del día y
aprende solo de cada ventana que vence. Protocolo en investigacion/LAB54.md.

Cada corrida (nube, :05 y :35 de cada hora de mercado):
1. Descarga las velas de 15 min desde el 2026-12-09 (con volumen) y calcula los rasgos de `probable.velas`.
2. Arranca con los pesos aprendidos hasta 2024 (LAB-54) y vuelve a recorrer el vivo en orden de reloj: cada ventana
   vencida corrige los pesos; cada decisión usa solo lo aprendido antes. Así el estado es reproducible.
3. Con `--registrar`, guarda con su hora los votos de las decisiones cuyo plazo sigue abierto (hasta 30 min tras el
   cierre de la vela de decisión) en `salidas/apuestas_autoaprendiz.jsonl`. La liga los califica.
4. Escribe `coordinacion/Autoaprendiz.md`: qué dice hoy, cómo va y en qué tipo de situación se equivoca.

No manda órdenes ni toca la cuenta paper. Uso: uv run python -m herramientas.autoaprendiz_vivo [--registrar]"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import autoaprendiz as aa
from probable import calendario, errores, graficos, intradia, velas
from probable import explorador as ex

AUTOR = aa.VERSION
# Cada versión vota con su propio nombre y arranca con los pesos de su laboratorio. v1 queda como se pre-registró
# (LAB-54, falló: perseguía el ruido); v2 (LAB-55) aprende de forma más lenta y por lotes.
PESOS_VERSION = {"autoaprendiz-v1": RAIZ / "calibraciones" / "lab54_autoaprendiz.json",
                 "autoaprendiz-v2": RAIZ / "calibraciones" / "lab55_autoaprendiz.json",
                 "autoaprendiz-v3": RAIZ / "calibraciones" / "lab56_autoaprendiz.json"}
# v3 ve además el análisis técnico de gráficos (LAB-56).
NOMBRES_VERSION = {"autoaprendiz-v1": velas.TODOS, "autoaprendiz-v2": velas.TODOS,
                   "autoaprendiz-v3": velas.TODOS + graficos.RASGOS}
# Regla de figuras del manual (LAB-56): vota solo cuando aparece una figura; si no, pasa.
CHARTISTA = "chartista-v1"
EXPLORADOR = ex.VERSION  # LAB-57: arriesga con ideas nuevas (Thompson) y aprende de todas
EXPLORADOR2 = "explorador-v2"  # LAB-58: aprende del diagnóstico (costos, rachas de suerte, condición) y de la memoria de errores
ESTADO_EXPLORADOR = RAIZ / "calibraciones" / "lab57_explorador.json"
ESTADOS_EXPLORADOR = {EXPLORADOR: ESTADO_EXPLORADOR, EXPLORADOR2: RAIZ / "calibraciones" / "lab58_explorador.json"}
AUTORES = [*PESOS_VERSION, CHARTISTA, EXPLORADOR, EXPLORADOR2]


def vivos() -> list[str]:
    """Versiones que votan: v1 por pre-registro; v2 y v3 solo si su laboratorio dio un Brier no peor que la tasa base
    (requisito de LAB-55/56, marcado como «sensato» en sus pesos). Sin pesos, no votan."""
    out = []
    for v, ruta in PESOS_VERSION.items():
        if not ruta.exists():
            continue
        d = json.loads(ruta.read_text(encoding="utf-8"))
        if (d.get("sensato", v == AUTOR) is True and d.get("version", AUTOR) == v
                and d.get("nombres") == NOMBRES_VERSION[v]):
            out.append(v)
    return out
VOTOS = RAIZ / "salidas" / "apuestas_autoaprendiz.jsonl"
ESTADO = RAIZ / "salidas" / "autoaprendiz_estado.json"
RESUMEN = RAIZ / "coordinacion" / "Autoaprendiz.md"
RASGOS_NOTICIAS = RAIZ / "salidas" / "rasgos_noticias.jsonl"
ENTRADA = "2026-12-17"  # primera sesión con votos que cuentan (tras el pre-registro)
TOLERANCIA = pd.Timedelta(minutes=30)  # igual que la liga (LAB-42)


def _leer(ruta) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def modelo_inicial(version: str = AUTOR) -> tuple[aa.Autoaprendiz, str]:
    ruta = PESOS_VERSION[version]
    if ruta.exists():
        d = json.loads(ruta.read_text(encoding="utf-8"))
        if d.get("nombres") == NOMBRES_VERSION[version] and d.get("version", aa.VERSION) == version:
            return aa.Autoaprendiz.de_dict(d), f"pesos aprendidos en 2016–2024 ({ruta.name})"
    return aa.Autoaprendiz(NOMBRES_VERSION[version], version), "sin pesos previos (empieza desde cero)"


def rasgos(barras: pd.DataFrame, noticias: list[dict], fed: set | None = None) -> pd.DataFrame:
    """Rasgos de todas las acciones/ETF del vivo, con el puntaje de noticias leídas antes de cada decisión."""
    if barras.empty:
        return pd.DataFrame()
    grupos = [(str(a), b) for a, b in barras.groupby("symbol") if "/" not in str(a)]
    if not grupos:
        return pd.DataFrame()
    fed = fed if fed is not None else set(calendario.FOMC) | set(calendario.proximas())
    x = velas.con_mercado(pd.concat([velas.rasgos_activo(b, a) for a, b in grupos], ignore_index=True), fed=fed)
    g = pd.concat([graficos.rasgos(b, a) for a, b in grupos], ignore_index=True)
    x = x.merge(g, on=["activo", "inicio"], how="left")
    x[graficos.RASGOS] = x[graficos.RASGOS].fillna(0.0)
    x = x.sort_values(["decision", "activo"]).reset_index(drop=True)
    if noticias:
        from herramientas.forzado import puntaje_noticias
        x["noticias"] = puntaje_noticias(x, noticias).clip(-velas.TOPE, velas.TOPE).to_numpy()
    return x


def correr(x: pd.DataFrame, modelo: aa.Autoaprendiz, previas: list[dict], ahora: pd.Timestamp) -> tuple[pd.DataFrame, list[dict]]:
    """P(sube) de cada decisión, aprendiendo en orden de reloj, y los votos nuevos dentro de plazo."""
    if x.empty:
        return x, []
    x = x.assign(p=aa.recorrer(x, modelo))
    x["dir"] = np.where(x.p >= 0.5, 1, -1)
    autor = modelo.version
    hechos = {(v["activo"], pd.Timestamp(v["inicio"]).value) for v in previas if v.get("autor") == autor}
    plazo = (x.decision <= ahora) & (ahora <= x.decision + TOLERANCIA) & (x.fecha >= ENTRADA)
    nuevas = []
    for _, f in x.loc[plazo].iterrows():
        if (f.activo, f.inicio.value) in hechos:
            continue
        nuevas.append({"autor": autor, "version": autor, "inicio": f.inicio.isoformat(), "activo": f.activo,
                       "dir": int(f.dir), "p": round(float(f.p), 4), "hecho_en": ahora.isoformat(),
                       "rasgos": {k: round(float(f[k]), 3) for k in modelo.nombres if not k.startswith("f")}})
    return x, nuevas


def correr_chartista(x: pd.DataFrame, previas: list[dict], ahora: pd.Timestamp) -> list[dict]:
    """Votos de chartista-v1 dentro de plazo (solo cuando aparece una figura del manual)."""
    if x.empty:
        return []
    x = x.assign(dir=graficos.chartista(x))
    hechos = {(v["activo"], pd.Timestamp(v["inicio"]).value) for v in previas if v.get("autor") == CHARTISTA}
    plazo = (x.decision <= ahora) & (ahora <= x.decision + TOLERANCIA) & (x.fecha >= ENTRADA) & (x.dir != 0)
    figuras = {n: np.asarray(f(x), float) for n, f in graficos.REGLAS.items()}
    nuevas = []
    for k in np.flatnonzero(plazo.to_numpy()):
        f = x.iloc[k]
        if (f.activo, f.inicio.value) in hechos:
            continue
        porque = next((n for n, v in figuras.items() if v[k] != 0 and np.sign(v[k]) == f.dir), "")
        nuevas.append({"autor": CHARTISTA, "version": CHARTISTA, "inicio": f.inicio.isoformat(), "activo": f.activo,
                       "dir": int(f.dir), "porque": porque, "hecho_en": ahora.isoformat()})
    return nuevas


def diagnostico(v: pd.DataFrame, titulo: str) -> str:
    """Por qué pierde (probable/errores.py), con la condición del mercado de cada voto si se conoce."""
    if v.empty:
        return errores.texto({}, titulo)
    v = v.assign(costo=v.activo.map(intradia.costo_ida_vuelta))
    if "spy_ap" in v:
        v["contexto"] = np.where(v.spy_ap > 0, "SPY sube en el día", "SPY baja en el día")
    return "\n" + errores.texto(errores.diagnosticar(v), titulo) + "\n"


def explorador_inicial(version: str = EXPLORADOR) -> tuple[ex.Explorador, str]:
    """v2 arranca además con la memoria de errores vigente (lo que ya falló empieza con desconfianza)."""
    cic = errores.cicatrices() if version != EXPLORADOR else None
    ruta = ESTADOS_EXPLORADOR[version]
    if ruta.exists():
        d = json.loads(ruta.read_text(encoding="utf-8"))
        if d.get("nombres") == ex.BASE and d.get("version") == version:
            e = ex.Explorador.de_dict(d)
            if cic is not None:
                e.cicatriz = cic
            return e, f"lo aprendido en 2016–2024 ({ruta.name})"
    return ex.Explorador(version=version, cicatriz=cic), "sin experiencia previa (empieza desde cero)"


def correr_explorador(x: pd.DataFrame, e: ex.Explorador, previas: list[dict], ahora: pd.Timestamp
                      ) -> tuple[pd.DataFrame, list[dict]]:
    """Votos de explorador-v1 dentro de plazo. Guarda la idea elegida y P(sube) para el Brier de la liga."""
    if x.empty:
        return x, []
    x = pd.concat([x, ex.recorrer(x, e)], axis=1)
    autor = e.version
    hechos = {(v["activo"], pd.Timestamp(v["inicio"]).value) for v in previas if v.get("autor") == autor}
    plazo = (x.decision <= ahora) & (ahora <= x.decision + TOLERANCIA) & (x.fecha >= ENTRADA) & (x.dir != 0)
    nuevas = []
    for _, f in x.loc[plazo].iterrows():
        if (f.activo, f.inicio.value) in hechos:
            continue
        p_sube = f.p if f.dir > 0 else 1 - f.p
        nuevas.append({"autor": autor, "version": autor, "inicio": f.inicio.isoformat(), "activo": f.activo,
                       "dir": int(f.dir), "p": round(float(p_sube), 4), "idea": f.idea, "hecho_en": ahora.isoformat()})
    return x, nuevas


def _ahora() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC")


def anotar(votos: list[dict], ruta=None) -> list[dict]:
    """Sella la emisión al guardar, tras descargar y calcular. No anticipa ni rescata votos."""
    if not votos:
        return []
    destino = ruta if ruta is not None else VOTOS
    destino.parent.mkdir(exist_ok=True)
    escritos = []
    with destino.open("a", encoding="utf-8") as f:
        for v in votos:
            cierre = pd.Timestamp(v["inicio"]) + intradia.VELA
            sello = _ahora()
            if not max(cierre, pd.Timestamp(v["hecho_en"])) <= sello <= cierre + TOLERANCIA:
                continue
            registro = v | {"hecho_en": sello.isoformat()}
            f.write(json.dumps(registro, ensure_ascii=False, allow_nan=False) + "\n")
            escritos.append(registro)
        f.flush()
        os.fsync(f.fileno())
    return escritos


def calificados(votos: list[dict], x: pd.DataFrame, autor: str = AUTOR) -> pd.DataFrame:
    """Votos guardados a tiempo, unidos a su resultado (rendimiento a 2 h de las velas) y a sus rasgos."""
    if not votos or x.empty:
        return pd.DataFrame()
    v = pd.DataFrame([w for w in votos if w.get("autor") == autor])
    if v.empty:
        return v
    v["inicio"] = pd.to_datetime(v.inicio, utc=True, format="ISO8601").dt.tz_convert(intradia.ZONA)
    sello = pd.to_datetime(v.hecho_en, utc=True, format="ISO8601")
    cierre = v.inicio + intradia.VELA
    v = v.loc[sello.between(cierre, cierre + TOLERANCIA)].drop_duplicates(["activo", "inicio"])
    r = x.set_index(["activo", "inicio"])[[c for c in ("r", "franja", "fecha", "spy_ap") if c in x]]
    v = v.join(r, on=["activo", "inicio"]).dropna(subset=["r"])
    if "p" not in v:
        v["p"] = np.nan
    if "rasgos" not in v:
        v["rasgos"] = [{}] * len(v)
    v["rasgos"] = [d if isinstance(d, dict) else {} for d in v.rasgos]
    for k in ("vrel", "cuerpo", "ap", "noticias"):
        v[k] = [float(d.get(k, 0.0)) for d in v.rasgos]
    v["bien"] = (v.dir * v.r) > 0
    v["extra"] = v.dir * v.r - v.r
    v["neto"] = v.dir * v.r - v.activo.map(intradia.costo_ida_vuelta)
    return v


def _hora(franja: int) -> str:
    m = 9 * 60 + 30 + 15 * (int(franja) + 1)
    return f"{m // 60}:{m % 60:02d}"


def tipos_de_error(v: pd.DataFrame) -> dict[str, pd.Series]:
    """Etiqueta cada voto por la situación en que se dio (para ver dónde se equivoca más)."""
    conf = (v.p - 0.5).abs()
    return {
        "Activo": v.activo,
        "Hora de la decisión (NY)": v.franja.map(_hora),
        "Volumen de la vela": pd.Series(np.select([v.vrel > 0.3, v.vrel < -0.3], ["alto", "bajo"], "normal"), index=v.index),
        "La vela iba a favor del voto": pd.Series(np.where(np.sign(v.cuerpo) == v.dir, "sí", "no"), index=v.index),
        "Día": pd.Series(np.where(v.ap.abs() > 1, "movido", "tranquilo"), index=v.index),
        "Noticias": pd.Series(np.where(v.noticias != 0, "con noticias", "sin noticias"), index=v.index),
        "Confianza": pd.Series(np.select([conf >= 0.05, conf >= 0.02], ["≥55 %", "52–55 %"], "<52 %"), index=v.index),
        "Dijo": pd.Series(np.where(v.dir > 0, "sube", "baja"), index=v.index),
    }


CABECERA = ["# Autoaprendiz: el modelo propio que siempre da dirección y aprende de sus errores", "",
            ("Generado por `herramientas/autoaprendiz_vivo.py` (protocolos `investigacion/LAB54.md` y `LAB55.md`). En cada "
             "decisión (10:15, 10:45, …, 13:45 de Nueva York) dice si cree que el activo **sube o baja** en las 2 horas "
             "siguientes. Cuando la ventana vence, compara lo que dijo con lo que pasó y corrige sus pesos. Son apuestas de "
             "aprendizaje: **no operan la cuenta paper** (simulación)."), ""]


def informe(x: pd.DataFrame, v: pd.DataFrame, modelo: aa.Autoaprendiz, inicio: aa.Autoaprendiz, origen: str,
            ahora: pd.Timestamp) -> str:
    aviso = ([("- Ojo: en 2016–2024 (LAB-54) esta versión acertó menos que una moneda (AUC 0,48): perseguía el ruido. "
               "Sigue en vivo tal como se pre-registró; su espejo («contrario») se mide aparte en la liga.")]
             if modelo.version == "autoaprendiz-v1" else [])
    lineas = [f"## {modelo.version}", "", *aviso,
              f"- Arrancó con {origen}. Ventanas de las que ya aprendió en total: {modelo.n:,} ({modelo.n - inicio.n:,} en vivo).",
              f"- Actualizado: {ahora.tz_convert(intradia.ZONA):%Y-%m-%d %H:%M} NY ({ahora.tz_convert('America/Lima'):%H:%M} Lima).", ""]
    if not x.empty:
        ult = x.loc[x.decision <= ahora]
        if not ult.empty:
            u = ult.loc[ult.decision == ult.decision.max()]
            lineas += [f"### Lo último que dijo (decisión de las {_hora(u.franja.iloc[0])} NY del {u.fecha.iloc[0]:%Y-%m-%d})", "",
                       "| Activo | Dice | P(sube) |", "|---|---|---|",
                       *[f"| {f.activo} | {'sube' if f.dir > 0 else 'baja'} | {100 * f.p:.1f} % |" for f in u.itertuples()], ""]
    lineas += ["### Cómo va (votos guardados a tiempo desde " + ENTRADA + ")", ""]
    if v.empty:
        lineas += ["Todavía no hay votos vencidos que calificar.", ""]
    else:
        lineas += [(f"- {len(v)} votos en {v.fecha.nunique()} sesiones: acertó {100 * v.bien.mean():.1f} %; "
                    f"frente a «siempre sube» {1e4 * v.extra.mean():+.1f} pb por voto; neto de costos {1e4 * v.neto.mean():+.1f} pb."),
                   f"- Brier {float(((v.p - (v.r > 0)) ** 2).mean()):.4f} (moneda 0,25).", "",
                   "### Dónde se equivoca (por tipo de situación)", "",
                   "Con pocas sesiones, estas diferencias pueden ser azar; sirven para ver patrones, no para cambiar reglas.", ""]
        for nombre, grupo in tipos_de_error(v).items():
            g = v.groupby(grupo)
            tab = pd.DataFrame({"n": g.size(), "acierto": 100 * g.bien.mean(), "extra": 1e4 * g.extra.mean()})
            lineas += [f"**{nombre}**", "", "| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |", "|---|---|---|---|",
                       *[f"| {k} | {int(r.n)} | {r.acierto:.0f} % | {r.extra:+.1f} |" for k, r in tab.iterrows()], ""]
    p0, p1 = inicio.pesos(), modelo.pesos()
    fuerza = p1.reindex(p1.abs().sort_values(ascending=False).index)[:8]
    cambio = (p1 - p0).reindex((p1 - p0).abs().sort_values(ascending=False).index)[:6]
    lineas += ["### Lo que cree hoy (los 8 rasgos que más pesan)", "",
               "Positivo: cuando ese rasgo sube, cree más en «sube». Negativo: cree más en «baja».", "",
               *[f"- {velas.NOMBRES.get(k, k)}: {w:+.3f}" for k, w in fuerza.items()], "",
               "### Lo que más cambió por sus errores en vivo", "",
               *([f"- {velas.NOMBRES.get(k, k)}: {d:+.4f}" for k, d in cambio.items()] if modelo.n > inicio.n
                 else ["- Aún no aprendió nada en vivo."]), ""]
    return "\n".join(lineas)


def informe_chartista(x: pd.DataFrame, v: pd.DataFrame, ahora: pd.Timestamp) -> str:
    lineas = [f"## {CHARTISTA}: figuras del manual (LAB-56)", "",
              ("Vota solo cuando aparece una figura: hombro-cabeza-hombro, doble techo o suelo, ruptura, bandera, "
               "triángulo, Fibonacci, soporte o resistencia, RSI, Bollinger, Gann o línea de tendencia. Cada una "
               "apuesta la dirección que dice el manual."), ""]
    if not x.empty:
        u = x.loc[x.decision <= ahora]
        if not u.empty:
            u = u.loc[u.decision == u.decision.max()].assign(dir=lambda z: graficos.chartista(z))
            fig = {n: np.asarray(f(u), float) for n, f in graficos.REGLAS.items()}
            filas = []
            for k, f in enumerate(u.itertuples()):
                if f.dir != 0:
                    n = next((n for n, val in fig.items() if val[k] != 0 and np.sign(val[k]) == f.dir), "")
                    filas.append(f"| {f.activo} | {'sube' if f.dir > 0 else 'baja'} | {n} |")
            lineas += [f"### Lo que ve ahora (decisión de las {_hora(u.franja.iloc[0])} NY)", ""]
            lineas += (["| Activo | Dice | Figura |", "|---|---|---|", *filas] if filas else ["Ninguna figura a la vista."]) + [""]
    if v.empty:
        lineas += ["Todavía no hay votos vencidos que calificar.", ""]
    else:
        g = v.groupby([w.get("porque", "") for w in v.to_dict("records")])
        lineas += [f"- {len(v)} votos: acertó {100 * v.bien.mean():.1f} %; frente a «siempre sube» {1e4 * v.extra.mean():+.1f} pb.",
                   "", "| Figura | Votos | Acierto | Frente a «siempre sube» (pb) |", "|---|---|---|---|",
                   *[f"| {k} | {len(s)} | {100 * s.bien.mean():.0f} % | {1e4 * s.extra.mean():+.1f} |" for k, s in g], ""]
    return "\n".join(lineas)


def informe_explorador(v: pd.DataFrame, e: ex.Explorador, origen: str, ahora: pd.Timestamp) -> str:
    que = ("LAB-58: aprende del diagnóstico y de la memoria de errores" if e.version == EXPLORADOR2
           else "LAB-57: arriesga con ideas nuevas y aprende de todas")
    lineas = ["", f"## {e.version} ({que})", "",
              (f"Punto de partida: {origen}. Lleva {len(e.ideas)} ideas vivas ({e.creadas} mezclas creadas en total) y "
              f"aprendió de {e.n} ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco "
              "probadas salen a menudo y las que aciertan, más. No toca la cuenta paper."), "",
              "Ideas que mejor van (acierto esperado con olvido):", "", "| Idea | Acierto | Datos |", "|---|---|---|",
              *[f"| {f.idea} | {100 * f.acierto:.1f} % | {f.datos:.0f} |" for f in e.ranking(10).itertuples()], ""]
    if not v.empty:
        lineas += [diagnostico(v, "Diagnóstico de sus votos en vivo")]
    if v.empty:
        return "\n".join([*lineas, f"Sin votos calificados aún ({ahora.tz_convert(intradia.ZONA):%Y-%m-%d %H:%M} NY)."])
    g = v.groupby("idea")
    lineas += [(f"Votos en vivo: {len(v)}; acertó {100 * v.bien.mean():.1f} %; frente a «siempre sube» "
               f"{1e4 * v.extra.mean():+.1f} pb; neto {1e4 * v.neto.mean():+.1f} pb."), "",
               "| Idea usada | Votos | Acierto |", "|---|---|---|",
               *[f"| {k} | {len(s)} | {100 * s.bien.mean():.0f} % |" for k, s in sorted(g, key=lambda q: -len(q[1]))[:15]], ""]
    return "\n".join(lineas)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    registrar = "--registrar" in sys.argv
    from herramientas.intradia_vivo import ACCIONES, descargar
    try:
        barras = descargar()
    except ValueError:
        barras = pd.DataFrame()
    if not barras.empty:
        barras = barras.loc[barras.symbol.isin(ACCIONES)]
    base = rasgos(barras, _leer(RASGOS_NOTICIAS))
    ahora = pd.Timestamp.now(tz="UTC")
    previas = _leer(VOTOS)
    partes, estados = list(CABECERA), {}
    for version in reversed(vivos()):  # la más nueva primero en el informe
        modelo, origen = modelo_inicial(version)
        inicio, _ = modelo_inicial(version)
        x, nuevas = correr(base, modelo, previas, ahora)
        if registrar:
            nuevas = anotar(nuevas)
            previas += nuevas
        estados[version] = modelo.a_dict()
        partes.append(informe(x, calificados(previas, x, version), modelo, inicio, origen, ahora))
        partes.append(diagnostico(calificados(previas, x, version), f"Diagnóstico de {version}"))
        print(f"{version}: {len(nuevas)} votos {'guardados' if registrar else 'propuestos'}; aprendió de {modelo.n} ventanas")
    nuevas = correr_chartista(base, previas, ahora)
    if registrar:
        nuevas = anotar(nuevas)
        previas += nuevas
    vc = calificados(previas, base, CHARTISTA)
    partes.append(informe_chartista(base, vc, ahora))
    partes.append(diagnostico(vc, f"Diagnóstico de {CHARTISTA}"))
    print(f"{CHARTISTA}: {len(nuevas)} votos")
    for version in (EXPLORADOR2, EXPLORADOR):
        e, origen = explorador_inicial(version)
        xe, nuevas = correr_explorador(base, e, previas, ahora)
        if registrar:
            nuevas = anotar(nuevas)
            previas += nuevas
        ve = calificados(previas, xe if not xe.empty else base, version)
        if not ve.empty and "idea" not in ve:
            ve["idea"] = ""
        partes.append(informe_explorador(ve, e, origen, ahora))
        estados[version] = e.a_dict()
        print(f"{version}: {len(nuevas)} votos; {len(e.ideas)} ideas")
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estados | {"actualizado": ahora.isoformat()}, ensure_ascii=False), encoding="utf-8")
    RESUMEN.write_text("\n".join(partes), encoding="utf-8")


if __name__ == "__main__":
    main()
