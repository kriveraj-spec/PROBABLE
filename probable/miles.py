"""Miles de cuentas simuladas con varias operaciones abiertas a la vez en un mismo mercado (LAB-MC1, protocolo en
investigacion/LAB_MC1.md; pedido de Rivera del 28-dic-2026). Funciones puras: no pide datos ni manda órdenes.

Cada cuenta es un camino fijo: qué mira, si lo sigue o va en contra, a qué hora, con qué filtro, en qué mercados, cómo sale
y cuántas operaciones acumula por mercado. Los caminos salen de un sorteo con semilla y no cambian. Mil cuentas más tiran
una moneda con las mismas salidas y topes: son la vara de la suerte. Al final van las cuentas libres: gemelas de las primeras,
sin tope de operaciones ni de dinero, que entran todas las veces que su lectura lo diga.

Entre miles, muchas ganan sin saber nada. Por eso no se mira a la mejor de hoy: cada 20 sesiones se eligen las mejores con
lo ya ocurrido y se las juzga solo en las sesiones siguientes (`elegir`, `caminata`)."""

from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import blood, temporalidades
from probable.cuentas import ACTIVOS, CAPITAL, HORA, Mercado
from probable.cuentas import mercado as _mercado
from probable.intradia import costo_ida_vuelta

SEMILLA = 281226
POR_OPERACION = 100.0  # las libres ponen siempre lo mismo en cada operación; se anota cuánto dinero llegaron a usar
MERCADOS = 4  # el capital alcanza para el tope de operaciones en 4 mercados a la vez; nunca hay préstamo
CADA = 3  # velas entre dos entradas de la misma cuenta en el mismo mercado: 15 minutos
DESDE, SIN_ENTRAR = 2, 6  # primera vela con entradas; velas antes del cierre en que ya no se entra
TOPES = (1, 3, 6, 10, None)  # operaciones abiertas a la vez en un mismo mercado; None: sin tope (solo las libres)
FILTROS = ("ninguno", "4 de 7 temporalidades a favor", "el mercado va para ese lado")


@dataclass(frozen=True)
class Mundo:
    """Un grupo de mercados que comparten horario, reglas y vara (el primer activo)."""

    nombre: str
    ambitos: dict[str, tuple[str, ...]]  # el primero contiene a todos
    horarios: dict[str, tuple[int, int]]
    velas: int  # de una sesión normal
    maximo: int  # de la sesión más larga
    grande: float  # en operaciones de días, el stop y el objetivo se miden en movimientos de un día, no de una hora
    costo: Callable[[str], float]  # ida y vuelta
    quietos: tuple[str, ...] = ()
    cortos: bool = True
    huecos: bool = False  # mercados que a ratos no se negocian: la orden se ejecuta en el primer precio que aparezca, no en el último visto
    caminos: int = 4000
    monedas: int = 1000
    libres: int = 1000  # gemelas sin tope de los primeros caminos y de las primeras monedas
    monedas_libres: int = 500

    @property
    def activos(self) -> tuple[str, ...]:
        return next(iter(self.ambitos.values()))

    @property
    def vara(self) -> str:
        return self.activos[0].split("/")[0]

    @property
    def base(self) -> int:
        return self.caminos + self.monedas


SESION = {"todo el día": (0, 78), "mañana": (0, 24), "mediodía": (24, 54), "tarde": (54, 78)}
BOLSA = Mundo("bolsa", {"todos": ACTIVOS, "índices": ("SPY", "QQQ", "IWM", "DIA"), "tecnología": ("XLK", "SMH", "NVDA", "AAPL", "MSFT", "AMD", "TSLA"),
                        "oro, bonos y cobre": ("GLD", "TLT", "FCX")}, SESION, 78, 78, 2.5, costo_ida_vuelta, ("SPY", "TLT", "GLD"))


@dataclass(frozen=True)
class Salida:
    nombre: str
    velas: int | None  # None: hasta el cierre de la última sesión
    noches: int = 0
    stop: float | None = None
    objetivo: float | None = None
    movil: float | None = None


