"""LAB-4: rotación, tendencia y calendario de baja frecuencia (investigacion/LAB4.md).

Funciones puras sobre un panel de aperturas y cierres diarios (sesiones × ETF). La señal usa
solo cierres hasta la sesión de señal; la entrada y la salida son aperturas posteriores."""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

from probable.laboratorio import costo_lado

INICIO_VALIDACION, INICIO_PRUEBA = date(2022, 1, 1), date(2025, 1, 2)
SESIONES_MES = {1: 21, 3: 63, 6: 126, 12: 252}


@dataclass(frozen=True)
class Variante:
    nombre: str
    familia: str  # 'R' rotación, 'T' tendencia, 'C' calendario
    meses: int = 0
    n: int = 0
    ventana: str = ""  # 'cambio_mes' o 'vispera'


def catalogo() -> list[Variante]:
    v = [Variante(f"R_L{m}_N{n}", "R", meses=m, n=n) for m in (1, 3, 6, 12) for n in (1, 3)]
    v += [Variante(f"T_L{m}", "T", meses=m) for m in (6, 12)]
    v += [Variante("C_cambio_mes", "C", ventana="cambio_mes"), Variante("C_vispera", "C", ventana="vispera")]
    return v


def panel(diarios: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aperturas y cierres alineados en las sesiones comunes a todos los ETF."""
    aperturas = pd.DataFrame({s: d["apertura"] for s, d in diarios.items()}).dropna()
    cierres = pd.DataFrame({s: d["cierre"] for s, d in diarios.items()}).loc[aperturas.index]
    if any(s >= INICIO_PRUEBA for s in aperturas.index):
        raise ValueError("prueba final: fuera de LAB-4")
    return aperturas, cierres


def periodo(entrada: date, salida: date) -> str:
    def p(s: date) -> str:
        if s >= INICIO_PRUEBA:
            raise ValueError("prueba final: prohibido en LAB-4")
        return "diseno" if s < INICIO_VALIDACION else "validacion"
    a, b = p(entrada), p(salida)
    return a if a == b else "cruce"


def fin_de_mes(sesiones: pd.Index) -> np.ndarray:
    """Posiciones de la última sesión de cada mes (excepto el último mes, que puede estar incompleto)."""
    mes = pd.Series([(s.year, s.month) for s in sesiones])
    return np.flatnonzero(mes.ne(mes.shift(-1)).to_numpy())[:-1]


def visperas(sesiones: pd.Index) -> np.ndarray:
    """Posiciones de sesiones seguidas por al menos un día hábil (lunes a viernes) sin sesión."""
    s = pd.to_datetime(pd.Index(sesiones))
    salto = np.array([np.busday_count(a.date(), b.date()) for a, b in itertools.pairwise(s)])
    return np.flatnonzero(salto > 1)


def _rendimiento(aperturas: pd.DataFrame, i: int, j: int) -> pd.Series:
    return aperturas.iloc[j] / aperturas.iloc[i] - 1


def _neto(bruto: pd.Series) -> pd.Series:
    c = pd.Series({s: costo_lado(s) for s in bruto.index})
    return (1 + bruto) * (1 - c) / (1 + c) - 1


def operaciones(v: Variante, aperturas: pd.DataFrame, cierres: pd.DataFrame) -> pd.DataFrame:
    """Una fila por operación: mes (unidad de remuestreo), activo, entrada, salida, bruto, neto
    y periodo. En rotación la fila es la cartera del mes (activo = lista elegida) y lleva además
    el rendimiento bruto igual ponderado de los 10 ETF ('todos')."""
    ses = aperturas.index
    n = len(ses)
    filas = []
    if v.familia in ("R", "T"):
        largo = SESIONES_MES[v.meses]
        inicio = SESIONES_MES[12] if v.familia == "R" else largo
        fm = fin_de_mes(ses)
        for k, e in enumerate(fm[:-1]):
            if e < inicio:
                continue
            i, j = e + 1, fm[k + 1] + 1
            if j >= n:
                break
            pasado = cierres.iloc[e] / cierres.iloc[e - largo] - 1
            bruto = _rendimiento(aperturas, i, j)
            neto = _neto(bruto)
            base = {"mes": (ses[i].year, ses[i].month), "entrada": ses[i], "salida": ses[j],
                    "periodo": periodo(ses[i], ses[j])}
            if v.familia == "R":
                elegidos = pasado.sort_values(ascending=False, kind="stable").index[: v.n]
                filas.append(base | {"activo": ",".join(elegidos), "bruto": bruto[elegidos].mean(),
                                     "neto": neto[elegidos].mean(), "todos": bruto.mean()})
            else:
                for a in pasado.index[pasado > 0]:
                    filas.append(base | {"activo": a, "bruto": bruto[a], "neto": neto[a]})
    else:
        if v.ventana == "cambio_mes":
            pares = [(e, e + 4) for e in fin_de_mes(ses) if e + 4 < n]
        else:
            pares = [(e, e + 1) for e in visperas(ses) if e + 1 < n]
        for i, j in pares:
            bruto = _rendimiento(aperturas, i, j)
            neto = _neto(bruto)
            for a in bruto.index:
                filas.append({"mes": (ses[i].year, ses[i].month), "entrada": ses[i], "salida": ses[j],
                              "periodo": periodo(ses[i], ses[j]), "activo": a,
                              "bruto": bruto[a], "neto": neto[a]})
    op = pd.DataFrame(filas)
    op.insert(0, "estrategia", v.nombre)
    return op


def referencia(v: Variante, aperturas: pd.DataFrame, periodo_ref: str) -> pd.Series:
    """Rendimiento bruto medio por ETF de la misma ventana en todas las ocasiones del periodo:
    meses completos (T), ventanas de 4 sesiones (cambio de mes) o de 1 sesión (víspera)."""
    ses = aperturas.index
    if v.familia == "T":
        fm = fin_de_mes(ses)
        pares = [(e + 1, f + 1) for e, f in itertools.pairwise(fm) if f + 1 < len(ses)]
    else:
        h = 4 if v.ventana == "cambio_mes" else 1
        pares = [(i, i + h) for i in range(len(ses) - h)]
    pares = [(i, j) for i, j in pares if periodo(ses[i], ses[j]) == periodo_ref]
    return pd.DataFrame([_rendimiento(aperturas, i, j) for i, j in pares]).mean()


def excesos(v: Variante, op: pd.DataFrame, aperturas: pd.DataFrame, periodo_ref: str) -> pd.Series:
    if v.familia == "R":
        return op["neto"] - op["todos"]
    return op["neto"] - op["activo"].map(referencia(v, aperturas, periodo_ref))
