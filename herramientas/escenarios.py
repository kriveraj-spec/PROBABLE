"""LAB-53: miles de escenarios con justificación, registrados ANTES de que pase y calificados solos contra lo real
(protocolo en investigacion/LAB53.md). Corre en la nube en la corrida diaria, tras el pronóstico. No decide nada.

Cada día, para cada activo del pronóstico diario y cada horizonte (1, 2 y 5 sesiones), cada «justificación»
(familia de escenarios) simula 1.000 caminos a partir del rango del pronóstico y guarda su forma: cuantiles y
probabilidad de subir. Cuando el horizonte vence, se califica cada familia con la pérdida de cuantiles (≈ CRPS) y
el acierto de dirección. El resumen dice qué justificación acierta más, por activo, horizonte y régimen.

  uv run python -m herramientas.escenarios"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DIARIO = RAIZ / "salidas" / "escenarios.jsonl"
PRONOSTICOS = RAIZ / "salidas" / "pronosticos.jsonl"
RASGOS = RAIZ / "salidas" / "rasgos_noticias.jsonl"
SUBASTAS = RAIZ / "salidas" / "subastas_proximas.jsonl"
RESUMEN = RAIZ / "coordinacion" / "Escenarios.md"
CAMINOS, SEMILLA = 1000, 20261213
Q = (0.05, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.95)
INDICES = ("SPY", "QQQ", "IWM", "DIA")
DERIVA_DIA = 0.0003
JUSTIFICACIONES = {
    "base": "nada especial: el rango del pronóstico tal cual",
    "deriva": "el mercado tiende a subir (+3 pb por sesión)",
    "sigue_hoy": "lo que se movió hoy sigue (20 % del movimiento de hoy por sesión)",
    "revierte_hoy": "lo que se movió hoy se devuelve (20 % por sesión)",
    "volatil": "se viene más movimiento del previsto (rango ×1,5)",
    "calma": "se viene menos movimiento (rango ×0,7)",
    "colas": "pocos días pero bruscos (t de Student, 3 grados)",
    "fed": "la Fed empuja los índices al alza antes del anuncio (LAB-44)",
    "subasta": "TLT baja antes de una subasta larga (LAB-50)",
    "noticias": "las noticias leídas por Claude marcan el rumbo",
}


def _leer(ruta: Path) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def medias(activo: str, h: int, sigma: float, hoy: float, contexto: dict) -> dict[str, tuple[float, float, bool]]:
    """(media, escala, colas) de cada justificación. Las que no aplican hoy repiten la base y se marcan como tal."""
    out = {"base": (0.0, 1.0, False), "deriva": (DERIVA_DIA * h, 1.0, False),
           "sigue_hoy": (0.2 * hoy * h, 1.0, False), "revierte_hoy": (-0.2 * hoy * h, 1.0, False),
           "volatil": (0.0, 1.5, False), "calma": (0.0, 0.7, False), "colas": (0.0, 1.0, True)}
    out["fed"] = (0.0024 if activo in INDICES and contexto.get("fed_en", 99) < h else 0.0, 1.0, False)
    dias_subasta = contexto.get("dias_subasta", 0)
    out["subasta"] = (-0.00095 * min(h, dias_subasta) if activo == "TLT" else 0.0, 1.0, False)
    p = contexto.get("noticias", {}).get(activo, 0) + (contexto.get("noticias", {}).get("mercado", 0) if activo in INDICES else 0)
    out["noticias"] = (0.3 * sigma * np.sign(p) if abs(p) >= 2 else 0.0, 1.0, False)
    return out


def simular(sigma: float, media: float, escala: float, colas: bool, rng) -> np.ndarray:
    if colas:
        x = rng.standard_t(3, CAMINOS) / np.sqrt(3.0)  # varianza 1
    else:
        x = rng.standard_normal(CAMINOS)
    return media + sigma * escala * x


def generar(pron: list[dict], hoy: dict[str, float], contexto: dict, ahora: datetime) -> list[dict]:
    if not pron:
        return []
    fecha = max(p["fecha"] for p in pron)
    rng = np.random.default_rng(SEMILLA + int(fecha.replace("-", "")))
    filas = []
    for p in (x for x in pron if x["fecha"] == fecha):
        sigma = (p["p95"] - p["p05"]) / 3.29
        if not np.isfinite(sigma) or sigma <= 0:
            continue
        for nombre, (mu, esc, colas) in medias(p["activo"], p["h"], sigma, hoy.get(p["activo"], 0.0), contexto).items():
            x = simular(sigma, mu, esc, colas, rng)
            filas.append({"fecha": fecha, "activo": p["activo"], "h": p["h"], "cierre": p["cierre"], "familia": nombre,
                          "creado_en": ahora.isoformat(), "caminos": CAMINOS, "media": float(mu),
                          "q": [float(v) for v in np.quantile(x, Q)], "p_sube": float((x > 0).mean()),
                          "vix": p.get("vix"), "hoy": hoy.get(p["activo"])})
    return filas


def _posterior(sesion: str, creado_en: str | None) -> bool:
    """El resultado cuenta solo si su sesión es posterior al día (NY) en que se guardó el escenario."""
    if not creado_en:
        return False
    return sesion > str(pd.Timestamp(creado_en).tz_convert("America/New_York").date())


def vigente(fecha: str | None, cierres: pd.DataFrame) -> bool:
    """Solo se generan escenarios de un pronóstico de la última sesión cerrada (nunca de uno atrasado)."""
    return bool(fecha) and not cierres.empty and fecha == str(cierres.index[-1].date())


def pinball(q: list[float], r: float) -> float:
    return float(np.mean([max(a * (r - v), (a - 1) * (r - v)) for a, v in zip(Q, q)]))


def calificar(diario: list[dict], cierres: pd.DataFrame) -> list[dict]:
    """Rellena «real», «perdida» y «acierta» en los escenarios cuyo horizonte ya venció (solo sesiones cerradas)."""
    sesiones = [str(d.date()) for d in cierres.index]
    for e in diario:
        if "real" in e or e["fecha"] not in sesiones or e["activo"] not in cierres:
            continue
        i = sesiones.index(e["fecha"]) + e["h"]
        if i >= len(sesiones) or not _posterior(sesiones[i], e.get("creado_en")):
            continue
        fin = cierres[e["activo"]].iloc[i]
        if not np.isfinite(fin):
            continue
        inicio = cierres[e["activo"]].iloc[i - e["h"]]  # misma serie que `fin`: el guardado no lleva los dividendos de después
        r = float(fin / (inicio if np.isfinite(inicio) else e["cierre"]) - 1)
        e["real"], e["perdida"], e["acierta"] = r, pinball(e["q"], r), bool((e["p_sube"] >= 0.5) == (r > 0))
    return diario


def resumen(diario: list[dict]) -> list[str]:
    c = pd.DataFrame([e for e in diario if "real" in e])
    total = len(diario) * CAMINOS
    lineas = ["# Escenarios con justificación (LAB-53)", "",
              f"Generado por `herramientas/escenarios.py`. Escenarios simulados hasta hoy: {total:,} caminos en {len(diario):,} "
              f"juegos (activo × horizonte × justificación). Calificados: {len(c):,}.".replace(",", "."), "",
              ("Cada justificación es una forma de ver el futuro. Se guarda antes de que pase y se califica sola: menor "
               "pérdida = describió mejor lo que realmente ocurrió. No es una orden."), ""]
    if c.empty:
        return [*lineas, "Aún no vence ningún horizonte.", ""]
    base = c.loc[c.familia == "base"].set_index(["fecha", "activo", "h"]).perdida
    c["mejora_%"] = [100 * (1 - p / base.get((f, a, h), np.nan)) for f, a, h, p in zip(c.fecha, c.activo, c.h, c.perdida)]
    g = c.groupby("familia").agg(juegos=("perdida", "size"), perdida=("perdida", "mean"), mejora=("mejora_%", "mean"),
                                 acierto=("acierta", "mean")).sort_values("perdida")
    lineas += ["## Ranking general", "", "| justificación | qué dice | juegos | pérdida media (pb) | frente a la base | acierto de dirección |",
               "|---|---|---:|---:|---:|---:|"]
    lineas += [f"| {k} | {JUSTIFICACIONES[k]} | {int(x.juegos)} | {1e4 * x.perdida:.1f} | {x.mejora:+.1f} % | {100 * x.acierto:.0f} % |"
               for k, x in g.iterrows()]
    lineas += ["", "## La mejor justificación por horizonte y por régimen", ""]
    for nombre, col in (("horizonte", "h"), ("VIX", "regimen")):
        if col == "regimen":
            # TLT y GLD guardan su propia volatilidad en «vix»: el régimen usa el VIX de los índices de esa fecha.
            ref = c.loc[c.activo.isin(INDICES)].groupby("fecha").vix.first()
            vix = pd.to_numeric(c.fecha.map(ref), errors="coerce")
            c["regimen"] = np.where(vix.isna(), "VIX sin dato", np.where(vix >= 20, "VIX ≥ 20", "VIX < 20"))
        for v, x in c.groupby(col):
            m = x.groupby("familia").perdida.mean().sort_values()
            lineas.append(f"- {nombre} {v}: gana «{m.index[0]}» ({1e4 * m.iloc[0]:.1f} pb), última «{m.index[-1]}» "
                          f"({1e4 * m.iloc[-1]:.1f} pb), {x.fecha.nunique()} días.")
    lineas += ["", "Con pocos días calificados el ranking cambia mucho: tomarlo como pista hasta tener 40 sesiones.", ""]
    return lineas


def contexto_hoy(fecha: str, ahora: datetime) -> dict:
    from herramientas.lab45 import sesiones
    from probable import calendario
    s = [str(d) for d in sesiones("2026-01-01", "2028-12-31")]
    i = s.index(fecha) if fecha in s else None
    ctx: dict = {}
    if i is not None:
        fomc = {str(d) for d in calendario.proximas()}
        ctx["fed_en"] = next((k for k in range(1, 6) if i + k < len(s) and s[i + k] in fomc), 99) - 1
        sub = [x["fecha"] for x in _leer(SUBASTAS) if x["fecha"] in s and pd.Timestamp(x["visto_en"]) <= pd.Timestamp(ahora)]
        ctx["dias_subasta"] = max([s.index(f) - i for f in sub if 0 < s.index(f) - i <= 5], default=0)
    corte = pd.Timestamp(ahora) - pd.Timedelta(hours=18)
    notas: dict[str, int] = {}
    for r in _leer(RASGOS):
        if corte < pd.Timestamp(r["publicado"]) and pd.Timestamp(r["leido_en"]) <= pd.Timestamp(ahora):
            notas[r["activo"]] = notas.get(r["activo"], 0) + r["signo"] * r["intensidad"]
    ctx["noticias"] = notas
    return ctx


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import pronostico_diario, vigilar_tom
    ahora = datetime.now(UTC)
    diario = _leer(DIARIO)
    pron = _leer(PRONOSTICOS)
    try:
        cierres = vigilar_tom.descargar(pronostico_diario.ACTIVOS)
    except Exception as e:  # noqa: BLE001
        print(f"Sin cierres ({e}): no se generan ni califican escenarios.")
        return
    hoy = {a: float(cierres[a].iloc[-1] / cierres[a].iloc[-2] - 1) for a in cierres if cierres[a].dropna().size >= 2}
    fecha = max((p["fecha"] for p in pron), default=None)
    nuevos = []
    if not vigente(fecha, cierres):
        print(f"Pronóstico más reciente {fecha} no es de la última sesión cerrada: no se generan escenarios nuevos.")
    elif not any(e["fecha"] == fecha for e in diario):
        nuevos = generar(pron, hoy, contexto_hoy(fecha, ahora), ahora)
    diario = calificar(diario + nuevos, cierres)
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in diario), encoding="utf-8")
    RESUMEN.write_text("\n".join(resumen(diario)), encoding="utf-8")
    print(f"Escenarios nuevos: {len(nuevos)} juegos ({len(nuevos) * CAMINOS} caminos). Calificados: "
          f"{sum('real' in e for e in diario)}.")


if __name__ == "__main__":
    main()
