"""Referencia descriptiva de LAB-1 con las mismas ventanas y nominal por operación."""

from decimal import Decimal

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable import laboratorio as lab
from probable.g01 import ET


def separar(ops, inicio, fin):
    """Cada tramo comienza plano. La señal también debe pertenecer al periodo."""
    dentro = (ops.sesion >= inicio) & (ops.d0 >= inicio) & (ops.d1 <= fin)
    toca = (ops.sesion <= fin) & (ops.d1 >= inicio)
    return ops.loc[dentro], int((toca & ~dentro).sum())


class ControlHorario:
    def __init__(self, calendario, barras, capital):
        self.capital = capital
        self.dias = calendario
        self.pos = {d: i for i, d in enumerate(calendario)}
        cal = mcal.get_calendar("NYSE").schedule(calendario[0], calendario[-1])
        if list(cal.index.date) != list(calendario):
            raise ValueError("calendario NYSE incompleto")
        self.cierres = cal.market_close.dt.tz_convert(ET).dt.strftime("%H:%M").to_numpy()
        self.precios = {}
        for activo, b in barras.items():
            periodo = b[b.sesion.isin(calendario)].copy()
            if periodo.duplicated(["sesion", "franja"]).any():
                raise ValueError(f"{activo}: barra duplicada")
            self.precios[activo] = (
                periodo.pivot(index="sesion", columns="franja", values="open").reindex(calendario),
                periodo.pivot(index="sesion", columns="franja", values="close").reindex(calendario),
            )
        self.cache = {}

    def _media(self, activo, h0, h1, salto):
        aperturas, cierres = self.precios[activo]
        if salto in (1, 3) and h0 == h1 == "09:30":
            if h0 not in aperturas:
                raise ValueError("falta apertura diaria")
            # Entrada al día siguiente de la señal. El primer día no tiene señal previa local.
            ent = aperturas[h0].iloc[1:-salto].to_numpy()
            sal = aperturas[h0].iloc[1 + salto :].to_numpy()
        elif salto == 0 and h0 < h1:
            mascara = self.cierres == h1
            ultima = (pd.Timestamp("2000-01-01 " + h1) - pd.Timedelta(minutes=15)).strftime("%H:%M")
            if h0 not in aperturas or ultima not in cierres:
                raise ValueError("falta franja intradía")
            ent = aperturas[h0].to_numpy()[mascara]
            sal = cierres[ultima].to_numpy()[mascara]
        else:
            raise ValueError("ventana ajena a LAB-1")
        if len(ent) < 2 or not all(np.isfinite(x).all() and (x > 0).all() for x in (ent, sal)):
            raise ValueError(f"{activo} {h0}–{h1}: cobertura insuficiente")
        c = lab.costo_lado(activo)
        return self.capital * Decimal(str(float(np.mean((sal / ent) * (1 - c) - (1 + c)))))

    def neto(self, ops):
        """Esperanza monetaria, sin simular una segunda cartera ni ordenar señales."""
        total = Decimal(0)
        for op in ops.itertuples():
            t0, t1 = (pd.Timestamp(t).tz_convert(ET) for t in (op.entrada_t, op.salida_t))
            i, j = self.pos[t0.date()], self.pos[t1.date()]
            h0, h1 = t0.strftime("%H:%M"), t1.strftime("%H:%M")
            if i == j and self.cierres[i] != h1:
                raise ValueError("salida distinta del cierre oficial")
            if self.pos[op.sesion] != i - int(j > i):
                raise ValueError("señal y entrada desalineadas")
            clave = (op.activo, h0, h1, j - i)
            if clave not in self.cache:
                self.cache[clave] = self._media(*clave)
            total += self.cache[clave]
        return total
