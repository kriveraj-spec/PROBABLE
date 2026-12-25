"""LAB-ML1 · memoria larga de la mente. Pre-registro: investigacion/LAB_ML1.md. Corre en la nube:
`.github/workflows/laboratorio.yml`, opción `labml1` (necesita salidas/experimentos_mente.jsonl de `experimentador`).

    uv run python -m herramientas.labml1 datos

Escribe calibraciones/fechas_1994_2015.json, calibraciones/labml1.json e investigacion/LAB_ML1_resultados.md. No opera.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from herramientas.verificar_fomc import BASE, MESES, texto
from probable import experimentador as ex
from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
SEMILLA = 20261225
HASTA = "2026-12-24T23:59:59"  # la tanda de ideas del pre-registro
CONJUNTA = RAIZ / "calibraciones" / "labml1.json"
_M = "|".join(MESES)
_REUNION = re.compile(rf"\b({_M})\s+(\d{{1,2}})(?:\s*[-–]\s*(?:({_M})\s+)?(\d{{1,2}}))?\s+Meeting\s*-\s*(\d{{4}})")


def fomc_del_anio(t: str, anio: int) -> list[date]:
    """Último día de cada reunión programada («February 3-4 Meeting - 1994»); las llamadas no cuentan."""
    out = set()
    for m in _REUNION.finditer(t):
        if int(m[5]) == anio:
            out.add(date(anio, MESES.index(m[3] or m[1]) + 1, int(m[4] or m[2])))
    # Dos días seguidos con su propio título (15 y 16 de septiembre de 2003) son una sola reunión: queda el último.
    return [d for d in sorted(out) if d + timedelta(days=1) not in out]


def fechas_viejas(carpeta: Path) -> dict:
    from herramientas.lab50 import API, filtrar
    fomc, dudas = [], []
    for y in range(1994, 2016):
        r = fomc_del_anio(texto(f"{BASE}fomchistorical{y}.htm"), y)
        fomc += r
        if len(r) != 8:
            dudas.append(f"{y}: {len(r)} reuniones de la Fed (se esperan 8)")
    q = ("?fields=auction_date,announcemt_date,security_type,original_security_term&filter=auction_date:gte:1994-01-01,"
         "auction_date:lt:2025-01-01,security_type:in:(Note,Bond)&page%5Bsize%5D=5000")
    filas = json.loads(ml._bajar(API + q, carpeta / "subastas_1994_2024.json"))["data"]
    sub = [d.isoformat() for d in filtrar(filas) if d < date(2016, 1, 1)]
    anuncio: dict[str, str] = {}
    for x in filas:  # con dos subastas largas el mismo día vale la que se anunció primero
        if filtrar([x]) and x.get("announcemt_date") not in (None, "", "null"):
            anuncio[x["auction_date"]] = min(x["announcemt_date"], anuncio.get(x["auction_date"], "9999"))
    return {"fuentes": [BASE + "fomchistoricalAAAA.htm", API], "consultado": datetime.now(UTC).date().isoformat(),
            "dudas": dudas, "fomc": [d.isoformat() for d in fomc], "subasta_larga": sub, "anuncio_subasta": dict(sorted(anuncio.items()))}


def _pb(d: dict | None) -> str:
    if not d or not d.get("n"):
        return "—"
    return (f"{d['n']} casos, {100 * d['acierto']:.0f} % vs {100 * d['acierto_base']:.0f} %, {d['media_pb']:+.1f} pb, "
            f"p {d['p']:.4f}")


def informe(a: list[dict], reciente: dict[str, dict], b: list[dict], parec: dict[str, float], fechas: dict) -> str:
    conf = [x for x in a if x["veredicto"] == "confirmada"]
    cuenta = {k: sum(x["veredicto"] == k for x in a) for k in ("confirmada", "eco", "no alcanza", "se cae", "sin sustituto", "regla vieja")}
    t = ["# LAB-ML1 · Resultados de la memoria larga", "",
         "Pre-registro: `investigacion/LAB_ML1.md`. Generado por `herramientas/labml1.py`.", "",
         f"Fechas viejas: {len(fechas['fomc'])} reuniones de la Fed y {len(fechas['subasta_larga'])} días con subasta larga"
         + (f" (dudas: {'; '.join(fechas['dudas'])})" if fechas["dudas"] else "") + ".", "",
         "## Parte A · Las ideas que ya habían pasado el diseño", "",
         f"**Confirmadas: {len(conf)} de {len(a)}.** " + ", ".join(f"{k}: {v}" for k, v in cuenta.items()) + ".", "",
         "| idea | sustituto | 2022–24 | 1994–2015 | p conjunta | nivel | veredicto |", "|---|---|---|---|---:|---:|---|"]
    for x in sorted(a, key=lambda x: x["p_conjunta"]):
        t.append(f"| {x['id']} {x['descripcion']} | {x['sustituto']} | {_pb(reciente[x['id']])} | {_pb(x['viejo'])} | "
                 f"{x['p_conjunta']:.5f} | {x['nivel']:.5f} | {x['veredicto']} |")
    con_eco = [x for x in a if x.get("eco")]
    if con_eco:
        t += ["", "### ¿Señal propia o eco del empleo y de la Fed?", "",
              "Las que iban a confirmarse, medidas sin esos días (y, en subastas, solo con las ya anunciadas al entrar).", "",
              "| idea | 2022–24 | 1994–2015 | p conjunta | queda como |", "|---|---|---|---:|---|"]
        t += [f"| {x['id']} {x['descripcion']} | {_pb(x['eco']['reciente'])} | {_pb(x['eco']['viejo'])} | "
              f"{x['eco']['p_conjunta']:.5f} | {x['veredicto']} |" for x in con_eco]
    pasan = [x for x in b if x["pasa"]]
    t += ["", "## Parte B · Buscar en 1994–2015 y comprobar en 2016–24", "",
          f"**Pasan: {len(pasan)} de {len(b)} fechas** (nuevas: {sum(not x['ya_conocido'] for x in pasan)}).", "",
          "| fecha | mejor idea en 1994–2015 | z | casos | 2016–24 | ¿pasa Holm? |", "|---|---|---:|---:|---|---|"]
    t += [f"| {x['evento']}{' (ya conocida)' if x['ya_conocido'] else ''} | {x['descripcion']} | {x['z_viejo']:.2f} | "
          f"{x['n_viejo']} | {_pb(x['reciente'])} | {'sí' if x['pasa'] else 'no'} |" for x in b]
    malos = [f"{k} {v:.2f}" for k, v in sorted(parec.items(), key=lambda kv: kv[1]) if v < ml.CORR_MIN]
    t += ["", "## Qué tan parecidos son los sustitutos (correlación diaria 2016–24)", "",
          ", ".join(f"{k} {v:.2f}" for k, v in sorted(parec.items(), key=lambda kv: -kv[1])) + ".",
          f"No se usan (menos de {ml.CORR_MIN}): {', '.join(malos) or 'ninguno'}."]
    return "\n".join(t) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from herramientas import experimentador as he
    datos = Path(sys.argv[1] if len(sys.argv) > 1 else "datos")
    carpeta = datos / "memoria_larga"
    fechas = fechas_viejas(carpeta)
    ml.FECHAS.write_text(json.dumps(fechas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(fechas["dudas"], len(fechas["fomc"]), len(fechas["subasta_larga"]))
    m = ml.mercado(carpeta)
    real = he.mercado(datos)
    parec = ml.parecido(m, real)
    libro = [r for r in he._libro() if r.get("preregistrado", "") <= HASTA]
    estado: dict = {}
    ex.corregir(real, estado, libro, SEMILLA)  # adenda 2: el filtro se mira una sesión antes de entrar
    libro = ex.vigente(libro, estado)
    a = ml.revisar(libro, estado, m, parec, SEMILLA, real)
    b = ml.descubrir(m, SEMILLA)
    CONJUNTA.write_text(json.dumps({"larga": estado["larga"], "corregidas": estado["corregidas"], "parecido": parec, "descubrir": b}, ensure_ascii=False,
                                   indent=1), encoding="utf-8")
    t = informe(a, {r["id"]: r["verificacion"] for r in ml.pendientes(libro)}, b, parec, fechas)
    (RAIZ / "investigacion" / "LAB_ML1_resultados.md").write_text(t, encoding="utf-8")
    print(t)


if __name__ == "__main__":
    main()