SALIDAS = (
    Salida("a los 30 min", 6), Salida("a las 2 h", 24), Salida("al cierre", None),
    Salida("al cierre de mañana", None, 1), Salida("al cierre de pasado mañana", None, 2),
    Salida("stop 1, objetivo 2, o al cierre", None, 0, 1, 2), Salida("stop 1, objetivo 2, o mañana", None, 1, 1, 2),
    Salida("stop 1, objetivo 2, o pasado mañana", None, 2, 1, 2), Salida("stop móvil 1,5, o al cierre", None, 0, movil=1.5),
    Salida("stop móvil 1,5, o pasado mañana", None, 2, movil=1.5), Salida("stop 2, objetivo 1, o al cierre", None, 0, 2, 1),
    Salida("stop 2, objetivo 1, o mañana", None, 1, 2, 1))


def mercado(barras: pd.DataFrame, sesiones: pd.DataFrame, diarias: pd.DataFrame | None = None, u: Mundo = BOLSA) -> Mercado:
    return _mercado(barras, sesiones, None, diarias, u.activos, u.quietos)


# ---------------------------------------------------------------- lo que mira cada camino
def senales(m: Mercado, u: Mundo = BOLSA) -> dict[str, np.ndarray]:
    """Nombre → matriz tiempo × activo con +1 (al alza), −1 (a la baja) o 0. La fila t solo usa velas cerradas en t."""
    x, k = m.x, m.k[:, None]
    c, s = x["c"], x["sigma"]
    out: dict[str, np.ndarray] = {}

    def pon(nombre: str, alza: np.ndarray, baja: np.ndarray) -> np.ndarray:
        out[nombre] = alza.astype(np.int8) - baja.astype(np.int8)
        return out[nombre]

    with np.errstate(invalid="ignore", divide="ignore"):
        rapida = x["ema9"] > x["ema21"]
        for z in (0.25, 0.5, 1.0, 1.5):
            pon(f"tendencia, precio a más de {z} del VWAP", rapida & (x["zvwap"] > z), ~rapida & (x["zvwap"] < -z))
        for z in (1.5, 2.0, 2.5, 3.0):
            pon(f"rebote desde {z} del VWAP", (x["zvwap"] < -z) & (c > x["hprev"]), (x["zvwap"] > z) & (c < x["lprev"]))
        for v in (1.0, 1.5, 2.5):
            pon(f"rompe el extremo del día con volumen {v}", (k >= 6) & (x["rvol"] >= v) & (c > x["maxp"]), (k >= 6) & (x["rvol"] >= v) & (c < x["minp"]))
        for v in (0.0, 1.5):
            pon(f"rompe el rango de la primera media hora con volumen {v}", (x["rvol"] >= v) & (c > x["rmax"]) & (x["previo"] <= x["rmax"]),
                (x["rvol"] >= v) & (c < x["rmin"]) & (x["previo"] >= x["rmin"]))
        orden = x["puesto"]
        for z in (0.5, 1.0, 2.0):
            pon(f"de los más fuertes o débiles frente a {u.vara}, {z}", (orden < 2) & (x["zpropia"] > z), (orden >= c.shape[1] - 2) & (x["zpropia"] < -z))
        for n, z in itertools.product((6, 12, 24), (1.0, 2.0)):
            atras = np.vstack([np.full((n, c.shape[1]), np.nan), c[:-n]])
            q = np.where(k >= n, np.log(c / atras) / (s * np.sqrt(n)), 0.0)
            pon(f"impulso de {5 * n} min mayor que {z}", q > z, q < -z)
        cierre_ayer = np.full(c.shape, np.nan)
        for d in range(1, m.dia[-1] + 1):
            f = np.flatnonzero(m.dia == d)
            cierre_ayer[f] = c[f[0] - 1]
        salto = np.log(x["apertura"] / cierre_ayer) / (s * np.sqrt(u.velas))
        for z in (0.5, 1.0):
            pon(f"salto de apertura mayor que {z}", (k <= 6) & (salto > z), (k <= 6) & (salto < -z))
        for z in (1.0, 1.5, 2.0):
            pon(f"lejos de su apertura, {z}", x["zdia"] > z, x["zdia"] < -z)
        final = (m.faltan < 18)[:, None]
        for z in (0.0, 0.5):
            pon(f"última hora y media, el día va {z}", final & (x["zdia"] > z), final & (x["zdia"] < -z))
        vela = np.log(c / x["o"]) / s
        for v in (2.0, 3.0):
            pon(f"vela grande con volumen {v}", (x["rvol"] > v) & (vela > 1.5), (x["rvol"] > v) & (vela < -1.5))
        tres = np.vstack([np.full((3, c.shape[1]), np.nan), c[:-3]])
        r3 = np.where(k >= 3, np.log(c / tres), np.nan)
        spy, falta = r3[:, :1] / (s[:, :1] * np.sqrt(3)), (x["beta"] * r3[:, :1] - r3) / (s * np.sqrt(3))
        for z in (1.0, 1.5):
            pon(f"{u.vara} se movió {z} y este aún no", (spy > z) & (falta > 0.5), (spy < -z) & (falta < -0.5))
        alza, baja = _temporalidades(m)
        for n in (4, 5, 6):
            pon(f"{n} de 7 temporalidades de acuerdo", alza >= n, baja >= n)
        votos = sum(out[q].astype(int) for q in (
            "tendencia, precio a más de 0.5 del VWAP", "rompe el extremo del día con volumen 1.5", f"de los más fuertes o débiles frente a {u.vara}, 1.0",
            "impulso de 60 min mayor que 1.0", "lejos de su apertura, 1.0", "4 de 7 temporalidades de acuerdo"))
        for n in (3, 4):
            pon(f"{n} de 6 lecturas juntas", votos >= n, votos <= -n)
    return out


