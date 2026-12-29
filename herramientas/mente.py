"""Hablar con la mente de PROBABLE (probable/mente.py). Red: solo git (sus ojos y sus cuentas) y la voz local opcional.

    uv run python -m herramientas.mente pensar                         # reflexiona sola y escribe coordinacion/Mente.md
    uv run python -m herramientas.mente preguntar --de codex "¿ya probaste el RSI?"
    uv run python -m herramientas.mente preguntar --de claude "probemos Fibonacci en 5 min" --voz
    uv run python -m herramientas.mente preguntar "prueba comprar QQQ un día antes de la Fed"   # la anota para la noche
    uv run python -m herramientas.mente preguntar "¿y por qué?"         # sigue el hilo de la última pregunta
    uv run python -m herramientas.mente calificar P-1a2b3c4d sirvio --de claude --nota-texto "se hizo en PR 220"
    uv run python -m herramientas.mente agenda                         # sus metas abiertas
    uv run python -m herramientas.mente experimentar                   # redacta el borrador de su propuesta de investigación

`--estado` señala la carpeta con las salidas en vivo; `--estado-git` las toma de la rama origin/estado-paper (útil en la
laptop y en Claude Code, donde `salidas/` no tiene lo de la nube).

Voz (opcional, gratis): si hay un modelo de lenguaje local en Ollama (http://localhost:11434, modelo en
PROBABLE_VOZ_MODELO, por defecto qwen2.5:7b), `--voz` le pide que redacte la respuesta usando SOLO lo que la mente le
entrega. Si la voz cita algo que no está en la evidencia, se descarta y queda la respuesta mecánica. La voz nunca
decide, nunca ve claves y nunca manda órdenes."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from probable import habilidades, mente

RAIZ = mente.RAIZ
INFORME = RAIZ / "coordinacion" / "Mente.md"
DIALOGO = RAIZ / "coordinacion" / "contexto" / "dialogo_mente.jsonl"
CALIFICACIONES = RAIZ / "coordinacion" / "contexto" / "calificaciones_mente.jsonl"
PEDIDOS = RAIZ / habilidades.PEDIDOS
BORRADORES = RAIZ / "investigacion" / "borradores"
DESDE_ESTADO = ("salidas/liga_direccion.json", "salidas/paper_latidos.json", "salidas/subastas_proximas.jsonl",
                "salidas/mente_estado.json", "salidas/mente_propuestas.json", "salidas/pronosticos.jsonl",
                "salidas/graficos_diario.jsonl", "salidas/titulares.jsonl")
OLLAMA = os.environ.get("PROBABLE_VOZ_URL", "http://localhost:11434")
MODELO = os.environ.get("PROBABLE_VOZ_MODELO", "qwen2.5:7b")


def _de_rama(rama: str, archivo: str) -> dict:
    """JSON publicado en una rama de origin (solo lectura, sin escribir en la carpeta). Vacío si falta o no hay red."""
    try:
        f = subprocess.run(["git", "fetch", "-q", "origin", f"+refs/heads/{rama}:refs/remotes/origin/{rama}"], cwd=RAIZ,
                           check=False, capture_output=True, timeout=60)
        if f.returncode != 0:
            return {}
        r = subprocess.run(["git", "show", f"origin/{rama}:{archivo}"], cwd=RAIZ, check=False, capture_output=True,
                           timeout=30)
        d = json.loads(r.stdout) if r.returncode == 0 else {}
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {}
    return d if isinstance(d, dict) else {}


def sentir(s: mente.Saber) -> None:
    """Trae lo último que ven sus ojos y lo que aprenden sus cuentas simuladas, si no estaba ya en el estado."""
    s.ojos = s.ojos or _de_rama("observador", "salidas/ojos_resumen.json")
    s.dibujos = s.dibujos or _de_rama("dibujante", "salidas/dibujos/ultimo.json")
    s.analisis = s.analisis or _de_rama("dibujante", "salidas/dibujos/analisis.json")
    s.footprint = s.footprint or _de_rama("footprint", "salidas/footprint_resumen.json")
    s.movimientos = s.movimientos or _de_rama("movimientos", "salidas/movimientos_resumen.json")
    s.indicadores = s.indicadores or _de_rama("indicadores", "salidas/indicadores_tv.json")
    s.cot = s.cot or _de_rama("indicadores", "salidas/cot.json")
    s.mundo = s.mundo or _de_rama("novedades", "salidas/novedades_resumen.json")
    s.criterio = s.criterio or _de_rama("criterio", "salidas/criterio.json")
    s.vigia = s.vigia or _de_rama("vigia", "salidas/vigia.json")
    s.curiosidad = s.curiosidad or _de_rama("novedades", "salidas/curiosidad.json")
    s.cuentas = s.cuentas or _de_rama("cuentas", "salidas/cuentas/resumen.json")


def _estado_git() -> Path:
    """Copia lo necesario de origin/estado-paper a una carpeta temporal (solo lectura del estado en vivo)."""
    d = Path(tempfile.mkdtemp(prefix="mente_"))
    (d / "salidas").mkdir()
    subprocess.run(["git", "fetch", "-q", "origin", "estado-paper"], cwd=RAIZ, check=False, capture_output=True)
    for f in DESDE_ESTADO:
        r = subprocess.run(["git", "show", f"origin/estado-paper:{f}"], cwd=RAIZ, check=False, capture_output=True)
        if r.returncode == 0:
            (d / f).write_bytes(r.stdout)
    subprocess.run(["git", "fetch", "-q", "origin", "investigador"], cwd=RAIZ, check=False, capture_output=True)
    r = subprocess.run(["git", "show", "origin/investigador:salidas/investigador_hallazgos.jsonl"], cwd=RAIZ,
                       check=False, capture_output=True)
    if r.returncode == 0:
        (d / "salidas" / "investigador_hallazgos.jsonl").write_bytes(r.stdout)
    subprocess.run(["git", "fetch", "-q", "origin", "experimentador"], cwd=RAIZ, check=False, capture_output=True)
    for f in ("salidas/experimentos_mente.jsonl", "salidas/sombra_mente.jsonl", "salidas/libro_mente.jsonl",
              "salidas/libro_mente_estado.json", "salidas/consejo.jsonl", "salidas/trader.jsonl",
              "salidas/rangos.jsonl", "salidas/lectura.json", "salidas/planes.jsonl", "salidas/experimentador_estado.json"):
        r = subprocess.run(["git", "show", f"origin/experimentador:{f}"], cwd=RAIZ, check=False, capture_output=True)
        if r.returncode == 0:
            (d / f).write_bytes(r.stdout)
    return d


def _jsonl(ruta: Path) -> list[dict]:
    return mente._leer_jsonl(ruta)


def _anexar(ruta: Path, fila: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")


def _ahora() -> datetime:
    return datetime.now(UTC)


def voz(r: dict, s: mente.Saber) -> str | None:
    """Pide a un modelo local que redacte la respuesta con la evidencia entregada. None si no hay voz o si inventa."""
    fichas = "\n".join(f"[{h.id}] {h.texto[:400]} → {h.resultado[:150]}" for h in s.hechos if h.id in r["evidencia"])
    prompt = (
        "Eres la voz de PROBABLE, un sistema de simulación financiera. Responde en español sencillo, en primera "
        "persona, máximo 150 palabras. Usa SOLO los hechos de abajo y cita sus ids entre corchetes. Si no alcanza, "
        "di que no lo sabes. Nunca recomiendes dinero real ni cambiar límites.\n\n"
        f"Pregunta: {r['pregunta']}\n\nLo que la mente ya concluyó:\n{r['respuesta']}\n\nHechos:\n{fichas}\n")
    cuerpo = json.dumps({"model": MODELO, "prompt": prompt, "stream": False,
                         "options": {"temperature": 0.2}}).encode()
    try:
        req = urllib.request.Request(f"{OLLAMA}/api/generate", data=cuerpo, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            texto = json.loads(resp.read()).get("response", "").strip()
    except (OSError, ValueError):
        return None
    citados = set(re.findall(r"\[([^\]]+)\]", texto))
    if not texto or not citados <= set(r["evidencia"]):
        return None  # citó algo que no le dimos: no se usa
    return texto


def pensar(s: mente.Saber, estado: Path, ahora: datetime) -> str:
    cuando = ahora.astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M")
    historial = mente._leer_json(estado / "salidas" / "mente_propuestas.json", {})
    props = mente.seguir(mente.proponer(s, mente.pensar(s, ahora), ahora), historial, _jsonl(CALIFICACIONES), cuando)
    texto = mente.redactar(s, ahora, props, mente.agenda(historial))
    INFORME.write_text(texto, encoding="utf-8")
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "mente_propuestas.json").write_text(json.dumps(historial, ensure_ascii=False, indent=1),
                                                             encoding="utf-8")
    (RAIZ / "salidas" / "mente_estado.json").write_text(json.dumps(mente.instantanea(s, ahora), ensure_ascii=False),
                                                         encoding="utf-8")
    _anexar(RAIZ / "salidas" / "mente_pensamientos.jsonl",
            {"cuando": cuando, "pensamientos": [mente.a_dict(p) for p in mente.pensar(s, ahora)],
             "propuestas": [{"id": p.id, **mente.a_dict(p)} for p in props]})
    return texto


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--estado", type=Path, help="carpeta con salidas/ en vivo (por defecto la raíz)")
    ap.add_argument("--estado-git", action="store_true", help="tomar el estado en vivo de origin/estado-paper")
    sub = ap.add_subparsers(dest="que", required=True)
    sub.add_parser("pensar")
    sub.add_parser("agenda")
    sub.add_parser("experimentar")
    q = sub.add_parser("preguntar")
    q.add_argument("pregunta")
    q.add_argument("--de", default="rivera", choices=("claude", "codex", "rivera", "otro"))
    q.add_argument("--voz", action="store_true")
    q.add_argument("--json", action="store_true")
    c = sub.add_parser("calificar")
    c.add_argument("id")
    c.add_argument("nota", choices=mente.CALIFICACIONES)
    c.add_argument("--de", default="claude", choices=("claude", "codex", "rivera", "otro"))
    c.add_argument("--nota-texto", default="")
    a = ap.parse_args(argv)

    estado = _estado_git() if a.estado_git else (a.estado or RAIZ)
    s = mente.conocer(RAIZ, estado)
    if a.estado is None and a.que in ("pensar", "preguntar", "experimentar"):
        sentir(s)
    ahora = _ahora()
    if a.que == "pensar":
        print(pensar(s, estado, ahora))
    elif a.que == "agenda":
        historial = mente._leer_json(estado / "salidas" / "mente_propuestas.json", {})
        for m in mente.agenda(historial) or [{"id": "-", "titulo": "sin metas abiertas: corre `pensar` primero"}]:
            print(f"{m['id']}  plazo {m.get('plazo', '?')}  [{m.get('quien', '')}]  {m['titulo']}")
    elif a.que == "experimentar":
        props = mente.proponer(s, mente.pensar(s, ahora), ahora)
        inv = [p for p in props if p.tipo == "investigar"]
        if not inv:
            sys.exit("No tengo ninguna propuesta de investigación ahora.")
        BORRADORES.mkdir(parents=True, exist_ok=True)
        n = len(list(BORRADORES.glob("MENTE-*.md"))) + 1
        ruta = BORRADORES / f"MENTE-{n:03d}.md"
        ruta.write_text(mente.borrador(inv[0], ahora.astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M Lima"), n),
                        encoding="utf-8")
        print(f"Borrador escrito: {ruta.relative_to(RAIZ)}")
    elif a.que == "preguntar":
        r = mente.responder(s, a.pregunta, ahora, mente._leer_json(estado / "salidas" / "mente_propuestas.json", {}),
                            _jsonl(CALIFICACIONES), de=a.de)
        if a.voz:
            v = voz(r, s)
            r["voz"] = v or "(sin voz local disponible o la voz citó algo fuera de la evidencia; respuesta mecánica)"
        cuando = ahora.astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M")
        _anexar(DIALOGO, {"cuando": cuando, "de": a.de, "pregunta": a.pregunta, "tipo": r["tipo"],
                          "evidencia": r["evidencia"][:10], "confianza": r["confianza"],
                          **({"entendi": r["entendi"]} if "entendi" in r else {})})
        if "pedido" in r and r["pedido"]["id"] not in {p.get("id") for p in _jsonl(PEDIDOS)}:
            _anexar(PEDIDOS, {"cuando": cuando, "de": a.de, **r["pedido"]})
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            print(r.get("voz") if a.voz and r.get("voz", "").strip() and not r["voz"].startswith("(") else r["respuesta"])
            if r["evidencia"]:
                print("\nEvidencia: " + ", ".join(r["evidencia"][:10]))
            print(f"Confianza: {r['confianza']}\n{r['limites']}")
    elif a.que == "calificar":
        historial = mente._leer_json(estado / "salidas" / "mente_propuestas.json", {})
        tipo = historial.get(a.id, {}).get("tipo", "otra")
        _anexar(CALIFICACIONES, {"cuando": ahora.astimezone(mente.LIMA).strftime("%Y-%m-%d %H:%M"), "id": a.id,
                                 "tipo": tipo, "nota": a.nota, "de": a.de, "texto": a.nota_texto})
        print(f"Anotado: {a.id} ({tipo}) → {a.nota}. Lo usaré para pesar mis próximas propuestas de ese tipo.")


if __name__ == "__main__":
    main()
