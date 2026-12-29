"""El vigía en vivo (.github/workflows/vigia.yml): lee las ramas donde cada parte de PROBABLE publica, pide precios y escribe
coordinacion/Vigia.md, salidas/vigia.json y salidas/vigia_avisos.jsonl. No tiene cómo mandar órdenes: solo consulta precios.

Uso: python -m herramientas.vigia   (solo biblioteca estándar; sin claves mira solo los precios de cripto)"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from probable import vigia as vg

RAIZ = Path(__file__).resolve().parents[1]
ESTADO, DIARIO, INFORME = RAIZ / "salidas" / "vigia.json", RAIZ / "salidas" / "vigia_avisos.jsonl", RAIZ / "coordinacion" / "Vigia.md"
DATOS = "https://data.alpaca.markets"


def _git(*a: str) -> str | None:
    r = subprocess.run(["git", *a], cwd=RAIZ, check=False, capture_output=True, text=True, encoding="utf-8", timeout=120)
    return r.stdout if r.returncode == 0 else None


class Ramas:
    """Lee archivos publicados sin copiarlos a la carpeta. `faltan` junta lo que debía estar y no se pudo leer."""

    def __init__(self) -> None:
        self.faltan: list[str] = []
        self.ultimas: dict[str, datetime | None] = {}
        hay = _git("ls-remote", "--heads", "origin")
        if hay is None:
            raise SystemExit("No pude hablar con el repositorio: no publico un informe a ciegas")
        existen = {x.split("refs/heads/")[1] for x in hay.splitlines()}
        for r in vg.TRABAJOS:
            self.ultimas[r] = None
            if r not in existen:
                continue
            if _git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{r}:refs/remotes/origin/{r}") is None:
                self.faltan.append(f"la rama {r}")
                continue
            self.ultimas[r] = datetime.fromisoformat((_git("log", "-1", "--format=%cI", f"origin/{r}") or "").strip())

    def texto(self, rama: str, archivo: str, opcional: bool = False) -> str:
        if self.ultimas.get(rama) is None:
            return ""
        t = _git("show", f"origin/{rama}:{archivo}")
        if t is None and not opcional:
            self.faltan.append(archivo)
        return t or ""

    def json(self, rama: str, archivo: str) -> dict:
        try:
            return json.loads(self.texto(rama, archivo) or "{}")
        except ValueError:
            self.faltan.append(archivo)
            return {}

    def jsonl(self, rama: str, archivo: str, opcional: bool = False) -> list[dict]:
        try:
            return [json.loads(x) for x in self.texto(rama, archivo, opcional).splitlines() if x.strip()]
        except ValueError:
            self.faltan.append(archivo)
            return []


def _pedir(ruta: str, claves: dict[str, str]) -> dict:
    with urllib.request.urlopen(urllib.request.Request(DATOS + ruta, headers=claves), timeout=30) as r:
        return json.loads(r.read())


def precios(simbolos: set[str], faltan: list[str]) -> dict[str, float]:
    """Punto medio entre compra y venta en cripto; última operación en bolsa."""
    out: dict[str, float] = {}
    k, s = os.environ.get("ALPACA_API_KEY", ""), os.environ.get("ALPACA_SECRET_KEY", "")
    claves = {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s} if k and s else {}
    cripto, bolsa = sorted(x for x in simbolos if "/" in x), sorted(x for x in simbolos if "/" not in x)
    if cripto:
        try:
            q = _pedir("/v1beta3/crypto/us/latest/quotes?symbols=" + urllib.parse.quote(",".join(cripto)), claves)["quotes"]
            out |= {a: (x["ap"] + x["bp"]) / 2 for a, x in q.items() if x.get("ap") and x.get("bp")}
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            faltan.append(f"los precios de cripto ({e})")
    if bolsa and claves:
        try:
            q = _pedir("/v2/stocks/trades/latest?feed=iex&symbols=" + ",".join(bolsa), claves)["trades"]
            out |= {a: x["p"] for a, x in q.items() if x.get("p")}
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as e:
            faltan.append(f"los precios de bolsa ({e})")
    elif bolsa:
        faltan.append("los precios de bolsa (sin claves)")
    return out


def _proximas(consejo_md: str) -> list[str]:
    """«Lo que viene» del informe del consejo, sin la explicación larga."""
    if "## Lo que viene" not in consejo_md:
        return []
    trozo = consejo_md.split("## Lo que viene", 1)[1].split("\n## ", 1)[0]
    return [x[2:].split(": espero", 1)[0].rstrip(".") + "." for x in trozo.splitlines() if x.startswith("- ")]


def mirar(ahora: datetime, r: Ramas, previos: dict[str, dict]) -> tuple[str, dict, list[dict], list[dict]]:
    merc = r.json("mercados", "salidas/mercados/operaciones.json")
    libros, horas = r.json("estado-paper", "salidas/paper_libros.json"), r.jsonl("estado-paper", "salidas/paper_intradia.jsonl")
    pares = r.jsonl("estado-paper", "salidas/paper_rebalanceo.jsonl")
    relleno = r.jsonl("estado-paper", "salidas/paper_relleno.jsonl", opcional=True)
    cuentas = r.json("cuentas", "salidas/cuentas/estado.json")
    abiertas, vienen, sin_nota = vg.de_senales(r.jsonl("experimentador", "salidas/consejo.jsonl"), r.jsonl("experimentador", "salidas/sombra_mente.jsonl"),
                                               ahora.astimezone(vg.NY).date())
    sin = vg.de_mercados(merc, {}) + vg.de_paper(libros, horas, pares, {}, relleno)
    p = precios({o["activo"] for o in sin} | {"SPY"}, r.faltan)
    ops = vg.de_mercados(merc, p) + vg.de_paper(libros, horas, pares, p, relleno) + vg.de_cuentas(cuentas) + abiertas
    for o in ops:
        o |= vg.plan(o, ahora)
    md = r.texto("experimentador", "coordinacion/Consejo.md")
    fuentes = {"analisis": r.json("dibujante", "salidas/dibujos/analisis.json"), "ojos": r.json("observador", "salidas/ojos_resumen.json"),
               "footprint": r.json("footprint", "salidas/footprint_resumen.json"), "novedades": r.json("novedades", "salidas/novedades_resumen.json"),
               "riesgo": r.jsonl("estado-paper", "salidas/intradia.jsonl")[-60:], "resumen_cuentas": r.json("cuentas", "salidas/cuentas/resumen.json"),
               "experimentador": r.json("experimentador", "salidas/experimentador_estado.json"),
               "hallazgos": len(r.jsonl("investigador", "salidas/investigador_hallazgos.jsonl"))}
    cer = vg.cerebros(fuentes, r.ultimas, vg.piezas_que_votan(md))
    avisos = vg.revisar_operaciones(ops, sin_nota, pares, ahora) + vg.revisar_trabajos(r.ultimas, ahora)
    vivos, nacen, fin = vg.seguir(avisos, previos, ahora)
    if r.faltan:  # sin poder leer algo no se puede decir que se arregló
        vivos |= {x["clave"]: previos[x["clave"]] for x in fin}
        fin = []
    plata = vg.dinero(merc, libros, cuentas, p, r.texto("mercados", "coordinacion/Mercados.md"), relleno)
    texto = vg.redactar(ahora, ops, vienen, vivos, fin, cer, _proximas(md), r.faltan, plata)
    estado = {"cuando": ahora.isoformat(timespec="seconds"), "hora_lima": vg.lima(ahora), "limites": "Simulación. El vigía mira y avisa; no manda órdenes ni vota.",
              "dinero": plata, "resumen": vg.resumen(ops), "avisos": vivos, "cerebros": cer, "faltan": r.faltan,
              "operaciones": [{k: v for k, v in o.items() if v not in (None, "")} for o in ops if o["libro"] != "cuentas simuladas"], "vienen": vienen}
    return texto, estado, nacen, fin


def main() -> int:
    ahora = datetime.now(UTC)
    previos = json.loads(ESTADO.read_text(encoding="utf-8"))["avisos"] if ESTADO.exists() else {}
    texto, estado, nacen, fin = mirar(ahora, Ramas(), previos)
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    INFORME.write_text(texto, encoding="utf-8")
    with DIARIO.open("a", encoding="utf-8") as f:
        for tipo, xs in (("nace", nacen), ("se arregla", fin)):
            for x in xs:
                f.write(json.dumps({"tipo": tipo, "hora": estado["cuando"], **x}, ensure_ascii=False) + "\n")
    print(texto)
    graves = [x["texto"] for x in nacen if x["grave"]]
    (ESTADO.parent / "vigia_grave").unlink(missing_ok=True)
    if graves:
        (ESTADO.parent / "vigia_grave").write_text("; ".join(graves), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
