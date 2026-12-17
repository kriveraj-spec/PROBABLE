"""Cerebro de PROBABLE, componentes C1 y C2 (coordinacion/Plan_maestro.md).

C1, registro de hipótesis y evidencia: cada hipótesis avanza por fases en orden
(preregistro → diseño → validación → prueba final) y no puede saltarse ninguna. Una fase
fallida la descarta para siempre: reintentar con otros parámetros es una hipótesis nueva.

C2, motor de decisión "sin ventaja por defecto": parte de una previa escéptica y la actualiza
con cada fase. Una fase fuera de muestra superada aporta como máximo el límite de Sellke,
Bayarri y Berger (2001), 1 / (−e·p·ln p), que sobreestima la evidencia y por eso es prudente.
Superar el diseño no suma nada: es la muestra con la que se eligió la hipótesis y está
contaminada por la búsqueda. Una fase fallida, en cualquier periodo, aporta
(1 − potencia) / (1 − α). El veredicto global es "sin ventaja demostrada" mientras
ninguna hipótesis haya superado la prueba final.

C3, presupuesto de hipótesis: la prueba final (desde 2025) es un único conjunto de datos que
comparten todas las hipótesis que lleguen a ella. La k-ésima que la abra debe superar
α_k = α·6/(π²·k²), una secuencia de gasto de α cuya suma total es α. Así el riesgo de
declarar por azar alguna ventaja en toda la historia del proyecto queda acotado en el 5 %."""

from __future__ import annotations

import json
import math
import numbers
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

FASES = ("diseno", "validacion", "prueba_final")
ALFA = 0.05
PREVIA = 0.05
REGISTRO = Path(__file__).resolve().parents[1] / "coordinacion" / "registro_hipotesis.json"


@dataclass
class Evidencia:
    p: float  # p ajustado por comparaciones múltiples (diseño) o p de la variante (después)
    exceso: float  # exceso medio neto, en fracción (0,001 = 0,1 %)
    variantes: int = 1
    potencia: float = 0.5  # probabilidad declarada de detectar el efecto si existiera
    nota: str = ""
    umbral: float = ALFA  # lo fija el registro; en la prueba final depende del orden
    t: list[float] = field(default_factory=list)  # t de cada variante evaluada en la fase
    ncp: float = 0.0  # t esperado si el efecto previsto fuera real: efecto / (σ/√n)

    def __post_init__(self) -> None:
        if not isinstance(self.t, list):
            raise TypeError("se espera una lista de estadísticos")

        def real(x):
            # Acepta números de numpy (lo que entregan pandas y los bootstraps) y los guarda como
            # float de Python; rechaza booleanos, textos, NaN e infinitos.
            if isinstance(x, bool) or not isinstance(x, numbers.Real) or not math.isfinite(x):
                raise ValueError("evidencia numérica no válida")
            return float(x)

        for campo in ("p", "exceso", "potencia", "umbral", "ncp"):
            setattr(self, campo, real(getattr(self, campo)))
        self.t = [real(x) for x in self.t]
        if isinstance(self.variantes, numbers.Integral) and not isinstance(self.variantes, bool):
            self.variantes = int(self.variantes)
        if not 0 <= self.p <= 1 or not 0 <= self.potencia <= 1 or not 0 < self.umbral < 1:
            raise ValueError("p, potencia o umbral fuera de rango")
        if type(self.variantes) is not int or self.variantes < 1 or self.ncp < 0:
            raise ValueError("variantes o ncp fuera de rango")

    def supera(self) -> bool:
        return self.p < self.umbral and self.exceso > 0


def umbral_final(k: int) -> float:
    """Umbral de la k-ésima hipótesis (k ≥ 1) que abre la prueba final."""
    return ALFA * 6 / (math.pi ** 2 * k ** 2)


@dataclass
class Hipotesis:
    id: str
    descripcion: str
    familia: str
    informacion: str  # qué información usa: precio propio, fuerza relativa, calendario...
    frecuencia: str
    etiqueta: str = ""  # etiqueta git del pre-registro
    documento: str = ""
    fases: dict[str, Evidencia] = field(default_factory=dict)

    @property
    def estado(self) -> str:
        if not self.etiqueta:
            return "propuesta"
        for f in FASES:
            if f not in self.fases:
                return "preregistrada" if f == "diseno" else f"pendiente_{f}"
            if not self.fases[f].supera():
                return f"descartada_{f}"
        return "validada"


def factor_bayes(e: Evidencia, fase: str) -> float:
    if e.supera() and fase == "diseno":
        return 1.0
    if fase != "diseno" and e.t and e.ncp > 0:
        # Fuera de muestra con t conocidos: razón de verosimilitud normal entre "efecto previsto"
        # y "sin efecto", promediada entre las variantes evaluadas (cada una igual de probable a
        # priori). Usa toda la información del t, no solo si cruzó el umbral, y no premia elegir
        # la mejor variante después de mirar.
        return sum(math.exp(t * e.ncp - e.ncp ** 2 / 2) for t in e.t) / len(e.t)
    if e.supera():
        p = min(max(e.p, 1e-12), 1 / math.e)
        return 1 / (-math.e * p * math.log(p))
    return (1 - e.potencia) / (1 - ALFA)


