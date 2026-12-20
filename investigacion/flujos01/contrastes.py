"""Diagnósticos solicitados durante la revisión independiente de LAB-76.

Comparaciones posteriores al registro. No intervienen en los seis veredictos.
"""

import numpy as np
import pandas as pd

from .auditoria import estadisticas
from .datos import coste
from .eventos import par


def lotes(c, fechas):
    """LAB-62/76 vuelve a entrar si una subasta acaba justo en otra entrada."""
    fin = c.index.get_indexer(fechas)
    if (fin < 5).any() or not fechas.is_monotonic_increasing:
        raise ValueError("Falta historia de subasta o secuencia inválida")
    grupos = np.split(fin, np.flatnonzero(np.diff(fin) >= 5) + 1)
    abre = [g[0] - 5 for g in grupos]
    cierra = [g[-1] for g in grupos]
    return pd.DataFrame(
        {
            "bruto": 1e4 * (1 - c.iloc[cierra].to_numpy() / c.iloc[abre].to_numpy()),
            "coste": coste("TLT"),
        },
        index=c.index[cierra],
    )


def trimestral(sip, trimestrales):
    """Mismos precios, fechas, costes y demora. Sólo cambia la base de la señal."""
    mes = par(sip, anticipo=1).loc[trimestrales.index]
    dif = pd.DataFrame(
        {"bruto": trimestrales.bruto - mes.bruto, "coste": trimestrales.coste - mes.coste}
    )
    return {
        "mes": estadisticas(mes),
        "trimestre_menos_mes": estadisticas(dif),
        "coinciden_juicio": int((mes.lado == trimestrales.lado).loc["2022":].sum()),
    }


def reconciliar(sip, fechas, casos):
    # Si el viernes de abril es festivo se adelanta el VX de marzo. La omisión de
    # cada uno de estos dos contratos también pierde el par del mes anterior.
    vx = casos[4]
    omitidos = vx.index.to_period("M").isin(
        pd.PeriodIndex(["2019-02", "2019-03", "2022-02", "2022-03", "2024-11"], freq="M")
    )
    return {
        "VX_muestra_LAB76": estadisticas(vx.loc[~omitidos]),
        "subastas_LAB76": estadisticas(lotes(sip["TLT"].fijo_close, fechas)),
        "base_mensual": trimestral(sip, casos[5]),
    }
