"""Revisión mensual del cerebro: junta en una página el estado de las vigilancias en vivo, las
decisiones vigentes y los avisos de salud. Uso: uv run python -m herramientas.revision_mensual
Escribe coordinacion/Revision_mensual.md (solo agregados). La rutina la regenera cada día."""

import re
import sys
from datetime import date

from herramientas.lab4 import RAIZ
from probable import cerebro, panel
from probable.vigencia import aviso_temporal, fecha_lima

LIMITE_INFORMATIVA = 120  # meses: una vigilancia que tarda más de 10 años en decidir no informa


def _leer(ruta):
    return ruta.read_text(encoding="utf-8") if ruta.exists() else ""


def generar(hoy: date | None = None) -> str:
    hoy = hoy or fecha_lima()
    reg = cerebro.Registro.cargar()
    tom = _leer(RAIZ / "coordinacion" / "Vigilancia_TOM.md")
    l14 = _leer(RAIZ / "coordinacion" / "Vigilancia_LAB14.md")
    meses = re.search(r"decidir si el efecto es real: ≈ (\d+)", tom)
    avisos = []
    if meses and int(meses.group(1)) > LIMITE_INFORMATIVA:
        avisos.append(f"La vigilancia del cambio de mes necesita ≈ {meses.group(1)} meses para decidir: "
                      "con este efecto (0,25 %) y este ruido no es informativa. Se mantiene solo como registro; "
                      "no se toma ninguna decisión con ella.")
    if "calentando" in l14:
        avisos.append("LAB-14 sigue calentando: aún no hay evaluación en vivo.")
    estados = {}
    for h in reg.hipotesis.values():
        estados[h.estado] = estados.get(h.estado, 0) + 1
    ds = panel.ultimas_decisiones()
    lineas = [f"# Revisión mensual del cerebro ({hoy:%Y-%m})", "",
              "Generado por `herramientas/revision_mensual.py`. Solo simulación; la prueba final sigue sellada.", "",
              (f"- Veredicto: **{reg.veredicto()}**. Hipótesis: {len(reg.hipotesis)} "
              f"({', '.join(f'{v} {k}' for k, v in sorted(estados.items()))}). Variantes probadas: {reg.variantes_totales()}."),
              "", "## Decisiones vigentes", ""]
    actuales, historicas = [], []
    for d in ds:
        if d["asunto"][:3] in ("G01", "LAB") and d["decision"] == "descartar":
            continue
        aviso = aviso_temporal(d["asunto"], d.get("datos_hasta", ""), hoy)
        if aviso:
            historicas.append(f"- {d['asunto']}. {aviso}")
        else:
            actuales.append(f"- **{d['asunto']}:** {d['decision']}.")
    lineas += actuales or ["- Sin decisiones."]
    if historicas:
        lineas += ["", "## Cobertura temporal", "", *historicas]
    lineas += ["", "## Vigilancias en vivo", "", "### Cambio de mes (LAB-6-TOM)", "",
               *[ln for ln in tom.splitlines() if ln.startswith("- ")], "",
               "### Tendencia como complemento (LAB-14)", "", *[ln for ln in l14.splitlines() if ln.startswith("- ")], "",
               "## Avisos de salud", ""]
    lineas += [f"- {a}" for a in avisos] or ["- Ninguno."]
    return "\n".join(lineas) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    texto = generar()
    (RAIZ / "coordinacion" / "Revision_mensual.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
