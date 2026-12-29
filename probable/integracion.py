"""¿Qué parte de lo que aprendimos está conectada a su cerebro y qué quedó suelta?

Rivera, 28-dic-2026: «que pueda integrar todos los conocimientos y todos los PR o cosas buenas que sacamos». Cada hilo suma
pruebas, piezas y ramas por su lado; aquí la mente se revisa sola. Una prueba queda conectada si tiene veredicto y, cuando salió
bien, si una pieza del consejo o una parte del cerebro la usa. `tests/test_cerebro_conectado.py` lo exige en cada PR: lo que llegue suelto
no pasa la revisión hasta decir dónde se usa.
"""

from __future__ import annotations

import re
from pathlib import Path

BUENOS = {"pasa", "mixto", "parcial"}
# Lo que salió bien, o a medias, y no es una pieza del consejo: dónde lo usa, o por qué no se usa.
DONDE = {
    "LAB-50": "pieza de subastas (LAB-SUB1 la repitió con más años)",
    "LAB-62": "la fuerza de cada señal no se filtra: todas pesan por su evidencia",
    "LAB-EX2": "freno al entrar pegada a un máximo o mínimo", "LAB-EX4": "tamaño de sus apuestas simuladas",
    "LAB-ML1": "memoria larga del experimentador", "LAB-RT1": "ataques a cada idea confirmada", "LAB-RT2": "ataques a cada idea confirmada",
    "LAB-CAL2": "cuánto se cree sus propias señales", "LAB-RG1": "rangos de 79 activos",
    "LAB-VL1": "cumplió, pero la prueba definitiva (LAB-VL2) no: no se usa",
    "LAB-PO1": "la mitad de las ideas que prueba cada tanda son de canasta",
    "LAB-NV1": "expectativa de día fuerte con las noticias", "LAB-NV2": "expectativa de día fuerte con las noticias",
    "LAB-44b": "rango de 2 horas el día de la Fed", "LAB-5/6": "los modelos de cambio de mes quedaron en el rebalanceo (LAB-74)",
    "M03-BC": "sin confirmar: al quitar los días de la Fed no queda ventaja",
    "LAB-SR1": "no se adopta: con costo doble deja de ganar", "LAB-PR3": "no se adopta: acierta un poco, pero no paga el costo",
    "LAB-MM3": "pieza de enero; los bonos de fin de mes son el rebalanceo", "LAB-MM3B": "pieza de enero",
    "LAB-MM9": "misma causa que la pieza de enero: no apuesta aparte; se sigue sin órdenes en enero_municipal_2027.json",
    "LAB-MM9B": "ataques de LAB-MM9",
    "LAB-MM10": "todavía no apuesta: seguimiento mensual sin órdenes en fondos_baratos.json hasta juntar 12 meses",
    "LAB-MM10B": "ataques de LAB-MM10",
    "LAB-MM11": "no se adopta: no aguanta costo doble ni entrar una semana después",
    "LAB-MM12": "no se adopta: no aguanta costo doble ni quitar las rebajas de 2020",
    "LAB-MM13": "no se adopta: misma causa que la pieza de enero y no aguanta costo doble",
}
# Documentos de laboratorio sin línea propia en el registro: dónde vive su resultado.
DOCUMENTOS = {
    "LAB-E1": "pieza de empleo", "LAB-E2": "pieza de empleo: los días del IPC no la repiten", "LAB10_original": "copia de LAB-10",
    "LAB20": "alertas horarias de caída", "LAB37": "rango diario", "LAB38": "pieza del rango de 2 horas", "LAB42": "liga en vivo",
    "LAB67b": "costo del retraso de LAB-67", "LAB84": "las señales juntas en una cuenta", "LAB_AUD1": "correcciones del experimentador",
    "LAB_GB1b": "parte de LAB-GB1", "LAB_MC2_cripto": "parte de LAB-MC2", "LAB_MC2_global": "parte de LAB-MC2", "LAB_QC2": "comprobación de LAB-QC1 con fondos reales", "LAB_R9b": "ataque de LAB-R9", "LAB_R12b": "ataque de LAB-R12",
    "LAB_SR1_robustez": "ataque de LAB-SR1", "LAB_TR1_robustez": "ataque de LAB-TR1",
}


def expandir(k: str) -> list[str]:
    """«LAB-16/17/18» son tres pruebas anotadas juntas."""
    if "/" not in k:
        return [k]
    primera, *otras = k.split("/")
    prefijo = re.sub(r"\d+$", "", primera)
    return [k, primera, *[prefijo + x for x in otras]]


