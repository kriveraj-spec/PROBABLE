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
ninguna hipótesis haya superado la prueba final."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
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

    def supera(self) -> bool:
        return self.p < ALFA and self.exceso > 0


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
        h.fases[fase] = e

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
        r = cls()
        for d in json.loads(ruta.read_text(encoding="utf-8")):
            fases = {f: Evidencia(**e) for f, e in d.pop("fases").items()}
            h = Hipotesis(**d)
            r.agregar(h)
            for f in FASES:
                if f in fases:
                    r.registrar(h.id, f, fases[f])
        return r


if __name__ == "__main__":
    print(Registro.cargar().informe())
