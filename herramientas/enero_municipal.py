"""Rebote de enero de 2027 en fondos cerrados municipales, sin órdenes (protocolo en investigacion/ENERO_MUNICIPAL.md).

La primera corrida anota la lista; solo vale antes del cierre del 30 de diciembre de 2026. Las siguientes califican cada
ventana cuando ya terminó. Uso: uv run python -m herramientas.enero_municipal CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import UTC, date, datetime

import pandas as pd

from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo, barras
from herramientas.labmm9 import COSTO, MINIMO, REFERENCIA, exceso, fondos

LISTA = RAIZ / "calibraciones" / "enero_municipal_2027.json"
INFORME = RAIZ / "investigacion" / "ENERO_MUNICIPAL_resultados.md"
LIMITE = datetime(2026, 12, 30, 21, 0, tzinfo=UTC)  # 16:00 de Nueva York
ARCHIVO, ENTRADA = date(2026, 12, 15), date(2026, 12, 30)
SALIDAS = {"corta": date(2027, 1, 7), "larga": date(2027, 1, 29)}


def pendientes(lista: dict, ahora: datetime) -> list[str]:
    """Ventanas que ya terminaron (desde el día siguiente a la salida) y siguen sin nota."""
    return [k for k, s in SALIDAS.items() if ahora.date() > s and k not in lista.get("resultado", {})]


def nota(p: pd.DataFrame, salida: date) -> dict:
    x, n, cortados = exceso(p, ENTRADA, salida)
    return {"neto_pb": 1e4 * (x - COSTO), "bruto_pb": 1e4 * x, "fondos": n, "cortados": cortados,
            "mub_pb": 1e4 * float(p.loc[salida, REFERENCIA] / p.loc[ENTRADA, REFERENCIA] - 1)}


def texto(lista: dict) -> str:
    t = ["# Fondos cerrados municipales en enero de 2027 · seguimiento sin órdenes", "",
         "Generado por `herramientas/enero_municipal.py` con el protocolo de `investigacion/ENERO_MUNICIPAL.md`.", "",
         f"- **Anotada:** {lista['anotada']} (UTC), {len(lista['fondos'])} fondos del archivo de FINRA del {ARCHIVO}.",
         "- **Regla:** comprar todos por partes iguales al cierre del 30 de diciembre y restar lo que haga MUB.",
         f"- **Salidas:** cierre del {SALIDAS['corta']} y cierre del {SALIDAS['larga']}. Costo de 30 pb.", "",
         "**Lista:** " + ", ".join(lista["fondos"]), "", "## Resultado", ""]
    for k, s in SALIDAS.items():
        r = lista.get("resultado", {}).get(k)
        t.append(f"- Hasta el {s}: " + (f"**{r['neto_pb']:+.0f} pb** después de costos ({r['bruto_pb']:+.0f} antes), con {r['fondos']} "
                                        f"fondos. MUB hizo {r['mub_pb']:+.0f}." if r else "pendiente."))
    return "\n".join([*t, "- Un solo enero no confirma ni descarta la señal."]) + "\n"


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ahora = datetime.now(UTC)
    if not LISTA.exists():
        if ahora >= LIMITE:
            raise SystemExit("Ya cerró el 30 de diciembre: una lista hecha ahora no vale como anticipada.")
        n = fondos(archivo(ARCHIVO))
        p = barras([REFERENCIA, *n], date(2026, 12, 21), date(2026, 12, 24), date(2026, 12, 24), False)
        vivos = {s: x for s, x in n.items() if s in p and pd.notna(p[s].iloc[-1])}
        if len(vivos) < MINIMO:
            raise SystemExit(f"Solo {len(vivos)} fondos con precio: no se anota.")
        lista = {"anotada": ahora.strftime("%Y-%m-%d %H:%M"), "fondos": vivos}
    else:
        lista = json.loads(LISTA.read_text(encoding="utf-8"))
        toca = pendientes(lista, ahora)
        if not toca:
            raise SystemExit("La lista ya está anotada y no se cambia; todavía no hay una ventana por calificar.")
        for k in toca:
            p = barras([REFERENCIA, *lista["fondos"]], ENTRADA, SALIDAS[k], ENTRADA, True)
            lista.setdefault("resultado", {})[k] = nota(p, SALIDAS[k])
    LISTA.write_text(json.dumps(lista, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(lista), encoding="utf-8")
    print(texto(lista))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
