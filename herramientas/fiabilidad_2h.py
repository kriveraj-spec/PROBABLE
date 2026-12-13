"""Diagnóstico de diseño sin red. Usar el parquet original de SPY."""

import argparse
import json
from pathlib import Path

import numpy as np

from herramientas import integridad_sip as sip
from herramientas.auditar_lab1 import RAIZ, guardar, sha
from herramientas.lab25 import realizada
from probable import fiabilidad as f
from probable import intradia
from probable.diario_experimentos import registrar


def conteos_diarios(b):
    """Errores al cierre de cada sesión completa, sobre barras auditadas por A1."""
    s = intradia.sesion(b).sort_values("inicio")
    perfil = intradia.perfil(s.loc[s.fecha < "2018-01-01"])
    t = intradia.tabla(s, realizada(s)[1] / 100, perfil, en_curso=True)
    cal = t.loc[t.fecha < "2018-01-01", "z"]
    if cal.empty or not np.isfinite(t.z).all() or t.inicio.duplicated().any():
        raise ValueError("Calibración o ventanas inválidas")
    lo, hi = np.quantile(cal, [0.05, 0.95])
    pr = t.loc[t.fecha >= "2018-01-01"]
    conteos = (~pr.z.between(lo, hi)).groupby(pr.fecha).agg(fallos="sum", ventanas="size")
    if len(conteos) != 1008 or len(pr) != 18036:
        raise ValueError("Cobertura de ventanas distinta de A1")
    return conteos


def fallos_diarios(b):
    c = conteos_diarios(b)
    return c.fallos / c.ventanas


def calcular(b):
    panel = f.retrospectiva(fallos_diarios(b))
    test = f.contrastes(panel)

    def resumen(g):
        return {
            "sesiones": len(g),
            "fallos": g.fallos.mean() if len(g) else None,
            "brier": {c: g[c].mean() for c in g if c.startswith("brier")} if len(g) else {},
        }

    return {
        "total": resumen(panel),
        "con_alerta": resumen(panel[panel.cautela]),
        "sin_alerta": resumen(panel[~panel.cautela]),
        "por_anio": {str(a): resumen(g) for a, g in panel.groupby(panel.index.year)},
        "contrastes": test,
        "estres": f.estres(),
        "conclusion": "requiere réplica"
        if all(v["delta"] < 0 and v["holm"] < 0.05 for v in test.values())
        else "sin mejora demostrada",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivo", type=Path)
    p.add_argument("--salida", type=Path)
    args = p.parse_args()
    with registrar(RAIZ / "salidas/auditoria.sqlite", {"id": "F1"}) as intento:
        b, datos = sip.auditar(sip.leer(args.archivo), "SPY")
        fuentes = [
            "investigacion/Fiabilidad_2h.md",
            "probable/fiabilidad.py",
            "herramientas/fiabilidad_2h.py",
            "probable/intradia.py",
            "herramientas/lab25.py",
            "herramientas/integridad_sip.py",
        ]
        protocolo = {
            "id": "F1",
            "datos": datos,
            "fuentes": {s: sha(RAIZ / s) for s in fuentes},
            "ventana": 20,
            "prior": 0.1,
            "peso_prior": 20,
            "umbral": 0.15,
            "semillas": [106, 20261212],
        }
        intento.fijar(protocolo)
        r = calcular(b)
        print(intento.terminar(r), json.dumps(r, ensure_ascii=False))
        if args.salida:
            guardar(args.salida, {"protocolo": protocolo, "resultado": r})


if __name__ == "__main__":
    main()
