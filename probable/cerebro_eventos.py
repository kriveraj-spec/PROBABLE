"""Pieza de eventos del cerebro integrado (LAB-62, metaetiquetado).

Las dos señales de dirección que pasaron su prueba proponen la entrada:
- víspera de la Fed (LAB-44 H2): comprar los 4 índices de las 14:00 de la víspera a las 13:45 del día del anuncio;
- subastas largas del Tesoro (LAB-50 H1): vender TLT en las 5 sesiones que terminan con la subasta (subastas que caen
  en la misma ventana se juntan en un solo evento).

El cerebro decide si toma cada propuesta y con cuánta fuerza (0 a 1), mirando el contexto que ya se conocía al entrar
(tendencia y movimiento reciente del activo, régimen de volatilidad y cómo le fue al último evento del mismo tipo).
Aprende en línea, con una regresión bayesiana del resultado neto (en desvíos) que solo se actualiza cuando el evento
ya terminó. Sin contexto informativo, toma la mitad: la señal tiene ventaja, pero no sabe aún cuándo es mayor.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

ANTES = 5
RASGOS = ["tendencia20", "ultimos5", "regimen_vol", "ultimo_evento", "es_fed"]
NOMBRES = {"tendencia20": "tendencia de 20 sesiones", "ultimos5": "lo que se movió en 5 sesiones",
           "regimen_vol": "volatilidad frente a la del año", "ultimo_evento": "cómo le fue al último evento",
           "es_fed": "es la Fed (no subasta)"}
PREVIA = np.array([1.0, 20.0, 20.0, 20.0, 20.0, 5.0])  # intercepto débil; pendientes escépticas
ESCALA_FUERZA = 0.5  # predicción de +0,5 desvíos → fuerza 1; −0,5 → 0 (no entra)


def subastas(ses: list[date], fechas: list[date], tlt: pd.Series) -> pd.DataFrame:
    """Eventos de subasta: TLT corto desde el cierre 5 sesiones antes hasta el cierre del día de la (última) subasta."""
    idx = {d: i for i, d in enumerate(ses)}
    marcas = sorted(idx[d] for d in fechas if d in idx)
    grupos: list[list[int]] = []
    for i in marcas:
        if grupos and i - ANTES < grupos[-1][-1]:
            grupos[-1].append(i)
        else:
            grupos.append([i])
    filas = []
    for g in grupos:
        a, b = ses[g[0] - ANTES], ses[g[-1]]
        if a in tlt.index and b in tlt.index:
            filas.append({"tipo": "subasta", "activo": "TLT", "dir": -1, "entrada": a, "salida": b,
                          "r": tlt[b] / tlt[a] - 1, "dias": g[-1] - g[0] + ANTES})
    return pd.DataFrame(filas)


def fed(previa: pd.DataFrame, fechas: list[date], ses: list[date]) -> pd.DataFrame:
    """Eventos Fed: media de los 4 índices de 14:00 de la víspera a 13:45 del anuncio (previa de lab44)."""
    idx = {d: i for i, d in enumerate(ses)}
    m = previa.assign(fecha=pd.to_datetime(previa.fecha).dt.date).groupby("fecha").r.mean()
    filas = [{"tipo": "fed", "activo": "SPY", "dir": 1, "entrada": ses[idx[d] - 1], "salida": d, "r": float(m[d]), "dias": 1}
             for d in fechas if d in m.index and d in idx and idx[d] > 0]
    return pd.DataFrame(filas)


def contexto(ev: pd.DataFrame, cierres: dict[str, pd.Series]) -> pd.DataFrame:
    """Rasgos conocidos al entrar: con cierres hasta la sesión ANTERIOR a la entrada (la Fed entra a las 14:00)."""
    out = []
    for e in ev.itertuples():
        c = cierres[e.activo]
        c = c.loc[c.index < e.entrada]
        r = np.log(c).diff().dropna()
        s20 = r.tail(20).std()
        s250 = r.tail(250).std()
        if len(r) < 60 or not s20 > 0:
            out.append(dict.fromkeys(["tendencia20", "ultimos5", "regimen_vol", "sigma"], np.nan))
            continue
        out.append({"tendencia20": e.dir * r.tail(20).sum() / (s20 * np.sqrt(20)),
                    "ultimos5": e.dir * r.tail(5).sum() / (s20 * np.sqrt(5)),
                    "regimen_vol": float(np.log(s20 / s250)), "sigma": float(s20 * np.sqrt(max(e.dias, 1)))})
    return pd.concat([ev.reset_index(drop=True), pd.DataFrame(out)], axis=1)


class Meta:
    """Regresión bayesiana del neto (en desvíos) sobre el contexto; decide fuerza 0..1."""

    def __init__(self):
        self.A = np.diag(PREVIA).astype(float)
        self.b = np.zeros(len(PREVIA))
        self.n = 0

    @staticmethod
    def _u(f: dict) -> np.ndarray:
        return np.array([1.0, *[np.clip(np.nan_to_num(f[k]), -4, 4) for k in RASGOS]])

    def predecir(self, f: dict) -> float:
        return float(self._u(f) @ np.linalg.solve(self.A, self.b))

    def fuerza(self, f: dict) -> float:
        return float(np.clip(0.5 + 0.5 * self.predecir(f) / ESCALA_FUERZA, 0.0, 1.0))

    def porque(self, f: dict) -> str:
        w = np.linalg.solve(self.A, self.b)[1:]
        ap = self._u(f)[1:] * w
        top = np.argsort(-np.abs(ap))[:2]
        return "; ".join(f"{NOMBRES[RASGOS[j]]} {'a favor' if ap[j] > 0 else 'en contra'}" for j in top if abs(ap[j]) > 1e-3)

    def aprender(self, f: dict, y: float) -> None:
        u = self._u(f)
        self.A += np.outer(u, u)
        self.b += u * float(np.clip(y, -4, 4))
        self.n += 1

    def a_dict(self) -> dict:
        return {"A": self.A.tolist(), "b": self.b.tolist(), "n": self.n, "rasgos": RASGOS}

    @classmethod
    def de_dict(cls, d: dict) -> Meta:
        m = cls()
        m.A, m.b, m.n = np.array(d["A"]), np.array(d["b"]), d["n"]
        return m


def recorrer(ev: pd.DataFrame, costos: dict[str, float], m: Meta | None = None) -> tuple[pd.DataFrame, Meta]:
    """Decide cada evento en orden de entrada y aprende de los que ya terminaron antes de esa entrada."""
    m = m or Meta()
    ev = ev.sort_values(["entrada", "tipo"]).reset_index(drop=True)
    ev["es_fed"] = (ev.tipo == "fed").astype(float)
    ev["neto"] = ev.dir * ev.r - ev.activo.map(costos)
    ev["y"] = ev.neto / ev.sigma
    ev["ultimo_evento"] = np.nan
    pendientes: list[int] = []
    fuerza, pred, porque = [], [], []
    ultimo: dict[str, float] = {}
    for i, e in ev.iterrows():
        for j in [j for j in pendientes if ev.at[j, "salida"] < e.entrada]:
            if np.isfinite(ev.at[j, "y"]):
                m.aprender(ev.loc[j].to_dict(), ev.at[j, "y"])
                ultimo[ev.at[j, "tipo"]] = ev.at[j, "y"]
            pendientes.remove(j)
        ev.at[i, "ultimo_evento"] = ultimo.get(e.tipo, 0.0)
        f = ev.loc[i].to_dict()
        fuerza.append(m.fuerza(f) if np.isfinite(e.sigma) else 0.0)
        pred.append(m.predecir(f))
        porque.append(m.porque(f))
        pendientes.append(i)
    for j in pendientes:  # al final, aprende también de los que terminaron (estado para el vivo)
        if np.isfinite(ev.at[j, "y"]):
            m.aprender(ev.loc[j].to_dict(), ev.at[j, "y"])
    return ev.assign(fuerza=fuerza, prediccion=pred, porque=porque), m
