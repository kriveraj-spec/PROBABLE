"""Memoria direccional de investigación. Una actualización por sesión cerrada y activo."""

from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable.entradas_dos_horas import PLAZO
from probable.g01 import DURACION, ET, sesion_regular

RASGOS = (
    "constante",
    "salto",
    "sesion_actual",
    "impulso",
    "aceleracion",
    "rango",
    "ubicacion",
    "distancia",
    "actividad",
    "hora",
    "impulso_actividad",
    "impulso_hora",
    "salto_hora",
    "distancia_rango",
)
N = len(RASGOS)
OLVIDO = 0.5 ** (1 / 63)


def contextos(barras):
    """Solo usa la vela recién cerrada, las anteriores y el calendario de la bolsa."""
    if barras.empty or barras.symbol.nunique() != 1 or barras.symbol.isna().any():
        raise ValueError("Se requiere un activo")
    b = sesion_regular(barras)
    if b.empty or b.timestamp.duplicated().any():
        raise ValueError("Sin sesión regular o barras duplicadas")
    precios = b[["open", "high", "low", "close"]]
    if (
        not np.isfinite(precios).all().all()
        or precios.le(0).any().any()
        or (b.high < precios.max(axis=1)).any()
        or (b.low > precios.min(axis=1)).any()
        or not np.isfinite(b.volume).all()
        or b.volume.lt(0).any()
    ):
        raise ValueError("Barra inválida")
    calendario = mcal.get_calendar("NYSE").schedule(
        start_date=b.sesion.iloc[0], end_date=b.sesion.iloc[-1]
    )
    # La última sesión puede seguir en curso en una consulta con futuro oculto.
    cierres_previos = calendario.market_close.iloc[:-1] - DURACION
    if not cierres_previos.isin(b.timestamp).all():
        raise ValueError("Sesión anterior incompleta o ausente")
    grupos = b.groupby("sesion")
    inicio = b.timestamp.dt.tz_convert(ET).dt.normalize() + pd.Timedelta("9h30min")
    if not (b.timestamp == inicio + grupos.cumcount() * DURACION).all():
        raise ValueError("Serie de 15 minutos incompleta o desalineada")
    apertura = grupos.open.transform("first")
    cierre_anterior = b.sesion.map(grupos.close.last().shift())
    previo = grupos.close.shift().fillna(apertura)
    cuadrados = np.log(b.close / previo) ** 2
    varianza = cuadrados.groupby(b.sesion).mean().shift().rolling(20).mean()
    riesgo = np.sqrt(8 * b.sesion.map(varianza))
    riesgo = riesgo.where(riesgo > 0)
    base = b.groupby("franja").volume.transform(
        lambda v: v.shift().rolling(20).median()
    )
    tipico = (b.high + b.low + b.close) / 3
    volumen = grupos.volume.cumsum()
    centro = (tipico * b.volume).groupby(b.sesion).cumsum() / volumen.where(volumen > 0)
    amplitud = b.high - b.low
    tiempo = (b.disponible_desde - inicio) / DURACION
    x = pd.DataFrame(index=b.index)
    x["constante"] = 1.0
    x["salto"] = np.log(apertura / cierre_anterior) / riesgo
    x["sesion_actual"] = np.log(b.close / apertura) / riesgo
    movimiento = np.log(b.close / previo)
    anterior = movimiento.groupby(b.sesion).shift()
    x["impulso"] = (movimiento + anterior) / riesgo
    x["aceleracion"] = (movimiento - anterior) / riesgo
    x["rango"] = amplitud / b.open / riesgo
    x["ubicacion"] = (
        (2 * b.close - b.high - b.low) / amplitud.where(amplitud > 0)
    ).fillna(0)
    x["distancia"] = np.log(b.close / centro) / riesgo
    x["actividad"] = np.log1p(b.volume / base.where(base > 0)) - np.log(2)
    x["hora"] = (tiempo - 9) / 7
    x["impulso_actividad"] = x.impulso * x.actividad
    x["impulso_hora"] = x.impulso * x.hora
    x["salto_hora"] = x.salto * x.hora
    x["distancia_rango"] = x.distancia * x.rango
    x = x.clip(-4, 4)
    x["riesgo"] = riesgo
    x["entrada"] = b.disponible_desde + DURACION
    x["salida"] = x.entrada + PLAZO
    x["activo"] = b.symbol
    x["cierre_sesion"] = b.cierre_sesion
    x.index = pd.DatetimeIndex(b.disponible_desde, name="decision")
    return x.loc[x.salida < x.cierre_sesion].dropna()


