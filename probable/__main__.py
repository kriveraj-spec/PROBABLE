"""Demostración del paso 3: uv run python -m probable

Recorre el escenario ficticio, simula un reinicio a mitad de camino y muestra los avisos.
La bitácora se escribe en una carpeta temporal y se borra al terminar.
"""

import sys
import tempfile
from pathlib import Path

from probable.escenario import eventos, registro_demo
from probable.motor import Motor

DEMO = registro_demo()  # evidencia inventada solo para el escenario ficticio

ACTIVO = "ACTIVO-FICTICIO"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    todos = eventos()
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "bitacora.jsonl"
        motor = Motor(ruta, ACTIVO, registro=DEMO)
        for e in todos[:24]:  # hasta la entrada simulada
            motor.procesar(e)
        print("--- Reinicio simulado del proceso ---")
        motor = Motor(ruta, ACTIVO, registro=DEMO)  # reconstruye desde la bitácora
        for e in todos:  # se reenvían todos: los repetidos se ignoran
            motor.procesar(e)
        for aviso in motor.avisos:
            print(aviso.texto(ACTIVO))
        print(f"\nEfectivo ficticio final: {motor.efectivo}")
        print(f"Operaciones: {len(motor.operaciones)} · Avisos: {len(motor.avisos)}")


if __name__ == "__main__":
    main()
