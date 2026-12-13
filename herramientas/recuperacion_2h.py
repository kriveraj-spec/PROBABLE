"""F2 sobre la misma muestra de diseño que F1. Sin descargas."""

import argparse
import json
from pathlib import Path

from herramientas import integridad_sip as sip
from herramientas.auditar_lab1 import RAIZ, guardar, sha
from herramientas.fiabilidad_2h import fallos_diarios
from probable import fiabilidad, recuperacion
from probable.diario_experimentos import registrar


def evaluar(y):
    panel = fiabilidad.retrospectiva(y)
    a, b = recuperacion.alertas(y.to_numpy()[None, :])
    if not (panel.cautela == a[0]).all():
        raise ValueError("F1 no coincide")

    def resumen(mask):
        return {"sesiones": int(mask.sum()), "fallos": y[mask].mean() if mask.any() else None}

    pruebas = fiabilidad.contrastes(panel)
    for v in pruebas.values():
        v["ajuste_universo"] = min(1.0, v["holm"] * len(sip.UNIVERSO))
    return {
        "mantenidas": resumen(b[0]),
        "retiradas": resumen(a[0] & ~b[0]),
        "sin_alerta_f1": resumen(~a[0]),
        "contrastes_f1": pruebas,
    }


def ejecutar(carpeta, diario):
    with registrar(diario, {"id": "F2"}) as intento:
        control = sip.revisar_carpeta(carpeta)
        fuentes = [
            "probable/fiabilidad.py",
            "probable/recuperacion.py",
            "herramientas/fiabilidad_2h.py",
            "herramientas/recuperacion_2h.py",
            "herramientas/integridad_sip.py",
            "probable/intradia.py",
            "herramientas/lab25.py",
            "investigacion/Recuperacion_F2.md",
        ]
        protocolo = {
            "id": "F2",
            "control": control,
            "semilla": 122026,
            "fuentes": {f: sha(RAIZ / f) for f in fuentes},
        }
        intento.fijar(protocolo)
        escenarios = recuperacion.estres()
        activos = {}
        for activo, meta in control.items():
            if meta["estado"] != "íntegro":
                continue
            (ruta,) = carpeta.glob(f"{activo.lower()}_15m_sip_*.parquet")
            b, datos = sip.auditar(sip.leer(ruta), activo)
            if datos["sha256"] != meta["sha256"]:
                raise ValueError("Datos cambiados durante la auditoría")
            activos[activo] = evaluar(fallos_diarios(b))
        if not activos:
            raise ValueError("Ningún archivo íntegro")
        r = {
            "escenarios": escenarios,
            "activos": activos,
            "faltan": len(control) - len(activos),
            "conclusion": "requiere réplica"
            if all(x["pasa"] for x in escenarios.values())
            else "descartar F2",
        }
        print(intento.terminar(r), json.dumps(r, ensure_ascii=False))
        return {"protocolo": protocolo, "resultado": r}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("carpeta", type=Path)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    paquete = ejecutar(args.carpeta, RAIZ / "salidas/auditoria.sqlite")
    if args.salida:
        guardar(args.salida, paquete)
