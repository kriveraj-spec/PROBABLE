"""¿Se cumple lo que la mente dice creer? (LAB-CAL1, `investigacion/LAB_CAL1.md`)

Se para en el pasado, calcula la certeza con la cuenta del consejo y mira si los tres años siguientes le dieron la razón."""

from __future__ import annotations

import math
from datetime import date

import numpy as np
import pandas as pd
from scipy import stats

from probable import consejo as co
from probable import experimentador as ex
from probable import memoria_larga as ml

INICIOS = range(1994, 2005)
ELEGIR, COMPROBAR, FUTURO = 6, 3, 3
FIN = date(2016, 1, 1)
N_ELEGIR, N_RESTO = 18, 9
P_ELEGIR, P_COMPROBAR = 0.01, 0.05
PREVIAS = (2.5, 5.0, 10.0, 15.0, 20.0)
AJUSTE, PRUEBA = range(1994, 1999), range(2001, 2005)
CAUSAS = {"fin_mes": "cambio de mes", "inicio_mes": "cambio de mes", "fin_trimestre": "cambio de mes",
          "opex": "opciones", "opex_trimestral": "opciones", "vispera_feriado": "feriados", "post_feriado": "feriados"}
POBLACIONES = {"una": "Una idea", "mil": "Mil ideas"}
YA_VISTAS = ("fomc", "empleo")


def creer(media, error, tau: float = co.TAU_INICIAL):
    """La cuenta de `consejo.pesar`: lo esperado tras encoger, su desvío y la probabilidad de que la ventaja sea real."""
    precision = 1 / tau**2 + 1 / np.asarray(error, float) ** 2
    mu, sd = np.asarray(media, float) / np.asarray(error, float) ** 2 / precision, 1 / np.sqrt(precision)
    return mu, sd, stats.norm.cdf(mu / sd)


def _resumen(r: np.ndarray, ent: np.ndarray, dias: int, desde: int, hasta: int) -> dict | None:
    """Ventaja (pb) de entrar en `ent` contra entrar cualquier día, con entrada y salida dentro de [desde, hasta)."""
    base = r[desde:max(desde, hasta - dias)]
    base = base[np.isfinite(base)]
    e = ent[(ent >= desde) & (ent + dias < hasta)]
    g = r[e]
    ok = np.isfinite(g)
    g, e = g[ok], e[ok]
    if len(g) < 2 or len(base) < 2 or g.std(ddof=1) == 0:
        return None
    medio = (desde + hasta) // 2
    a, b = g[e < medio], g[e >= medio]
    media, error = 1e4 * (g.mean() - max(0.0, base.mean())), 1e4 * g.std(ddof=1) / math.sqrt(len(g))
    return {"n": len(g), "media": media, "error": error, "neto": g.mean(), "p": float(stats.norm.sf(media / error)),
            "mitades": len(a) > 0 and len(b) > 0 and a.mean() > 0 and b.mean() > 0,
            "acierto": float((g > 0).mean() - (base > 0).mean())}


def casos(m: ex.Mercado, activos=ml.REPRESENTANTES, inicios=INICIOS) -> pd.DataFrame:
    """Una fila por regla y ventana que pasó la comprobación: lo que creería la mente y lo que pasó después."""
    ses = pd.Index(m.ses)
    pos = {k: ses.get_indexer(v)[ses.get_indexer(v) >= 0] for k, v in m.eventos.items() if k in ex.EVENTOS and k != "russell"}
    corte = {a: int(np.searchsorted(np.array(m.ses), date(a, 1, 1))) for a in range(min(inicios), FIN.year + 1)}
    filas = []
    for a in activos:
        for modo in ex.MODOS:
            if modo == f"vs_{a}":
                continue
            for dias in ex.DIAS:
                for filtro in ml.FILTROS_B:
                    # Con desfase 1 la entrada es el propio día: una sola cuenta sirve para todos los eventos y desfases.
                    g = ex.ganancias(m, ex.Espec("fomc", a, 1, dias, modo, filtro), anclas=m.ses)
                    r = np.full(len(ses), np.nan)
                    r[ses.get_indexer(g.index)] = g.to_numpy()
                    for ev, p in pos.items():
                        for desfase in ex.DESFASES:
                            ent = p + desfase - 1
                            ent = ent[(ent >= 0) & (ent < len(ses))]
                            for i in inicios:
                                t = [corte[i], corte[i + ELEGIR], corte[i + ELEGIR + COMPROBAR],
                                     corte[i + ELEGIR + COMPROBAR + FUTURO]]
                                b = _resumen(r, ent, dias, t[1], t[2])
                                if b is None or b["n"] < N_RESTO or b["p"] >= P_COMPROBAR or b["neto"] <= 0:
                                    continue
                                c = _resumen(r, ent, dias, t[2], t[3])
                                if c is None or c["n"] < N_RESTO:
                                    continue
                                x = _resumen(r, ent, dias, t[0], t[1])
                                elegida = bool(x and x["n"] >= N_ELEGIR and x["mitades"] and x["p"] < P_ELEGIR
                                               and x["acierto"] >= ex.MARGEN_ACIERTO)
                                filas.append({"evento": ev, "causa": CAUSAS.get(ev, ev), "inicio": i, "activo": a, "modo": modo,
                                              "dias": dias, "desfase": desfase, "filtro": filtro, "elegida": elegida,
                                              "media": b["media"], "error": b["error"], "futuro": c["media"],
                                              "error_futuro": c["error"]})
    return pd.DataFrame(filas)