@dataclass
class Memoria:
    activo: str
    sesiones: int = 0
    ultima: str | None = None
    gram: np.ndarray = field(default_factory=lambda: np.zeros((N, N)))
    cruzado: np.ndarray = field(default_factory=lambda: np.zeros(N))
    potencia: np.ndarray = field(default_factory=lambda: np.zeros(2))
    producto: np.ndarray = field(default_factory=lambda: np.zeros(2))

    def estado(self):
        estado = asdict(self)
        for clave in ("gram", "cruzado", "potencia", "producto"):
            estado[clave] = estado[clave].tolist()
        return {"version": 1, "rasgos": list(RASGOS), **estado}

    @classmethod
    def restaurar(cls, estado):
        datos = dict(estado)
        if datos.pop("version") != 1 or tuple(datos.pop("rasgos")) != RASGOS:
            raise ValueError("Versión de memoria incompatible")
        for clave, forma in (
            ("gram", (N, N)),
            ("cruzado", (N,)),
            ("potencia", (2,)),
            ("producto", (2,)),
        ):
            matriz = np.asarray(datos[clave], dtype=float)
            if matriz.shape != forma or not np.isfinite(matriz).all():
                raise ValueError("Estado de memoria inválido")
            datos[clave] = matriz
        return cls(**datos)

    def pronosticar(self, dia):
        if (
            dia.empty
            or not dia.activo.eq(self.activo).all()
            or dia.cierre_sesion.nunique() != 1
            or not dia.index.is_unique
            or not dia.index.is_monotonic_increasing
            or (self.ultima and dia.index[0] <= pd.Timestamp(self.ultima))
        ):
            raise ValueError("Se requiere una sesión posterior del mismo activo")
        x = dia.loc[:, RASGOS].to_numpy(dtype=float)
        riesgo = dia.riesgo.to_numpy()
        if (
            not np.isfinite(x).all()
            or not np.isfinite(riesgo).all()
            or (riesgo <= 0).any()
        ):
            raise ValueError("Contexto inválido")
        coef = np.linalg.solve(self.gram + 10 * np.eye(N), self.cruzado)
        aportes = x * coef
        bruto = aportes.sum(axis=1) * riesgo
        pendiente = np.clip(self.producto / (1 + self.potencia), 0, 1)
        factor = np.where(bruto >= 0, pendiente[0], pendiente[1])
        dominante = np.argmax(abs(aportes), axis=1)
        return pd.DataFrame(
            {
                "sesiones_previas": self.sesiones,
                "bruto_estimado": bruto,
                "factor": factor,
                "ajustado": bruto * factor,
                "principal": np.array(RASGOS)[dominante],
                "aporte_principal": aportes[np.arange(len(x)), dominante] * riesgo,
            },
            index=dia.index,
        )

    def cerrar(self, dia, observado, ahora):
        """Recalcula antes de aprender. Un reintento del mismo día no duplica experiencia."""
        if not observado.index.equals(dia.index) or not np.isfinite(observado).all():
            raise ValueError("Faltan resultados exactos o están desordenados")
        if dia.empty or ahora < dia.cierre_sesion.max() or (dia.salida > ahora).any():
            raise ValueError("Sesión todavía abierta")
        pred = self.pronosticar(dia)
        x = dia.loc[:, RASGOS].to_numpy(dtype=float)
        y = np.clip((observado / dia.riesgo).to_numpy(), -4, 4)
        estimado = (pred.bruto_estimado / dia.riesgo).to_numpy()
        por_lado = np.column_stack([np.maximum(estimado, 0), np.minimum(estimado, 0)])
        self.gram = OLVIDO * self.gram + x.T @ x / len(x)
        self.cruzado = OLVIDO * self.cruzado + x.T @ y / len(x)
        self.potencia = OLVIDO * self.potencia + (por_lado**2).mean(axis=0)
        self.producto = OLVIDO * self.producto + por_lado.T @ y / len(x)
        self.sesiones += 1
        self.ultima = dia.cierre_sesion.iloc[0].isoformat()
        return pred
