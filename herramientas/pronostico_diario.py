"""Pronóstico diario en vivo (simulado) a 5 sesiones para SPY, QQQ, IWM y DIA, con diario de
aciertos que califica cada pronóstico cuando madura y corrige la escala con sus errores.
Uso: uv run python -m herramientas.pronostico_diario

Calibración: datos hasta 2024 (Stooq + VIX de FRED). En vivo solo usa cierres (Alpaca) y VIX
(FRED) desde el 2026-12-09: el bloque 2025-01-02 … 2026-12-08 sigue sellado. No opera.
Los pronósticos quedan en salidas/ (sin versionar); a coordinacion/ solo van agregados."""

import io
import json
import sys
import urllib.request

import numpy as np
import pandas as pd

from herramientas import vigilar_tom
from herramientas.lab4 import RAIZ
from probable import bitacora, freno, monitor, stooq
from probable import pronostico as pn
from probable.lab7 import fred

ACTIVOS = ["SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV", "TLT", "GLD"]
VOL_PROPIA = {"TLT", "GLD"}
CORTOS = (1, 2)  # horizontes cortos en sesiones: mañana y pasado mañana
CORTO = CORTOS[0]


def perdida(h: int) -> float:
    """Pérdida tolerada en el escenario malo a h sesiones: el presupuesto semanal escalado por √(h/5)."""
    return pn.PERDIDA_MAX * (h / pn.H) ** 0.5  # su riesgo no sigue al VIX: se escala con su propia volatilidad
DIARIO = RAIZ / "salidas" / "pronosticos.jsonl"
DETALLE = RAIZ / "salidas" / "pronostico.md"
RESUMEN = RAIZ / "coordinacion" / "Pronostico_diario.md"


CALIBRACION = RAIZ / "salidas" / "calibracion_pronostico.npz"


def calibracion(h: int = pn.H, cache=None) -> dict[str, np.ndarray]:
    """z calibrados con datos hasta 2024 (Stooq y FRED locales). Se guardan ordenados y sin fechas en
    `salidas/calibracion_pronostico.npz` (solo la distribución, no la serie de precios): así la nube,
    que no tiene los datos locales, pronostica igual. Todo lo que se usa de z (cuantiles y frecuencias)
    no depende del orden, así que el resultado es idéntico."""
    cache = cache or CALIBRACION
    try:
        vix = fred("VIXCLS")
        salida = {}
        for a in ACTIVOS:
            c = stooq.leer(a)["cierre"]
            salida[a] = np.sort(pn.tabla_z(c, pn.vol_propia(c) if a in VOL_PROPIA else vix, h)["z"].to_numpy())
    except FileNotFoundError:
        if not cache.exists():
            raise
        with np.load(cache) as f:
            return {a: f[f"{a}_h{h}"] for a in ACTIVOS}
    cache.parent.mkdir(exist_ok=True)
    previo = dict(np.load(cache)) if cache.exists() else {}
    nuevo = previo | {f"{a}_h{h}": z for a, z in salida.items()}
    if set(nuevo) != set(previo) or any(not np.array_equal(nuevo[k], previo[k]) for k in nuevo):
        np.savez_compressed(cache, **nuevo)
    return salida


CBOE_VIX = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"


def _bajar(url: str) -> bytes:
    from herramientas.red import reintentar

    def leer() -> bytes:
        # FRED responde 403 al agente por defecto de urllib (desde el 18-dic-2026): se identifica como navegador.
        pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
        with urllib.request.urlopen(pedido, timeout=30) as f:
            return f.read()
    return reintentar(leer)


def vix_cboe(texto: str) -> pd.Series:
    """Cierres del VIX publicados por Cboe (DATE en MM/DD/YYYY, CLOSE): la misma serie que VIXCLS de FRED."""
    df = pd.read_csv(io.StringIO(texto))
    df.columns = [c.strip().upper() for c in df.columns]
    s = pd.Series(pd.to_numeric(df["CLOSE"], errors="coerce").to_numpy(),
                  index=pd.to_datetime(df["DATE"], format="%m/%d/%Y")).dropna()
    return s.sort_index()


