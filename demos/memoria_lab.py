"""Demostración local de memoria con LAB-1 y sesiones sintéticas, sin archivos de mercado."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

from probable import laboratorio as lab
from probable.evaluador import evaluar
from probable.evaluador import informe as informe_predictivo
from probable.memoria_lab import registrar, resumen


def main():
    cal = mcal.get_calendar("NYSE").schedule("2020-01-02", "2022-01-31")
    dias = list(cal.index.date)
    tiempos = pd.DatetimeIndex(
        [
            t
            for inicio, fin in zip(cal.market_open, cal.market_close, strict=True)
            for t in pd.date_range(inicio, fin, freq="15min", inclusive="left")
        ]
    )
    local = tiempos.tz_convert("America/New_York")
    rng = np.random.default_rng(42)
    precios = 100 * np.exp(rng.normal(0, 0.002, len(tiempos)).cumsum())
    b = pd.DataFrame(
        {
            "timestamp": tiempos,
            "sesion": local.date,
            "franja": local.strftime("%H:%M"),
            "open": np.r_[100, precios[:-1]],
            "close": precios,
        }
    )
    b["high"] = b[["open", "close"]].max(axis=1)
    b["low"] = b[["open", "close"]].min(axis=1)
    d = lab.diario(b)
    estrategias = lab.catalogo()
    ops = pd.concat([lab.operaciones(e, b, d, "SPY") for e in estrategias], ignore_index=True)
    with TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "demo.sqlite"

        def cargar():
            return registrar(ruta, "demo-42", "SPY", ops, d["cierre"], dias)

        primera = cargar()
        segunda = cargar()
        informe = resumen(ruta, "demo-42", "2022-01-01T05:00Z")
        if (
            primera["nuevas"] != segunda["repetidas"]
            or informe.operaciones.sum() != primera["nuevas"]
        ):
            raise RuntimeError("los totales de la memoria no coinciden")
        print(f"Simulación ficticia con {len(estrategias)} estrategias y {len(ops)} operaciones.")
        print(primera)
        print(f"Registros nuevos al repetir la carga: {segunda['nuevas']}")
        print(informe.groupby(["direccion", "volatilidad"]).operaciones.sum().to_string())
        detalle = evaluar(ruta, "demo-42", "2022-01-01T05:00Z")
        tabla = informe_predictivo(detalle)
        print("Evaluación retrospectiva ficticia. Menor Brier indica menor error.")
        print(tabla.to_string(index=False))
        print(f"Contexto usado en {tabla.con_contexto.sum()} de {len(detalle)} operaciones.")
        for campo in ("p_base", "p_modelo"):
            error = ((detalle[campo] - detalle.positivo) ** 2).mean()
            print(f"Brier por operación de {campo} = {error:.6f}")
        print(
            f"Menor error en {(tabla.mejora > 0).sum()} estrategias, "
            f"mayor en {(tabla.mejora < 0).sum()} y sin contexto suficiente en "
            f"{(tabla.con_contexto == 0).sum()}."
        )


if __name__ == "__main__":
    main()
