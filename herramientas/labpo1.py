"""LAB-PO1: ¿por qué ninguna idea pasa, y juntar muchas empresas lo arregla? (investigacion/LAB_PO1.md)

Solo mide el ruido y la honradez de la prueba en 2016–2021. No dice qué idea gana: ese examen lo hace el experimentador.
Uso: uv run python -m herramientas.labpo1 CARPETA_DATOS"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import stats

from probable import canastas
from probable import experimentador as ex
from probable.dias import UNIVERSO

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "calibraciones" / "labpo1.json"
INFORME = RAIZ / "investigacion" / "LAB_PO1_resultados.md"
SEMILLA = 20261228
TRAMO = (date(2019, 1, 1), date(2022, 1, 1))  # tres años, como la comprobación, sin tocar 2022–24
IDEAS, CORRIDAS = 300, 20
NIVEL = 1e-5  # lo que LORD++ pide hoy (prueba 100)
PLANTADAS = (10, 20, 40, 80)
EXIGE = {0.01: 0.015, 0.001: 0.003}


def _g_sola(m: ex.Mercado, e: ex.Espec) -> tuple[np.ndarray, float]:
    """Resultado bruto de una idea de un activo, ya sin lo que da un día cualquiera, y su error."""
    g = ex._tramo(ex.ganancias(m, e), TRAMO, m, e).to_numpy()
    base = ex._tramo(ex.ganancias(m, e, anclas=m.ses), TRAMO, m, e).to_numpy()
    if len(g) < ex.N_MIN or len(base) < 50:
        return g, float("nan")
    return g - base.mean(), float(base.std(ddof=1) / np.sqrt(len(g)))


def _canasta(m: ex.Mercado, e: ex.Espec, corrida: int) -> tuple[np.ndarray, np.ndarray]:
    fechas, ent, s, r = canastas.casos(m, e, corrida=corrida)
    if not fechas:
        return np.zeros(0), np.zeros(0, int)
    d = (1 if e.modo == "largo" else -1) * canastas._diferencia(s, r)
    entra = np.array([m.ses[k] for k in ent])
    sale = np.array([m.ses[k + e.dias] for k in ent])
    ok = (entra >= TRAMO[0]) & (sale < TRAMO[1])
    return d[ok], ent[ok]




def estudio(m: ex.Mercado, ideas: int = IDEAS, corridas: int = CORRIDAS) -> dict:
    rng = np.random.default_rng(SEMILLA)
    z = float(stats.norm.isf(NIVEL))
    solas = []
    for e in ex.sortear([a for a in UNIVERSO if a in m.cierres], rng, set(), 6 * ideas):
        error = _g_sola(m, e)[1]
        if np.isfinite(error):
            solas.append(1e4 * error)
        if len(solas) >= ideas:
            break
    errores, casos, costos, p = [], [], [], []
    for e in canastas.sortear(rng, set(), 6 * ideas):
        d, ent = _canasta(m, e, 0)
        if len(d) < ex.N_MIN:
            continue
        errores.append(1e4 * canastas.p_media(d, ent, e.dias)[1])
        casos.append(len(d))
        costos.append(1e4 * canastas.costo(m, e.activo))
        for corrida in rng.integers(60, 700, corridas):  # la señal de un día con los precios de meses después: no puede saber nada
            x, en = _canasta(m, e, int(corrida))
            if len(x) >= ex.N_MIN:
                p.append(canastas.p_media(x, en, e.dias)[0])
        if len(errores) >= ideas:
            break
    solas, errores, p = np.array(solas), np.array(errores), np.array(p)
    falsas = {str(k): round(float((p < k).mean()), 5) for k in (0.05, 0.01, 0.001, 0.0001)}
    out = {"ideas_solas": len(solas), "ideas_canasta": len(errores), "pruebas_al_azar": len(p), "falsas": falsas,
           "error_sola_pb": round(float(np.median(solas)), 1), "error_canasta_pb": round(float(np.median(errores)), 1),
           "necesita_sola_pb": round(float(np.median(solas)) * z, 1), "necesita_canasta_pb": round(float(np.median(errores)) * z, 1),
           "costo_canasta_pb": round(float(np.median(costos)), 1), "casos_canasta": int(np.median(casos)),
           "detecta": {str(x): {"sola": round(float(np.mean(stats.norm.sf(z - x / solas))), 3),
                                "canasta": round(float(np.mean(stats.norm.sf(z - x / errores))), 3)} for x in PLANTADAS}}
    out["honrada"] = all(falsas[str(k)] <= v for k, v in EXIGE.items())
    out["menos_ruido"] = out["error_canasta_pb"] <= 0.5 * out["error_sola_pb"]
    out["adopta"] = bool(out["honrada"] and out["menos_ruido"])
    return out


def texto(r: dict) -> str:
    f = r["falsas"]
    filas = [f"| {k} pb | {100 * v['sola']:.0f} % | {100 * v['canasta']:.0f} % |" for k, v in r["detecta"].items()]
    return "\n".join([
        "# LAB-PO1 · resultados", "", "Generado por `herramientas/labpo1.py`, con precios de 2019–2021. No mira qué idea gana.", "",
        f"- **Ruido:** el error típico de una idea con un solo activo es {r['error_sola_pb']} pb; con canasta, {r['error_canasta_pb']} pb.",
        (f"- **Lo que tendría que ganar para pasar** (nivel {NIVEL}): {r['necesita_sola_pb']} pb con un activo y "
         f"{r['necesita_canasta_pb']} pb con canasta, antes de costos. La canasta cuesta {r['costo_canasta_pb']} pb."),
        (f"- **Falsas alarmas** en {r['pruebas_al_azar']} pruebas donde no puede haber nada: {100 * f['0.05']:.1f} % bajo 0,05; "
         f"{100 * f['0.01']:.2f} % bajo 0,01; {100 * f['0.001']:.3f} % bajo 0,001."), "",
        "| Ganancia verdadera | La detecta con un activo | La detecta con canasta |", "|---|---:|---:|", *filas, "",
        (f"**Prueba honrada:** {'sí' if r['honrada'] else 'no'}. **Mitad de ruido o menos:** {'sí' if r['menos_ruido'] else 'no'}. "
        f"**{'Se adopta' if r['adopta'] else 'No se adopta'}.**"), ""])


def main(carpeta: str) -> None:
    from herramientas.experimentador import mercado
    sys.stdout.reconfigure(encoding="utf-8")
    m = mercado(Path(carpeta))
    m = ex.Mercado(m.cierres.loc[m.cierres.index < date(2022, 1, 1)], m.costos)  # nada de 2022 en adelante
    r = estudio(m)
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    INFORME.write_text(texto(r), encoding="utf-8")
    print(texto(r))


if __name__ == "__main__":
    main(sys.argv[1])
