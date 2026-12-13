"""Repite A1 sin red y sin acceso al periodo reservado."""

import argparse
import hashlib
import json
import platform
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from herramientas import evaluar_memoria_2h, integridad_sip
from probable import auditoria_lab1 as a
from probable import cerebro, laboratorio
from probable.diario_experimentos import huella, registrar

RAIZ = Path(__file__).resolve().parents[1]
FUENTES = [
    "investigacion/Auditoria_LAB1.md",
    "pyproject.toml",
    "probable/auditoria_lab1.py",
    "probable/diario_experimentos.py",
    "probable/laboratorio.py",
    "probable/g01.py",
    "probable/cerebro.py",
    "probable/pronostico.py",
    "probable/intradia.py",
    "herramientas/auditar_lab1.py",
    "herramientas/integridad_sip.py",
    "herramientas/reparar_barras.py",
    "herramientas/evaluar_memoria_2h.py",
    "herramientas/lab24.py",
    "herramientas/lab25.py",
]


def sha(ruta):
    return hashlib.sha256(ruta.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def inventario():
    filas = []
    for h in cerebro.Registro.cargar().hipotesis.values():
        doc = RAIZ / h.documento
        filas.append(
            {
                "id": h.id,
                "estado": h.estado,
                "decision": cerebro.decision(h),
                "documento": h.documento,
                "sha256": sha(doc) if doc.is_file() else None,
                "fases": list(h.fases),
                "reproducido_integral": False,
            }
        )
    return filas


def protocolo(datos):
    h = cerebro.Registro.cargar().hipotesis["LAB-1"]
    reglas = laboratorio.catalogo()
    if len({e.nombre for e in reglas}) != h.fases["diseno"].variantes:
        raise ValueError("Catálogo distinto al registrado")
    return {
        "hipotesis": asdict(h),
        "auditoria": "A1",
        "datos": datos,
        "rango": [integridad_sip.INICIO, integridad_sip.FIN],
        "anios": list(a.ANIOS),
        "costo_lado": laboratorio.costo_lado(a.ACTIVO),
        "multiplicadores": [1, 2],
        "reglas": [asdict(e) for e in reglas],
        "max_t": a.BOOT,
        "memoria": {"semilla": 106, "replicas": 4000, "bloque": 20},
        "fuentes": {f: sha(RAIZ / f) for f in FUENTES},
        "entorno": dict(
            python=platform.python_version(),
            **{
                p: version(p)
                for p in ("numpy", "pandas", "pyarrow", "pandas_market_calendars", "tzdata")
            },
        ),
    }


def calcular(b):
    balance = a.evaluar(b)
    # Solo barras regulares. Las ruedas cortas no admiten ventanas postmercado.
    memoria = evaluar_memoria_2h.evaluar(b[["timestamp", "close"]])
    return {
        "lab1": balance,
        "memoria": json.loads(memoria.to_json(orient="records", double_precision=12)),
        "conclusion": f"{balance['rechazos']} diferencias con p max-t < 0,05 en diseño. "
        "Sin cambio de fase ni autorización operativa.",
    }


def ejecutar(ruta, diario, verificar=None, salida=None):
    with registrar(diario, {"id": "LAB-1", "protocolo": "A1", "archivo": ruta.name}) as intento:
        b, datos = integridad_sip.auditar(integridad_sip.leer(ruta), a.ACTIVO)
        manifiesto = protocolo(datos)
        intento.fijar(manifiesto)
        resultado = calcular(b)
        paquete = {
            "manifiesto": manifiesto,
            "clave": intento.clave,
            "resultado": resultado,
            "sha_resultado": huella(resultado),
        }
        estado = intento.terminar(resultado)
        if verificar:
            esperado = json.loads(verificar.read_text(encoding="utf-8"))
            if paquete != esperado:
                raise ValueError(
                    "Diferencia con el archivo de referencia en "
                    + ", ".join(k for k in paquete if esperado.get(k) != paquete[k])
                )
        if salida:
            guardar(salida, paquete)
        return estado, paquete


def guardar(ruta, objeto):
    ruta.parent.mkdir(exist_ok=True, parents=True)
    with ruta.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(objeto, f, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parquet", type=Path, nargs="?")
    p.add_argument("--diario", type=Path, default=RAIZ / "salidas" / "auditoria.sqlite")
    p.add_argument("--salida", type=Path)
    p.add_argument("--verificar", type=Path)
    p.add_argument("--inventario", type=Path, help="Solo revisa evidencias documentales")
    args = p.parse_args()
    if args.inventario:
        if args.parquet or args.verificar or args.salida:
            p.error("--inventario se usa por separado")
        guardar(args.inventario, inventario())
        return
    if not args.parquet:
        p.error("Falta el parquet de SPY")
    estado, paquete = ejecutar(args.parquet, args.diario, args.verificar, args.salida)
    print(estado, paquete["sha_resultado"], paquete["resultado"]["conclusion"])
    if args.verificar:
        print("Coincidencia íntegra con la referencia")


if __name__ == "__main__":
    main()
