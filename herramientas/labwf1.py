"""LAB-WF1: ¿su manera de elegir ideas gana de verdad? (investigacion/LAB_WF1.md)

Revive 2000–2024 año por año: elige solo con los seis años anteriores y sigue todo lo elegido el año siguiente.
Uso: uv run python -m herramientas.labwf1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labwf1.json"
INFORME = RAIZ / "investigacion" / "LAB_WF1_resultados.md"
SEMILLA = 20261229
IDEAS = 3000
ANIOS = tuple(range(2000, 2025))
MITAD = 2012
ATRAS = 6


class Idea:
    """Los casos de una idea en toda la historia: día de entrada, de salida y resultado."""

    def __init__(self, m: ex.Mercado, e: ex.Espec, cualquiera: dict):
        self.e, self.canasta = e, canastas.es(e.activo)
        pos = {d: i for i, d in enumerate(m.ses)}
        g = ex.ganancias(m, e)
        self.ent = np.array([pos[d] for d in g.index], dtype=int) + e.desfase - 1
        self.sal, self.g = self.ent + e.dias, g.to_numpy(dtype=float).copy()
        if self.canasta:
            self.costo = canastas.costo(m, e.activo)
            return
        self.costo = m.costos[e.activo] + (m.costos[e.modo[3:]] if e.modo.startswith("vs_") else 0.0)
        clave = (e.activo, e.dias, e.modo, e.filtro)
        if clave not in cualquiera:  # la misma regla en un día cualquiera
            b = ex.ganancias(m, ex.Espec("fin_mes", e.activo, 1, e.dias, e.modo, e.filtro), anclas=m.ses)
            cualquiera[clave] = np.array([pos[d] for d in b.index], dtype=int), b.to_numpy(dtype=float)
        self.base = cualquiera[clave]


def elegida(i: Idea, a: int, medio: int, b: int) -> bool | None:
    """¿Pasa el diseño con lo que entró desde la sesión `a` y salió antes de `b`? None si tuvo pocos casos."""
    ok = (i.ent >= a) & (i.sal < b)
    g, ent = i.g[ok], i.ent[ok]
    if len(g) < ex.N_MIN:
        return None
    primera = ent < medio
    if primera.all() or not primera.any() or min(g.mean(), g[primera].mean(), g[~primera].mean()) <= 0:
        return False
    if i.canasta:
        return canastas.p_media(g + i.costo, ent, i.e.dias)[0] < ex.P_DISENO
    dia, x = i.base
    x = x[(dia >= a) & (dia + i.e.dias < b)]
    return bool(len(x) > 50 and x.std() > 0 and stats.norm.sf((g.mean() - x.mean()) / (x.std() / np.sqrt(len(g)))) < ex.P_DISENO)


def siguiente(i: Idea, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
    """Lo que dejó el año siguiente: neto de costos y sin lo que da un día cualquiera."""
    ok = (i.ent >= a) & (i.ent < b)
    if i.canasta or not ok.any():
        return i.ent[ok], i.g[ok]
    dia, x = i.base
    x = x[(dia >= a) & (dia < b)]
    return i.ent[ok], i.g[ok] - (x.mean() if len(x) else 0.0) - i.costo


def p_meses(s: pd.Series, atras: int = 3) -> float:
    """p de una cola con Newey-West. Un mes sin operaciones ocupa su lugar en el calendario, pero no cuenta como dato."""
    x, n = s.to_numpy(dtype=float), len(s)
    if n < 12 or x.std() == 0:
        return 1.0
    d = np.zeros(int(s.index[-1] - s.index[0]) + 1)
    d[s.index.to_numpy(dtype=int) - int(s.index[0])] = x - x.mean()
    v = float(d @ d) + 2 * sum((1 - k / (atras + 1)) * float(d[k:] @ d[:-k]) for k in range(1, atras + 1))
    return float(stats.t.sf(x.mean() / (np.sqrt(max(v, float(d @ d))) / n), n - 1))


def estudio(m: ex.Mercado, ideas: int = IDEAS, anios: tuple[int, ...] = ANIOS) -> dict:
    rng = np.random.default_rng(SEMILLA)
    activos = [a for a in ml.REPRESENTANTES if a in m.cierres]
    cualquiera: dict = {}
    especs = ex.sortear(activos, rng, set(), ideas // 2) + canastas.sortear(rng, set(), ideas - ideas // 2)
    todas = [Idea(m, e, cualquiera) for e in especs if m.tiene(e.evento)]
    dias = np.array(m.ses)
    corte = {y: int(np.searchsorted(dias, date(y, 1, 1))) for y in range(anios[0] - ATRAS, anios[-1] + 2)}
    mes = np.array([d.year * 12 + d.month for d in m.ses])
    filas, cuantas = [], {}
    for y in anios:
        cuantas[y] = 0
        for i in todas:
            si = elegida(i, corte[y - ATRAS], corte[y - ATRAS // 2], corte[y])
            if si is None:
                continue
            cuantas[y] += si
            ent, x = siguiente(i, corte[y], corte[y + 1])
            filas += [(mes[k], y, si, i.canasta, v) for k, v in zip(ent, x, strict=True)]
    f = pd.DataFrame(filas, columns=["mes", "anio", "si", "canasta", "x"])

    def resume(q: pd.DataFrame) -> dict:
        s = q[q.si].groupby("mes").x.mean()
        dif = (s - q[~q.si].groupby("mes").x.mean()).dropna()
        por = s.groupby((s.index - 1) // 12).mean()
        return {"operaciones": int(q.si.sum()), "meses": len(s), "media_pb": round(1e4 * float(s.mean()), 2) if len(s) else 0.0,
                "p": p_meses(s), "mitades_pb": [round(1e4 * float(s[k].mean()), 2) if k.any() else 0.0
                for k in ((s.index - 1) // 12 < MITAD, (s.index - 1) // 12 >= MITAD)],
                "contra_no_elegidas_pb": round(1e4 * float(dif.mean()), 2) if len(dif) else 0.0, "p_contra": p_meses(dif),
                "anios_a_favor": f"{int((por > 0).sum())}/{len(por)}"}
    r = {"ideas": len(todas), "elegidas_por_anio": cuantas, "todo": resume(f), "un_activo": resume(f[~f.canasta]), "canasta": resume(f[f.canasta])}
    t = r["todo"]
    r["pasa"] = bool(t["p"] < 0.05 and t["p_contra"] < 0.05 and min(t["mitades_pb"]) > 0)
    return r


def texto(r: dict) -> str:
    filas = [f"| {n} | {t['operaciones']} | {t['media_pb']:+.1f} | {t['p']:.4f} | {t['mitades_pb'][0]:+.1f} / {t['mitades_pb'][1]:+.1f} | "
             f"{t['contra_no_elegidas_pb']:+.1f} | {t['p_contra']:.4f} | {t['anios_a_favor']} |"
             for n, t in (("**Todo (decide)**", r["todo"]), ("Un activo", r["un_activo"]), ("Canasta", r["canasta"]))]
    n = list(r["elegidas_por_anio"].values())
    return "\n".join([
        "# LAB-WF1 · resultados", "", "Generado por `herramientas/labwf1.py`. Netos de costos y sin lo que da un día cualquiera.", "",
        f"{r['ideas']} ideas al azar; cada año eligió entre {min(n)} y {max(n)}.", "",
        "| Grupo | Operaciones | pb por operación | p | 2000–11 / 2012–24 | Contra no elegidas | p | Años a favor |",
        "|---|---:|---:|---:|---:|---:|---:|---:|", *filas, "", f"**{'Pasa' if r['pasa'] else 'No pasa'}.**", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(ml.mercado(Path(carpeta) / "memoria_larga"))
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
