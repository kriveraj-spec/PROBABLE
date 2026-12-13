"""El despertador de la nube (cron-job.org, minutos 5 y 35) debe caer dentro del plazo de voto de cada franja.

Codex detectó el 13-dic que codex-v1 solo votaba en las corridas de :35, siempre fuera de plazo (10:35 > 10:30).
"""
import re
from datetime import timedelta
from pathlib import Path

import pandas as pd

from probable import intradia, sombra_intradia

YML = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "paper.yml"
RETRASO_DATOS = timedelta(minutes=20)  # intradia_vivo pide barras hasta ahora − 20 min (SIP gratis)
DEMORA = timedelta(minutes=8)          # arranque de Actions + uv + corrida de horas, aproximado


def _vota_en(minuto: int) -> bool:
    texto = YML.read_text(encoding="utf-8")
    bloque = texto[:texto.index("herramientas.cerebro_direccion")]
    cond = re.findall(r'date -u \+%M\)" -(lt|ge) (\d+)', bloque)[-1]
    return minuto < int(cond[1]) if cond[0] == "lt" else minuto >= int(cond[1])


def test_cada_franja_tiene_una_corrida_que_vota_en_plazo():
    dia = pd.Timestamp("2026-12-14 09:30", tz=intradia.ZONA)
    corridas = [dia.normalize() + pd.Timedelta(hours=h, minutes=m) for h in range(9, 16) for m in (5, 35)]
    for f in sombra_intradia.FRANJAS:
        inicio = dia + f * intradia.VELA
        cierre, limite = inicio + intradia.VELA, inicio + intradia.VELA + sombra_intradia.TOLERANCIA
        buenas = [t for t in corridas if _vota_en(t.minute)
                  and cierre <= t + DEMORA <= limite and inicio <= t - RETRASO_DATOS]
        assert buenas, f"franja {f}: ninguna corrida vota entre {cierre:%H:%M} y {limite:%H:%M}"