def veredictos(resultado_de: dict[str, str]) -> dict[str, str]:
    """Los mismos veredictos, con las pruebas agrupadas separadas. Lo escrito para una sola manda sobre lo del grupo."""
    out: dict[str, str] = {}
    for k, v in resultado_de.items():
        for x in expandir(k):
            out.setdefault(x, v)
    return out | resultado_de


def veredicto(h: str, todos: dict[str, str]) -> str:
    """El de la prueba o, si es una variante numerada («LAB-5-TOM», «G01-v2»), el de su prueba madre."""
    madre = re.match(r"(LAB-\d+|G01)-", h)
    return todos.get(h) or (todos.get(madre[1], "") if madre else "")


def citadas(leccion) -> set[str]:
    """Las pruebas que esa lección resume, según su última columna."""
    return {x for y in re.findall(r"(?:LAB-|G01)[\w/-]*\w", leccion.resultado) for x in expandir(y)}


def _plano(x: str) -> str:
    return re.sub(r"[-_]", "", x).upper()


def _menciona(texto: str, k: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", texto) is not None


def sueltas(s, raiz: Path) -> dict[str, list[str]]:
    """Lo que no está conectado, por tipo. Vacío: todo lo aprendido llega a su cerebro."""
    labs = " ; ".join(str(p.get("lab")) for p in s.piezas)
    buenas = [e["id"] for e in s.errores.get("errores", []) if e.get("resultado") in BUENOS]
    conocidos = {_plano(x) for h in s.registro for x in expandir(h["id"])}
    conocidos |= {_plano(x) for e in s.errores.get("errores", []) for x in expandir(e["id"])}
    propios = {h.get("documento") for h in s.registro}
    docs = set()
    for f in sorted((raiz / "investigacion").glob("LAB*.md")):
        nombre = re.sub(r"_(resultados?|correccion|preregistro)", "", f.stem)
        if f"investigacion/{f.name}" not in propios and _plano(nombre) not in conocidos and nombre not in DOCUMENTOS:
            docs.add(nombre)
    cerradas = [h.id for h in s.hechos if h.tema == "hipotesis" and re.match(r"\w+: p ", h.resultado)]
    return {"sin veredicto": cerradas,
            "buenas sin usar": [k for k in buenas if k not in DONDE and not any(_menciona(labs, x) for x in expandir(k))],
            "documentos sin registro": sorted(docs)}


SENTIDOS = {  # atributo de la mente → qué le cuenta
    "ojos": "lo que ven sus ojos en los gráficos", "graficos": "el gráfico diario", "indicadores": "los indicadores",
    "lectura": "la lectura de 4 horas, día, semana y mes", "cot": "el informe de grandes operadores (COT)",
    "footprint": "la compra y venta agresiva", "movimientos": "los movimientos que se están armando", "rangos": "los rangos de precio",
    "mundo": "las noticias", "curiosidad": "lo que averigua por su cuenta", "cuentas": "sus cuentas simuladas",
    "experimentos": "sus experimentos", "liga": "la liga en vivo", "consejo": "las decisiones del consejo", "trader": "sus decisiones de trader",
}


def contar(s, raiz: Path) -> list[str]:
    """Respuesta a «¿qué tienes conectado?»."""
    vivos = [n for k, n in SENTIDOS.items() if getattr(s, k, None)]
    mudos = [n for k, n in SENTIDOS.items() if not getattr(s, k, None)]
    lecciones = sum(h.tema == "leccion" for h in s.hechos)
    out = [(f"Tengo conectadas {len(s.registro)} pruebas, {lecciones} lecciones y {len(s.piezas)} piezas que opinan en mi consejo. "
            "Pesan por lo que demostraron: casi todas informan o callan, muy pocas votan."),
           f"Ahora mismo recibo {len(vivos)} de {len(SENTIDOS)} fuentes: " + ", ".join(vivos) + "."]
    if mudos:
        out.append("De esto no tengo nada en este momento: " + ", ".join(mudos) + ".")
    x = {k: v for k, v in sueltas(s, raiz).items() if v}
    out.append("No encuentro nada suelto: cada prueba tiene su veredicto y todo lo que salió bien tiene un lugar." if not x else
               "Me falta conectar: " + "; ".join(f"{k}: {', '.join(v[:6])}" + (f" y {len(v) - 6} más" if len(v) > 6 else "") for k, v in x.items()) + ".")
    return out