def _temporalidades(m: Mercado) -> tuple[np.ndarray, np.ndarray]:
    if m.tf is None:
        return (np.zeros(m.x["c"].shape, int),) * 2
    q = np.stack([m.tf.tendencia[n] for n in temporalidades.NOMBRES])
    return (q == 1).sum(axis=0), (q == -1).sum(axis=0)


# ---------------------------------------------------------------- los caminos
@dataclass(frozen=True)
class Caminos:
    """Una fila por cuenta: caminos, monedas (señal −1), caminos libres y monedas libres."""

    senal: np.ndarray
    sentido: np.ndarray
    horario: np.ndarray
    filtro: np.ndarray
    ambito: np.ndarray
    salida: np.ndarray
    tope: np.ndarray
    nombres: tuple[str, ...]
    mundo: Mundo = BOLSA

    def __len__(self) -> int:
        return len(self.senal)

    @property
    def moneda(self) -> np.ndarray:
        return self.senal < 0

    @property
    def libre(self) -> np.ndarray:
        return self.tope == len(TOPES) - 1

    def describir(self, i: int) -> str:
        que = "moneda al aire" if self.senal[i] < 0 else f"{'sigue' if self.sentido[i] > 0 else 'va en contra de'} «{self.nombres[self.senal[i]]}»"
        filtro = "" if self.filtro[i] == 0 else f"; solo si {FILTROS[self.filtro[i]]}"
        return (f"{que}; {list(self.mundo.horarios)[self.horario[i]]}; {list(self.mundo.ambitos)[self.ambito[i]]}{filtro}; sale {SALIDAS[self.salida[i]].nombre}; "
                + ("entra todas las veces que quiera" if self.libre[i] else f"hasta {TOPES[self.tope[i]]} a la vez por mercado"))


def nombre(i: int, u: Mundo = BOLSA) -> str:
    libre, i = ("-libre", i - u.base) if i >= u.base else ("", i)
    n = u.libres if libre else u.caminos
    return (f"camino-{i + 1:04d}" if i < n else f"moneda-{i - n + 1:04d}") + libre


def _posible(que: str, sentido: int, horario: int, filtro: int, u: Mundo) -> bool:
    """Fuera los caminos que no podrían operar nunca: hora equivocada, o ir contra las temporalidades y exigirlas a favor."""
    a, b = list(u.horarios.values())[horario]
    if que.startswith("salto") and (a > 0 or u.velas > 78) or que.startswith("última hora") and b < u.velas:
        return False
    return not (sentido < 0 and filtro == 1 and "de 7 temporalidades" in que)


def caminos(nombres: tuple[str, ...], u: Mundo = BOLSA) -> Caminos:
    """El sorteo: todas las señales salen casi las mismas veces y ningún camino se repite."""
    rng = np.random.default_rng(SEMILLA)
    vistos, filas, partes = set(), [], (u.horarios, FILTROS, u.ambitos, SALIDAS, TOPES[:-1])
    for i in itertools.count():
        if len(filas) == u.caminos:
            break
        f = (i % len(nombres), int(rng.choice((1, -1))), *(int(rng.integers(len(q))) for q in partes))
        if f not in vistos and _posible(nombres[f[0]], *f[1:4], u):
            vistos.add(f)
            filas.append(f)
    for _ in range(u.monedas):
        filas.append((-1, 1, int(rng.integers(len(u.horarios))), 0, *(int(rng.integers(len(q))) for q in partes[2:])))
    filas += [(*f[:-1], len(TOPES) - 1) for f in (*filas[: u.libres], *filas[u.caminos : u.caminos + u.monedas_libres])]
    q = np.array(filas).T
    return Caminos(*q, nombres, u)


