"""Las seis reglas de FLUJOS_01_PRE y variantes explícitas de reloj y notional."""

import numpy as np
import pandas as pd

from .datos import INV, coste, validar


def actividad(upro, spxu):
    importe = 6 * upro.close_raw * upro.volume + 12 * spxu.close_raw * spxu.volume
    ayer = importe.shift(1)
    umbral = ayer.rolling(20, min_periods=20).median()
    return (ayer > umbral).where(umbral.notna())


def terceros(idx):
    fechas = pd.date_range("2016-01-01", "2024-12-31", freq="WOM-3FRI")
    t = fechas[(fechas.month % 3 == 0) & (fechas != pd.Timestamp("2020-03-20"))]
    return idx[idx.get_indexer(t, method="pad")]


def par(
    datos,
    nombres=("SPY", "TLT"),
    *,
    k=5,
    anticipo=0,
    trimestre=False,
    apertura=False,
    prestamo=True,
):
    """k sesiones desde señal hasta fin, salvo anticipo que adelanta sólo la señal."""
    a, b = nombres
    x, y = datos[a], datos[b]
    idx = x.index
    if k < 1 or anticipo < 0 or not idx.equals(y.index):
        raise ValueError("Ventana o índice del par inválido")
    extremos = (
        pd.Series(np.arange(len(idx)), index=idx)
        .groupby(idx.to_period("Q" if trimestre else "M"))
        .last()
    )
    base = extremos.to_numpy()[:-1]
    fin = extremos.to_numpy()[1:]
    senal = fin - k - anticipo
    entrada = fin - k + int(apertura)
    if (senal <= base).any():
        raise ValueError("Señal anterior a la base")
    c = np.stack([x.close, y.close], axis=1)
    precio = np.stack([x.open, y.open], axis=1) if apertura else c
    lado = -np.sign((c[senal] / c[base]) @ np.array([1.0, -1.0]))
    bruto = lado * ((c[fin] / precio[entrada]) @ np.array([1.0, -1.0])) * 1e4
    dias = (idx[fin] - idx[entrada]).days.to_numpy()
    gastos = coste(a, b) + (100 * dias / 365 if prestamo else 0)
    return pd.DataFrame(
        {
            "bruto": bruto,
            "coste": abs(lado) * gastos,
            "lado": lado,
            "senal": idx[senal],
            "entrada": idx[entrada],
        },
        index=idx[fin],
    )


def cierre(x, y=None, fijo=False):
    def tramo(z):
        return z.c1515 / z.close.shift() - 1, z.close / z.o1530 - 1

    r, cambio = tramo(x)
    if y is not None:
        otro, delta = tramo(y)
        r, cambio = r - otro, cambio - delta
    signo = 1.0 if fijo else np.sign(r)
    gastos = coste("SPY") if y is None else coste("SPY", "IWM")
    return pd.DataFrame({"bruto": signo * cambio * 1e4, "coste": abs(signo) * gastos}).where(
        x.completa
    )


def reembolso(b, fechas, simbolo="TLT"):
    dias = b.index.to_series().diff().dt.days
    return pd.DataFrame(
        {"bruto": (1 - b.open / b.close.shift()) * 1e4, "coste": coste(simbolo) + 100 * dias / 365}
    ).reindex(fechas)


def eventos(sip, externos, contratos):
    x, y = sip["SPY"], sip["IWM"]
    idx = x.index
    validar(idx)
    calendario = pd.read_csv(INV / "flujo_fechas_publicas.csv", parse_dates=["fecha"])

    def fechas(nombre, hora):
        f = calendario.loc[calendario.tipo == nombre]
        t = pd.DatetimeIndex(f.fecha)
        validar(t)
        if not t.isin(idx).all() or not f.hora_ny.eq(hora).all():
            raise ValueError(nombre)
        return t

    russell = fechas("russell", "16:00")
    refund = fechas("reembolso", "08:30")
    ap = actividad(externos["UPRO"], externos["SPXU"])
    diarios = cierre(x).where(ap.notna())
    diarios["activo"] = ap.eq(True)
    ok = x.completa & (np.arange(len(idx)) >= 20)
    return {
        1: diarios.loc[ok],
        2: cierre(x, y).reindex(terceros(idx)),
        3: cierre(y, x, True).reindex(russell),
        4: contratos,
        5: par(sip, trimestre=True, anticipo=1),
        6: reembolso(sip["TLT"], refund),
    }
