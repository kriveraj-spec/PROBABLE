"""Cerebro C6: explicador. Redacta en español llano qué se probó, qué se cree y por qué, a
partir del registro de hipótesis (C1–C3). Uso:
    uv run python -m probable.explicador   # escribe coordinacion/Estado_cerebro.md"""

from __future__ import annotations

from pathlib import Path

from probable.cerebro import FASES, Registro, decision, probabilidad

NOMBRE_FASE = {"diseno": "diseño", "validacion": "validación (fuera de muestra)",
               "prueba_final": "la prueba final (2025 en adelante)"}
SALIDA = Path(__file__).resolve().parents[1] / "coordinacion" / "Estado_cerebro.md"


def explicar_hipotesis(h) -> str:
    partes = [f"### {h.id}: {h.descripcion}", "",
              f"Usa {h.informacion}, con frecuencia {h.frecuencia}."]
    for f in FASES:
        if f not in h.fases:
            continue
        e = h.fases[f]
        resultado = "la superó" if e.supera() else "no la superó"
        partes.append(f"En {NOMBRE_FASE[f]} {resultado}: p = {e.p:.3g} (umbral {e.umbral:.3g}), "
                      f"exceso medio {100 * e.exceso:+.3f} %, {e.variantes} variante(s)."
                      + (f" {e.nota[0].upper()}{e.nota[1:]}." if e.nota else ""))
    if not h.fases:
        partes.append("Todavía no tiene resultados.")
    partes.append(f"Estimación interna de ventaja: {100 * probabilidad(h):.1f} %. "
                  f"Decisión: **{decision(h)}**."
                  + (f" Detalle en `{h.documento}`." if h.documento else ""))
    return "\n".join(partes)


def explicar(r: Registro) -> str:
    descartadas = sum(decision(h) == "descartar" for h in r.hipotesis.values())
    probadas = sum("diseno" in h.fases for h in r.hipotesis.values())
    return "\n\n".join([
        "# Estado del cerebro de PROBABLE",
        ("Generado automáticamente por `probable/explicador.py` a partir de "
        "`coordinacion/registro_hipotesis.json`. No editar a mano."),
        (f"**Conclusión: {r.veredicto()}.** Se han probado {probadas} hipótesis "
        f"({r.variantes_totales()} variantes en diseño) y {descartadas} quedaron descartadas. "
        "El informe es descriptivo. La vigilancia simulada requiere una decisión independiente."),
        ("El modelo parte de una previa del 5 %. Sus estimaciones no son tasas de acierto calibradas. "
        "Superar el diseño no la sube, porque con esos datos se eligió. Solo los periodos que no "
        f"se usaron para diseñarla la suben. La próxima hipótesis que llegue a la prueba final "
        f"necesitará p < {r.umbral_siguiente_final():.4f}."),
        "## Hipótesis", *[explicar_hipotesis(h) for h in r.hipotesis.values()],
    ]) + "\n"


if __name__ == "__main__":
    SALIDA.write_text(explicar(Registro.cargar()), encoding="utf-8")
    try:  # el mapa de grep se mantiene al día con cada cambio del registro
        from herramientas import mapa
        mapa.main()
    except ImportError:
        pass
    print(f"escrito {SALIDA}")