def vix_vivo() -> pd.Series:
    """VIX de FRED desde el inicio de la vigilancia. FRED publica el cierre al día siguiente; Cboe lo publica
    la misma tarde, así que se agregan de Cboe solo los días que FRED aún no tiene (si Cboe falla, se sigue
    solo con FRED). Con eso el pronóstico de hoy usa el VIX de hoy y el de 1 día cubre la sesión siguiente."""
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS&cosd={monitor.INICIO_VIGILANCIA}"
    try:
        df = pd.read_csv(io.StringIO(_bajar(url).decode()), parse_dates=["observation_date"], index_col="observation_date")
        s = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna()
    except (OSError, ValueError, KeyError) as exc:  # sin FRED se sigue con Cboe, que publica la misma serie
        print(f"VIX de FRED no disponible ({type(exc).__name__}); se usa solo Cboe.")
        s = pd.Series(dtype=float)
    try:
        c = vix_cboe(_bajar(CBOE_VIX).decode())
        s = pd.concat([s, c.loc[c.index > s.index.max()]]) if len(s) else c
    except (OSError, ValueError, KeyError) as exc:
        if not len(s):
            raise RuntimeError("VIX no disponible ni en FRED ni en Cboe") from exc
        print(f"VIX de Cboe no disponible ({type(exc).__name__}); se usa solo FRED.")
    return s.loc[s.index >= pd.Timestamp(monitor.INICIO_VIGILANCIA)]


def leer_diario(ruta=None) -> list[dict]:
    ruta = ruta or DIARIO  # se resuelve al llamar (permite redirigirlo en pruebas)
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def actualizar(diario: list[dict], cierres: pd.DataFrame, vix: pd.Series, cal: dict[str, np.ndarray],
               cortos: dict[int, dict[str, np.ndarray]] | None = None) -> list[dict]:
    """Califica los pronósticos maduros y agrega los del último día con cierre y VIX (sin duplicar).
    Con `cortos` ({h: calibración}), además pronostica a esos horizontes cortos con el mismo método."""
    sesiones = list(cierres.index)
    for p in diario:
        f = pd.Timestamp(p["fecha"])
        if "resultado" not in p and f in sesiones and sesiones.index(f) + p["h"] < len(sesiones):
            final = cierres[p["activo"]].iloc[sesiones.index(f) + p["h"]]
            if pd.notna(final):
                p["resultado"] = pn.calificar(p, float(final))
                if "decision" in p:
                    bitacora.calificar(p)
    comunes = [d for d in sesiones if d in vix.index]
    if comunes:
        d = comunes[-1]
        hechos = {(p["fecha"], p["activo"], p["h"]) for p in diario}
        f = freno.estado([p for p in diario if "resultado" in p])["factor"]  # aprende de sus peores errores
        planes = [(pn.H, cal)] + sorted((cortos or {}).items())
        for (h, calh), a in ((x, a) for x in planes for a in ACTIVOS):
            c = cierres.at[d, a] if a in cierres else np.nan
            vol = (pn.vol_propia(cierres[a].dropna()).get(d, np.nan) if a in VOL_PROPIA else vix.at[d]) if pd.notna(c) else np.nan
            if pd.notna(vol) and (str(d.date()), a, h) not in hechos:
                vivos = np.array([p["resultado"]["r"] / float(pn.escala(p["vix"], p["h"]))
                                  for p in diario if p["activo"] == a and p["h"] == h and "resultado" in p])
                k = pn.ajuste_aprendido(calh[a], vivos)
                pr = pn.pronosticar(calh[a], float(vol) * k, float(c), str(d.date()), a, h, perdida(h)).dict()
                pr["vix"], pr["ajuste"] = float(vol), k  # se guarda la volatilidad sin corregir
                pr["freno"], pr["tamano"] = f, pr["tamano"] * f
                bitacora.anotar(pr, diario)
                diario.append(pr)
    return diario


