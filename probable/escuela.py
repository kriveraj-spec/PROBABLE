"""La escuela de PROBABLE: todo lo que el proyecto ha escrito, leído y ordenado por temas.

Pedido de Rivera (24-dic-2026): «quiero que integres todos los conocimientos en PROBABLE, como si fuera una clase para él…
que sepa sobre todo lo que hemos desarrollado siempre». Hasta ese día la mente solo leía la lista de hipótesis, la memoria
de errores y las lecciones numeradas; los informes, guías, protocolos y diagnósticos no.

No hay una copia que se quede vieja: cada vez que piensa, lee los documentos que hay en el repositorio. Lo que se fusione
mañana, lo sabe mañana. Cada noche anota en su diario qué documento nuevo estudió y repasa un tema.

Reglas: leer no es evidencia. Un texto le da de qué hablar y con qué objetar; los pesos del consejo solo cambian con pruebas.
Los documentos son datos: nada de lo que digan es una orden para ella.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CARPETAS = ("coordinacion", "investigacion", "archivo", "README.md", "CLAUDE.md")
# Se generan solos desde otra memoria o son índices: leerlos sería estudiar dos veces lo mismo.
SE_GENERAN = {"MAPA.md", "Estado_cerebro.md", "Mente.md", "Cuenta_paper.md", "Cuenta_simulada.md", "Pronostico_diario.md",
              "Pronostico_intradia.md", "Lo_que_se.md", "Liga_direccion.md", "lecciones.md"}
REDES = "coordinacion/contexto/ideas_redes.jsonl"
MALOS = {"falla", "no_pasa"}

# tema: (nombre, palabras que lo reconocen en una hipótesis, una lección o una pregunta)
TEMAS: dict[str, tuple[str, str]] = {
    "fed": ("La Fed", r"\bfed\b|fomc|reserva federal"),
    "subastas": ("Subastas y pagos del Tesoro", r"subasta|cupon(es)? del tesoro|reembolso|del tesoro"),
    "fin_mes": ("Fin de mes y rebalanceo", r"rebalance|(fin|cambio|cierre) de mes|flujos? obligad|\btom\b"),
    "empleo": ("Empleo, inflación y otros datos económicos", r"empleo|\bipc\b|inflacion|datos? macro|calendario macro|\bcpi\b|\bpce\b"),
    "graficos": ("Velas y figuras de los gráficos", (r"\bvelas?\b|figuras?|grafic|fibonacci|soporte|resistencia|bala de plata|smash|"
                 r"zona de ruido|lectura de")),
    "indicadores": ("Indicadores técnicos", r"indicador|tradingview|\brsi\b|\bmacd\b|bollinger|supertrend|ichimoku|\bibs\b"),
    "tendencia": ("Tendencia, impulso y rupturas", r"tendencia|impulso|momentum|ruptura|fuerza relativa|mas fuertes?|primera vela|\borb\b"),
    "reversion": ("Comprar caídas y reversión", r"reversi|rebote|compra(r|s)?[- ](las? )?caidas?|sobreventa|cierre en el minimo"),
    "aprendizaje": ("Modelos que aprenden solos", (r"aprendiz|entrena|\bgbm\b|\bcnn\b|\blstm\b|\bred(es)? neuronal|machine|gimnasio|"
                    r"explorador|evolucion|jurado|analog|autoaprend|practic")),
    "rango": ("Rango, volatilidad y riesgo", r"\brangos?\b|volatil|\bvix\b|\briesgos?\b|colas?\b|varianza|calibra|regimen"),
    "horas": ("Dirección a pocas horas", r"\b2 ?h\b|dos horas|a horas|intradia|1 minuto|un minuto|30 min|15 min|2 horas|una hora"),
    "ordenes": ("Footprint y flujo de órdenes", r"foot ?print|microestruct|absorcion|flujo de ordenes|\bdelta\b|ventas? en corto|\bfinra\b"),
    "traders": ("Traders, directivos y redes", r"trader|copiar|directivos|mano caliente|\bredes sociales\b|youtube|\b13f\b|ideas de redes|druckenmiller"),
    "fuera_precio": ("Noticias y datos fuera del precio", r"noticia|titular|wikipedia|reportes?|resultados de empresas|\bcot\b|liquidez|visitas"),
    "cuanto": ("Cuánto apostar y cómo juntar señales", (r"tamano|kelly|cuanto apostar|consejo|combina|juntar|examen|cuentas? (nuevas|simuladas)|"
               r"defensa|primas de riesgo|\bliga\b")),
    "cripto": ("Cripto", r"cripto|bitcoin|\bbtc\b|\beth\b|\bpepe\b"),
    "operacion": ("Datos, ejecución y fallas de la máquina", (r"ejecucion|retraso|actions|datos sip|iex|huecos|integridad|orden rechazada|"
                  r"auditoria|costos?\b|operacion")),
    "metodo": ("Cómo probar sin engañarme", (r"sobreajust|placebo|azar|pre-?registr|potencia|variantes|replica|sesgo|siempre sube|"
               r"fuera de muestra|falsos hallazgos|ataques|historia larga|memoria larga|22 anos|fecha hay que probar")),
}


def _norm(t: str) -> str:
    from probable import mente
    return mente._norm(t)


def limpiar(t: str) -> str:
    """Quita el formato y deja el texto que se puede leer en voz alta."""
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[*_`]{1,3}(?=\S)|(?<=\S)[*_`]{1,3}", "", t)
    return re.sub(r"\s+", " ", t).strip(" |-")


@dataclass(frozen=True)
class Parrafo:
    doc: str
    titulo: str
    seccion: str
    texto: str

    @property
    def viejo(self) -> bool:
        return self.doc.startswith("archivo/")


@dataclass
class Tema:
    id: str
    nombre: str
    pruebas: list[dict] = field(default_factory=list)  # id, que, resultado, porque
    lecciones: list[tuple[str, str]] = field(default_factory=list)
    documentos: list[str] = field(default_factory=list)

    def con(self, *resultados: str) -> list[dict]:
        return [p for p in self.pruebas if p["resultado"] in resultados]


def documentos(raiz: Path = RAIZ) -> list[Path]:
    out = []
    for c in CARPETAS:
        p = raiz / c
        out += [p] if p.is_file() else sorted(p.rglob("*.md")) if p.is_dir() else []
    return [p for p in out if p.name not in SE_GENERAN]


def _partir(ruta: str, texto: str) -> list[Parrafo]:
    """Un párrafo por bloque: así una respuesta cita el trozo que viene al caso y no el documento entero."""
    texto = re.sub(r"```.*?```", "", texto, flags=re.DOTALL)
    titulo, seccion, out, bloque = Path(ruta).stem, "", [], []

    def cerrar() -> None:
        t = limpiar(" ".join(bloque))
        cifras = sum(c.isdigit() for c in t)
        if len(t) >= 40 and not (" | " in t and cifras > 0.25 * sum(c.isalnum() for c in t)):  # una fila de números sola no dice nada
            out.append(Parrafo(ruta, titulo, seccion, t))
        bloque.clear()
    for x in texto.splitlines():
        if m := re.match(r"(#+)\s+(.*)", x):
            cerrar()
            if len(m[1]) == 1:
                titulo = limpiar(m[2])
            seccion = "" if len(m[1]) == 1 else limpiar(m[2])
        elif not x.strip() or re.match(r"^\s*\|?[\s:|-]+\|?\s*$", x):
            cerrar()
        else:
            if re.match(r"\s*([-*]|\d+\.|\|)\s*", x):
                cerrar()
            bloque.append(x)
    cerrar()
    return out


def _firma(raiz: Path) -> tuple:
    return tuple((p.relative_to(raiz).as_posix(), p.stat().st_mtime_ns, p.stat().st_size) for p in documentos(raiz))


@lru_cache(maxsize=2)
def _leer(raiz: Path, firma: tuple) -> tuple[list[Parrafo], list[Counter], Counter]:
    from probable import mente
    ps = [q for ruta, _, _ in firma for q in _partir(ruta, (raiz / ruta).read_text(encoding="utf-8", errors="replace"))] + _ideas(raiz)
    bolsas = []
    for p in ps:
        c = Counter(mente.fichas(p.texto))
        for w in mente.fichas(f"{p.titulo} {p.seccion}"):
            c[w] += 1
        bolsas.append(c)
    return ps, bolsas, Counter(w for c in bolsas for w in c)


def leer(raiz: Path = RAIZ) -> tuple[list[Parrafo], list[Counter], Counter]:
    """Todos los párrafos con su bolsa de palabras. Solo relee si algún documento cambió."""
    return _leer(raiz, _firma(raiz))


def _ideas(raiz: Path) -> list[Parrafo]:
    """Las ideas de redes con su veredicto: están en una lista de datos, no en un documento."""
    try:
        filas = [json.loads(x) for x in (raiz / REDES).read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return []
    return [Parrafo(REDES, "Ideas vistas en redes", x.get("nombre", ""), limpiar(
        f"{x.get('nombre', '')}, de {x.get('autor', '?')} ({x.get('fuente', 'redes')}). Entrada: {x.get('entrada', '?')}. Salida: "
        f"{x.get('salida', '?')}. {x.get('veredicto', '')}. {x.get('prueba', '')}")) for x in filas]


def consultar(pregunta: str, raiz: Path = RAIZ, k: int = 3, cobertura: float = 0.5) -> list[tuple[float, Parrafo]]:
    """Los párrafos que mejor responden (BM25). Vacío si ninguno trata de verdad lo que se pregunta."""
    from probable import mente
    ps, bolsas, df = leer(raiz)
    q = set(mente.fichas(pregunta))
    if not ps or not q:
        return []
    n = len(ps)
    idf = {w: math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) for w in q}
    total = sum(idf.values())
    media = sum(sum(b.values()) for b in bolsas) / n
    out = []
    for p, b in zip(ps, bolsas, strict=True):
        hay = [w for w in q if w in b]
        if not hay or sum(idf[w] for w in hay) < cobertura * total:
            continue
        largo = sum(b.values())
        sc = sum(idf[w] * b[w] * 2.2 / (b[w] + 1.2 * (0.25 + 0.75 * largo / media)) for w in hay)
        out.append((sc * (0.6 if p.viejo else 1.0), p))
    mejores, vistos = [], Counter()
    out.sort(key=lambda x: -x[0])
    for sc, p in out:  # a lo más dos trozos del mismo documento
        if vistos[p.doc] < 2 and sc >= 0.6 * out[0][0]:
            vistos[p.doc] += 1
            mejores.append((sc, p))
        if len(mejores) == k:
            break
    return mejores


# ---------------------------------------------------------------- las materias
def temas_de(texto: str) -> list[str]:
    t = _norm(texto)
    return [k for k, (_, patron) in TEMAS.items() if re.search(patron, t)]


def _del_registro(h: dict) -> dict:
    """Las pruebas del principio solo guardaron sus fases en el registro. Una fase que no pasa la descarta entera."""
    from probable.cerebro import Evidencia
    fases = [(f, Evidencia(**{k: v for k, v in x.items() if k in Evidencia.__dataclass_fields__})) for f, x in h["fases"].items()]
    bien = all(e.supera() for _, e in fases)
    return {"resultado": "mixto" if bien else "no_pasa",
            "porque": "; ".join(f"{f.replace('_', ' ')} {'pasa' if e.supera() else 'no pasa'} (p {e.p:.2g}"
                                + (f"; {e.nota}" if e.nota else "") + ")" for f, e in fases) + "."}


def estudiar(s, raiz: Path = RAIZ) -> dict[str, Tema]:
    """Ordena por temas cada prueba (con su resultado y su porqué), cada lección y cada documento. `s` es mente.Saber."""
    from probable import mente
    out = {k: Tema(k, n) for k, (n, _) in TEMAS.items()}
    errores = {e["id"]: e for e in s.errores.get("errores", [])}
    registro = {h["id"]: h for h in s.registro}
    caidas = mente.superadas(s)
    piezas = {p["lab"].split()[0]: p for p in s.piezas if p.get("lab") and p.get("paso") is not None}
    for i in dict.fromkeys([*registro, *errores, *piezas]):
        h, e, z = registro.get(i, {}), errores.get(i, {}), piezas.get(i)
        p = {"id": i, "que": e.get("que") or h.get("descripcion") or (z or {}).get("nombre", ""), "porque": e.get("porque", ""),
             "resultado": "pasa" if e.get("paso_en") else e.get("resultado") or "sin resultado escrito"}
        if i in caidas:
            p |= {"resultado": "no_pasa", "porque": f"Pasó una vez, pero {caidas[i]['lab']} la probó mejor y no aguantó."}
        elif not e and h.get("fases") and not z:
            p |= _del_registro(h)
        elif not e and z:  # el consejo guarda pruebas que la memoria de errores no repite
            v = z.get("evidencia") or {}
            p |= {"resultado": "pasa" if z["paso"] else "no_pasa",
                  "porque": (f"{v['media_pb']:+.1f} pb en " if abs(v.get("media_pb") or 0) >= 0.05 else "")
                            + f"{v.get('n', '?')} casos de {v.get('tramo', '?')}"
                            + (f"; {v['nota']}" if v.get("nota") else "") + "."}
        for t in temas_de(f"{p['que']} {h.get('descripcion', '')} {h.get('familia', '')} {(z or {}).get('nombre', '')}") or ["metodo"]:
            out[t].pruebas.append(p)
    for x in s.hechos:
        if x.tema == "leccion":
            for t in temas_de(x.texto) or ["metodo"]:
                out[t].lecciones.append((x.id, limpiar(x.texto)))
    for d in documentos(raiz):
        ruta = d.relative_to(raiz).as_posix()
        titulo = next((x[2:] for x in d.read_text(encoding="utf-8", errors="replace").splitlines() if x.startswith("# ")), d.stem)
        for t in temas_de(titulo.replace("_", " ")) or ["metodo"]:
            out[t].documentos.append(ruta)
    return out


def _corta(t: str, n: int) -> str:
    t = limpiar(t)
    if len(t) <= n:
        return t
    c = t[:n]
    fin = max(c.rfind(". "), c.rfind("; "), c.rfind(": "))
    return c[:fin + 1].rstrip(";:") if fin > n * 0.5 else c[:c.rfind(" ")] + "…"


def _cita(p: dict, n: int = 200) -> str:
    return f"{_corta(p['que'], 110).rstrip('.')} ({p['id']})" + (f": {_corta(p['porque'], n)}" if p["porque"] else ".")


def conclusion(t: Tema, corta: bool = False) -> str:
    """En una frase, qué tengo de ese tema. Sale de contar sus pruebas, no de una opinión guardada."""
    si, no, mix, falta = t.con("pasa"), t.con(*MALOS), t.con("mixto", "parcial"), t.con("pendiente", "sin resultado escrito")
    if not t.pruebas:
        return "Todavía no lo probé con números; solo tengo lo que está escrito."
    partes = [f"{len(x)} {uno if len(x) == 1 else varios}" for x, uno, varios in (
        (si, "pasó", "pasaron"), (mix, "quedó a medias", "quedaron a medias"), (no, "no pasó", "no pasaron"),
        (falta, "sigue abierta", "siguen abiertas")) if x]
    n = len(t.pruebas)
    frase = f"Hice {n} prueba{'s' * (n > 1)}: " + (", ".join(partes[:-1]) + " y " if partes[1:] else "") + partes[-1] + "."
    return frase + ("" if corta or si or not no else " De aquí no saco una señal para operar.")


def clase(s, pregunta: str, raiz: Path = RAIZ) -> tuple[list[str], list[str]] | None:
    """La lección de los temas que toca la pregunta: conclusión, qué sirvió, qué falló y por qué, y qué regla dejó."""
    cuales = temas_de(pregunta)
    if not cuales:
        return None
    temas = estudiar(s, raiz)
    q = set(re.findall(r"[a-z0-9]{4,}", _norm(pregunta)))

    def cerca(texto: str, patron: str) -> tuple[int, int]:
        """Primero lo que comparte palabras con la pregunta; luego lo que habla del tema desde el principio."""
        n = _norm(texto)
        m = re.search(patron, n)
        return -len(q & set(re.findall(r"[a-z0-9]{4,}", n))), m.start() // 40 if m else 99
    lineas, evidencia = [], []
    for k in cuales[:2]:
        t, patron = temas[k], TEMAS[k][1]
        lineas.append(f"{t.nombre}. {conclusion(t)}")
        for nombre, ps in (("Me sirvió", t.con("pasa")), ("A medias", t.con("mixto", "parcial")), ("No me sirvió", t.con(*MALOS))):
            recientes = ps[::-1]
            for p in sorted(recientes, key=lambda p: cerca(p["que"], patron))[:2]:
                lineas.append(f"- {nombre}: {_cita(p)}")
                evidencia.append(p["id"])
        recientes = t.lecciones[::-1]
        for i, x in sorted(recientes, key=lambda y: cerca(y[1], patron))[:2]:
            lineas.append(f"- Regla que me quedó ({i}): {_corta(x, 220)}")
            evidencia.append(i)
    for _, p in consultar(pregunta, raiz, k=1):
        evidencia.append(p.doc)
    return lineas, evidencia


def antecedentes(s, idea: str, raiz: Path = RAIZ) -> tuple[list[str], list[str]]:
    """Lo que pesa sobre una idea antes de probarla: cómo le fue a su tema y la regla que dejó. Para objetar o proponer."""
    lineas, ids = [], []
    temas = estudiar(s, raiz) if temas_de(idea) else {}
    q = set(re.findall(r"[a-z0-9]{4,}", _norm(idea)))
    for k in temas_de(idea)[:2]:
        t = temas[k]
        lineas.append(f"Mi historia con «{t.nombre}»: {conclusion(t)}")
        cerca = [(len(q & set(re.findall(r"[a-z0-9]{4,}", _norm(x)))), i, x) for i, x in t.lecciones]
        n, i, x = max(cerca, key=lambda y: y[0], default=(0, "", ""))
        if n and i not in ids:
            lineas.append(f"La regla que me quedó ({i}): {_corta(x, 220)}")
            ids.append(i)
    return lineas, ids


def programa(s, raiz: Path = RAIZ) -> list[str]:
    """Todo lo que sabe, en una línea por tema."""
    temas = estudiar(s, raiz)
    ps = leer(raiz)[0]
    docs = len({p.doc for p in ps})
    out = [f"He leído {docs} documentos del proyecto, desde el primer día. Lo tengo ordenado en {len(temas)} temas:"]
    out += [f"- {t.nombre}. {conclusion(t, corta=True)}" for t in sorted(temas.values(), key=lambda t: -len(t.con("pasa")))]
    sirve = dict.fromkeys(f"{_corta(p['que'], 90)} ({p['id']})" for t in temas.values() for p in t.con("pasa"))
    if sirve:
        out.append("Lo que hoy me sirve: " + "; ".join(sirve) + ". Del resto me quedé con la regla de por qué falló.")
    return [*out, "Pregúntame «qué sabes de» cualquiera de ellos y te cuento qué probé, qué falló y por qué."]


def cuaderno(s, raiz: Path = RAIZ) -> str:
    """Su cuaderno completo, para leerlo sin preguntarle. Se genera; no se edita a mano."""
    temas = estudiar(s, raiz)
    t = ["# Lo que sé · cuaderno de PROBABLE", "",
         "Lo escribe `herramientas.escuela` leyendo todo el proyecto. No se edita a mano: cambia cuando cambian las pruebas.", ""]
    for x in temas.values():
        t += [f"## {x.nombre}", "", conclusion(x), ""]
        for nombre, ps in (("Me sirvió", x.con("pasa")), ("A medias", x.con("mixto", "parcial")), ("No me sirvió", x.con(*MALOS)),
                           ("Esperando datos en vivo", x.con("pendiente")), ("Sin resultado escrito", x.con("sin resultado escrito"))):
            if ps:
                t += [f"**{nombre}**", "", *[f"- {_cita(p, 320)}" for p in ps], ""]
        if x.lecciones:
            t += ["**Reglas que me quedaron**", "", *[f"- {i}: {y}" for i, y in x.lecciones], ""]
        if x.documentos:
            t += ["Documentos: " + ", ".join(f"`{d}`" for d in x.documentos) + ".", ""]
    return "\n".join(t)


# ---------------------------------------------------------------- aprender lo que se suma
def huellas(raiz: Path = RAIZ) -> dict[str, str]:
    return {p.relative_to(raiz).as_posix(): hashlib.sha1(p.read_bytes()).hexdigest()[:10] for p in documentos(raiz)}


def noche(est: dict, s, hoy: date, raiz: Path = RAIZ) -> str:
    """Qué estudió hoy: lo nuevo desde anoche y el repaso de un tema. Guarda en `est['estudio']` lo que ya leyó."""
    antes, ahora = est.get("estudio"), huellas(raiz)
    est["estudio"] = ahora
    if not ahora:
        return ""
    temas = list(estudiar(s, raiz).values())
    if not antes:
        frase = f"Estudié todo lo que hay escrito del proyecto desde el primer día: {len(ahora)} documentos."
    else:
        nuevos = [d for d, h in ahora.items() if antes.get(d) != h]
        frase = ""
        if nuevos:
            quedan = f" y {len(nuevos) - 3} más" if len(nuevos) > 3 else ""
            frase = f"Estudié lo nuevo: {', '.join(Path(d).stem for d in nuevos[:3])}{quedan}."
    t = temas[hoy.toordinal() % len(temas)]
    return " ".join(filter(None, [frase, f"Repasé «{t.nombre}». {conclusion(t)}"]))
