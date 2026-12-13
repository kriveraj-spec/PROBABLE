"""Reproduce la memoria de F1 por sesión cerrada, sin red. Solo diseño SIP 2016–2021."""

import argparse
import json
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import integridad_sip as sip
from herramientas.auditar_lab1 import RAIZ, guardar, sha
from herramientas.fiabilidad_2h import conteos_diarios
from probable import fiabilidad, umbrales
from probable.diario_experimentos import huella, registrar
from probable.memoria_f1 import calendario, memoria

FUENTES = [
    "investigacion/Replica_F1_16.md",
    "investigacion/Fiabilidad_2h.md",
    "investigacion/Recuperacion_F2.md",
    "investigacion/Recuperacion_F3.md",
    "probable/diario_experimentos.py",
    "probable/fiabilidad.py",
    "probable/umbrales.py",
    "probable/recuperacion.py",
    "probable/memoria_f1.py",
    "probable/intradia.py",
    "probable/g01.py",
    "herramientas/lab25.py",
    "herramientas/replica_f1.py",
    "herramientas/reparar_barras.py",
    "herramientas/integridad_sip.py",
    "herramientas/confirmacion_f3.py",
    "herramientas/fiabilidad_2h.py",
]


def reproducir(conteos, diario):
    """Entrega al diario el resultado solo después de fijar la estimación del día."""
    if conteos.empty or conteos.index.has_duplicates or not conteos.index.is_monotonic_increasing:
        raise ValueError("Se requiere una sola fila por sesión en orden")
    filas = []
    for fecha, fallos, ventanas in conteos[["fallos", "ventanas"]].itertuples(name=None):
        dia = fecha.date().isoformat()
        p = diario.abrir(dia)
        diario.cerrar(dia, fallos, ventanas, calendario()[dia][1])
        filas.append(p)
    return pd.DataFrame(filas, index=conteos.index)


def _resumen(panel):
    return {
        "sesiones": len(panel),
        "fallos": panel.fallos.mean(),
        "brier": {m: panel["brier_" + m].mean() for m in ("reciente", "nominal", "acumulada")},
        "cautelas": int(panel.exacta.sum()),
        "empates_recuperados": int((panel.exacta & ~panel.cautela).sum()),
    }


def evaluar(conteos, diario):
    if tuple(conteos.index.strftime("%Y-%m-%d")) != tuple(calendario()):
        raise ValueError("Calendario incompleto de diseño")
    pred = reproducir(conteos, diario)
    panel = fiabilidad.retrospectiva(conteos.fallos / conteos.ventanas)
    for modelo in ("reciente", "acumulada"):
        if not (abs(panel[modelo] - pred[modelo]) < 1e-14).all():
            raise ValueError("El pronóstico persistido difiere de F1")
    exacta = umbrales.disparar(
        conteos.fallos.to_numpy()[None, :], conteos.ventanas.to_numpy()[None, :]
    )["F1"][0]
    if not np.array_equal(exacta, pred.estado.eq("cautela")):
        raise ValueError("El diario no coincide con los conteos enteros")
    panel["exacta"] = exacta
    if ((panel.cautela != exacta) & (pred.reciente != 0.15)).any():
        raise ValueError("Cambio de alerta fuera del umbral")
    pruebas = fiabilidad.contrastes(panel)
    for v in pruebas.values():
        v["ajuste_universo"] = min(1.0, v["holm"] * len(sip.UNIVERSO))
    pasa = all(v["delta"] < 0 and v["ajuste_universo"] < 0.05 for v in pruebas.values())
    return {
        "ventanas": int(conteos.ventanas.sum()),
        "total": _resumen(panel),
        "anios": {str(a): _resumen(g) for a, g in panel.groupby(panel.index.year)},
        "contrastes_f1": pruebas,
        "dictamen": "requiere réplica independiente" if pasa else "sin mejora demostrada",
    }


def manifiesto(control):
    return {
        "id": "F1-SIP-16",
        "universo": sip.UNIVERSO,
        "control": control,
        "inicio": sip.INICIO,
        "fin_exclusivo": sip.FIN,
        "calibracion_hasta": "2017-12-31",
        "horizonte_minutos": 120,
        "modelo": "LAB-38 sin mezcla",
        "fuentes": {f: sha(RAIZ / f) for f in FUENTES},
        "python": platform.python_version(),
        "dependencias": {
            p: version(p)
            for p in ("numpy", "pandas", "pyarrow", "pandas_market_calendars", "tzdata")
        },
    }


def ejecutar(carpeta, destino, verificar=None):
    with registrar(destino / "auditoria.sqlite", {"id": "F1-SIP-16"}) as intento:
        control = sip.revisar_carpeta(carpeta)
        protocolo = manifiesto(control)
        intento.fijar(protocolo)
        activos = {}
        for activo, meta in control.items():
            if meta["estado"] != "íntegro":
                continue
            (archivo,) = carpeta.glob(f"{activo.lower()}_15m_sip_*.parquet")
            b, actual = sip.auditar(sip.leer(archivo), activo)
            if actual["sha256"] != meta["sha256"]:
                raise ValueError(f"Cambió la serie de {activo} durante la réplica")
            # Solo la calibración y el código identifican el modelo, nunca el tramo evaluado.
            cal = b.loc[b.timestamp.dt.year < 2018, ["timestamp", "close"]]
            clave = huella(
                [
                    protocolo["fuentes"],
                    protocolo["modelo"],
                    protocolo["horizonte_minutos"],
                    cal.to_csv(index=False, float_format="%.17g", lineterminator="\n"),
                ]
            )
            with memoria(destino / "memoria_f1.sqlite", activo, clave) as diario:
                resumen = evaluar(conteos_diarios(b), diario)
                activos[activo] = {
                    "version": clave,
                    "sha_diario": diario.huella_diario(),
                    **resumen,
                }
        if not activos:
            raise ValueError("Ninguna serie íntegra")
        resultado = {"activos": activos, "sensibilidad": umbrales.sensibilidad()}
        paquete = {
            "protocolo": protocolo,
            "resultado": resultado,
            "sha_resultado": huella(resultado),
        }
        estado = intento.terminar(resultado)
        if verificar is not None:
            esperado = json.loads(verificar.read_text(encoding="utf-8"))
            if esperado != paquete:
                raise ValueError(
                    "Diferencia con la referencia en "
                    + ", ".join(k for k in paquete if esperado.get(k) != paquete[k])
                )
        return estado, paquete


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("carpeta", type=Path)
    p.add_argument("--destino", type=Path, default=RAIZ / "salidas" / "f1")
    p.add_argument("--salida", type=Path)
    p.add_argument("--verificar", type=Path)
    args = p.parse_args()
    if not args.carpeta.is_dir():
        p.error("Carpeta de datos inexistente")
    estado, paquete = ejecutar(args.carpeta, args.destino, args.verificar)
    if args.salida:
        guardar(args.salida, paquete)
    print(estado, paquete["sha_resultado"])
    for a, info in paquete["protocolo"]["control"].items():
        r = paquete["resultado"]["activos"].get(a)
        if r is None:
            print(a, info["estado"], info.get("motivo", ""))
        else:
            print(a, r["dictamen"], "· cautelas", r["total"]["cautelas"])
    print("Solo fiabilidad del rango. Sin señal de dirección ni cambio de fase.")


if __name__ == "__main__":
    main()