def agregados(diario: list[dict]) -> dict:
    cal = [p for p in diario if "resultado" in p]
    if not cal:
        return {"pronosticos": len(diario), "calificados": 0}
    r = [p["resultado"] for p in cal]
    return {"pronosticos": len(diario), "calificados": len(cal),
            "cobertura_5_95": float(np.mean([x["dentro"] for x in r])),
            "brier_caida": float(np.mean([x["brier_caida"] for x in r])),
            "brier_sube": float(np.mean([x["brier_sube"] for x in r])),
            "subio": float(np.mean([x["subio"] for x in r])),
            "calibracion_caida": pn.calibracion(np.array([p["p_caida"] for p in cal]), np.array([x["cayo"] for x in r]))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cal, cortos = calibracion(), {h: calibracion(h) for h in CORTOS}
    try:
        cierres = vigilar_tom.descargar(ACTIVOS)
    except ValueError:  # aún no hay barras diarias desde el inicio de la vigilancia
        cierres = pd.DataFrame(columns=ACTIVOS)
    vix = vix_vivo()
    diario = actualizar(leer_diario(), cierres, vix, cal, cortos)
    DIARIO.parent.mkdir(exist_ok=True)
    DIARIO.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in diario), encoding="utf-8")
    ag = agregados([p for p in diario if p["h"] == pn.H])
    ag_cortos = {h: agregados([p for p in diario if p["h"] == h]) for h in CORTOS}
    ult = [p for p in diario if p["fecha"] == max((q["fecha"] for q in diario), default="") and p["h"] == pn.H]
    filas = ["| activo | cierre | VIX | peor razonable (5 %) | mediana | mejor razonable (95 %) | P(sube) | P(caída > 3 %) | tamaño máx. |",
             "|---|---|---|---|---|---|---|---|---|"]
    filas += [f"| {p['activo']} | {p['cierre']:.2f} | {p['vix']:.1f} | {100 * p['p05']:+.1f} % | {100 * p['p50']:+.1f} % | "
              f"{100 * p['p95']:+.1f} % | {100 * p['p_sube']:.0f} % | {100 * p['p_caida']:.0f} % | {100 * p['tamano']:.0f} % |" for p in ult]
    estado = (f"Pronósticos del {ult[0]['fecha']} a 5 sesiones." if ult else
              "Pendiente: aún no hay un cierre y un VIX posteriores al 2026-12-09.")
    DETALLE.write_text("\n".join(["# Pronóstico diario (local, sin versionar)", "", estado, "", *(filas if ult else []), "",
                                  "Tamaño máx.: fracción de la cuenta para que el escenario malo (5 %) no cueste más de 2 %.",
                                  "Señal direccional: ninguna validada; P(sube) es la frecuencia histórica."]), encoding="utf-8")
    RESUMEN.write_text("\n".join(["# Pronóstico diario: diario de aciertos (agregados)", "",
                                  "Generado por `herramientas/pronostico_diario.py`. Solo agregados: los pronósticos viven en `salidas/`.", "",
                                  *[f"- {k}: {round(v, 4) if isinstance(v, float) else v}" for k, v in ag.items()
                                    if k != "calibracion_caida"], "",
                                  "Calibración del riesgo de caída > 3 % (anunciada frente a real):", "",
                                  *[f"- {f['tramo']}: {f['casos']} casos, anunciada {100 * f['anunciada']:.1f} %, "
                                    f"real {100 * f['real']:.1f} %" for f in ag.get("calibracion_caida", [])], "",
                                  *[x for h, a in ag_cortos.items() for x in (
                                      f"## Horizonte de {h} sesión(es) (desde el 2026-12-09)", "",
                                      *[f"- {k}: {round(v, 4) if isinstance(v, float) else v}" for k, v in a.items()
                                        if k != "calibracion_caida"], "")]]), encoding="utf-8")
    print(estado, ag)


if __name__ == "__main__":
    main()
