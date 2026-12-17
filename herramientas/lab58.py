"""LAB-58: diagnóstico de por qué perdió explorador-v1 y explorador-v2, que aprende de ese diagnóstico (protocolo en
investigacion/LAB58.md). Uso: uv run python -m herramientas.lab58 CARPETA_PARQUETS"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from herramientas import lab54, lab56, lab57
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap, costo
from probable import errores
from probable import explorador as ex

ESTADO = RAIZ / "calibraciones" / "lab58_explorador.json"
RESULTADOS = RAIZ / "investigacion" / "LAB58_resultados.md"
SEMILLA = 58


def votos(x: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    m = x.r.notna() & (x.r != 0) & (d.dir != 0)
    v = x.loc[m, ["activo", "fecha", "franja", "spy_ap", "r"]].assign(dir=d.dir[m], idea=d.idea[m], p=d.p[m])
    v["costo"] = v.activo.map(costo)
    v["contexto"] = [ex.CONTEXTOS[c] for c in ex.contexto(v.spy_ap, v.franja)]
    v["fecha"] = pd.to_datetime(v.fecha)
    return v


def diagnostico(v: pd.DataFrame, titulo: str) -> list[str]:
    d = errores.diagnosticar(v.assign(p=v.p), minimo=300)
    lineas = [errores.texto(d, titulo), "", "| Condición | Votos | Acierto | Dice sube |", "|---|---|---|---|"]
    lineas += [f"| {c['contexto']} | {c['n']} | {100 * c['acierto']:.1f} % | {100 * c['sube']:.0f} % |"
               for c in d.get("por_contexto", [])]
    bruto_bien = (v.dir * v.r > 0).mean()
    neto_bien = (v.dir * v.r > v.costo).mean()
    lineas += ["", (f"Acierta la dirección {100 * bruto_bien:.1f} % de las veces, pero gana más que el costo solo el "
                   f"{100 * neto_bien:.1f} %. Costo medio {1e4 * v.costo.mean():.1f} pb frente a un movimiento típico de "
                   f"{1e4 * v.r.abs().median():.1f} pb (mediana) en 2 h."), ""]
    return lineas


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    x = lab56.preparar(Path(sys.argv[1]))
    corridas = {
        "explorador-v1": ex.Explorador(),
        "explorador-v2 (sin memoria de errores: H1)": ex.Explorador(version="explorador-v2"),
        "explorador-v2 con memoria de errores (descriptivo)": ex.Explorador(version="explorador-v2",
                                                                            cicatriz=errores.cicatrices()),
    }
    res, vs = {}, {}
    for nombre, e in corridas.items():
        d = ex.recorrer(x, e)
        res[nombre] = lab57.evaluar(x, d)
        vs[nombre] = votos(x, d)
    v1, v2 = vs["explorador-v1"], vs["explorador-v2 (sin memoria de errores: H1)"]
    # H2: v2 mejora a v1 (neto por sesión, mismas fechas).
    n1 = v1.loc[v1.fecha >= lab54.PRUEBA].assign(neto=lambda q: q.dir * q.r - q.costo).groupby("fecha").neto.mean()
    n2 = v2.loc[v2.fecha >= lab54.PRUEBA].assign(neto=lambda q: q.dir * q.r - q.costo).groupby("fecha").neto.mean()
    dif = (n2 - n1).dropna()
    h2 = bootstrap(dif.to_numpy(), semilla=SEMILLA)
    e2 = corridas["explorador-v2 con memoria de errores (descriptivo)"]
    ESTADO.write_text(json.dumps(e2.a_dict() | {"protocolo": "investigacion/LAB58.md", "hasta": "2024-12-31"},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    h1 = res["explorador-v2 (sin memoria de errores: H1)"]
    lin = ["# LAB-58 · resultados (diagnóstico del explorador y explorador-v2)", "",
           "Generado por `herramientas/lab58.py` con el protocolo `investigacion/LAB58.md`.", "",
           f"{len(x)} decisiones de 16 activos, 2016–2024. Se juzga 2022–2024.", "",
           "## 1. Por qué perdió explorador-v1 (2016–2021, años que no se juzgan)", "",
           *diagnostico(v1.loc[v1.fecha < lab54.PRUEBA], "explorador-v1, 2016–2021"),
           "## 2. Hipótesis", "",
           (f"- **H1 (v2 gana tras costos y a «siempre sube», 2022–2024):** sobre la deriva "
            f"{1e4 * h1['deriva']['media']:+.2f} pb por sesión (p {h1['deriva']['p']:.3f}); neto {1e4 * h1['neto']['media']:+.2f} pb "
            f"(p {h1['neto']['p']:.3f}). **{'PASA' if h1['pasa'] else 'No pasa'}.**"),
           (f"- **H2 (v2 pierde menos que v1):** {1e4 * h2['media']:+.2f} pb por sesión (p {h2['p']:.3f}). "
            f"**{'PASA' if h2['p'] < 0.05 and h2['media'] > 0 else 'No pasa'}.**"), "",
           "| Versión | Votos | Acierto | Dice sube | Sobre deriva (pb) | Neto (pb) |", "|---|---|---|---|---|---|"]
    for nombre, r in res.items():
        lin.append(f"| {nombre} | {r['n']} | {r['acierto_%']:.1f} % | {r['sube_%']:.0f} % | "
                   f"{1e4 * r['deriva']['media']:+.2f} | {1e4 * r['neto']['media']:+.2f} |")
    lin += ["", "## 3. Diagnóstico de v2 en 2022–2024", "",
            *diagnostico(v2.loc[v2.fecha >= lab54.PRUEBA], "explorador-v2, 2022–2024"),
            "### ¿Sabe cuándo confiar? (v2, 2022–2024)", "", "| Confianza | Votos | Acierto | Sobre deriva (pb) |",
            "|---|---|---|---|",
            *[f"| {k} | {t['n']} | {t['acierto_%']:.1f} % | {t['sobre_deriva_pb']:+.2f} |" for k, t in h1["tramos"].items()],
            "", "## 4. Lo que cree v2 con memoria de errores al cierre de 2024, por condición", ""]
    for c, nombre in enumerate(ex.CONTEXTOS):
        lin += [f"**{nombre}:** " + "; ".join(f"{f.idea} {100 * f.acierto:.1f} %" for f in e2.ranking(5, ctx=c).itertuples()), ""]
    lin += [f"Promedio de acierto neto de todas las ideas: {100 * e2.promedio():.1f} % (ganar más que el costo).",
            f"Ideas vivas {len(e2.ideas)}; mezclas creadas {e2.creadas}; cicatrices de la memoria {len(e2.cicatriz)}.", ""]
    RESULTADOS.write_text("\n".join(lin), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
