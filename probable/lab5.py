"""LAB-5: cambio de mes y momentum de industrias con historia larga (investigacion/LAB5.md).

Rendimientos diarios de cierre a cierre (biblioteca de French). El costo se cobra como si se
operara el ETF equivalente: SPY para el mercado y el promedio de los ETF sectoriales para las
industrias, con los diferenciales medidos en G01 (supuesto optimista para décadas antiguas)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable.laboratorio import costo_lado

COSTO_MERCADO = costo_lado("SPY")
COSTO_SECTOR = float(np.mean([costo_lado(s) for s in ("XLF", "XLK", "XLE", "XLV")]))

PERIODOS = {  # fijados en el protocolo antes de mirar rendimientos
    "diseno": ("1926-07-01", "1987-12-31"),
    "posterior_publicacion": ("1988-01-01", "2005-12-31"),  # solo descriptivo
    "validacion": [("2006-01-01", "2015-12-31"), ("2022-01-01", "2024-12-31")],
    "visto_en_lab4": ("2016-01-01", "2021-12-31"),  # solo descriptivo
}


@dataclass(frozen=True)
class Variante:
    nombre: str
    familia: str  # 'TOM' o 'IND'
    antes: int = 1  # TOM: sesiones del mes que termina dentro de la ventana
    despues: int = 3  # TOM: sesiones del mes nuevo dentro de la ventana
    meses: int = 0  # IND: meses de historia
    saltar: int = 0  # IND: meses recientes que se omiten
    n: int = 3  # IND: industrias compradas


def catalogo() -> list[Variante]:
    return [Variante("TOM_-1_+3", "TOM", 1, 3), Variante("TOM_-4_+3", "TOM", 4, 3),
            Variante("IND_6_0", "IND", meses=6, saltar=0), Variante("IND_12_1", "IND", meses=12, saltar=1)]


def periodo(fecha: pd.Timestamp) -> str:
    for nombre, rango in PERIODOS.items():
        tramos = rango if isinstance(rango, list) else [rango]
        if any(pd.Timestamp(a) <= fecha <= pd.Timestamp(b) for a, b in tramos):
            return nombre
    raise ValueError(f"fecha fuera de los periodos de LAB-5: {fecha:%Y-%m-%d}")


def tom(v: Variante, r: pd.Series, periodizar=None, costo: float = COSTO_MERCADO) -> pd.DataFrame:
    """Una fila por cambio de mes. x = rendimiento compuesto de la ventana, neto de un costo de
    ida y vuelta, menos el rendimiento medio compuesto de una ventana de la misma longitud en
    el mismo periodo (todas las posiciones posibles)."""
    periodo_de = periodizar or periodo
    if (r.abs() > 0.5).mean() > 0.01:
        raise ValueError("la serie parece de precios, no de rendimientos diarios")
    r = r.sort_index()
    mes = r.index.to_period("M")
    ultimo = np.flatnonzero(mes[:-1] != mes[1:])  # última sesión de cada mes
    largo = v.antes + v.despues
    log = np.log1p(r.to_numpy())
    acum = np.concatenate([[0.0], np.cumsum(log)])
    filas = []
    for u in ultimo:
        i, j = u - v.antes + 1, u + v.despues + 1  # sesiones [i, j)
        if i < 0 or j > len(r):
            continue
        bruto = np.expm1(acum[j] - acum[i])
        a, b = periodo_de(r.index[i]), periodo_de(r.index[j - 1])
        filas.append({"fecha": r.index[j - 1], "periodo": a if a == b else "cruce", "bruto": bruto,
                      "neto": (1 + bruto) * (1 - costo) / (1 + costo) - 1})
    op = pd.DataFrame(filas)
    ventanas = pd.Series(np.expm1(acum[largo:] - acum[:-largo]), index=r.index[largo - 1:])
    ref = ventanas.groupby(ventanas.index.map(periodo_de)).mean()
    op["x"] = op["neto"] - op["periodo"].map(ref)
    op.insert(0, "estrategia", v.nombre)
    return op


def industria(v: Variante, r: pd.DataFrame) -> pd.DataFrame:
    """Una fila por mes. Al cierre del mes t se ordenan las industrias por su rendimiento de los
    meses [t−meses+1+saltar … t−saltar] y se compran las n mejores durante el mes t+1.
    x = neto de la cartera − rendimiento igual ponderado de todas las industrias en t+1."""
    mensual = (1 + r).groupby(r.index.to_period("M")).prod() - 1
    fin = r.groupby(r.index.to_period("M")).apply(lambda g: g.index[-1])
    pasado = (np.log1p(mensual).rolling(v.meses - v.saltar).sum().shift(v.saltar))
    filas = []
    for k in range(v.meses, len(mensual) - 1):
        ranking = pasado.iloc[k].sort_values(ascending=False, kind="stable")
        elegidas = ranking.index[: v.n]
        siguiente = mensual.iloc[k + 1]
        bruto = siguiente[elegidas].mean()
        neto = (1 + bruto) * (1 - COSTO_SECTOR) / (1 + COSTO_SECTOR) - 1
        filas.append({"fecha": fin.iloc[k + 1], "elegidas": ",".join(elegidas), "bruto": bruto,
                      "neto": neto, "x": neto - siguiente.mean()})
    op = pd.DataFrame(filas)
    op["periodo"] = op["fecha"].map(periodo)
    op.insert(0, "estrategia", v.nombre)
    return op