def votan(d: pd.DataFrame, poblacion: str, tau: float = co.TAU_INICIAL, desde: float = co.VOTA_DESDE) -> pd.DataFrame:
    """Las que votarían, con lo prometido: certeza, pb esperados y probabilidad de que el futuro salga positivo."""
    mu, sd, prob = creer(d.media, d.error, tau)
    d = d.assign(espero=mu, certeza=prob, promete=stats.norm.cdf(mu / np.sqrt(sd**2 + d.error_futuro**2)),
                 cumple=(d.futuro > 0).astype(float))
    d = d.loc[d.certeza >= desde]
    if poblacion == "mil":
        d = d.loc[d.elegida].sort_values("espero", ascending=False).drop_duplicates(["causa", "inicio"])
    return d


def intervalo(celdas: pd.DataFrame, col: str) -> tuple[float, float, float]:
    """Media por celda y su intervalo del 95 % agrupado por causa (t con causas − 1 grados de libertad)."""
    x, g = celdas[col], celdas.causa
    m, k = float(x.mean()), g.nunique()
    if k < 2:
        return m, -math.inf, math.inf
    s = (x - m).groupby(g).sum()
    ee = math.sqrt(k / (k - 1) * float((s**2).sum())) / len(x)
    h = float(stats.t.ppf(0.975, k - 1)) * ee
    return m, m - h, m + h


def medir(d: pd.DataFrame, poblacion: str, tau: float = co.TAU_INICIAL, desde: float = co.VOTA_DESDE) -> dict:
    v = votan(d, poblacion, tau, desde)
    if v.empty:
        return {"reglas": 0, "casos": 0, "veredicto": "sin casos"}
    v = v.assign(dif_acierto=v.cumple - v.promete, dif_pb=v.futuro - v.espero)
    c = v.groupby(["causa", "inicio"], as_index=False)[["certeza", "promete", "cumple", "espero", "futuro", "dif_acierto", "dif_pb"]].mean()
    a, b = intervalo(c, "dif_acierto"), intervalo(c, "dif_pb")
    ver = ("exagera" if a[2] < 0 or b[2] < 0 else "se queda corta" if a[1] > 0 and b[1] > 0 else "no se nota diferencia")
    return {"reglas": len(v), "casos": len(c), "causas": int(c.causa.nunique()), "veredicto": ver,
            **{k: round(float(c[k].mean()), 3) for k in ("certeza", "promete", "cumple", "espero", "futuro")},
            "dif_acierto": [round(x, 3) for x in a], "dif_pb": [round(x, 1) for x in b],
            "por_causa": {k: {"casos": len(x), "promete": round(x.promete.mean(), 3), "cumple": round(x.cumple.mean(), 3),
                              "espero": round(x.espero.mean(), 1), "futuro": round(x.futuro.mean(), 1)} for k, x in c.groupby("causa")}}