# ---------------------------------------------------------------- qué da cada operación
@dataclass
class Resultados:
    """De una operación decidida en la vela i de la sesión: neto y costo por unidad invertida en cada sesión, y vela en que sale."""

    neto: np.ndarray  # salida × lado × vela × activo × sesión (0 = la de entrada)
    bruto: np.ndarray  # salida × lado × vela × activo (total)
    sale: np.ndarray  # salida × lado × vela × activo: vela en que sale, contada desde el comienzo de esta sesión (pasa de su largo si duerme abierta)


def _primer_precio(o: np.ndarray, crudo: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """La apertura de cada vela o, si en ella no hubo negocio, la de la siguiente que lo tuvo en la sesión; si ya no hubo, el último
    precio. Devuelve también en qué vela se ejecuta de verdad."""
    hay, t = np.isfinite(crudo), np.arange(len(o))[:, None]
    y = pd.DataFrame(np.where(hay, o, np.nan)).bfill().to_numpy()
    j = pd.DataFrame(np.where(hay, t, np.nan)).bfill().to_numpy()
    return np.where(np.isfinite(y), y, c), np.where(np.isfinite(j), j, t).astype(int)


def resultados(m: Mercado, d: int, filas: list[np.ndarray], mundo: Mundo = BOLSA, hasta: int | None = None) -> Resultados:
    """Decide al cierre de la vela i, entra en la apertura de la i+1 y sale en la apertura siguiente a la señal de salida.
    `hasta`: última vela ya cerrada (en vivo). Lo que saldría después sigue abierto: vale el último precio y aún no paga la salida."""
    f = filas[d]
    n, A = len(f), len(mundo.activos)
    tramos = [filas[j] for j in range(d, min(d + 3, len(filas)))]
    r = np.concatenate(tramos)
    c, o, Q = m.x["c"][r], m.x["o"][r], len(r)
    visto = Q if hasta is None else int((r <= hasta).sum())
    llega = np.broadcast_to(np.arange(Q)[:, None], (Q, A))  # vela en que se ejecuta lo pedido para cada vela
    if mundo.huecos:
        partes = [(a, *_primer_precio(o[a : a + len(q)], m.x["crudo"][q], c[a : a + len(q)])) for a, q in zip(np.cumsum([0, *map(len, tramos[:-1])]), tramos, strict=True)]
        o, llega = np.concatenate([y for _, y, _ in partes]), np.concatenate([a + j for a, _, j in partes])
    fin = np.cumsum([len(q) for q in tramos])  # fila siguiente al final de cada sesión
    sesion = np.repeat(np.arange(len(tramos)), [len(q) for q in tramos])
    entra = np.vstack([o[1:n], np.full((1, A), np.nan)])
    dentro = np.arange(Q)[None, :, None] >= np.vstack([llega[1:n], np.full((1, A), n)])[:, None]  # el stop y el objetivo miran solo desde la compra
    s = m.x["sigma"][f] * HORA
    medio = np.array([mundo.costo(a) / 2 for a in mundo.activos])
    neto = np.zeros((len(SALIDAS), 2, n, A, 3), np.float32)
    bruto = np.zeros((len(SALIDAS), 2, n, A), np.float32)
    sale = np.full((len(SALIDAS), 2, n, A), Q + 9, np.int16)
    with np.errstate(invalid="ignore", divide="ignore"):
        va = np.where(dentro, np.log(c[None] / entra[:, None]) / s[:, None], np.nan)  # vela × recorrido × activo
        subio = np.fmax.accumulate(np.where(dentro, va, 0.0), axis=1)
        bajo = np.fmin.accumulate(np.where(dentro, va, 0.0), axis=1)
        cierres = c[fin - 1]
        for e, y in enumerate(SALIDAS):
            u = mundo.grande if y.noches else 1.0
            ultima = fin[y.noches] - 2 if y.noches < len(tramos) else Q + 9  # aún no ha llegado: sigue abierta
            tiempo = np.full(n, ultima) if y.velas is None else np.minimum(np.arange(n) + y.velas, ultima)
            for z, lado in enumerate((1, -1) if mundo.cortos else (1,)):
                dec = np.broadcast_to(tiempo[:, None], (n, A)).copy()
                toca = np.zeros(va.shape, bool)
                if y.stop:
                    toca |= lado * va < -y.stop * u
                if y.objetivo:
                    toca |= lado * va > y.objetivo * u
                if y.movil:
                    toca |= (subio - va if lado > 0 else va - bajo) > y.movil * u
                if y.stop or y.movil:
                    dec = np.where(toca.any(axis=1), np.minimum(dec, toca.argmax(axis=1)), dec)
                x = dec + 1  # se ejecuta en la apertura siguiente
                abierta = x >= visto
                xs = np.minimum(x, Q - 1)
                precio = np.where(abierta, c[-1], np.take_along_axis(o, xs, axis=0))
                en = np.where(abierta, 9, sesion[xs])
                previo = entra
                for j in range(len(tramos)):
                    p = np.where(en == j, precio, cierres[j])
                    p = np.where(en < j, previo, p)
                    neto[e, z, :, :, j] = lado * (p - previo) / entra - medio * (en == j)
                    previo = p
                neto[e, z, :, :, 0] -= medio
                bruto[e, z] = lado * (previo - entra) / entra
                sale[e, z] = np.where(x < Q, np.take_along_axis(llega, xs, axis=0), x)
    return Resultados(np.nan_to_num(neto), np.nan_to_num(bruto), sale)


# ---------------------------------------------------------------- las cuentas en una sesión
def lotes(q: Caminos) -> np.ndarray:
    """Dólares por operación. Con tope: todos los cupos llenos usan el capital entero y nada más. Las libres, una suma fija."""
    noches = np.array([y.noches for y in SALIDAS])[q.salida]
    tope = np.array([t or 0 for t in TOPES])[q.tope]
    return np.where(tope > 0, CAPITAL / (np.maximum(tope, 1) * MERCADOS * (noches + 1)), POR_OPERACION)


def _monedas(fecha: str, n: int, u: Mundo) -> np.ndarray:
    """vela × moneda × activo. Depende solo de la fecha: se puede repetir."""
    rng = np.random.default_rng([SEMILLA, int(fecha.replace("-", ""))])
    p = 0.03 * 78 / u.velas  # tantas al día en un mercado de 24 horas como en uno de 6 y media
    x = rng.random((u.maximo, u.monedas, len(u.activos)))[:n]
    return np.where(x < p, 1, np.where(x > 1 - p, -1, 0)).astype(np.int8)


def sesion(m: Mercado, d: int, filas: list[np.ndarray], S: np.ndarray, q: Caminos, hasta: int | None = None, traidas: tuple[np.ndarray, ...] | None = None) -> dict:
    """Todas las cuentas en la sesión d. S: señal × tiempo × activo. `hasta`: última vela ya cerrada (en vivo).

    Cada sesión empieza con todos los cupos libres. Una salida que duerme N noches reparte su capital entre N+1 sesiones,
    así que lo abierto nunca pasa del capital; las libres no tienen ese límite y pueden entrar en cada vela. Devuelve, por cuenta, dólares por sesión (0, +1, +2), operaciones, máximo de
    operaciones abiertas a la vez en un mismo mercado y máximo de dinero en uso ese día.
    `traidas`: (vela en que sale, cuenta, activo) de lo que venía abierto; no quita cupos, pero cuenta en lo abierto y en el dinero
    en uso. Lo que sigue abierto al terminar vuelve en `duermen`."""
    f = filas[d]
    u = q.mundo
    n, N, A = len(f), len(q), len(u.activos)
    R = resultados(m, d, filas, u, hasta)
    ventana = np.array(list(u.horarios.values()))[q.horario]
    mio = np.array([[a in v for a in u.activos] for v in u.ambitos.values()])[q.ambito]
    tope = np.array([t or 10**6 for t in TOPES])[q.tope]
    cada = np.where(q.libre, 1, CADA)
    lote = lotes(q)
    alza, baja = _temporalidades(m)
    spy = np.sign(np.nan_to_num(m.x["zdia"][f, 0]))
    ok = np.isfinite(m.x["crudo"][f]) & np.isfinite(m.x["sigma"][f]) & (m.x["sigma"][f] > 0)
    es = q.moneda
    moneda = _monedas(m.fecha(f[0]), n, u)
    cual = np.arange(int(es.sum())) % u.monedas  # las monedas libres tiran la misma moneda que su gemela
    ultimo = n - 1 if hasta is None else min(n - 1, hasta - f[0])
    rapida = _sesion_blood(S[:, f], moneda, cual, q, u, R, ventana, mio, tope, cada, lote, alza[f], baja[f], spy, ok, ultimo, traidas)
    if rapida is not None:
        return rapida
    abiertas, espera = np.zeros((N, A), np.int16), np.zeros((N, A), np.int16)
    libera = np.zeros((n + 1, N, A), np.int16)
    usd, ops, bruto, junto, usado = np.zeros((N, 3)), np.zeros(N, int), np.zeros(N), np.zeros(N, int), np.zeros(N)
    ganadas, siguen = np.zeros(N, int), np.zeros(N, int)
    previas, suelta, duermen = np.zeros((N, A), np.int16), np.zeros((n + 1, N, A), np.int16), []
    if traidas is not None:
        x, j, a = traidas
        np.add.at(previas, (j, a), 1)
        np.add.at(suelta, (x[x < n], j[x < n], a[x < n]), 1)
        junto, usado = previas.max(axis=1).astype(int), previas.sum(axis=1) * lote
        np.add.at(siguen, j, x > ultimo)
        duermen.append((x[x >= n] - n, j[x >= n], a[x >= n]))
        previas -= suelta[:DESDE].sum(axis=0, dtype=np.int16)
    for i in range(DESDE, min(n - SIN_ENTRAR, ultimo)):
        abiertas -= libera[i]
        previas -= suelta[i]
        v = np.empty((N, A), np.int8)
        v[~es] = S[q.senal[~es], f[i]] * q.sentido[~es, None]
        v[es] = moneda[i][cual]
        quiere = ((v != 0) if u.cortos else (v > 0)) & mio & ok[i] & (abiertas < tope[:, None]) & (espera <= i) & ((ventana[:, 0] <= i) & (i < ventana[:, 1]))[:, None]
        quiere &= (q.filtro != 1)[:, None] | (np.where(v > 0, alza[f[i]], baja[f[i]]) >= temporalidades.A_FAVOR)
        quiere &= (q.filtro != 2)[:, None] | (v == spy[i])
        if not quiere.any():
            continue
        giro = np.roll(np.arange(A), -(i % A))  # si no alcanza para todos, el turno rota
        cupo = tope * MERCADOS - abiertas.sum(axis=1)
        w = quiere[:, giro]
        w &= np.cumsum(w, axis=1) <= cupo[:, None]
        entra = np.empty_like(w)
        entra[:, giro] = w
        j, a = np.nonzero(entra)
        z = (v[j, a] < 0).astype(int)
        e = q.salida[j]
        g = R.neto[e, z, i, a]
        np.add.at(usd, j, g * lote[j, None])
        np.add.at(bruto, j, R.bruto[e, z, i, a] * lote[j])
        np.add.at(ops, j, 1)
        np.add.at(ganadas, j, g.sum(axis=1) > 0)
        x = R.sale[e, z, i, a]
        dentro = x < n
        libera[x[dentro], j[dentro], a[dentro]] += 1
        np.add.at(siguen, j, x > ultimo)
        duermen.append((x[~dentro] - n, j[~dentro], a[~dentro]))
        abiertas[j, a] += 1
        espera[j, a] = i + cada[j]
        junto = np.maximum(junto, (abiertas + previas).max(axis=1))
        usado = np.maximum(usado, (abiertas + previas).sum(axis=1) * lote)
    return {"usd": usd, "ops": ops, "bruto": bruto, "junto": junto, "ganadas": ganadas, "siguen": siguen, "usado": usado,
            "duermen": tuple(np.concatenate(v) for v in zip(*duermen, strict=True)) if duermen else None}


def _sesion_blood(S: np.ndarray, moneda: np.ndarray, cual: np.ndarray, q: Caminos, u: Mundo, R: Resultados, ventana: np.ndarray, mio: np.ndarray,
                  tope: np.ndarray, cada: np.ndarray, lote: np.ndarray, alza: np.ndarray, baja: np.ndarray, spy: np.ndarray, ok: np.ndarray,
                  ultimo: int, traidas: tuple[np.ndarray, ...] | None) -> dict | None:
    """Lo mismo que el bucle de `sesion`, hecho por Blood cuenta por cuenta. None si Blood no está compilado."""
    if blood.biblioteca() is None:
        return None
    n, N, A = S.shape[1], len(q), S.shape[2]
    fila = q.senal.copy()
    fila[q.moneda] = len(S) + cual
    x, j, a = traidas if traidas is not None else (np.zeros(0, int),) * 3
    orden = np.argsort(j, kind="stable")
    corte = np.searchsorted(j[orden], np.arange(N + 1))
    cuenta = np.column_stack([fila, np.where(q.moneda, 1, q.sentido), ventana, q.filtro, q.salida, tope, cada, corte[:-1], corte[1:]])
    vela = ok + 2 * (alza >= temporalidades.A_FAVOR) + 4 * (baja >= temporalidades.A_FAVOR)
    r = blood.sesion([n, N, A, DESDE, min(n - SIN_ENTRAR, ultimo), ultimo, MERCADOS, u.cortos], cuenta, lote, mio,
                     np.concatenate([S, moneda.transpose(1, 0, 2)]), vela, spy, R.neto, R.bruto, R.sale, np.column_stack([x, a])[orden])
    if r is None:
        return None
    ent, usd, d = r
    viejas = x >= n
    return {"usd": usd[:, :3], "ops": ent[:, 0], "bruto": usd[:, 3], "junto": ent[:, 1], "ganadas": ent[:, 2], "siguen": ent[:, 3], "usado": usd[:, 4],
            "duermen": tuple(np.concatenate([v[viejas] - b, w - b]) for v, w, b in ((x, d[:, 1], n), (j, d[:, 2], 0), (a, d[:, 3], 0)))}


def correr(m: Mercado, dias: list[int], hasta: int | None = None, u: Mundo = BOLSA) -> dict[str, np.ndarray]:
    """Sesión × cuenta: dólares del día (con lo que siguió abierto de antes) y operaciones abiertas ese día. Los primeros dos
    días de `dias` no traen lo que venía de atrás; quien llama los descarta o empieza antes."""
    filas = [np.flatnonzero(m.dia == d) for d in range(m.dia[-1] + 1)]
    sen = senales(m, u)
    q = caminos(tuple(sen), u)
    S = np.stack(list(sen.values()))
    pos = {d: i for i, d in enumerate(dias)}
    out = {k: np.zeros((len(dias), len(q))) for k in ("usd", "ops", "bruto", "junto", "ganadas", "siguen", "usado")}
    traidas, ayer = None, None
    for d in dias:
        r = sesion(m, d, filas, S, q, hasta, traidas if ayer == d - 1 else None)
        traidas, ayer = r["duermen"], d
        for j in range(3):
            if d + j in pos:
                out["usd"][pos[d + j]] += r["usd"][:, j]
        for k in ("ops", "bruto", "junto", "ganadas", "siguen", "usado"):
            out[k][pos[d]] = r[k]
    return out


# ---------------------------------------------------------------- suerte o acierto
RONDA, MEJORES = 20, 0.01  # cada 20 sesiones, el 1 % mejor de cada grupo
MIN_OPS = 100


def sumas(usd: np.ndarray, spy: np.ndarray, ops: np.ndarray) -> np.ndarray:
    """Por cuenta, lo que hace falta para compararla con SPY: n, Σr, Σr², Σs, Σs², Σrs, operaciones. Se puede sumar entre tramos."""
    s = spy[:, None]
    uno = np.ones(usd.shape[1])
    return np.stack([len(usd) * uno, usd.sum(0), (usd**2).sum(0), s.sum() * uno, (s**2).sum() * uno, (usd * s).sum(0), ops.sum(0)])


def propio(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(t, beta): qué tan claro es lo que gana aparte de lo que le regala SPY."""
    n, r, r2, s, s2, rs, ops = x
    with np.errstate(invalid="ignore", divide="ignore"):
        vs = s2 - s * s / n
        beta = np.where(vs > 0, (rs - r * s / n) / vs, 0.0)
        alfa = (r - beta * s) / n
        resto = np.maximum(r2 - r * r / n - beta**2 * vs, 0) / np.maximum(n - 2, 1)
        t = np.where((ops >= MIN_OPS) & (resto > 0), alfa / np.sqrt(resto / n), -np.inf)
    return t, beta


def elegir(x: np.ndarray, moneda: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Las mejores hasta hoy entre los caminos y entre las monedas, y la beta de todas."""
    t, beta = propio(x)
    a = np.argsort(-np.where(moneda, -np.inf, t), kind="stable")[: max(1, round(MEJORES * (~moneda).sum()))]
    b = np.argsort(-np.where(moneda, t, -np.inf), kind="stable")[: max(1, round(MEJORES * moneda.sum()))]
    return a, b, beta


def caminata(usd: np.ndarray, spy: np.ndarray, ops: np.ndarray, moneda: np.ndarray, antes: np.ndarray) -> dict[str, np.ndarray]:
    """Cada RONDA sesiones elige con todo lo pasado (`antes` + lo ya corrido) y anota lo que las elegidas hacen después."""
    T = len(usd)
    out = {k: np.zeros(T) for k in ("elegidas", "propio", "monedas", "monedas_propio")}
    grupos, x = [], antes.copy()
    for i in range(0, T, RONDA):
        a, b, beta = elegir(x, moneda)
        h = slice(i, min(i + RONDA, T))
        out["elegidas"][h], out["monedas"][h] = usd[h][:, a].mean(1), usd[h][:, b].mean(1)
        out["propio"][h] = out["elegidas"][h] - beta[a].mean() * spy[h]
        out["monedas_propio"][h] = out["monedas"][h] - beta[b].mean() * spy[h]
        grupos.append(a)
        x = x + sumas(usd[h], spy[h], ops[h])
    return out | {"grupos": np.array(grupos)}


# ---------------------------------------------------------------- el porqué: ¿pasó lo que esperaba del gráfico?
PLAZOS = {"30 min": 6, "2 h": 24, "cierre": None}


def casos(m: Mercado, d: int, filas: list[np.ndarray], S: np.ndarray, hasta: int | None = None, u: Mundo = BOLSA) -> tuple[np.ndarray, np.ndarray]:
    """La primera vez del día que cada lectura habla de cada activo (mil cuentas en la misma vela son un solo caso).

    Devuelve la vela en que habló [señal, lado, activo] (−1 si no habló) y cuánto se movió después hacia donde decía, aparte
    de lo que se movió la bolsa, en pb y sin costos [señal, lado, activo, plazo]. En vivo, un plazo que no ha vencido no cuenta."""
    f = filas[d]
    n, A = len(f), len(u.activos)
    o = np.vstack([m.x["o"][f], m.x["c"][f[-1]][None]])
    vela = np.full((len(S), 2, A), -1)
    pasa = np.full((len(S), 2, A, len(PLAZOS)), np.nan)
    ok = np.isfinite(m.x["crudo"][f]) & np.isfinite(m.x["sigma"][f])
    a = np.arange(A)
    visto = n - 1 if hasta is None else hasta - f[0]
    for z, lado in enumerate((1, -1)):  # avisar de una baja sirve aunque no se pueda apostar a ella
        h = (S[:, f] == lado) & ok
        h[:, :DESDE] = h[:, n - SIN_ENTRAR :] = False
        hay, i = h.any(axis=1), h.argmax(axis=1)
        vela[:, z] = np.where(hay, i, -1)
        for j, y in enumerate(PLAZOS.values()):
            fin = np.full(i.shape, n - 1) if y is None else np.minimum(i + 1 + y, n - 1)
            va = o[fin, a] / o[i + 1, a] - 1
            va = va - np.where(a == 0, 0.0, m.x["beta"][f[0]]) * (o[fin, 0] / o[i + 1, 0] - 1)
            pasa[:, z, :, j] = np.where(hay & (fin <= visto), 1e4 * lado * va, np.nan)
    return vela, pasa


def por_sesion(pasa: np.ndarray) -> np.ndarray:
    """De los casos de una sesión a [señal, lado, plazo, (casos, aciertos, suma de pb)]."""
    v = np.isfinite(pasa)
    return np.stack([v.sum(axis=2), (np.nan_to_num(pasa) > 0).sum(axis=2), np.nansum(pasa, axis=2)], axis=-1).astype(np.float32)
