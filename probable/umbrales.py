"""Sensibilidad retrospectiva de F1–F3 al redondeo de empates. Solo simulación."""

import numpy as np

from probable.recuperacion import alertas, comparar


def disparar(conteos, ventanas):
    """Alertas antes de cada sesión. Filas independientes, una columna por sesión cerrada.

    Se admiten 18 ventanas o 6 en el cierre anticipado. Un día siempre pesa un voto.
    """
    c, v = np.asarray(conteos), np.asarray(ventanas)
    if (
        c.ndim != 2
        or not c.size
        or c.shape != v.shape
        or c.dtype.kind not in "iu"
        or v.dtype.kind not in "iu"
    ):
        raise ValueError("Se esperan dos matrices enteras no vacías de igual forma")
    if not np.isin(v, [6, 18]).all() or (c < 0).any() or (c > v).any():
        raise ValueError("Conteos imposibles o sesiones incompletas")
    salida = {k: np.zeros(c.shape, dtype=bool) for k in ("F1", "F2", "F3")}
    if c.shape[1] <= 20:
        return salida

    # Unificar en dieciochoavos sin redondear fracciones ni usar el día en curso.
    unidades = c.astype(np.int64, copy=False) * (18 // v.astype(np.int64, copy=False))
    historia = np.lib.stride_tricks.sliding_window_view(unidades[:, :-1], 20, axis=1)
    # (2 + suma de las fracciones) / 40 >= 15 % requiere 4 días de fallos.
    base = historia.sum(axis=-1) >= 4 * 18
    salida["F1"][:, 20:] = base
    salida["F2"][:, 20:] = base & (100 * historia[:, :, -7:].sum(axis=-1) >= 15 * 7 * 18)
    salida["F3"][:, 20:] = base & (8 * historia[:, :, -12:].sum(axis=-1) >= 12 * 18)
    return salida


def _muestras(modelo, semilla, n):
    """Un generador independiente para cotejar la sensibilidad con los archivos originales."""
    rng = np.random.default_rng(semilla)
    escenarios = (
        [("estable", 0.1), ("cambio", 0.4)]
        if modelo == "F1"
        else [("estable", 0.1), ("moderado", 0.25), ("fuerte", 0.4), ("recaida", 0.4)]
    )
    for nombre, tasa in escenarios:
        tasas = np.full((n, 120), 0.1)
        tasas[:, 60:90] = tasa
        if nombre == "recaida":
            if modelo == "F2":
                tasas[:, 72:79] = 0.1
            else:
                pausa = rng.integers(2, 13, size=(n, 1))
                tasas[:, 70:82] = np.where(np.arange(12) < pausa, 0.1, tasa)
        latente = rng.beta(tasas * 5, (1 - tasas) * 5)
        yield nombre, tasas, rng.binomial(18, latente)


def _metricas(modelo, tasas, base, variante):
    if modelo == "F1":
        return {
            "trayectorias": len(base),
            "alertas_dias_61_90": base[:, 60:90].mean(),
            "alertas_dias_91_120": base[:, 90:].mean(),
        }
    if not (tasas > 0.1).any():
        if modelo == "F2":
            return {
                "control": comparar(base, variante, slice(60, None)),
                "pasa": bool(variante.sum() <= base.sum()),
            }
        return {
            "f1": base[:, 60:].mean(),
            "f3": variante[:, 60:].mean(),
            "pasa": bool((variante <= base).all()),
        }
    rec = comparar(base, variante, slice(90, None))
    if modelo == "F2":
        riesgo = comparar(base, variante, tasas[0] > 0.1)
    else:
        from herramientas.confirmacion_f3 import contraste

        # En F3 la pausa varía por trayectoria. Cada una conserva un voto.
        riesgo = contraste(base, variante, tasas > 0.1)
        rec["f3"] = rec.pop("f2")
    return {
        "deteccion": riesgo,
        "recuperacion": rec,
        "pasa": bool(riesgo["superior"] <= 0.03 and rec["inferior"] > 0.05),
    }


def _cambios(antes, despues):
    a, b = antes[:, 60:], despues[:, 60:]
    return {"omitidas": int((~a & b).sum()), "sobrantes": int((a & ~b).sum())}


def sensibilidad():
    """Comparación pareada de los días 61–120. No sustituye los resultados originales."""
    from herramientas.confirmacion_f3 import confirmar

    informe = {}
    for modelo, semilla, n in [("F1", 20261212, 500), ("F2", 122026, 2000), ("F3", 345712, 3000)]:
        escenarios = {}
        for nombre, tasas, conteos in _muestras(modelo, semilla, n):
            original = confirmar if modelo == "F3" else alertas
            base, variante = original(conteos / 18)
            exactas = disparar(conteos, np.full_like(conteos, 18))
            cambios = {"F1": _cambios(base, exactas["F1"])}
            if modelo != "F1":
                cambios[modelo] = _cambios(variante, exactas[modelo])
            escenarios[nombre] = {
                "historico": _metricas(modelo, tasas, base, variante),
                "exacto": _metricas(modelo, tasas, exactas["F1"], exactas[modelo]),
                "cambios": cambios,
            }
        conclusion = "solo diagnóstico"
        if modelo != "F1":
            pasa = all(e["exacto"]["pasa"] for e in escenarios.values())
            conclusion = "requiere réplica" if pasa else f"descartar {modelo}"
        informe[modelo] = {
            "semilla": semilla,
            "trayectorias_por_escenario": n,
            "escenarios": escenarios,
            "conclusion": conclusion,
        }
    return informe
