"""Cerebros LAB-59, LAB-60 y LAB-61 en vivo. En cada corrida intradía vuelve a recorrer las velas vigiladas desde lo aprendido en
2016–2024, aprende de cada plazo vencido y anota las decisiones nuevas (esperar o sube/baja con plazo, ventaja
esperada, inclinación y porqué). No manda órdenes ni toca la cuenta paper.

  uv run python -m herramientas.cerebro_vivo [--registrar]"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from herramientas import contraste_cerebro, integral, intradia_vivo
from herramientas.autoaprendiz_vivo import (
    AUTORES,
    RASGOS_NOTICIAS,
    VOTOS,
    _ahora,
    _leer,
    anotar,
    rasgos,
)
from herramientas.lab4 import RAIZ
from probable import cerebro_integrado as cb
from probable import errores, intradia, revision_decision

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
        if (d.get("nombres") != cb.RASGOS or d.get("version") != version
                or d.get("autocalibra", False) != (version in (cb.VERSION2, cb.VERSION3))
                or (version == cb.VERSION3 and "J" not in d)
                or d.get("hasta") != "2024-12-31"):
            raise ValueError(f"Calibración incompatible para {version}")
        return cb.Cerebro.de_dict(d), "lo aprendido en 2016–2024"
    raise FileNotFoundError(f"Sin calibración de {version}. No se publican decisiones sin sus pesos.")


def hasta(x: pd.DataFrame, corte: pd.Timestamp) -> pd.DataFrame:
    """Sella resultados futuros aun si el llamador entregó un panel completo."""
    if corte.tzinfo is None:
        raise ValueError("El corte requiere zona horaria")
    if x.empty:
        return x.copy()
    y = x.loc[x.decision <= corte].copy()
    for k in cb.PLAZOS:
        fin = pd.to_datetime(y[f"fin_{k}"], utc=True)
        y.loc[fin.isna() | (fin > corte), f"R_{k}"] = np.nan
    y["r"] = y["R_2 h"]
    return y


def correr(x: pd.DataFrame, c: cb.Cerebro, previas: list[dict], ahora: pd.Timestamp) -> tuple[pd.DataFrame, list[dict]]:
    x = hasta(x, ahora)
    if x.empty:
        return x, []
    d = cb.recorrer(x, c)
    x = pd.concat([x, d], axis=1)
    hechas = {(v["activo"], pd.Timestamp(v["inicio"]).value) for v in previas
              if v.get("autor", cb.VERSION) == c.version}
    plazo = (x.decision <= ahora) & (ahora <= x.decision + TOLERANCIA) & (x.fecha.astype(str) >= ENTRADA)
    nuevas = []
    for _, f in x.loc[plazo].iterrows():
        if (f.activo, f.inicio.value) in hechas:
            continue
        nuevas.append({"autor": c.version, "activo": f.activo, "inicio": f.inicio.isoformat(), "plazo": f.plazo,
                       "dir": int(f.dir), "explora": bool(f.explora), "esperado_pb": round(float(f.esperado_pb), 2),
                       "p_sube_2h": float(f.p_sube_2h), "porque": f.porque, "hecho_en": ahora.isoformat(),
                       "costo": intradia.costo_ida_vuelta(f.activo)})
        if c.autocalibra:
            nuevas[-1]["alternativas"] = {
                k: {"senal": float(f[f"s_{k}"]), "beta": float(f[f"beta_{k}"]),
                    "limite": float(f[f"limite_{k}"]), "neto_pb": float(f[f"neto_pb_{k}"])}
                for k in cb.PLAZOS
            }
    return x, nuevas


def calificar(decisiones: list[dict], x: pd.DataFrame, corte: pd.Timestamp | None = None) -> pd.DataFrame:
    if not decisiones or x.empty:
        return pd.DataFrame()
    if corte is not None:
        x = hasta(x, corte)
    v = pd.DataFrame(decisiones)
    if "autor" not in v:
        v["autor"] = cb.VERSION
    for campo in ("inicio", "hecho_en"):
        # utc=True sin este filtro trataría un sello local ambiguo como UTC.
        serie = v[campo].astype(str)
        zona = serie.str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$")
        v[campo] = pd.to_datetime(serie.where(zona), utc=True, format="ISO8601", errors="coerce")
    v["inicio"] = v.inicio.dt.tz_convert(intradia.ZONA)
    sello = v.hecho_en
    cierre = v.inicio + intradia.VELA
    ok = sello.between(cierre, cierre + TOLERANCIA)
    if corte is not None:
        ok &= sello <= corte
    ok &= v.autor.isin(VERSIONES) & v.dir.isin([-1, 0, 1]) & v.p_sube_2h.between(0, 1)
    ok &= (v.dir.eq(0) & v.plazo.eq("esperar")) | (v.dir.ne(0) & v.plazo.isin(cb.PLAZOS))
    v = v.loc[ok].copy()
    cols = ["fecha", "spy_ap"] + [f"R_{k}" for k in cb.PLAZOS]
    v = v.join(x.set_index(["activo", "inicio"])[cols], on=["activo", "inicio"])
    v["R"] = np.nan
    for k in cb.PLAZOS:
        m = v.plazo == k
        v.loc[m, "R"] = v.loc[m, f"R_{k}"]
    v["R2"] = v["R_2 h"]
    original = v.activo.map(intradia.costo_ida_vuelta)
    v["costo"] = v.costo.fillna(original) if "costo" in v else original
    v = v.loc[v.costo.between(0, 1, inclusive="left")]
    return v.drop_duplicates(["autor", "activo", "inicio"])


def revisar_nuevas(nuevas: list[dict], x: pd.DataFrame, previas: list[dict], pares: list[dict],
                   rangos: dict, ahora: pd.Timestamp) -> None:
    """Anexa un diagnóstico a cada versión calibrada con su propia memoria."""
    if not nuevas:
        return
    claves = {(v["activo"], pd.Timestamp(v["inicio"])): [] for v in nuevas}
    for p in pares:
        if p.get("autor") not in AUTORES or p.get("version", p["autor"]) != p["autor"]:
            continue
        clave = p.get("activo"), pd.Timestamp(p.get("inicio"))
        if clave in claves:
            claves[clave].append(p)
    anteriores = {(p["activo"], pd.Timestamp(p["inicio"])): p for p in previas if p.get("autor") == cb.VERSION}
    version = nuevas[0]["autor"]
    historial = calificar([p for p in previas if p.get("autor") == version], x, corte=ahora)
    noticias = x.set_index(["activo", "inicio"]).noticias
    umbral = integral.cargar()["veto_noticias"]
    for v in nuevas:
        a, t = v["activo"], pd.Timestamp(v["inicio"])
        fecha = str(t.tz_convert(intradia.ZONA).date())
        memoria = revision_decision.memoria(historial, a, fecha, v["autor"])
        v["revision"] = revision_decision.revisar(
            v, anteriores.get((a, t)), claves[(a, t)], rangos.get(a), float(noticias.at[(a, t)]), umbral, memoria)


def informe(v: pd.DataFrame, c: cb.Cerebro, origen: str, ahora: pd.Timestamp) -> str:
    hora = ahora.tz_convert(intradia.ZONA)
    v = v.loc[v.autor == c.version] if "autor" in v else v
    extra = []
    if c.autocalibra:
        extra = [("β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja "
                  "debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad."), "",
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
        lin.append("Esperó en todas las oportunidades." if v.dir.eq(0).all() else "Aún no venció ninguna entrada.")
    else:
        a = a.assign(neto=a.dir * a.R - a.costo, bien=a.dir * a.R > 0)
        lin += ["| Plazo | Apuestas | Acierto | Neto (pb) |", "|---|---|---|---|",
                *[f"| {k} | {len(g)} | {100 * g.bien.mean():.0f} % | {1e4 * g.neto.mean():+.1f} |" for k, g in a.groupby("plazo")], ""]
        q = a.assign(r=a.R, contexto=np.where(a.spy_ap > 0, "SPY sube en el día", "SPY baja en el día"))
        lin.append(errores.texto(errores.diagnosticar(q), "Diagnóstico automático"))
    i = v.loc[v.R2.notna()]
    if len(i):
        brier = ((i.p_sube_2h - (i.R2 > 0)) ** 2).groupby(i.fecha).mean()
        lin += ["", (f"Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión {brier.mean():.5f} "
                     f"frente a 0.25000 al pronosticar 50 %. Menor es mejor. {len(i)} casos en {len(brier)} sesiones, "
                     f"{int(i.dir.eq(0).sum())} esperas y {int(i.R2.eq(0).sum())} retornos planos.")]
    if c.autocalibra and "revision" in v:
        senales = revision_decision.senales_vencidas(v)
        if senales:
            lin += ["", "### Señales archivadas por plazo", "",
                    ("Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. "
                     "Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes."), "",
                    "| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |", "|---|---|---|---|---|"]
            for k, s in senales.items():
                lin.append(f"| {k} | {s['n']} | {s['esperas']} | {s['sesiones']} | {s['neto_pb']:+.2f} |")
        lin += ["", "### Revisión en sombra", "",
                "Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.", ""]
        for f in hoy.itertuples():
            if not isinstance(f.revision, dict):
                continue
            rev = f.revision
            m = rev["memoria_2h"]
            memoria = f"Brier {m['brier']:.4f} en {m['sesiones']} sesiones previas" if m else "sin sesiones previas"
            razon = ", ".join(rev["frenos"]) or "conserva la propuesta"
            lin.append(f"- {(f.inicio + intradia.VELA):%H:%M} {f.activo} · {razon}. "
                       f"{len(rev['opiniones_2h'])} opiniones comparables, {memoria}.")
        b = revision_decision.balance(v)
        if b:
            lin += ["", (f"De {b['comparables']} entradas originales vencidas, habría frenado {b['frenadas']}. "
                         f"Pérdidas evitadas {b['perdidas_evitadas']}, ganancias omitidas {b['ganancias_omitidas']}. "
                         f"Neto medio original {b['original_pb']:+.2f} pb y revisado {b['revisado_pb']:+.2f} pb "
                         "sobre las mismas entradas, contando cada freno como cero.")]
        else:
            lin += ["", "Sin entradas revisadas vencidas para medir el efecto de los frenos."]
    return "\n".join(lin) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    registrar = "--registrar" in sys.argv
    from herramientas.intradia_vivo import ACCIONES, descargar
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
    partes = ["# Cerebro integrado", "", ("Se compara la regresión de v1, la autocalibración de v2 y el jurado de v3. "
              "La revisión en sombra conserva las decisiones originales y no manda órdenes."), ""]
    for version, ruta in VERSIONES.items():
        if not ruta.exists():
            partes.extend([f"## {version} ({LABS[version]})", "", "Pendiente de calibración. Sin emisión.", ""])
            print(f"{version} sin calibración, se omite.")
            continue
        c, origen = inicial(version)
        mias = [p for p in previas if p.get("autor", cb.VERSION) == version]
        ahora = _ahora()
        x, nuevas = correr(base, c, mias, ahora)
        if nuevas and c.autocalibra:
            rangos = intradia_vivo.vigentes(_leer(intradia_vivo.DIARIO), ahora.to_pydatetime())
            revisar_nuevas(nuevas, x, previas, _leer(VOTOS), rangos, ahora)
        if version == cb.VERSION3:
            historia = contraste_cerebro.vencidas(mias, barras, ahora)
            contraste_cerebro.agregar(nuevas, previas, x, historia, integral.cargar()["veto_noticias"])
        if registrar and nuevas:
            nuevas = anotar(nuevas, DECISIONES)
        previas.extend(nuevas)
        corte = _ahora()
        partes.append(informe(calificar(mias + nuevas, x, corte=corte), c, origen, corte))
        if version == cb.VERSION3:
            partes.insert(4, contraste_cerebro.informe(mias + nuevas, historia, corte))
        print(f"{version}: {len(nuevas)} decisiones {'guardadas' if registrar else 'propuestas'} "
              f"({sum(n['dir'] != 0 for n in nuevas)} apuestas)")
    try:  # pieza de eventos (LAB-62): víspera de la Fed y subastas del Tesoro con la fuerza que decide el cerebro
        from herramientas import contraste_eventos, eventos_vivo
        partes.append(eventos_vivo.seccion(registrar))
        partes.append(contraste_eventos.informe(_leer(eventos_vivo.DECISIONES), barras, _ahora()))
    except Exception as e:  # noqa: BLE001 - un fallo de la pieza de eventos no debe tumbar el informe del cerebro
        partes.append(f"## Eventos con ventaja (LAB-62)\n\nNo se pudo calcular: {type(e).__name__}.\n")
        print(f"::warning::pieza de eventos falló: {e}")
    RESUMEN.write_text("\n".join(partes), encoding="utf-8")


if __name__ == "__main__":
    main()
