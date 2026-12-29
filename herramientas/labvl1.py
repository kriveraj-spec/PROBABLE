"""LAB-VL1: buscar en 22 años y comprobar en 9, ¿ve ganancias más chicas sin dar falsas alarmas? (investigacion/LAB_VL1.md)

Uso: uv run python -m herramientas.labvl1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from herramientas import labpo1
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labvl1.json"
INFORME = RAIZ / "investigacion" / "LAB_VL1_resultados.md"
ANTES, AHORA = (date(2022, 1, 1), date(2025, 1, 1)), ml.RECIENTE
MENOS_RUIDO = 0.65


def medir(m: ex.Mercado, tramo: tuple[date, date], ideas: int, corridas: int) -> dict:
    antes = labpo1.TRAMO
    labpo1.TRAMO = tramo
    try:
        return labpo1.estudio(m, ideas, corridas)
    finally:
        labpo1.TRAMO = antes


def estudio(m: ex.Mercado, ideas: int = labpo1.IDEAS, corridas: int = labpo1.CORRIDAS) -> dict:
    r = {"antes": medir(m, ANTES, ideas, 1), "ahora": medir(m, AHORA, ideas, corridas)}
    a, b = r["antes"], r["ahora"]
    r["razon_sola"] = round(b["error_sola_pb"] / a["error_sola_pb"], 3)
    r["razon_canasta"] = round(b["error_canasta_pb"] / a["error_canasta_pb"], 3)
    r["adopta"] = bool(b["honrada"] and max(r["razon_sola"], r["razon_canasta"]) <= MENOS_RUIDO)
    return r


def texto(r: dict) -> str:
    a, b = r["antes"], r["ahora"]
    f = b["falsas"]
    filas = [f"| {n} | {a[k]} | {b[k]} |" for n, k in (("Error típico, un activo (pb)", "error_sola_pb"), ("Error típico, canasta (pb)", "error_canasta_pb"),
             ("Tendría que ganar, un activo (pb)", "necesita_sola_pb"), ("Tendría que ganar, canasta (pb)", "necesita_canasta_pb"))]
    filas += [f"| Detecta {k} pb con {n} | {100 * a['detecta'][k][c]:.0f} % | {100 * b['detecta'][k][c]:.0f} % |"
              for k in ("40", "80") for n, c in (("un activo", "sola"), ("canasta", "canasta"))]
    return "\n".join([
        "# LAB-VL1 · resultados", "", "Generado por `herramientas/labvl1.py`. No mira qué idea gana.", "",
        "| | Comprobar en 2022–24 | Comprobar en 2016–24 |", "|---|---:|---:|", *filas, "",
        (f"**Falsas alarmas** en {b['pruebas_al_azar']} pruebas donde no puede haber nada: {100 * f['0.05']:.1f} % bajo 0,05; "
         f"{100 * f['0.01']:.2f} % bajo 0,01; {100 * f['0.001']:.3f} % bajo 0,001."), "",
        f"**{'Se adopta' if r['adopta'] else 'No se adopta'}.**", ""])


def main(carpeta: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(ml.mercado(Path(carpeta) / "memoria_larga"))
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
