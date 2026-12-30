"""El vigía en vivo (.github/workflows/vigia.yml): lee las ramas donde cada parte de PROBABLE publica, pide precios y escribe
coordinacion/Vigia.md, salidas/vigia.json y salidas/vigia_avisos.jsonl. No tiene cómo mandar órdenes: solo consulta precios.

Uso: python -m herramientas.vigia   (una mirada; solo biblioteca estándar; sin claves mira solo los precios de cripto)
     python -m herramientas.vigia --minutos 330 --publicar CARPETA   (turno: mira cada minuto y publica en ese clon de `vigia`)"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

from probable import vigia as vg

RAIZ = Path(__file__).resolve().parents[1]
ESTADO, DIARIO, INFORME = RAIZ / "salidas" / "vigia.json", RAIZ / "salidas" / "vigia_avisos.jsonl", RAIZ / "coordinacion" / "Vigia.md"
DATOS = "https://data.alpaca.markets"
CADA, PUBLICA = 60, timedelta(minutes=10)  # segundos entre miradas; lo más que pasa sin publicar
FALLAS = 15  # miradas malas seguidas antes de rendirse
MIO = ("probable/vigia.py", "herramientas/vigia.py", ".github/workflows/vigia.yml")


def _git(*a: str) -> str | None:
    r = subprocess.run(["git", *a], cwd=RAIZ, check=False, capture_output=True, text=True, encoding="utf-8", timeout=120)
    return r.stdout if r.returncode == 0 else None


class Ramas:
    """Lee archivos publicados sin copiarlos a la carpeta. `faltan` junta lo que debía estar y no se pudo leer."""

    def __init__(self) -> None:
        self.faltan: list[str] = []
        self.ultimas: dict[str, datetime | None] = {}
        self.sha: dict[str, str] = {}  # lo que ya traje de cada rama
        self.actualizar()

    def actualizar(self) -> None:
        """Vuelve a mirar todas las ramas y trae solo las que cambiaron."""
        self.faltan = []
        hay = _git("ls-remote", "--heads", "origin")
        if hay is None:
            raise RuntimeError("No pude hablar con el repositorio: no publico un informe a ciegas")
        existen = {x.split("refs/heads/")[1]: x.split()[0] for x in hay.splitlines()}
        self.main = existen.get("main")
        for r in vg.TRABAJOS:
            if r not in existen:
                self.ultimas[r] = None
                continue
            if self.sha.get(r) == existen[r]:
                continue
            self.ultimas.setdefault(r, None)
            if _git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{r}:refs/remotes/origin/{r}") is None:
                self.faltan.append(f"la rama {r}")
                continue
            self.ultimas[r] = datetime.fromisoformat((_git("log", "-1", "--format=%cI", f"origin/{r}") or "").strip())
            self.sha[r] = existen[r]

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


def mirar(ahora: datetime, r: Ramas, previos: dict[str, dict], huellas: dict[str, dict] | None = None) -> tuple[str, dict, list[dict], list[dict]]:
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
    huellas = vg.recordar(ops, huellas or {}, ahora, todo=not r.faltan)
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
    merc_md = r.texto("mercados", "coordinacion/Mercados.md")
    if merc_md and vg.va_mercados(merc_md) is None:
        r.faltan.append("cuánto gana la cuenta de todos los mercados en su última pasada (sale el primer valor del día)")
    plata = vg.dinero(merc, libros, cuentas, p, merc_md, relleno)
    texto = vg.redactar(ahora, ops, vienen, vivos, fin, cer, _proximas(md), r.faltan, plata)
    estado = {"cuando": ahora.isoformat(timespec="seconds"), "hora_lima": vg.lima(ahora), "limites": "Simulación. El vigía mira y avisa; no manda órdenes ni vota.",
              "dinero": plata, "resumen": vg.resumen(ops), "avisos": vivos, "cerebros": cer, "faltan": r.faltan, "huellas": huellas,
              "operaciones": [{k: v for k, v in o.items() if v not in (None, "")} for o in ops if o["libro"] != "cuentas simuladas"], "vienen": vienen}
    return texto, estado, nacen, fin


def _previo() -> dict:
    """La última mirada publicada. Si está rota se empieza de cero: peor sería no volver a mirar nunca."""
    try:
        return json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    except ValueError:
        print("::warning::la última mirada guardada está rota; empiezo sin memoria", flush=True)
        return {}


def anotar(texto: str, estado: dict, nacen: list[dict], fin: list[dict]) -> None:
    ESTADO.parent.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    INFORME.write_text(texto, encoding="utf-8")
    with DIARIO.open("a", encoding="utf-8") as f:
        for tipo, xs in (("nace", nacen), ("se arregla", fin)):
            for x in xs:
                f.write(json.dumps({"tipo": tipo, "hora": estado["cuando"], **x}, ensure_ascii=False) + "\n")
    if graves := [x["texto"] for x in nacen if x["grave"]]:
        (ESTADO.parent / "vigia_grave").write_text("; ".join(graves), encoding="utf-8")


def publicar(clon: Path) -> bool:
    """Copia lo último al clon de la rama `vigia` y lo sube. Si no se puede, queda guardado para el intento siguiente."""
    for f in (ESTADO, DIARIO, INFORME):
        a = clon / f.relative_to(RAIZ)
        a.parent.mkdir(parents=True, exist_ok=True)
        if f.exists():
            shutil.copyfile(f, a)
    g = ("-C", str(clon))
    _git(*g, "add", "-A")
    _git(*g, "-c", "user.name=probable-vigia", "-c", "user.email=probable-vigia@users.noreply.github.com", "commit", "-q", "-m",
         f"Mirada {datetime.now(UTC):%FT%H:%MZ}")
    return _git(*g, "push", "-q", "origin", "HEAD:refs/heads/vigia") is not None


def cambio_en_main(antes: str | None, ahora: str | None) -> str | None:
    """«apagar» si Rivera apagó a PROBABLE, «relevo» si cambió el código del vigía; nada si main sigue igual para él."""
    if ahora is None or ahora == antes or _git("fetch", "-q", "--depth", "1", "origin", "+refs/heads/main:refs/remotes/origin/main") is None:
        return None
    if _git("cat-file", "-e", "origin/main:coordinacion/APAGAR_PROBABLE") is not None:
        return "apagar"
    return "relevo" if _git("diff", "--quiet", "HEAD", "origin/main", "--", *MIO) is None else None


def pedir_criterio() -> None:
    """Con cada vela nueva de 30 minutos, que el criterio vuelva a preguntarse por cada operación abierta (criterio.yml)."""
    if not (repo := os.environ.get("GITHUB_REPOSITORY")):
        return  # fuera de la nube no hay a quién llamar
    try:
        r = subprocess.run(["gh", "workflow", "run", "criterio.yml", "--repo", repo, "--ref", "main"],
                           check=False, capture_output=True, text=True, timeout=60)
        mal = r.stderr.strip() if r.returncode else ""
    except (OSError, subprocess.TimeoutExpired) as e:
        mal = str(e)
    if mal:
        print(f"::warning::no pude llamar al criterio: {mal}", flush=True)


def turno(minutos: float, clon: Path) -> int:
    """Mira cada minuto hasta acabar el turno. Publica cada diez minutos o apenas nace o se arregla un aviso. Una mirada que
    falla no lo tumba; quince seguidas, sí. Deja en salidas/vigia_relevo que el siguiente turno debe entrar."""
    inicio = datetime.now(UTC)
    previo, r, main = _previo(), None, _git("rev-parse", "HEAD")
    avisos, huellas, main = previo.get("avisos", {}), previo.get("huellas", {}), (main or "").strip()
    publicado, pendiente, malas, buenas, vela, motivo = None, False, 0, 0, None, None
    while motivo is None:
        ahora, t0 = datetime.now(UTC), time.monotonic()
        try:
            if r is None:
                r = Ramas()
            else:
                r.actualizar()
            motivo = cambio_en_main(main, r.main)
            main = r.main or main
            if motivo == "apagar":
                break
            texto, estado, nacen, fin = mirar(ahora, r, avisos, huellas)
            avisos, huellas = estado["avisos"], estado["huellas"]
            anotar(texto, estado, nacen, fin)
            malas, buenas, pendiente = 0, buenas + 1, pendiente or bool(nacen or fin)
        except Exception:  # noqa: BLE001 - la red falla a ratos; el turno sigue y lo dice
            malas += 1
            print(f"::warning::mirada fallida ({malas} seguidas)\n{traceback.format_exc()}", flush=True)
            if malas >= FALLAS:
                publicar(clon)
                return 1
        grave = (ESTADO.parent / "vigia_grave").exists()
        if ahora - inicio >= timedelta(minutes=minutos):
            motivo = motivo or "relevo"
        elif grave and ahora - inicio >= PUBLICA:
            motivo = motivo or "relevo"  # termina en rojo para avisar ya, y otro turno sigue mirando
        if buenas and not malas and (pendiente or motivo or publicado is None or ahora - publicado >= PUBLICA):
            if publicar(clon):
                publicado, pendiente = ahora, False
                print(f"{vg.lima(ahora)} Lima: {buenas} miradas, {sum(a['dicho'] for a in avisos.values())} por atender", flush=True)
            else:
                print("::warning::no pude publicar; lo intento en la próxima mirada", flush=True)
        if (v := (ahora - timedelta(minutes=2)).replace(minute=(ahora - timedelta(minutes=2)).minute // 30 * 30, second=0, microsecond=0)) != vela:
            if vela is not None:
                pedir_criterio()
            vela = v
        if motivo is None:
            time.sleep(max(CADA - (time.monotonic() - t0), 5))
    print(f"Fin del turno ({motivo}): {buenas} miradas", flush=True)
    if motivo == "relevo" and publicado:
        (ESTADO.parent / "vigia_relevo").write_text("si", encoding="utf-8")
    return 0


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--minutos", type=float, default=0)
    a.add_argument("--publicar", type=Path)
    x = a.parse_args()
    for f in ("vigia_grave", "vigia_relevo"):
        (ESTADO.parent / f).unlink(missing_ok=True)
    if x.publicar:
        return turno(x.minutos, x.publicar)
    previo = _previo()
    texto, estado, nacen, fin = mirar(datetime.now(UTC), Ramas(), previo.get("avisos", {}), previo.get("huellas", {}))
    anotar(texto, estado, nacen, fin)
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
