"""Neurona 11 · experimentador autónomo de la mente de PROBABLE (pedido de Rivera, 22-dic-2026: «que haga sus propias
cosas y persiga subir la probabilidad»).

Cada noche la mente ELIGE sola qué experimentos correr, los PRE-REGISTRA (especificación y hora, antes de mirar
resultados), los prueba A CIEGAS con un protocolo fijo y aprende de lo que salió para elegir mejor la noche siguiente.
Nada de esto opera ni cambia el libro paper: lo que pase la verificación queda como «candidata» para que Claude o
Rivera decidan vigilarla en sombra (CLAUDE.md: no promover modelos de forma autónoma).

Gramática de experimentos (todo con fechas conocidas de antemano, sin mirar el precio del futuro):
    evento × activo × desfase × días × modo
    - evento: Fed, fin/inicio de mes, fin de trimestre, vencimiento de opciones, subastas largas del Tesoro,
      reembolso trimestral del Tesoro, reconstitución Russell, víspera y día siguiente a un feriado.
    - desfase: sesión de entrada relativa al evento (−5 … +1); se entra al cierre de la sesión anterior.
    - días: cuántas sesiones se mantiene (1, 2, 3, 5).
    - modo: largo, corto, contra SPY, contra TLT, revertir o seguir lo que se movió en las 5 sesiones previas.

Protocolo (igual para todos, fijado en este archivo):
    1. Diseño 2016–2021: n ≥ 18 eventos, media neta de costos > 0 en ambas mitades, acierto ≥ 3 puntos sobre el de la
       misma regla en días cualquiera (placebo) y p de placebo < 0,05. La comparación con el placebo descuenta la
       deriva («comprar siempre» no cuenta como acierto: lección L57).
    2. Verificación 2022–2024, una sola vez por experimento y solo si pasó el diseño. El nivel de cada prueba lo fija
       LORD++ (Ramdas et al., 2017), un control de falsos descubrimientos EN LÍNEA: la mente puede probar sin fin y la
       proporción esperada de «hallazgos» falsos sigue acotada al 5 %.
    3. 2025+ sellado: los datos que recibe terminan el 31-dic-2024.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from probable import canastas

RAIZ = Path(__file__).resolve().parents[1]
VERSION = 1

DISENO = (date(2016, 1, 1), date(2022, 1, 1))
MITAD = date(2019, 1, 1)
VERIFICACION = (date(2022, 1, 1), date(2025, 1, 1))
N_MIN = 18
MARGEN_ACIERTO = 0.03
P_DISENO = 0.01  # estricto: cada sobreviviente gasta nivel de verificación
SORTEOS_PLACEBO = 2000
SORTEOS_VERIFICACION = 40000  # resolución de p por debajo del nivel de LORD++ (~6e-4 al inicio)
P_PROMETEDORA = 0.05
ALFA, W0 = 0.05, 0.025  # LORD++: FDR objetivo y riqueza inicial

EVENTOS = {
    "fomc": "día de anuncio de la Fed",
    "fin_mes": "último día hábil del mes",
    "inicio_mes": "primer día hábil del mes",
    "fin_trimestre": "último día hábil del trimestre",
    "opex": "vencimiento mensual de opciones (tercer viernes)",
    "subasta_larga": "subasta del Tesoro a 10, 20 o 30 años",
    "reembolso": "anuncio del reembolso trimestral del Tesoro",
    "russell": "reconstitución anual del Russell",
    "ipc": "publicación del IPC (inflación, 8:30 NY)",
    "empleo": "informe de empleo (8:30 NY)",
    "vispera_feriado": "sesión antes de un feriado bursátil",
    "post_feriado": "sesión después de un feriado bursátil",
    # Fechas con flujo obligado que la mente proponía sin que nadie las probara (25-dic-2026, LAB-ML1).
    "cupones": "pago de cupones del Tesoro (15 de feb, may, ago y nov)",
    "quincena": "aportes quincenales a planes de jubilación (día 15)",
    "dividendo_spy": "pago del dividendo trimestral del SPY (último día hábil de ene, abr, jul y oct)",
    "opex_trimestral": "vencimiento trimestral de futuros y opciones",
    "silencio": "inicio del silencio de recompras (10 sesiones antes del fin de trimestre)",
}
# Una vez al año: en 2016–21 hay 6 casos y el diseño pide 18, así que solo se prueban con la memoria larga.
EVENTOS_ANUALES = {
    "fin_japon": "cierre del año fiscal japonés (último día hábil de marzo)",
    "fin_anio": "último día hábil del año",
}
SOLO_MEMORIA_LARGA = {"russell", *EVENTOS_ANUALES}


# Momentos del mercado (28-dic-2026, Rivera: «que pueda integrar todos los conocimientos»): lo que enseñaron los laboratorios de
# indicadores, máximos, saltos, crédito y petróleo se vuelve materia de sus experimentos. Se sabe al cierre y se entra al cierre
# siguiente. `*` depende del activo; lo demás, de otro mercado. Cada uno falló o casi pasó solo: aquí se combina con lo demás.
ESTADOS = {
    "*rsi2_bajo": "su RSI de 2 sesiones cae bajo 10",
    "*rsi2_alto": "su RSI de 2 sesiones pasa de 90",
    "*max20": "cierra en su máximo de 20 sesiones",
    "*min20": "cierra en su mínimo de 20 sesiones",
    "*max252": "cierra en su máximo de un año",
    "*tres_caidas": "cae tres sesiones seguidas",
    "*tres_subidas": "sube tres sesiones seguidas",
    "*macd_arriba": "su MACD cruza hacia arriba",
    "*macd_abajo": "su MACD cruza hacia abajo",
    "*salto_arriba": "salta más de 2 veces lo normal hacia arriba",
    "*salto_abajo": "salta más de 2 veces lo normal hacia abajo",
    "*calma": "se queda quieto: su volatilidad de 10 sesiones baja a la mitad de la de 100",
    "bolsa_cae": "SPY cae más de 2 veces lo normal en un día",
    "bonos_saltan": "TLT sube más de 2 veces lo normal en un día",
    "credito_sufre": "los bonos riesgosos (HYG) pierden contra los del Tesoro (IEF) más de lo normal en 5 sesiones",
    "petroleo_salta": "el petróleo (USO) sube más de 2 veces lo normal en un día",
}
CONTEXTO = ("SPY", "TLT", "IEF", "HYG", "USO")  # mercados que miran los estados y filtros además del activo
SEPARACION = 5  # sesiones entre dos casos del mismo estado: el plazo más largo, para que no se encimen


def nombre_evento(ev: str) -> str:
    return EVENTOS.get(ev) or EVENTOS_ANUALES.get(ev) or ESTADOS[ev]


DESFASES = (-5, -3, -2, -1, 0, 1)
DESFASES_ESTADO = (2, 3)  # el estado se conoce al cierre: lo primero que se puede hacer es entrar al cierre siguiente
DIAS = (1, 2, 3, 5)
MODOS = {
    "largo": "comprar",
    "corto": "vender",
    "vs_SPY": "comprar contra SPY",
    "vs_TLT": "comprar contra TLT",
    "revierte5": "ir contra lo que se movió en las 5 sesiones previas",
    "sigue5": "seguir lo que se movió en las 5 sesiones previas",
}
FILTROS = {
    "ninguno": "",
    "tend_arriba": "el activo está sobre su media de 50 sesiones",
    "tend_abajo": "el activo está bajo su media de 50 sesiones",
    "vol_alta": "su volatilidad de 20 sesiones está sobre su mediana histórica",
    "vol_baja": "su volatilidad de 20 sesiones está bajo su mediana histórica",
    "spy_arriba": "SPY está sobre su media de 50 sesiones",
    "spy_abajo": "SPY está bajo su media de 50 sesiones",
    "bonos_arriba": "TLT está sobre su media de 50 sesiones",
    "credito_sano": "HYG contra IEF está sobre su media de 50 sesiones",
    "cerca_max": "el activo está a menos de 2 % de su máximo de un año",
    "castigado": "el activo está 15 % o más bajo su máximo de un año",
}
SEGUIMIENTO = 0.35  # parte de cada tanda para explorar alrededor de lo que casi pasó
NUCLEO = ("SPY", "QQQ", "IWM", "DIA", "TLT", "IEF", "GLD", "XLF", "XLK", "XLE", "HYG", "SMH")
HERMANOS = (("SPY", "DIA", "QQQ", "IWM"), ("TLT", "IEF"), ("XLK", "SMH", "QQQ"), ("GLD", "SLV"), ("XLF", "KRE"))
# Eventos vecinos de las tres señales que sí pasaron (víspera Fed, subastas, rebalanceo de fin de mes).
CERCA_DE_LO_QUE_PASO = {"fomc": "LAB-44", "subasta_larga": "LAB-50", "fin_mes": "LAB-74"}


# ---------------------------------------------------------------------------------------------------------------
# Calendarios de eventos (anclas = sesiones bursátiles conocidas de antemano)
# ---------------------------------------------------------------------------------------------------------------

def _exactas(fechas, ses: list[date]) -> list[date]:
    """Solo las fechas que son sesión. Para informes de las 8:30 (empleo, IPC) que caen en feriado bursátil (p. ej.
    Viernes Santo): pasarlos al lunes metería el fin de semana en la señal (auditoría de Codex, PR 243)."""
    hay = set(ses)
    return sorted({f for f in fechas if f in hay})


def _en_sesion(fechas, ses: list[date], hacia_atras: bool = False) -> list[date]:
    """Lleva cada fecha a una sesión: la misma si existe, si no la siguiente (o la anterior con `hacia_atras`)."""
    idx = pd.Index(ses)
    out = set()
    for f in fechas:
        if not ses or (f < ses[0] if not hacia_atras else f > ses[-1]):  # fuera de la lista: no se pega al borde
            continue
        i = idx.searchsorted(f, side="right" if hacia_atras else "left") - (1 if hacia_atras else 0)
        if 0 <= i < len(ses):
            out.add(ses[i])
    return sorted(out)


def calendarios(ses: list[date], raiz: Path = RAIZ) -> dict[str, list[date]]:
    """Un calendario por evento sobre las sesiones dadas."""
    s = pd.Series(ses, index=ses)
    mes = s.groupby([d.year * 100 + d.month for d in ses])
    out: dict[str, list[date]] = {
        "fin_mes": sorted(mes.max()),
        "inicio_mes": sorted(mes.min()),
    }
    out["fin_trimestre"] = [d for d in out["fin_mes"] if d.month in (3, 6, 9, 12)]
    out["dividendo_spy"] = [d for d in out["fin_mes"] if d.month in (1, 4, 7, 10)]
    out["fin_japon"] = [d for d in out["fin_mes"] if d.month == 3]
    out["fin_anio"] = [d for d in out["fin_mes"] if d.month == 12]
    lugar = {d: i for i, d in enumerate(ses)}
    out["silencio"] = [ses[lugar[d] - 10] for d in out["fin_trimestre"] if lugar[d] >= 10]
    dias15 = [date(k // 100, k % 100, 15) for k in sorted({d.year * 100 + d.month for d in ses})]
    out["quincena"] = _en_sesion(dias15, ses, hacia_atras=True)  # la nómina se adelanta si cae en día no hábil
    out["cupones"] = _en_sesion([d for d in dias15 if d.month in (2, 5, 8, 11)], ses)  # el Tesoro paga el siguiente
    viernes3 = []
    for k in sorted({d.year * 100 + d.month for d in ses}):
        y, m = divmod(k, 100)
        primero = date(y, m, 1)
        v = primero + pd.Timedelta(days=(4 - primero.weekday()) % 7 + 14)
        viernes3.append(v.date() if hasattr(v, "date") else v)
    out["opex"] = _en_sesion(viernes3, ses, hacia_atras=True)
    out["opex_trimestral"] = [d for d in out["opex"] if d.month in (3, 6, 9, 12)]
    try:
        from probable.calendario import EMPLEO, FOMC, IPC
        out["fomc"] = _en_sesion(sorted(FOMC), ses)
        out["ipc"] = _exactas(IPC, ses)
        out["empleo"] = _exactas(EMPLEO, ses)
    except Exception:  # noqa: BLE001 - sin calendarios oficiales, esos eventos quedan vacíos
        out["fomc"], out["ipc"], out["empleo"] = [], [], []
    try:
        d = json.loads((raiz / "calibraciones" / "subastas_tesoro.json").read_text(encoding="utf-8"))
        out["subasta_larga"] = _en_sesion(sorted(date.fromisoformat(x) for x in d["fechas"]), ses)
    except (OSError, KeyError, ValueError):
        out["subasta_larga"] = []
    out["reembolso"], out["russell"] = [], []
    try:
        t = pd.read_csv(raiz / "investigacion" / "flujo_fechas_publicas.csv")
        for tipo in ("reembolso", "russell"):
            out[tipo] = _en_sesion(sorted(pd.to_datetime(t.loc[t.tipo == tipo, "fecha"]).dt.date), ses)
    except (OSError, KeyError, ValueError):
        pass
    vis, post = [], []
    for a, b in itertools.pairwise(ses):
        habiles = np.busday_count(a, b)  # días de semana entre a (incl.) y b (excl.)
        if habiles > 1:
            vis.append(a)
            post.append(b)
    out["vispera_feriado"], out["post_feriado"] = vis, post
    return out


# ---------------------------------------------------------------------------------------------------------------
# Experimentos
# ---------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Espec:
    evento: str
    activo: str
    desfase: int
    dias: int
    modo: str
    filtro: str = "ninguno"

    @property
    def id(self) -> str:
        d = asdict(self)
        if d["filtro"] == "ninguno":  # mismo id que la versión sin filtros (no repetir lo ya probado)
            del d["filtro"]
        return "X-" + hashlib.sha1(json.dumps(d, sort_keys=True).encode()).hexdigest()[:10]

    def describir(self) -> str:
        if self.evento in ESTADOS:
            cuando = f"{self.desfase - 1} cierre(s) después de que {nombre_evento(self.evento)}"
        else:
            cuando = ("el mismo día del evento" if self.desfase == 0 else
                  f"{abs(self.desfase)} sesión(es) {'antes' if self.desfase < 0 else 'después'} del evento")
        if canastas.es(self.activo):
            a, otro = canastas.nombre(self.activo), "su grupo entero"
            que = f"Comprar {a} contra {otro}" if self.modo == "largo" else f"Vender {a} contra {otro}"
            si = f", solo si {FILTROS[self.filtro]}" if self.filtro != "ninguno" else ""
            if self.evento not in ESTADOS:
                cuando += f" ({nombre_evento(self.evento)})"
            return f"{que} {cuando}{si}, y mantener {self.dias} sesión(es)"
        a = self.activo
        que = {"largo": f"Comprar {a}", "corto": f"Vender {a}", "vs_SPY": f"Comprar {a} contra SPY",
               "vs_TLT": f"Comprar {a} contra TLT", "revierte5": f"Ir contra el movimiento de 5 sesiones de {a}",
               "sigue5": f"Seguir el movimiento de 5 sesiones de {a}"}[self.modo]
        si = f", solo si {FILTROS[self.filtro]}" if self.filtro != "ninguno" else ""
        if self.evento not in ESTADOS:
            cuando += f" ({nombre_evento(self.evento)})"
        return f"{que} {cuando}{si}, y mantener {self.dias} sesión(es)"


FILTROS_VECINOS = ("ninguno", "tend_arriba", "tend_abajo", "vol_alta", "vol_baja")
POR_PISTA = 2  # variantes de una misma pista por tanda: cada una que pasa el diseño encarece todas las comprobaciones siguientes
SIN_FILTRO = 0.6  # un momento del mercado ya es una condición: con otra encima quedan muy pocos casos


def desfases(evento: str) -> tuple[int, ...]:
    return DESFASES_ESTADO if evento in ESTADOS else DESFASES


def vale(e: Espec, activos: list[str]) -> bool:
    """¿La idea cabe en lo que sé probar?"""
    if canastas.es(e.activo):
        return canastas.vale(e)
    return ((e.evento in EVENTOS and e.evento not in SOLO_MEMORIA_LARGA) or e.evento in ESTADOS) and e.activo in activos \
        and e.desfase in desfases(e.evento) and e.dias in DIAS and e.modo in MODOS and e.filtro in FILTROS \
        and (e.modo, e.activo) not in (("vs_SPY", "SPY"), ("vs_TLT", "TLT"))


def sortear(activos: list[str], rng: np.random.Generator, hechos: set[str], n: int = 8000) -> list[Espec]:
    """`n` ideas distintas sin probar, la mitad de fechas y la mitad de momentos del mercado. La lista completa ya no cabe en
    memoria (más de dos millones), y elegir de una muestra al azar es lo mismo."""
    out: dict[str, Espec] = {}
    fechas, modos, filtros = [e for e in EVENTOS if e not in SOLO_MEMORIA_LARGA], list(MODOS), list(FILTROS)
    for k in range(4 * n):
        ev = str(rng.choice(fechas if k % 2 else list(ESTADOS)))
        filtro = "ninguno" if ev in ESTADOS and rng.random() < SIN_FILTRO else str(rng.choice(filtros))
        e = Espec(ev, str(rng.choice(activos)), int(rng.choice(desfases(ev))), int(rng.choice(DIAS)), str(rng.choice(modos)), filtro)
        if vale(e, activos) and e.id not in hechos:
            out[e.id] = e
        if len(out) >= n:
            break
    return list(out.values())


def gramatica(activos: list[str]) -> list[Espec]:
    out = []
    for ev in (*EVENTOS, *ESTADOS):
        if ev in SOLO_MEMORIA_LARGA:
            continue
        for a in activos:
            for o in desfases(ev):
                for h in DIAS:
                    for m in MODOS:
                        if (m == "vs_SPY" and a == "SPY") or (m == "vs_TLT" and a == "TLT"):
                            continue
                        for f in FILTROS:
                            out.append(Espec(ev, a, o, h, m, f))
    return out


@dataclass
class Mercado:
    """Cierres ajustados y costos ida y vuelta por activo (fracción)."""
    cierres: pd.DataFrame
    costos: dict[str, float]
    ses: list[date] = field(init=False)
    eventos: dict[str, list[date]] = field(init=False)

    def __post_init__(self):
        self.cierres = self.cierres.sort_index()
        self.ses = list(self.cierres.index)
        self.eventos = calendarios(self.ses)
        self._cond: dict[tuple[str, str], np.ndarray] = {}

    def _contra(self, a: str, b: str | None = None) -> pd.Series:
        """Precio de un mercado de contexto (o su razón con otro); vacío si no está: así ningún caso cuenta."""
        if a not in self.cierres or (b and b not in self.cierres):
            return pd.Series(np.nan, index=self.cierres.index)
        return self.cierres[a] / self.cierres[b] if b else self.cierres[a]

    def tiene(self, evento: str) -> bool:
        return evento in self.eventos or evento in ESTADOS

    def anclas(self, evento: str, activo: str) -> list[date]:
        """Las fechas de un evento del calendario o los días en que se dio un momento del mercado."""
        if canastas.es(activo) and evento in ESTADOS and evento not in self.eventos:
            if not evento.startswith("*"):
                return self.anclas(evento, "SPY")
            return [d for d, x in zip(self.ses, canastas._momento(self, evento, activo).any(axis=1), strict=True) if x]
        if evento in self.eventos or evento not in ESTADOS or activo not in self.cierres:
            return self.eventos.get(evento, [])
        clave = (activo if evento.startswith("*") else "", "estado:" + evento)
        if clave not in self._cond:
            self._cond[clave] = np.array(_separadas(estado_por_dia(self, evento, activo)), dtype=int)
        return [self.ses[i] for i in self._cond[clave]]

    def condicion(self, activo: str, filtro: str) -> np.ndarray:
        """Por sesión k: ¿se cumple el filtro con precios hasta el cierre de k? (nada posterior)."""
        if filtro == "ninguno":
            return np.ones(len(self.ses), dtype=bool)
        clave = (activo, filtro)
        if clave not in self._cond:
            p = self.cierres[activo]
            otro = {"spy_arriba": ("SPY",), "spy_abajo": ("SPY",), "bonos_arriba": ("TLT",), "credito_sano": ("HYG", "IEF")}.get(filtro)
            if filtro.startswith("tend") or otro:
                if otro:
                    p = self._contra(*otro)
                ma = p.rolling(50).mean()
                c = (p < ma) if filtro.endswith("abajo") else (p > ma)
                c = c & ma.notna()
            elif filtro in ("cerca_max", "castigado"):
                maximo = p.rolling(252).max()
                c = p >= 0.98 * maximo if filtro == "cerca_max" else p <= 0.85 * maximo
            else:
                v = p.pct_change().rolling(20).std()
                med = v.expanding(min_periods=250).median()
                c = (v > med) if filtro == "vol_alta" else (v < med)
                c = c & med.notna()
            self._cond[clave] = c.to_numpy(dtype=bool)
        return self._cond[clave]


def activos_de(e: Espec) -> set[str]:
    """Los activos cuyos precios hacen falta para seguir la idea."""
    if not canastas.es(e.activo):
        return {e.activo}
    from probable.dias import EMPRESAS
    return set(EMPRESAS if e.activo.startswith("@acciones") else canastas.SECTORES)


def _separadas(c: np.ndarray, cada: int = SEPARACION) -> list[int]:
    """Posiciones donde el estado se cumple, sin dos a menos de `cada` sesiones."""
    out: list[int] = []
    for i in np.flatnonzero(c):
        if not out or i - out[-1] >= cada:
            out.append(int(i))
    return out


def estado_por_dia(m: Mercado, ev: str, activo: str) -> np.ndarray:
    """Por sesión k: ¿se cumple ese momento con los cierres de hasta k?"""
    p = m.cierres[activo] if ev.startswith("*") else None
    k = ev.removeprefix("*")

    def salto(x: pd.Series, dias: int = 1) -> pd.Series:
        r = x.pct_change(dias, fill_method=None)
        return r / r.rolling(60).std().shift(1)  # lo normal, conocido el día anterior
    if k.startswith("rsi2"):
        d = p.diff()
        sube, baja = (y.ewm(alpha=0.5, min_periods=20).mean() for y in (d.clip(lower=0), -d.clip(upper=0)))
        rsi = 100 * sube / (sube + baja)
        c = rsi < 10 if k == "rsi2_bajo" else rsi > 90
    elif k in ("max20", "max252"):
        c = p >= p.rolling(int(k[3:])).max()
    elif k == "min20":
        c = p <= p.rolling(20).min()
    elif k in ("tres_caidas", "tres_subidas"):
        d = p.diff() < 0 if k == "tres_caidas" else p.diff() > 0
        c = d & d.shift(1, fill_value=False) & d.shift(2, fill_value=False)
    elif k.startswith("macd"):
        linea = p.ewm(span=12, min_periods=35).mean() - p.ewm(span=26, min_periods=35).mean()
        h = linea - linea.ewm(span=9).mean()
        c = (h > 0) & (h.shift(1) <= 0) if k == "macd_arriba" else (h < 0) & (h.shift(1) >= 0)
    elif k.startswith("salto"):
        c = salto(p) > 2 if k == "salto_arriba" else salto(p) < -2
    elif k == "calma":
        r = p.pct_change(fill_method=None)
        c = r.rolling(10).std() < 0.5 * r.rolling(100).std()
    elif k == "bolsa_cae":
        c = salto(m._contra("SPY")) < -2
    elif k == "bonos_saltan":
        c = salto(m._contra("TLT")) > 2
    elif k == "petroleo_salta":
        c = salto(m._contra("USO")) > 2
    else:
        c = salto(m._contra("HYG", "IEF"), 5) < -2
    return c.to_numpy(dtype=bool)


def ganancias(m: Mercado, e: Espec, anclas: list[date] | None = None, retraso: int = 1) -> pd.Series:
    """Ganancia neta de costos por ancla (índice = fecha del evento). Entrada al cierre de la sesión anterior a la de
    entrada (desfase), salida al cierre `dias` sesiones después. Solo usa precios hasta la salida.

    El filtro y el movimiento de 5 sesiones se miran `retraso` sesiones antes de la entrada, como en vivo: a la hora de
    decidir, el cierre al que se entra todavía no existe. Hasta el 24-dic-2026 la historia usaba ese mismo cierre
    (`retraso=0`, que solo queda para repetir los laboratorios viejos)."""
    if canastas.es(e.activo):
        return canastas.ganancias(m, e, anclas)
    c = m.cierres
    if e.activo not in c:
        return pd.Series(dtype=float)
    p = c[e.activo].to_numpy(dtype=float)
    pos = pd.Index(m.ses)
    anclas = m.anclas(e.evento, e.activo) if anclas is None else anclas
    i = pos.get_indexer(anclas)
    ok = i >= 0
    i = i[ok]
    fechas = [a for a, b in zip(anclas, ok, strict=False) if b]
    ent = i + e.desfase - 1
    sal = ent + e.dias
    val = (ent >= 5 + retraso) & (sal < len(p))
    val[val] &= m.condicion(e.activo, e.filtro)[ent[val] - retraso]
    ent, sal = ent[val], sal[val]
    fechas = [f for f, v in zip(fechas, val, strict=False) if v]
    r = p[sal] / p[ent] - 1
    cst = m.costos.get(e.activo, 4e-4)
    if e.modo in ("vs_SPY", "vs_TLT"):
        x = e.modo[3:]
        if x not in c:
            return pd.Series(dtype=float)
        q = c[x].to_numpy(dtype=float)
        r = r - (q[sal] / q[ent] - 1)
        cst += m.costos.get(x, 4e-4)
    if e.modo == "corto":
        r = -r
    elif e.modo in ("revierte5", "sigue5"):
        previo = np.sign(p[ent - retraso] / p[ent - retraso - 5] - 1)
        r = (previo if e.modo == "sigue5" else -previo) * r
    g = pd.Series(r - cst, index=fechas)
    return g[np.isfinite(g.to_numpy())]


def _tramo(g: pd.Series, r: tuple[date, date], m: Mercado | None = None, e: Espec | None = None,
           entrada_dentro: bool = True) -> pd.Series:
    """Eventos del tramo. Con `m` y `e` exige además que la ENTRADA y la SALIDA caigan dentro del tramo: así ningún
    precio de 2022–24 entra al diseño (ni de 2025+ a la verificación), y la verificación no reusa días de 2021."""
    ok = (g.index >= r[0]) & (g.index < r[1])
    if m is not None and e is not None and len(g):
        i = pd.Index(m.ses).get_indexer(list(g.index)) + e.desfase - 1
        entrada = np.array([m.ses[k] if 0 <= k < len(m.ses) else date.min for k in i])
        salida = np.array([m.ses[k] if 0 <= k < len(m.ses) else date.max for k in i + e.dias])
        ok &= salida < r[1]
        if entrada_dentro:
            ok &= entrada >= r[0]
    return g[ok]


SORTEOS_TOPE = 20_000_000


def p_azar(igual_o_mas, sorteos: int, nivel: float | None = None) -> float:
    """p de un placebo: `igual_o_mas(k)` sortea k veces y cuenta cuántas igualan o superan lo observado.

    El p más chico posible es 1/(sorteos + 1): con 40.000 no se puede bajar de 2,5e-5, y LORD++ pide menos que eso desde
    la prueba 42 (hallazgo de Codex, PR 240). Con `nivel` se sigue sorteando, en tandas iguales, hasta tener 20 veces la
    resolución que ese nivel necesita. Se detiene antes solo cuando ya es imposible pasar: parar no cambia el veredicto."""
    meta = sorteos if nivel is None else min(max(sorteos, math.ceil(20 / max(nivel, 1e-12))), SORTEOS_TOPE)
    hechos = cuenta = 0
    while hechos < meta:
        k = min(sorteos, meta - hechos)
        cuenta += int(igual_o_mas(k))
        hechos += k
        if nivel is not None and 1 + cuenta > nivel * (meta + 1):
            break
    return (1 + cuenta) / (hechos + 1)


def placebo(m: Mercado, e: Espec, g: pd.Series, rango: tuple[date, date], rng: np.random.Generator,
            sorteos: int = SORTEOS_PLACEBO, nivel: float | None = None) -> dict:
    """La misma regla en días cualquiera del tramo: acierto de base y p de que la media del evento salga por azar."""
    todos = [d for d in m.ses if rango[0] <= d < rango[1]]
    base = _tramo(ganancias(m, e, anclas=todos), rango, m, e).to_numpy()
    n = len(g)
    if n == 0 or len(base) < 2 * n:
        return {"acierto_base": float("nan"), "p": 1.0}
    p = p_azar(lambda k: np.sum(base[rng.integers(0, len(base), (k, n))].mean(1) >= g.mean()), sorteos, nivel)
    return {"acierto_base": float((base > 0).mean()), "p": p}


def medir(m: Mercado, e: Espec, rango: tuple[date, date], rng: np.random.Generator,
          sorteos: int = SORTEOS_PLACEBO, nivel: float | None = None) -> dict:
    """Con `nivel` (el que LORD++ le da a esta prueba) sortea lo suficiente para poder compararse con él. p va sin redondear."""
    if canastas.es(e.activo):
        return canastas.medir(m, e, rango, rng)
    g = _tramo(ganancias(m, e), rango, m, e)
    if len(g) == 0:
        return {"n": 0}
    pl = placebo(m, e, g, rango, rng, sorteos, nivel)
    return {"n": len(g), "media_pb": round(1e4 * float(g.mean()), 2),
            "acierto": round(float((g > 0).mean()), 4), "acierto_base": round(pl["acierto_base"], 4),
            "p": pl["p"], "g": g}


def pasa_diseno(d: dict) -> tuple[bool, str]:
    if d.get("n", 0) < N_MIN:
        return False, f"pocos eventos ({d.get('n', 0)} < {N_MIN})"
    g = d["g"]
    m1, m2 = g[g.index < MITAD].mean(), g[g.index >= MITAD].mean()
    if not (d["media_pb"] > 0 and m1 > 0 and m2 > 0):
        return False, "no gana neto de costos en ambas mitades de 2016–21"
    if d["acierto"] < d["acierto_base"] + MARGEN_ACIERTO:
        return False, f"acierto {100 * d['acierto']:.0f} % no supera al de días cualquiera ({100 * d['acierto_base']:.0f} %)"
    if d["p"] >= P_DISENO:
        return False, f"podría ser azar (p {d['p']:.3f})"
    return True, "pasa el diseño"


# ---------------------------------------------------------------------------------------------------------------
# LORD++: control de falsos descubrimientos en línea
# ---------------------------------------------------------------------------------------------------------------

def gamma(j: int) -> float:
    """Sucesión de Javanmard y Montanari (2018) usada por LORD++; suma ≈ 1."""
    if j < 1:
        return 0.0
    lj = math.log(max(j, 2))
    return 0.07720838 * lj / (j * math.exp(math.sqrt(lj)))


def nivel_lord(t: int, rechazos: list[int]) -> float:
    """Nivel de la prueba t (1, 2, …) dados los índices de las pruebas rechazadas antes (Ramdas et al., 2017)."""
    a = gamma(t) * W0
    if rechazos:
        a += (ALFA - W0) * gamma(t - rechazos[0])
        a += ALFA * sum(gamma(t - tau) for tau in rechazos[1:])
    return a


# ---------------------------------------------------------------------------------------------------------------
# Elegir qué probar (curiosidad que aprende)
# ---------------------------------------------------------------------------------------------------------------

def estado_vacio() -> dict:
    return {"version": VERSION, "probados": [], "familias": {}, "lord": {"pruebas": 0, "rechazos": []}, "noches": 0}


def _beta(estado: dict, clave: str, rng: np.random.Generator) -> float:
    f = estado["familias"].get(clave, {"pasa": 0, "falla": 0})
    return float(rng.beta(1 + f["pasa"], 1 + f["falla"]))


REPLICAS_TEMA = 3  # con tantos activos prometedores, el tema ya no se replica: toca probarlo fuera de muestra


def tema(e: Espec) -> str:
    """La idea sin el activo: mismo evento, entrada, días, jugada y filtro."""
    return f"{e.evento}|{e.desfase}|{e.dias}|{e.modo}|{e.filtro}"


def _beta_verif(estado: dict, clave: str, rng: np.random.Generator) -> float:
    """Segunda etapa: de lo que pasó el diseño en esta familia, ¿cuánto aguantó en 2022–24?"""
    f = estado.get("verif", {}).get(clave, {"ok": 0, "no": 0})
    return float(rng.beta(1 + f["ok"], 1 + f["no"]))


def vecinos_de(e: Espec) -> list[Espec]:
    """Variantes que cambian una sola cosa: el día de entrada (al lado), cuántos días mantener, el filtro o el activo
    (por uno hermano)."""
    out = []
    lista = desfases(e.evento)
    i = lista.index(e.desfase) if e.desfase in lista else 0
    for j in (i - 1, i + 1):
        if 0 <= j < len(lista):
            out.append(Espec(e.evento, e.activo, lista[j], e.dias, e.modo, e.filtro))
    out += [Espec(e.evento, e.activo, e.desfase, h, e.modo, e.filtro) for h in DIAS if h != e.dias]
    out += [Espec(e.evento, e.activo, e.desfase, e.dias, e.modo, f) for f in FILTROS_VECINOS if f != e.filtro]
    # ¿Se repite en activos hermanos? Si el efecto es real, debería verse también en un activo parecido.
    for grupo in HERMANOS:
        if e.activo in grupo:
            for a in grupo:
                if a != e.activo and not (e.modo == "vs_SPY" and a == "SPY") and not (e.modo == "vs_TLT" and a == "TLT"):
                    out.append(Espec(e.evento, a, e.desfase, e.dias, e.modo, e.filtro))
    if canastas.es(e.activo):  # la otra canasta: ¿se repite entre sectores lo que se vio entre empresas?
        grupo, rasgo = canastas.partes(e.activo)
        out += [Espec(e.evento, g + (f":{rasgo}" if rasgo else ""), e.desfase, e.dias, e.modo, e.filtro)
                for g in canastas.GRUPOS if g != grupo]
        out = [x for x in out if canastas.vale(x)]
    return out


def seguir_pistas(estado: dict, k: int, hechos: set[str]) -> list[tuple[Espec, float, str]]:
    """Como una científica: antes de ir a terreno nuevo, mira alrededor de lo que casi pasó (o pasó el diseño).
    Las pistas más fuertes (p más bajo) primero."""
    out, vistos = [], set(hechos)
    for pista in sorted(estado.get("pistas", []), key=lambda x: x["p"]):
        base, suyas = Espec(**pista["espec"]), 0
        for v in vecinos_de(base):
            if v.id in vistos or suyas >= POR_PISTA:
                continue
            vistos.add(v.id)
            suyas += 1
            porque = (f"sigo la pista de {pista['id']} (p {pista['p']:.3f} en 2016–21): "
                      "cambio una sola cosa para ver si el efecto es real o casualidad")
            out.append((v, 1.0 - pista["p"], porque))
            if len(out) >= k:
                return out
    return out


def elegir(candidatos: list[Espec], estado: dict, k: int, rng: np.random.Generator,
           objetar=None, muestra: int = 4000) -> list[tuple[Espec, float, str]]:
    """Una parte sigue pistas (vecinos de lo que casi pasó); el resto, Thompson sobre familias (evento, modo,
    activo, filtro) + relevancia + novedad. `objetar(texto)` devuelve el id de un intento fallido que ya cubre la
    idea (la memoria de la mente) o None."""
    hechos = set(estado["probados"])
    pistas = seguir_pistas(estado, int(SEGUIMIENTO * k), hechos)
    hechos |= {c.id for c, _, _ in pistas}
    k -= len(pistas)
    vecinos: dict[tuple[str, str], int] = {}
    for x in estado.get("vistos", []):
        vecinos[(x[0], x[1])] = vecinos.get((x[0], x[1]), 0) + 1
    libres = [c for c in candidatos if c.id not in hechos]
    if not libres or k <= 0:
        return pistas
    pool = [libres[i] for i in rng.choice(len(libres), size=min(muestra, len(libres)), replace=False)]
    puntaje = []
    for c in pool:
        th = (_beta(estado, "evento:" + c.evento, rng) + _beta(estado, "modo:" + c.modo, rng)
              + _beta(estado, "activo:" + c.activo, rng) + _beta(estado, "filtro:" + c.filtro, rng)) / 4
        # Aprender de lo que se cayó al verificar: familias que pasan el diseño y se caen en 2022–24 pesan menos.
        vf = (_beta_verif(estado, "evento:" + c.evento, rng) + _beta_verif(estado, "modo:" + c.modo, rng)
              + _beta_verif(estado, "filtro:" + c.filtro, rng)) / 3
        th = 0.6 * th + 0.4 * vf
        rel = (0.15 * (c.activo in NUCLEO) + 0.10 * (c.evento in CERCA_DE_LO_QUE_PASO)
               + 0.10 * (c.evento in estado.get("eventos_amplios", ())))
        n_tema = len(estado.get("temas", {}).get(tema(c), []))
        # Replicar una idea prometedora en otro activo vale la pena hasta tener REPLICAS_TEMA; después, cada prueba
        # más gasta nivel de LORD++ en lo mismo: mejor probar el tema fuera de muestra (lo propone la mente).
        rel += 0.15 if 0 < n_tema < REPLICAS_TEMA else -0.20 if n_tema >= REPLICAS_TEMA else 0.0
        nov = -0.03 * min(vecinos.get((c.evento, c.activo), 0), 10)
        puntaje.append(th + rel + nov)
    orden = np.argsort(puntaje)[::-1]
    out, usados = list(pistas), set()
    k += len(pistas)
    for j in orden:
        c = pool[j]
        if (c.evento, c.activo, c.modo) in usados:  # diversidad dentro de la tanda
            continue
        porque = (f"curiosidad {puntaje[j]:.2f}"
                  + (f"; vecino de {CERCA_DE_LO_QUE_PASO[c.evento]}" if c.evento in CERCA_DE_LO_QUE_PASO else ""))
        if objetar is not None:
            ya = objetar(c.describir())
            if ya:
                porque += f"; mi memoria dice que {ya} se parece y falló: lo pruebo igual con el protocolo nuevo"
        out.append((c, float(puntaje[j]), porque))
        usados.add((c.evento, c.activo, c.modo))
        if len(out) >= k:
            break
    return out


def _aprender(estado: dict, e: Espec, paso: bool) -> None:
    for clave in ("evento:" + e.evento, "modo:" + e.modo, "activo:" + e.activo, "filtro:" + e.filtro):
        f = estado["familias"].setdefault(clave, {"pasa": 0, "falla": 0})
        f["pasa" if paso else "falla"] += 1


def _aprender_verif(estado: dict, e: Espec, aguanto: bool) -> None:
    for clave in ("evento:" + e.evento, "modo:" + e.modo, "filtro:" + e.filtro):
        f = estado.setdefault("verif", {}).setdefault(clave, {"ok": 0, "no": 0})
        f["ok" if aguanto else "no"] += 1
    if aguanto:
        activos = estado.setdefault("temas", {}).setdefault(tema(e), [])
        if e.activo not in activos:
            activos.append(e.activo)


def reconstruir_aprendizaje(estado: dict, libro: list[dict]) -> dict:
    """Rehace `verif` y `temas` desde el libro (para estados anteriores a esta versión). No cambia veredictos."""
    estado["verif"], estado["temas"] = {}, {}
    for r in libro:
        if r.get("verificacion") and "espec" in r and r.get("tipo") != "amplio":
            v = str(r.get("veredicto", ""))
            _aprender_verif(estado, Espec(**r["espec"]), v.startswith(("PASA", "prometedora")))
    return estado


# ---------------------------------------------------------------------------------------------------------------
# Una noche de experimentos
# ---------------------------------------------------------------------------------------------------------------

def costo_de(m: Mercado, e: Espec) -> float:
    if canastas.es(e.activo):
        return canastas.costo(m, e.activo)
    otro = m.costos.get(e.modo[3:], 4e-4) if e.modo in ("vs_SPY", "vs_TLT") else 0.0
    return m.costos.get(e.activo, 4e-4) + otro


def _limpio(d: dict | None) -> dict | None:
    return None if d is None else {k: v for k, v in d.items() if k != "g"}


def preregistrar(activos: list[str], estado: dict, presupuesto: int, ahora: datetime, semilla: int,
                 objetar=None, pedidos: list[tuple[Espec, str]] = ()) -> list[dict]:
    """Paso 1: elige la tanda y la deja escrita (especificación, motivo y hora) ANTES de calcular nada. En la nube
    este archivo se sube a la rama `experimentador` antes del paso 2, así la hora del commit prueba la anticipación. `pedidos` (idea, quién la pidió) van primero y ocupan lugar en la tanda, con el mismo juez."""
    rng = np.random.default_rng(semilla)
    cuando = ahora.isoformat(timespec="seconds")
    pedidos = list(pedidos)[:max(presupuesto, 0)]  # los que no caben esperan a la noche siguiente
    suyas = {e.id for e, _ in pedidos}
    hechos = set(estado["probados"])
    # La mitad son canastas (LAB-PO1): con un solo activo el ruido tapa casi cualquier ganancia. El juez y la cuenta de pruebas son los mismos.
    en_canasta = int(canastas.PARTE_TANDA * presupuesto)
    propias = elegir(sortear(activos, rng, hechos), estado, presupuesto - en_canasta, rng, objetar=objetar)
    propias += elegir(canastas.sortear(rng, hechos | {x[0].id for x in propias}), {**estado, "pistas": []}, en_canasta, rng, objetar=objetar)
    propias = [propias[i] for i in rng.permutation(len(propias)) if propias[i][0].id not in suyas]
    tanda = [(e, 1.0, porque) for e, porque in pedidos] + propias[:max(presupuesto - len(pedidos), 0)]
    return [{"id": e.id, "preregistrado": cuando, "version": VERSION, "semilla": semilla, "espec": asdict(e),
             "descripcion": e.describir(), "curiosidad": round(punt, 3), "porque": porque}
            for e, punt, porque in tanda]


def probar(m: Mercado, estado: dict, registros: list[dict], semilla: int) -> tuple[list[dict], dict]:
    """Paso 2: diseño (2016–21) para todas; verificación en línea (2022–24) solo para las que pasan; aprende."""
    rng = np.random.default_rng(semilla + 1)
    lord = estado["lord"]
    hechos = set(estado["probados"])
    out = []
    for reg in registros:
        if reg["id"] in hechos:  # nunca se prueba dos veces lo mismo
            continue
        e = Espec(**reg["espec"])
        reg = {**reg, "retraso": 1}
        d = medir(m, e, DISENO, rng)
        ok, motivo = pasa_diseno(d)
        if d.get("n", 0) >= N_MIN and d["media_pb"] > 0 and d["p"] < 0.05:  # pista para seguir otra noche
            pistas = [x for x in estado.setdefault("pistas", []) if x["id"] != e.id]
            pistas.append({"id": e.id, "espec": asdict(e), "p": d["p"]})
            estado["pistas"] = sorted(pistas, key=lambda x: x["p"])[:60]
        if d.get("n"):  # lo que el hilo de preguntas necesita para saber por qué falló
            g = d["g"]
            d["mitades"] = [round(1e4 * float(x.mean()), 1) if len(x) else 0.0 for x in (g[g.index < MITAD], g[g.index >= MITAD])]
            d["costo_pb"] = round(1e4 * costo_de(m, e), 1)
        d["pasa"] = ok
        reg["diseno"], reg["motivo"], reg["verificacion"] = _limpio(d), motivo, None
        if ok:
            lord["pruebas"] += 1
            t = lord["pruebas"]
            a = nivel_lord(t, lord["rechazos"])
            v = medir(m, e, VERIFICACION, rng, SORTEOS_VERIFICACION, nivel=a)
            bien = v.get("n", 0) >= 6 and v["media_pb"] > 0 and v["acierto"] > v["acierto_base"]
            gana = bien and v["p"] <= a
            if gana:
                lord["rechazos"].append(t)
            reg["verificacion"] = {**(_limpio(v) or {}), "nivel_lord": a, "prueba": t}
            reg["veredicto"] = ("PASA (candidata, sin adoptar)" if gana else
                                "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"
                                if bien and v["p"] < P_PROMETEDORA else "pasó el diseño, no la verificación")
            _aprender_verif(estado, e, bien and v["p"] < P_PROMETEDORA)
        else:
            reg["veredicto"] = "descartada en el diseño"
        _aprender(estado, e, ok)
        estado["probados"].append(e.id)
        estado.setdefault("vistos", []).append([e.evento, e.activo])
        hechos.add(e.id)
        out.append(reg)
    estado["noches"] = estado.get("noches", 0) + 1
    estado["ultima"] = registros[0]["preregistrado"] if registros else estado.get("ultima")
    return out, estado


def por_anio(m: Mercado, e: Espec) -> dict:
    """Acierto y neto por año calendario 2016–2024 (la salida dentro del mismo año; 2025+ sellado)."""
    g = ganancias(m, e)
    out = {}
    for y in range(DISENO[0].year, VERIFICACION[1].year):
        x = _tramo(g, (date(y, 1, 1), date(y + 1, 1, 1)), m, e, entrada_dentro=False)  # solo describe el año
        if len(x):
            out[str(y)] = {"n": len(x), "acierto": round(100 * float((x > 0).mean()), 1),
                           "media_pb": round(1e4 * float(x.mean()), 1)}
    return out


def robustez(m: Mercado, estado: dict, libro: list[dict]) -> dict:
    """Año por año de las candidatas y prometedoras (descriptivo: no cambia ningún veredicto)."""
    out = {}
    for r in libro:
        v = str(r.get("veredicto", ""))
        if "espec" in r and r.get("tipo") != "amplio" and v.startswith(("PASA", "prometedora")):
            e = Espec(**r["espec"])
            anios = por_anio(m, e)
            out[e.id] = {"descripcion": r["descripcion"], "anios": anios,
                         "a_favor": sum(1 for x in anios.values() if x["media_pb"] > 0)}
    estado["robustez"] = out
    return out


CAE = "cae con la regla corregida"


def usa_cierre(e: Espec) -> bool:
    """¿La idea decide algo (filtro o lado) mirando un cierre? Solo a esas les cambia algo la corrección del 25-dic-2026."""
    return e.filtro != "ninguno" or e.modo in ("revierte5", "sigue5")


def corregir(m: Mercado, estado: dict, libro: list[dict], semilla: int) -> dict[str, dict]:
    """Vuelve a medir, con el filtro mirado una sesión antes, lo que pasó el diseño con la regla vieja (LAB-AUD1). El
    libro no se reescribe: la corrección queda en `estado['corregidas']` y `vigente` la aplica al leer. Solo puede
    bajar de nivel: una idea que con la regla corregida quedaría mejor conserva el nivel que tenía."""
    hechas = estado.setdefault("corregidas", {})
    nuevas = {}
    for r in libro:
        if (not r.get("verificacion") or r.get("retraso") or r.get("tipo") == "amplio" or "espec" not in r
                or r["id"] in hechas or not usa_cierre(e := Espec(**r["espec"]))):
            continue
        rng = np.random.default_rng([semilla, int(e.id.split("-")[1], 16)])
        d = medir(m, e, DISENO, rng, SORTEOS_VERIFICACION)
        v = medir(m, e, VERIFICACION, rng, SORTEOS_VERIFICACION)
        ok, motivo = pasa_diseno(d)
        buena = v.get("n", 0) >= 6 and v["media_pb"] > 0 and v["acierto"] > v["acierto_base"] and v["p"] < P_PROMETEDORA
        antes = str(r.get("veredicto", ""))
        ahora = (CAE if not ok else antes if buena or not antes.startswith(("PASA", "prometedora"))
                 else "pasó el diseño, no la verificación")
        nuevas[r["id"]] = {"diseno": _limpio(d), "motivo": motivo, "veredicto": ahora, "veredicto_antes": antes,
                           "verificacion": {**r["verificacion"], **(_limpio(v) or {})}}
    hechas.update(nuevas)
    if nuevas:  # las pistas («casi pasó») también salieron de la regla vieja
        quedan = []
        for x in estado.get("pistas", []):
            e = Espec(**x["espec"])
            if usa_cierre(e):
                d = medir(m, e, DISENO, np.random.default_rng([semilla, int(e.id.split("-")[1], 16)]))
                if d.get("n", 0) < N_MIN or d["media_pb"] <= 0 or d["p"] >= 0.05:
                    continue
                x = {**x, "p": d["p"]}
            quedan.append(x)
        estado["pistas"] = sorted(quedan, key=lambda x: x["p"])
    return nuevas


def vigente(libro: list[dict], estado: dict) -> list[dict]:
    """El libro tal como hoy se sostiene: lo anotado, con las correcciones encima."""
    c = estado.get("corregidas", {})
    return [{**r, **c[r["id"]]} if r.get("id") in c and not r.get("retraso") else r for r in libro]


def noche(m: Mercado, estado: dict, presupuesto: int, ahora: datetime, semilla: int,
          objetar=None) -> tuple[list[dict], dict]:
    """Los dos pasos seguidos (pruebas y uso local)."""
    activos = [a for a in m.cierres.columns if m.cierres[a].notna().sum() > 500]
    return probar(m, estado, preregistrar(activos, estado, presupuesto, ahora, semilla, objetar), semilla)


# ---------------------------------------------------------------------------------------------------------------
# Metaanálisis por evento: ¿mueve el evento a MUCHOS activos a la vez, aunque sea poco a cada uno?
# ---------------------------------------------------------------------------------------------------------------

SORTEOS_META = 500
P_META = 0.01


def _desc_amplio(evento: str, desfase: int, dias: int) -> str:
    cuando = ("el mismo día" if desfase == 0 else
              f"{abs(desfase)} sesión(es) {'antes' if desfase < 0 else 'después'}")
    return f"Todos los activos a la vez, {cuando} del evento ({nombre_evento(evento)}), mantener {dias} sesión(es)"


def amplitud(m: Mercado, entradas: np.ndarray, dias: int, rango: tuple[date, date], rng: np.random.Generator,
             sorteos: int = SORTEOS_META, nivel: float | None = None) -> dict:
    """Estadístico de amplitud: media entre activos de z = (media en el evento − media en días cualquiera) / error.
    Su p sale de sortear conjuntos de días cualquiera del mismo tamaño, con TODOS los activos a la vez, así la
    correlación entre activos queda dentro del placebo."""
    p = m.cierres.to_numpy(dtype=float)
    n_ses = len(m.ses)
    k_ok = np.array([rango[0] <= d < rango[1] for d in m.ses])
    k_ok[max(n_ses - dias, 0):] = False
    salida_ok = np.zeros(n_ses, dtype=bool)  # la salida (k + dias) también dentro del tramo
    salida_ok[:max(n_ses - dias, 0)] = np.array([d < rango[1] for d in m.ses[dias:]])
    k_ok &= salida_ok
    k_ok[:5] = False
    base_idx = np.flatnonzero(k_ok)
    entradas = entradas[np.isin(entradas, base_idx)]
    n = len(entradas)
    if n < 6 or len(base_idx) < 4 * n:
        return {"n": int(n)}
    r = p[base_idx + dias] / p[base_idx] - 1  # días cualquiera × activos
    mu, sd = np.nanmean(r, 0), np.nanstd(r, 0)
    pos = {k: j for j, k in enumerate(base_idx)}

    def estad(filas: np.ndarray) -> np.ndarray:
        x = r[filas]  # (…, n, activos)
        z = (np.nanmean(x, -2) - mu) / (sd / np.sqrt(n))
        return np.nanmean(z, -1)

    obs = float(estad(np.array([pos[k] for k in entradas])))
    dos_lados = []

    def sortear(k: int) -> int:
        nul = estad(rng.integers(0, len(base_idx), (k, n)))
        dos_lados.append((int(np.sum(np.abs(nul) >= abs(obs))), k))
        return int(np.sum(nul * np.sign(obs) >= abs(obs)))

    p_dir = p_azar(sortear, sorteos, nivel)
    p_val = (1 + sum(c for c, _ in dos_lados)) / (sum(k for _, k in dos_lados) + 1)
    with np.errstate(all="ignore"):
        ev_mu = np.nanmean(r[[pos[k] for k in entradas]], 0)
    validos = np.isfinite(ev_mu) & np.isfinite(mu)  # activos sin datos no cuentan ni a favor ni en contra
    if not validos.any():
        return {"n": int(n)}
    a_favor = (ev_mu[validos] > mu[validos]) if obs > 0 else (ev_mu[validos] < mu[validos])
    return {"n": int(n), "z_medio": round(obs, 3), "p": p_val, "p_direccion": p_dir,
            "activos_a_favor": round(float(a_favor.mean()), 3), "activos": int(validos.sum()),
            "sentido": "sube" if obs > 0 else "baja"}


def metaanalisis(m: Mercado, estado: dict, ahora: datetime, semilla: int) -> list[dict]:
    """Recorre la grilla evento × desfase × días que aún no revisó (protocolo fijo en este archivo, así que la grilla
    entera queda pre-registrada por el código). Lo que pasa el diseño gasta una prueba LORD++ en 2022–24."""
    rng = np.random.default_rng(semilla + 2)
    hechas = set(estado.setdefault("meta_hecho", []))
    lord = estado["lord"]
    pos = pd.Index(m.ses)
    out = []
    for ev, anclas in m.eventos.items():
        if ev in SOLO_MEMORIA_LARGA:
            continue
        i = pos.get_indexer(anclas)
        i = i[i >= 0]
        for o in DESFASES:
            for h in DIAS:
                clave = f"{ev}|{o}|{h}"
                if clave in hechas:
                    continue
                ent = i + o - 1
                d = amplitud(m, ent, h, DISENO, rng)
                reg = {"id": "M-" + hashlib.sha1(clave.encode()).hexdigest()[:10], "tipo": "amplio",
                       "preregistrado": ahora.isoformat(timespec="seconds"), "version": VERSION,
                       "espec": {"evento": ev, "desfase": o, "dias": h}, "descripcion": _desc_amplio(ev, o, h),
                       "porque": "metaanálisis de la grilla completa", "diseno": d, "verificacion": None}
                if d.get("n", 0) >= N_MIN and d["p"] < P_META and d["activos_a_favor"] >= 0.6:
                    lord["pruebas"] += 1
                    t = lord["pruebas"]
                    a = nivel_lord(t, lord["rechazos"])
                    v = amplitud(m, ent, h, VERIFICACION, rng, SORTEOS_VERIFICACION // 10, nivel=a)
                    gana = v.get("n", 0) >= 6 and v.get("sentido") == d["sentido"] and v["p_direccion"] <= a
                    if gana:
                        lord["rechazos"].append(t)
                    reg["verificacion"] = {**v, "nivel_lord": a, "prueba": t,
                                           "acierto": v.get("activos_a_favor", 0), "acierto_base": 0.5,
                                           "media_pb": 0.0}
                    reg["veredicto"] = ("PASA (candidata, sin adoptar)" if gana else
                                        "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"
                                        if v.get("sentido") == d["sentido"] and v.get("p_direccion", 1) < P_PROMETEDORA
                                        else "pasó el diseño, no la verificación")
                    reg["motivo"] = f"mueve al {100 * d['activos_a_favor']:.0f} % de los activos hacia {d['sentido']}"
                else:
                    reg["veredicto"] = "descartada en el diseño"
                    reg["motivo"] = "no mueve a la mayoría de activos más que un día cualquiera"
                if d.get("n", 0) >= N_MIN and d.get("p", 1) < 0.05:
                    amplios = set(estado.get("eventos_amplios", []))
                    amplios.add(ev)
                    estado["eventos_amplios"] = sorted(amplios)
                hechas.add(clave)
                out.append(reg)
    estado["meta_hecho"] = sorted(hechas)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Lo que la mente sabe de sus propios experimentos
# ---------------------------------------------------------------------------------------------------------------

def resumen(registros: list[dict]) -> dict:
    """Marcador del objetivo «subir el acierto» con los experimentos propios."""
    dis = [r for r in registros if r.get("diseno")]
    ver = [r for r in registros if r.get("verificacion")]
    ganan = [r for r in registros if str(r.get("veredicto", "")).startswith("PASA")]
    prom = [r for r in registros if str(r.get("veredicto", "")).startswith("prometedora")]
    mejor = max(ganan, key=lambda r: r["verificacion"]["acierto"] - r["verificacion"]["acierto_base"], default=None)
    return {"probados": len(dis), "pasan_diseno": len(ver), "pasan_verificacion": len(ganan),
            "prometedoras": [{"id": r["id"], "descripcion": r["descripcion"], "acierto": r["verificacion"]["acierto"],
                              "acierto_base": r["verificacion"]["acierto_base"], "p": r["verificacion"]["p"]}
                             for r in prom[-10:]],
            "mejor": None if mejor is None else {
                "id": mejor["id"], "descripcion": mejor["descripcion"],
                "acierto": mejor["verificacion"]["acierto"], "acierto_base": mejor["verificacion"]["acierto_base"],
                "media_pb": mejor["verificacion"]["media_pb"], "n": mejor["verificacion"]["n"]}}


def informe(registros: list[dict], estado: dict, nuevos: list[dict], ahora: datetime) -> str:
    r = resumen(registros)
    t = [f"# Experimentos propios de la mente · {ahora:%Y-%m-%d %H:%M} UTC", "",
         ("Generado por `herramientas/experimentador.py` (protocolo en `probable/experimentador.py`). La mente elige "
         "sola qué probar, lo pre-registra y lo prueba a ciegas: diseño 2016–21, verificación 2022–24 con control de "
         "falsos descubrimientos en línea (LORD++, 5 %), 2025+ sellado. Nada de esto opera: lo que pase queda como "
         "candidata para vigilar en sombra."), "",
         "## Objetivo: subir el acierto", "",
         f"- Experimentos probados en total: **{r['probados']}** en {estado.get('noches', 0)} tanda(s).",
         (f"- Pasaron el diseño: {r['pasan_diseno']}. Pasaron también la verificación: **{r['pasan_verificacion']}**. "
         f"Prometedoras (p < 0,05 en 2022–24 pero sin el nivel estricto): {len(r['prometedoras'])}."),
         (f"- Pistas abiertas (casi pasan en 2016–21; exploro a su alrededor): {len(estado.get('pistas', []))}. "
         f"Experimentos de seguimiento en esta tanda: {sum(str(x.get('porque', '')).startswith('sigo') for x in nuevos)}."),
         (f"- Pruebas de verificación gastadas: {estado['lord']['pruebas']} (nivel de la próxima: "
         f"{nivel_lord(estado['lord']['pruebas'] + 1, estado['lord']['rechazos']):.4f}).")]
    if r["mejor"]:
        b = r["mejor"]
        t.append(f"- Mejor hallazgo: {b['descripcion']}: acierta {100 * b['acierto']:.0f} % vs "
                 f"{100 * b['acierto_base']:.0f} % en días cualquiera, {b['media_pb']:+.1f} pb netos, n {b['n']} "
                 f"(2022–24).")
    t += ["", "## Esta noche", "", "| id | experimento | diseño (acierto vs base, pb, p) | verificación | veredicto |",
          "|---|---|---|---|---|"]
    amplios = [x for x in nuevos if x.get("tipo") == "amplio"]
    nuevos = [x for x in nuevos if x.get("tipo") != "amplio"]
    for x in nuevos:
        d, v = x.get("diseno") or {}, x.get("verificacion")
        ds = (f"{100 * d['acierto']:.0f} vs {100 * d['acierto_base']:.0f} %, {d['media_pb']:+.1f}, {d['p']:.3f}"
              if d.get("n") else "sin eventos")
        vs = (f"{100 * v['acierto']:.0f} vs {100 * v['acierto_base']:.0f} %, {v['media_pb']:+.1f} pb, p {v['p']:.3f} "
              f"(nivel {v['nivel_lord']:.4f})" if v else "—")
        t.append(f"| {x['id']} | {x['descripcion']} | {ds} | {vs} | {x['veredicto']} |")
    if amplios:
        t += ["", f"## Metaanálisis por evento ({len(amplios)} combinaciones nuevas, todos los activos a la vez)", "",
              "| evento | z medio | activos a favor | p (2016–21) | 2022–24 | veredicto |", "|---|---:|---:|---:|---|---|"]
        for x in sorted(amplios, key=lambda r: r["diseno"].get("p", 1))[:15]:
            d, v = x["diseno"], x.get("verificacion")
            vs = (f"{v.get('sentido', '?')}, {100 * v.get('activos_a_favor', 0):.0f} % a favor, p {v.get('p_direccion', 1):.4f}"
                  if v else "—")
            t.append(f"| {x['descripcion']} | {d.get('z_medio', float('nan')):+.2f} | "
                     f"{100 * d.get('activos_a_favor', 0):.0f} % | {d.get('p', 1):.3f} | {vs} | {x['veredicto']} |")
    ideas = estado.get("larga", {}).get("ideas", {})
    if ideas:
        cuenta = Counter(x["veredicto"] for x in ideas.values())
        t += ["", "## Memoria larga: lo que pasó el diseño, medido también en 1994–2015", "",
              ("Las dos muestras que la idea no vio se juntan en una sola p y se comparan con el mismo nivel estricto "
               "(LORD++, 5 %). Un «eco» deja de ganar sin los días del empleo y de la Fed. Protocolo: "
               "`investigacion/LAB_ML1.md`."), "",
              f"Juzgadas {len(ideas)}: " + ", ".join(f"{k} {v}" for k, v in cuenta.most_common()) + ".", ""]
        t += [f"- **{x['veredicto']}** · {i} {x['descripcion']}: p conjunta {x['p_conjunta']:.5f} (nivel {x['nivel']:.5f})"
              for i, x in sorted(ideas.items(), key=lambda kv: kv[1]["p_conjunta"]) if x["veredicto"] in ("confirmada", "eco")]
    temas = {k: v for k, v in estado.get("temas", {}).items() if len(v) >= 2}
    if temas:
        t += ["", "## Temas: la misma idea prometedora en varios activos", "",
              (f"Activos parecidos se mueven juntos: un tema cuenta como UNA pista. Con {REPLICAS_TEMA} o más activos la "
               "mente deja de replicarlo (gastaría nivel de LORD++ en lo mismo) y propone probarlo fuera de muestra."),
              "", "| tema (evento, entrada, días, jugada, filtro) | activos |", "|---|---|"]
        t += [f"| {k} | {', '.join(v)} |" for k, v in sorted(temas.items(), key=lambda kv: -len(kv[1]))]
    rob = estado.get("robustez", {})
    if rob:
        t += ["", "## Año por año de lo más prometedor (2016–2024, salida dentro del año)", "",
              "Un efecto real debería ganar en la mayoría de los años, no solo en uno o dos.", "",
              "| experimento | años a favor | por año (acierto %, eventos) |", "|---|---:|---|"]
        for x in rob.values():
            celdas = ", ".join(f"{a}: {v['acierto']:.0f} % ({v['n']})" for a, v in sorted(x["anios"].items()))
            t.append(f"| {x['descripcion']} | {x['a_favor']}/{len(x['anios'])} | {celdas} |")
    fam = sorted(estado["familias"].items(), key=lambda kv: -(1 + kv[1]["pasa"]) / (2 + kv[1]["pasa"] + kv[1]["falla"]))
    t += ["", "## Qué familias le están dando más (pasan el diseño / probadas)", ""]
    t += [f"- {k}: {f['pasa']}/{f['pasa'] + f['falla']}" for k, f in fam[:12]]
    return "\n".join(t) + "\n"
