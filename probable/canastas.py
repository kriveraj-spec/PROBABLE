"""Una misma idea en muchas empresas a la vez, contra su grupo (28-dic-2026).

De 3.988 ideas ninguna pasó, y en parte era imposible: con un solo activo y tres años de comprobación, una idea típica tendría que
ganar unos 148 pb por operación para superar el nivel que exige LORD++. Aquí la idea compra las acciones donde se cumple y vende el
grupo entero, así que lo que hace todo el mercado se cancela y cada caso promedia varias empresas. El examen no baja: baja el ruido.

`activo` de la idea: «@acciones» (las que muestran el momento de `evento`) o «@acciones:peor5» (en la fecha del evento, el quinto con
peor semana). `largo` compra las elegidas contra el grupo; `corto`, al revés. Los rasgos y filtros se miran un cierre antes de entrar.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import pandas as pd
from scipy import stats

if TYPE_CHECKING:
    from probable.experimentador import Espec, Mercado

SECTORES = ("XLE", "XLF", "XLK", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "SMH", "KRE", "XBI", "GDX", "VNQ")
GRUPOS = {"@acciones": "empresas grandes", "@sectores": "fondos de sectores"}
RASGOS = {
    "peor5": ("r5", -1, "con peor semana"), "mejor5": ("r5", 1, "con mejor semana"),
    "peor20": ("r20", -1, "con peor mes"), "mejor20": ("r20", 1, "con mejor mes"),
    "peor252": ("mom12", -1, "con peor año"), "mejor252": ("mom12", 1, "con mejor año"),
    "calmado": ("vol20", -1, "más tranquilas"), "movido": ("vol20", 1, "que más se mueven"),
    "lejos": ("maximo", -1, "más lejos de su máximo del año"), "cerca": ("maximo", 1, "más cerca de su máximo del año"),
}
MODOS = ("largo", "corto")
FILTROS = ("ninguno", "spy_arriba", "spy_abajo", "bonos_arriba", "credito_sano")  # los del mercado: valen para todo el grupo
MIEMBROS_MIN = 8
PARTE = 0.2
AZARES = 20
PARTE_TANDA = 0.5  # de cada tanda del experimentador, cuántas ideas son de canasta


def es(activo: str) -> bool:
    return activo.startswith("@")


def partes(activo: str) -> tuple[str, str]:
    grupo, _, rasgo = activo.partition(":")
    return grupo, rasgo


def miembros(m: Mercado, activo: str) -> list[str]:
    """Las empresas del grupo que hay en este mercado. En la memoria larga son industrias (columnas «I49_…» e «I12_…»)."""
    from probable.dias import EMPRESAS
    grupo = partes(activo)[0]
    viejas = [c for c in m.cierres.columns if c.startswith("I49_" if grupo == "@acciones" else "I12_")]
    hay = viejas or [a for a in (EMPRESAS if grupo == "@acciones" else SECTORES) if a in m.cierres]
    return hay if grupo in GRUPOS and len(hay) >= MIEMBROS_MIN else []


def vale(e: Espec) -> bool:
    from probable import experimentador as ex
    grupo, rasgo = partes(e.activo)
    propio = e.evento.startswith("*")
    evento = e.evento in ex.ESTADOS or (e.evento in ex.EVENTOS and e.evento not in ex.SOLO_MEMORIA_LARGA)
    return (grupo in GRUPOS and evento and (rasgo == "" if propio else rasgo in RASGOS) and e.modo in MODOS
            and e.desfase in ex.desfases(e.evento) and e.dias in ex.DIAS and e.filtro in FILTROS)


def sortear(rng: np.random.Generator, hechos: set[str], n: int = 4000) -> list[Espec]:
    """Ideas de canasta sin probar: la mitad por el momento de cada acción, la mitad por fecha y rasgo."""
    from probable import experimentador as ex
    fechas = [e for e in ex.EVENTOS if e not in ex.SOLO_MEMORIA_LARGA] + [e for e in ex.ESTADOS if not e.startswith("*")]
    propios = [e for e in ex.ESTADOS if e.startswith("*")]
    out: dict[str, Espec] = {}
    for k in range(3 * n):
        ev = str(rng.choice(fechas if k % 2 else propios))
        activo = str(rng.choice(list(GRUPOS))) + (":" + str(rng.choice(list(RASGOS))) if k % 2 else "")
        e = ex.Espec(ev, activo, int(rng.choice(ex.desfases(ev))), int(rng.choice(ex.DIAS)), str(rng.choice(MODOS)),
                     "ninguno" if rng.random() < ex.SIN_FILTRO else str(rng.choice(FILTROS)))
        if e.id not in hechos:
            out[e.id] = e
        if len(out) >= n:
            break
    return list(out.values())


def nombre(activo: str) -> str:
    grupo, rasgo = partes(activo)
    return f"las {GRUPOS[grupo]}" + (f" {RASGOS[rasgo][2]}" if rasgo else "")


def _rasgo(m: Mercado, activo: str) -> np.ndarray:
    """Por sesión k y miembro: ¿está en el quinto elegido, con cierres de hasta k?"""
    if ("canasta", activo) not in m._cond:
        c = m.cierres[miembros(m, activo)]
        que, signo, _ = RASGOS[partes(activo)[1]]
        x = {"r5": lambda: c / c.shift(5), "r20": lambda: c / c.shift(20), "mom12": lambda: c.shift(21) / c.shift(252),
             "vol20": lambda: c.pct_change(fill_method=None).rolling(20).std(), "maximo": lambda: c / c.rolling(252).max()}[que]() * signo
        orden = x.rank(axis=1, ascending=False, method="first")
        cuantas = np.ceil(PARTE * x.notna().sum(axis=1)).to_numpy()
        lleno = (x.notna().sum(axis=1) >= MIEMBROS_MIN).to_numpy()
        m._cond["canasta", activo] = (orden.to_numpy() <= cuantas[:, None]) & lleno[:, None]
    return m._cond["canasta", activo]


def _momento(m: Mercado, evento: str, activo: str) -> np.ndarray:
    """Por sesión k y miembro: ¿se dio en k su momento? (sin repetir a menos de 5 sesiones)"""
    from probable import experimentador as ex
    if (evento, activo) not in m._cond:
        s = np.zeros((len(m.ses), len(miembros(m, activo))), dtype=bool)
        for j, a in enumerate(miembros(m, activo)):
            s[ex._separadas(ex.estado_por_dia(m, evento, a)), j] = True
        m._cond[evento, activo] = s
    return m._cond[evento, activo]


def costo(m: Mercado, activo: str) -> float:
    """Ida y vuelta de lo comprado y del grupo vendido entero: más caro que cubrirse con un fondo."""
    return 2 * float(np.mean([m.costos.get(a, 4e-4) for a in miembros(m, activo)]))


def casos(m: Mercado, e: Espec, anclas=None, corrida: int = 0, abiertas: bool = False) -> tuple[list, np.ndarray, np.ndarray, np.ndarray]:
    """(fechas, sesión de entrada, elegidas, retornos por miembro) de cada caso. `corrida` mueve la entrada para simular azar.
    `abiertas`: solo lo que se sabe al entrar, aunque todavía no haya salida; el retorno es 0 donde hay precio."""
    from probable import experimentador as ex
    vacio = [], np.zeros(0, int), np.zeros((0, 0), bool), np.zeros((0, 0))
    grupo = miembros(m, e.activo)
    if not grupo or not vale(e):
        return vacio
    pos = {d: i for i, d in enumerate(m.ses)}
    dias = m.anclas(e.evento, e.activo) if anclas is None else anclas
    i = np.array([pos[d] for d in dias if d in pos], dtype=int)
    ent = i + e.desfase - 1
    sal = ent + e.dias
    ok = (ent >= 1) & ((ent if abiertas else sal) + corrida < len(m.ses))
    i, ent, sal = i[ok], ent[ok], sal[ok]
    ok = m.condicion("SPY", e.filtro)[ent - 1] if e.filtro != "ninguno" else np.ones(len(ent), bool)
    i, ent, sal = i[ok], ent[ok], sal[ok]
    elegidas = _momento(m, e.evento, e.activo)[i] if e.evento in ex.ESTADOS and e.evento.startswith("*") else _rasgo(m, e.activo)[ent - 1]
    p = m.cierres[grupo].to_numpy(dtype=float)
    r = p[ent + corrida] * 0.0 if abiertas else p[sal + corrida] / p[ent + corrida] - 1
    hay = np.isfinite(r)
    elegidas = elegidas & hay
    ok = elegidas.any(axis=1) & (hay.sum(axis=1) >= MIEMBROS_MIN)
    return [m.ses[k] for k in i[ok]], ent[ok] + corrida, elegidas[ok], r[ok]


def _diferencia(elegidas: np.ndarray, r: np.ndarray) -> np.ndarray:
    return np.where(elegidas, r, 0).sum(1) / elegidas.sum(1) - np.nanmean(r, axis=1)


def ganancias(m: Mercado, e: Espec, anclas=None) -> pd.Series:
    """Neto de costos por fecha: elegidas menos grupo (o al revés)."""
    fechas, _, s, r = casos(m, e, anclas)
    if not fechas:
        return pd.Series(dtype=float)
    return pd.Series((1 if e.modo == "largo" else -1) * _diferencia(s, r) - costo(m, e.activo), index=fechas)


def p_media(x: np.ndarray, ent: np.ndarray, dias: int) -> tuple[float, float]:
    """(p de una cola de que la media sea > 0, error). Newey-West: los casos que se enciman o se siguen no son independientes.
    A diferencia de un sorteo, distingue p muy pequeñas, que es lo que LORD++ pide."""
    n = len(x)
    if n < 3:
        return 1.0, float("nan")
    pasos = 2 * dias
    serie = np.zeros(ent[-1] - ent[0] + 1)
    np.add.at(serie, ent - ent[0], x - x.mean())
    var = float(serie @ serie) + 2 * sum((1 - k / (pasos + 1)) * float(serie[k:] @ serie[:-k]) for k in range(1, min(pasos, len(serie) - 1) + 1))
    var = max(var, float(serie @ serie))  # correlación negativa no abarata la prueba
    bloques = len(np.unique(ent // max(5, dias)))
    error = np.sqrt(var) / n * np.sqrt(bloques / max(bloques - 1, 1))
    return (float(stats.t.sf(x.mean() / error, max(bloques - 1, 1))) if error > 0 else 1.0), float(error)


def medir(m: Mercado, e: Espec, rango, rng: np.random.Generator) -> dict:
    """Como `experimentador.medir`. El acierto de base es el de elegir al azar el mismo número de empresas esos mismos días."""
    from probable import experimentador as ex
    fechas, ent, s, r = casos(m, e)
    if not fechas:
        return {"n": 0}
    signo, c = 1 if e.modo == "largo" else -1, costo(m, e.activo)
    g = pd.Series(signo * _diferencia(s, r) - c, index=fechas)
    dentro = g.index.isin(ex._tramo(g, rango, m, e).index)
    g, ent, s, r = g[dentro], ent[dentro], s[dentro], r[dentro]
    if len(g) == 0:
        return {"n": 0}
    base = []
    for _ in range(AZARES):
        azar = np.where(np.isfinite(r), rng.random(r.shape), 2.0)
        otras = azar.argsort(1).argsort(1) < s.sum(1)[:, None]
        base.append(float((signo * _diferencia(otras, r) - c > 0).mean()))
    p, error = p_media(g.to_numpy() + c, ent, e.dias)
    return {"n": len(g), "media_pb": round(1e4 * float(g.mean()), 2), "acierto": round(float((g > 0).mean()), 4),
            "acierto_base": round(float(np.mean(base)), 4), "p": p, "error_pb": round(1e4 * error, 2) if np.isfinite(error) else None, "g": g}
