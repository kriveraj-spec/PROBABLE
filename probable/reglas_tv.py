"""Las reglas de operación de la guía «De TradingView a MetaTrader» aplicadas a los avisos de cualquier indicador, y el
comparador señal por señal. Solo simulación sobre velas históricas: no conoce la cuenta ni manda órdenes.

Reglas: vela cerrada y entrada en la apertura siguiente; una sola operación, que el aviso contrario cierra y da vuelta;
stop fijo desde la entrada en la línea del indicador o, si no tiene, en el extremo de las últimas 10 velas; tamaño que
arriesga 0,5 % de la cuenta entre el precio de entrada y el stop, con tope de 1 vez la cuenta (sin apalancar); 500 velas antes del primer aviso.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

RIESGO = 0.005
TOPE = 1.0
CALENTAMIENTO = 500
EXTREMO = 10


@dataclass(frozen=True)
class Modo:
    con_stop: bool
    por_riesgo: bool  # tamaño por riesgo; si no, 1 vez la cuenta


GUIA = Modo(con_stop=True, por_riesgo=True)
SOLO_STOP = Modo(con_stop=True, por_riesgo=False)
SIN_REGLAS = Modo(con_stop=False, por_riesgo=False)


def nivel_stop(b: pd.DataFrame, lado: int, linea: pd.Series | None = None) -> pd.Series:
    """Stop de una operación que se decide al cierre de cada vela. La línea solo vale si queda del lado correcto."""
    extremo = (b.low.rolling(EXTREMO, min_periods=EXTREMO).min() if lado > 0
               else b.high.rolling(EXTREMO, min_periods=EXTREMO).max())
    if linea is None:
        return extremo
    return linea.where((b.close - linea) * lado > 0, extremo)


def primer_toque(o: np.ndarray, h: np.ndarray, lo: np.ndarray, lado: int, stop: float) -> tuple[int, float] | None:
    """(vela, precio) del primer toque del stop. Si la vela abre ya pasada, sale en la apertura y no en el stop."""
    toca = lo <= stop if lado > 0 else h >= stop
    if not toca.any():
        return None
    k = int(np.argmax(toca))
    return k, float(min(o[k], stop) if lado > 0 else max(o[k], stop))


def operar(b: pd.DataFrame, avisos: pd.DataFrame, costo: float, modo: Modo = GUIA,
           calentamiento: int = CALENTAMIENTO) -> tuple[np.ndarray, pd.DataFrame]:
    """Rendimiento neto por vela sobre la cuenta y lista de operaciones. `costo` es la ida y vuelta por unidad."""
    o, h, lo, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    s = avisos.aviso.to_numpy(int)
    stops = {lado: nivel_stop(b, lado, avisos.linea).to_numpy(float) for lado in (1, -1)}
    n, ret, ops = len(c), np.zeros(len(c)), []
    marcas = [i for i in np.flatnonzero(s) if calentamiento <= i < n - 1]
    libre = -1  # última vela ocupada por la operación anterior
    for j, i in enumerate(marcas):
        lado = int(s[i])
        if i < libre:
            continue  # sigue abierta una operación del mismo lado: no se suma
        e = i + 1
        stop = stops[lado][i]
        distancia = lado * (o[e] - stop) / o[e]  # desde la entrada real, no desde el cierre del aviso
        valido = np.isfinite(distancia) and distancia > 0 and lado * (c[i] - stop) > 0
        if (modo.con_stop or modo.por_riesgo) and not valido:
            continue  # sin stop válido, o la apertura ya lo pasó: no se abre
        peso = min(RIESGO / distancia, TOPE) if modo.por_riesgo else 1.0
        contrario = next((k for k in marcas[j + 1:] if s[k] == -lado), None)
        x, precio, motivo = (contrario + 1, o[contrario + 1], "giro") if contrario is not None else (n - 1, c[-1], "fin")
        if modo.con_stop:
            hasta = x if motivo == "giro" else n  # si sale en la apertura de x, esa vela ya no puede tocar el stop
            toque = primer_toque(o[e:hasta], h[e:hasta], lo[e:hasta], lado, stop)
            if toque is not None:
                x, precio, motivo = e + toque[0], toque[1], "stop"
        camino = np.r_[o[e], c[e:x], precio]
        ret[e:x + 1] += peso * lado * np.diff(camino) / o[e]
        ret[e] -= peso * costo / 2
        ret[x] -= peso * costo / 2
        ops.append((i, e, x, lado, peso, motivo, lado * (precio / o[e] - 1) - costo))
        # Tras un stop en la vela x, el aviso de su cierre ya puede abrir; tras un giro, el aviso contrario abre en x.
        libre = x if motivo == "stop" else x - 1
    return ret, pd.DataFrame(ops, columns=["vela", "entra", "sale", "lado", "peso", "motivo", "neto"])


def comparar(nuestros: pd.DataFrame, exportados: pd.DataFrame, tramo: pd.Series | None = None) -> dict:
    """Compara avisos señal por señal. Los dos llevan `time` (apertura de la vela, con zona) y `dir` (1 o −1).
    `tramo` son la primera y la última vela que se comparan; fuera de ahí no se cuenta nada."""
    a, z = (x.assign(time=pd.to_datetime(x.time, utc=True)).loc[x.dir != 0, ["time", "dir"]] for x in (nuestros, exportados))
    if tramo is not None:
        a, z = (x.loc[x.time.between(tramo.iloc[0], tramo.iloc[-1])] for x in (a, z))
    m = z.merge(a, on="time", how="outer", suffixes=("_tradingview", "_probable"))
    igual = m.dir_tradingview == m.dir_probable
    return {"exportados": len(z), "nuestros": len(a), "iguales": int(igual.sum()),
            "porcentaje": 100 * float(igual.mean()) if len(m) else 0.0, "diferencias": m.loc[~igual].reset_index(drop=True)}