def probabilidad(h: Hipotesis, previa: float = PREVIA) -> float:
    """Probabilidad prudente de que la hipótesis tenga ventaja real tras costos."""
    momios = previa / (1 - previa)
    for f in FASES:
        if f in h.fases:
            momios *= factor_bayes(h.fases[f], f)
    return momios / (1 + momios)


def decision(h: Hipotesis) -> str:
    estado = h.estado
    if estado.startswith("descartada"):
        return "descartar"
    if estado == "validada" and probabilidad(h) >= 0.5:
        return "vigilar en simulación"
    if estado in ("pendiente_validacion", "pendiente_prueba_final"):
        return "candidata: siguiente fase pre-registrada"
    return "seguir investigando"


class Registro:
    def __init__(self, hipotesis: list[Hipotesis] | None = None):
        self.hipotesis = {h.id: h for h in (hipotesis or [])}

    def agregar(self, h: Hipotesis) -> None:
        if h.id in self.hipotesis:
            raise ValueError(f"{h.id} ya existe: una variación es una hipótesis nueva con otro id")
        if h.fases:
            raise ValueError("una hipótesis nueva entra sin resultados")
        self.hipotesis[h.id] = h

    def registrar(self, id_: str, fase: str, e: Evidencia) -> None:
        h = self.hipotesis[id_]
        if fase not in FASES:
            raise ValueError(f"fase desconocida: {fase}")
        if not h.etiqueta:
            raise ValueError(f"{id_}: sin etiqueta de pre-registro no se registran resultados")
        if fase in h.fases:
            raise ValueError(f"{id_}: la fase {fase} ya tiene resultado y no se reescribe")
        previas = FASES[: FASES.index(fase)]
        if any(f not in h.fases or not h.fases[f].supera() for f in previas):
            raise ValueError(f"{id_}: no se puede abrir {fase} sin superar {', '.join(previas)}")
        umbral = umbral_final(self.abiertas_en_final() + 1) if fase == "prueba_final" else ALFA
        h.fases[fase] = replace(e, umbral=umbral)

    def abiertas_en_final(self) -> int:
        return sum("prueba_final" in h.fases for h in self.hipotesis.values())

    def umbral_siguiente_final(self) -> float:
        return umbral_final(self.abiertas_en_final() + 1)

    def variantes_totales(self) -> int:
        return sum(e.variantes for h in self.hipotesis.values() for f, e in h.fases.items() if f == "diseno")

    def veredicto(self) -> str:
        if any(decision(h) == "vigilar en simulación" for h in self.hipotesis.values()):
            return "hay al menos una señal validada para vigilar en simulación"
        return "sin ventaja demostrada"

    def informe(self) -> str:
        filas = ["| Hipótesis | Información | Estado | Prob. de ventaja | Decisión |", "|---|---|---|---|---|"]
        for h in self.hipotesis.values():
            filas.append(f"| {h.id} | {h.informacion} | {h.estado} | {100 * probabilidad(h):.1f} % | {decision(h)} |")
        return "\n".join([
            f"**Veredicto global: {self.veredicto()}.**", "",
            (f"Hipótesis registradas: {len(self.hipotesis)}. Variantes probadas en diseño: "
            f"{self.variantes_totales()}."), "", *filas])

    def guardar(self, ruta: Path = REGISTRO) -> None:
        datos = [asdict(h) for h in self.hipotesis.values()]
        ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def cargar(cls, ruta: Path = REGISTRO) -> Registro:
        return cls.desde_json(ruta.read_text(encoding="utf-8"))

    @classmethod
    def desde_json(cls, texto: str) -> Registro:
        def unico(pares):
            objeto = {}
            for k, v in pares:
                if k in objeto:
                    raise ValueError(f"clave JSON duplicada: {k}")
                objeto[k] = v
            return objeto

        datos = json.loads(texto, object_pairs_hook=unico)
        if not isinstance(datos, list):
            raise TypeError("el registro debe ser una lista")
        r = cls()
        finales = []
        for d in datos:
            fases = d.pop("fases")
            h = Hipotesis(**d)
            if not h.id.strip() or (fases and not h.etiqueta.strip()):
                raise ValueError("identificador o etiqueta vacíos")
            if not isinstance(fases, dict) or set(fases).difference(FASES):
                raise ValueError(f"{h.id}: fase desconocida")
            r.agregar(h)
            for f in FASES:
                if f not in fases:
                    continue
                e = Evidencia(**fases[f])
                if f == "prueba_final":
                    finales.append((h.id, e))
                else:
                    if e.umbral != ALFA:
                        raise ValueError(f"{h.id}: umbral alterado en {f}")
                    r.registrar(h.id, f, e)
        # El orden de apertura de la prueba final puede diferir del de las propuestas.
        for clave, e in sorted(finales, key=lambda par: -par[1].umbral):
            if e.umbral != r.umbral_siguiente_final():
                raise ValueError(f"{clave}: umbral final incoherente")
            r.registrar(clave, "prueba_final", e)
        return r


if __name__ == "__main__":
    print(Registro.cargar().informe())
