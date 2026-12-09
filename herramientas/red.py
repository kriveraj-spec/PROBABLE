"""Reintentos para las consultas de red de la rutina (Alpaca y FRED)."""

import time


def reintentar(fn, intentos: int = 3, espera: float = 5.0, dormir=time.sleep):
    """Llama a fn hasta `intentos` veces con espera creciente. Los ValueError no se reintentan:
    significan datos inválidos o vacíos, no un fallo de red."""
    for i in range(intentos):
        try:
            return fn()
        except ValueError:
            raise
        except Exception:
            if i == intentos - 1:
                raise
            dormir(espera * 2**i)
    return None