def previa_mejor(d: pd.DataFrame) -> dict:
    """Con qué previa lo esperado se parece más a lo que pasó: se elige en las primeras ventanas y se comprueba en las últimas."""
    v = votan(d, "una")

    def nota(x: pd.DataFrame, tau: float) -> float:
        mu, sd, _ = creer(x.media, x.error, tau)
        z = pd.Series(stats.norm.logpdf(x.futuro, mu, np.sqrt(sd**2 + x.error_futuro**2)), index=x.index)
        return float(z.groupby([x.causa, x.inicio]).mean().mean())
    a, b = v.loc[v.inicio.isin(AJUSTE)], v.loc[v.inicio.isin(PRUEBA)]
    if a.empty or b.empty:
        return {"tau": co.TAU_INICIAL, "mejora": False}
    na, nb = ({t: round(nota(x, t), 4) for t in PREVIAS} for x in (a, b))
    tau = max(na, key=na.get)
    return {"tau": tau, "ajuste": na, "prueba": nb, "mejora": tau != co.TAU_INICIAL and nb[tau] > nb[co.TAU_INICIAL]}


def estudio(m: ex.Mercado, activos=ml.REPRESENTANTES) -> dict:
    d = casos(m, activos)
    out = {k: medir(d, k) for k in POBLACIONES}
    nuevas = d.loc[~d.evento.isin(YA_VISTAS)]
    out["sin_conocidas"] = {k: medir(nuevas, k) for k in POBLACIONES}
    out["previa"] = previa_mejor(d) if out["una"]["veredicto"] == "exagera" else None
    return out


# ---------------------------------------------------------------- LAB-CAL2: qué cambiaría si se corrige
PREVIA_CORREGIDA = 2.5
YA_ES_VIEJA = ("empleo",)  # su evidencia ya es de 1994–2015: no se cuenta dos veces
OTRA_VENTANA = {"fed": 2.0}  # medida de cierre a cierre: se le cree con el doble de error


def evidencia_vieja(m: ex.Mercado, s) -> tuple[float, float, int]:
    """Ventaja (pb) de la señal en 1994–2015 sobre días cualquiera, su error y sus casos."""
    from probable import retador as rt

    def netos(anclas) -> np.ndarray:
        d = rt.casos(m, s, anclas)
        d = d.loc[(d.fecha >= ml.VIEJO[0]) & (d.sale < ml.VIEJO[1])]
        return 1e4 * (d.bruto - d.costo).to_numpy()
    g, base = netos(m.eventos[s.evento]), netos(m.ses)
    return float(g.mean() - max(0.0, base.mean())), float(g.std(ddof=1) / math.sqrt(len(g))), len(g)


def cuenta(evidencias: list[tuple[float, float]], tau: float, dudas: int) -> dict:
    """Certeza, voto y tamaño con varias evidencias, igual que `consejo.pesar` y `consejo.decidir`."""
    w = sum(1 / e**2 for _, e in evidencias)
    mu, _, prob = creer(sum(x / e**2 for x, e in evidencias) / w, math.sqrt(1 / w), tau)
    vota = bool(prob >= co.VOTA_DESDE and mu > 0)
    tam = co.MULTIPLO * co.TAMANO_MAX * 0.5**dudas * (2 * prob - 1) if vota else 0.0
    return {"espero_pb": round(float(mu), 1), "certeza": round(float(prob), 3), "vota": vota, "tamano": round(float(tam), 3)}


def _completa(m: ex.Mercado, s) -> bool:
    from probable import retador as rt
    return not rt.sin_datos(m, s)


def comparar(m: ex.Mercado, piezas: list[dict], senales: dict) -> list[dict]:
    out = []
    for p in piezas:
        if p["papel"] != "direccion" or p.get("paso") is not True:
            continue
        ev, dudas = p["evidencia"], len(p.get("dudas") or [])
        hoy = [(ev["media_pb"], co.error_pb(ev))]
        x = {"id": p["id"], "nombre": p["nombre"], "vieja": None}
        suma = hoy
        if p["id"] not in YA_ES_VIEJA and p["id"] in senales and _completa(m, senales[p["id"]]):
            media, error, n = evidencia_vieja(m, senales[p["id"]])
            error *= OTRA_VENTANA.get(p["id"], 1.0)
            x["vieja"] = {"media_pb": round(media, 1), "error_pb": round(error, 1), "n": n}
            suma = [*hoy, (media, error)]
        out.append({**x, "hoy": cuenta(hoy, co.TAU_INICIAL, dudas), "solo_previa": cuenta(hoy, PREVIA_CORREGIDA, dudas),
                    "corregida": cuenta(suma, PREVIA_CORREGIDA, dudas)})
    return out
