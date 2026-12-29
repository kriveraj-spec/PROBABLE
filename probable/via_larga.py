"""Buscar en 22 años y comprobar en 9 (LAB-VL1, 28-dic-2026).

Rivera: «que funcione bien su indagación». Hasta hoy la mente buscaba en 2016–21 y comprobaba en 2022–24: seis años dan pocos
casos para ver algo y tres, para confirmarlo. Aquí una idea nueva se busca en 1994–2015 y se comprueba una sola vez en 2016–24,
con la misma exigencia (LORD++, la misma cuenta de pruebas) y en industrias que nadie eligió sabiendo cuáles crecerían. Además
tiene que ganar en los activos de verdad y sin los días de la Fed y del empleo. Se eligen al azar: lo que la mente aprendió de
2016–21 no puede influir, porque esos años son parte de la comprobación. No opera.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime

import numpy as np

from probable import canastas
from probable import experimentador as ex
from probable import memoria_larga as ml

VIA = "larga"
SIN_VIEJO = ("credito_sufre", "petroleo_salta", "reembolso")  # HYG, USO y el calendario del reembolso no llegan a 1994
SIN_FILTRO_VIEJO = ("credito_sano",)
PARTE = 0.5  # de las ideas que elige en cada tanda, cuántas van por esta vía


def sirve(e: ex.Espec) -> bool:
    return e.evento not in SIN_VIEJO and e.filtro not in SIN_FILTRO_VIEJO


def elegir(rng: np.random.Generator, hechos: set[str], n: int) -> list[ex.Espec]:
    """Al azar y sin repetir: mitad de un activo con sustituto, mitad de canasta."""
    unas = [e for e in ex.sortear(list(ml.REPRESENTANTES), rng, hechos, 4 * n) if sirve(e)][:n - n // 2]
    return unas + [e for e in canastas.sortear(rng, hechos, 4 * n) if sirve(e)][:n // 2]


def preregistrar(estado: dict, n: int, ahora: datetime, semilla: int, tomadas: set[str]) -> list[dict]:
    rng = np.random.default_rng([semilla, 94])
    cuando = ahora.isoformat(timespec="seconds")
    return [{"id": e.id, "preregistrado": cuando, "version": ex.VERSION, "semilla": semilla, "espec": asdict(e), "via": VIA,
             "descripcion": e.describir(), "curiosidad": 0.0, "porque": "al azar: la busco en 1994–2015 y la compruebo en 2016–24"}
            for e in elegir(rng, set(estado["probados"]) | tomadas, n)]


def pasa_diseno(d: dict) -> tuple[bool, str]:
    """El mismo filtro de siempre, con las mitades y el mínimo de casos de la memoria larga."""
    if d.get("n", 0) < ml.N_MIN:
        return False, f"pocos eventos ({d.get('n', 0)} < {ml.N_MIN})"
    g = d["g"]
    if not (d["media_pb"] > 0 and g[g.index < ml.MEDIO_VIEJO].mean() > 0 and g[g.index >= ml.MEDIO_VIEJO].mean() > 0):
        return False, "no gana neto de costos en ambas mitades de 1994–2015"
    if d["acierto"] < d["acierto_base"] + ex.MARGEN_ACIERTO:
        return False, f"acierto {100 * d['acierto']:.0f} % no supera al de días cualquiera ({100 * d['acierto_base']:.0f} %)"
    if d["p"] >= ex.P_DISENO:
        return False, f"podría ser azar (p {d['p']:.3f})"
    return True, "pasa el diseño"


def probar(viejo: ex.Mercado, real: ex.Mercado, estado: dict, registros: list[dict], semilla: int, anuncios: dict | None = None) -> list[dict]:
    """Diseño en 1994–2015; las que pasan gastan una prueba de la misma cuenta LORD++ en 2016–24."""
    rng = np.random.default_rng([semilla, 95])
    lord, hechos, out = estado["lord"], set(estado["probados"]), []
    parec = ml.parecido(viejo, real)
    for reg in registros:
        if reg["id"] in hechos:
            continue
        e = ex.Espec(**reg["espec"])
        se_parece = all(parec.get(a, 0.0) >= ml.CORR_MIN for a in ml._patas(e))
        d = ex.medir(viejo, e, ml.VIEJO, rng) if se_parece else {"n": 0}
        ok, motivo = pasa_diseno(d) if se_parece else (False, "su sustituto de 1994–2015 no se le parece")
        reg = {**reg, "retraso": 1, "diseno": ex._limpio(d), "motivo": motivo, "verificacion": None, "veredicto": "descartada en el diseño"}
        if ok:
            lord["pruebas"] += 1
            t = lord["pruebas"]
            a = ex.nivel_lord(t, lord["rechazos"])
            v = ex.medir(viejo, e, ml.RECIENTE, rng, ex.SORTEOS_VERIFICACION, nivel=a)
            w = ex.medir(real, e, ml.RECIENTE, rng)
            bien = v.get("n", 0) >= ex.N_MIN and ml._gana(v) and w.get("n", 0) >= 6 and w["media_pb"] > 0
            eco = ml.prueba_eco(e, viejo, real, ml.anuncios_subasta() if anuncios is None else anuncios, rng) if bien and v["p"] <= a else None
            gana = bool(eco and eco["propia"])
            if gana:
                lord["rechazos"].append(t)
            reg["verificacion"] = {**(ex._limpio(v) or {}), "nivel_lord": a, "prueba": t, "real": ex._limpio(w), "eco": eco}
            reg["veredicto"] = ("PASA (candidata, sin adoptar)" if gana else "prometedora (p < 0,05 en 2016–24, sin superar LORD++)"
                                if bien and v["p"] < ex.P_PROMETEDORA else "pasó el diseño, no la verificación")
            # Sus años viejos ya se usaron para encontrarla: no pueden volver a confirmarla en la otra cuenta.
            estado["larga"]["ideas"][e.id] = {
                "viejo": ex._limpio(d), "p_conjunta": v.get("p", 1.0), "nivel": a, "prueba": t, "eco": eco, "via": VIA,
                "veredicto": "confirmada" if gana else "eco" if eco else "no alcanza", "descripcion": reg["descripcion"], "sustituto": ml._sustituto(e)}
        estado["probados"].append(e.id)
        hechos.add(e.id)
        out.append(reg)
    return out
