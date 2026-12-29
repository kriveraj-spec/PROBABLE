"""Operar en todos los mercados a la vez, con muchas operaciones abiertas en cada uno (LAB-TM1). Funciones puras.

Pedido de Rivera (28-dic-2026): «quiero que esté en todo lado, en todos los mercados o memecoins o coins», «no te quedes por
una operación en cada vaina, siempre metiéndole». Dos partes por activo:

- **presencia**: una compra que se queda, para estar siempre en todos los mercados;
- **lecturas**: cuatro formas de leer el gráfico, a plazo corto y largo. Cada una puede tener hasta `POR_LECTURA` operaciones
  abiertas. Cada operación nace con su porqué, su objetivo, su freno y su plazo, escritos antes de saber qué pasa.

«moneda» es el control: entra al azar con las mismas salidas y no manda órdenes. Solo compras: Alpaca no deja vender en corto
cripto. Una operación no se abre si su objetivo no llega a `VECES_COSTO` veces lo que cuesta entrar y salir."""

from __future__ import annotations

import zlib
from collections import defaultdict

import numpy as np
import pandas as pd

from probable import cuentas

# Parte del dinero por mercado. Redonda y fijada antes de ver resultados: las memecoins pesan poco porque se mueven mucho.
PARTES = {"EE. UU.": 0.25, "empresas": 0.15, "países": 0.15, "materias primas": 0.12, "bonos": 0.08, "monedas": 0.05,
          "coins": 0.15, "memecoins": 0.05}
BOLSA = {
    "EE. UU.": ("SPY", "QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "XLV"),
    "empresas": ("NVDA", "AAPL", "MSFT", "AMZN", "META", "GOOGL", "TSLA", "AMD", "PLTR", "COIN", "MSTR", "JPM"),
    "países": ("EFA", "EEM", "EWJ", "EWZ", "FXI", "INDA", "EWW", "EWG", "EPU"),
    "materias primas": ("GLD", "SLV", "CPER", "USO", "UNG", "DBA", "FCX", "SCCO"),
    "bonos": ("TLT", "IEF", "HYG"),
    "monedas": ("UUP", "FXE", "FXY", "FXB"),
}
MEMES = {"DOGE", "SHIB", "PEPE", "BONK", "WIF", "TRUMP", "FLOKI", "FARTCOIN", "PENGU", "MOG", "POPCAT", "BRETT"}
ESTABLES = {"USDC", "USDT", "USDG", "DAI", "PYUSD", "USDP", "TUSD", "EURC", "PAXG", "XAUT"}  # atadas al dólar, al euro o al oro
# Puntos básicos por lado si no hay medida: comisión (25 en cripto, el primer escalón de Alpaca) más media diferencia
# entre compra y venta. `calibraciones/mercados.json` los reemplaza por los medidos.
COMISION_CRIPTO = 25.0
COSTO_PB = {"EE. UU.": 2.0, "empresas": 2.0, "países": 4.0, "materias primas": 4.0, "bonos": 2.0, "monedas": 5.0,
            "coins": 35.0, "memecoins": 45.0}

PRESENCIA, TOPE = 0.35, 0.95  # parte del dinero siempre puesta / tope de lo invertido, sin deuda
ENTRADA_CRIPTO = 12.0  # US$ por entrada del gráfico en coins y memecoins: lo eligió Rivera el 29-dic-2026 (LAB-TM2: ahí se iba el dinero en costos)
NORMALES = 8  # operaciones con las que un activo usa su parte entera
PLAZOS = {"corta": 13, "larga": 65}  # velas de 30 min: 1 y 5 sesiones de bolsa; 6,5 y 32 horas en cripto
LECTURAS = ("tendencia", "ruptura", "rebote", "retroceso")
POR_LECTURA = 3
VOL, HISTORIA = 130, 400  # velas para medir lo normal / las que hacen falta para leer
OBJETIVO, FRENO, VENCE = 1.5, 1.0, 2  # en movimientos normales del plazo / plazos
VECES_COSTO = 3.0
AZAR = 0.03  # por vela y plazo
SALTO = 0.25  # en una vela de 30 minutos; TRUMP «cayó» 42 % de golpe el 29-dic-2026 y su freno quedó a 30 %
LEJOS = 0.03  # si la vela y la cotización de ahora distan más que esto, la vela no sirve para entrar
RELLENO = "SPY"  # adónde va el dinero que ninguna operación usa: "SPY" o "mejores" (LAB-TM2 eligió)
MEJORES = 10  # con "mejores": tantos fondos y empresas, un décimo del dinero libre cada uno
LLENO = 0.99  # con el relleno puesto, las coins entran de noche con lo que queda en efectivo, hasta aquí
MUEVE = 0.01  # parte del dinero que tiene que sobrar o faltar para mover el relleno: así no se paga por migajas
PORQUE = {"tendencia": "la media rápida va sobre la lenta y el precio sobre las dos",
          "ruptura": "rompió su máximo reciente", "rebote": "cayó mucho más de lo normal y ya giró hacia arriba",
          "retroceso": "viene subiendo, descansó y volvió a girar hacia arriba", "moneda": "control: entró al azar"}


def es_cripto(s: str) -> bool:
    return "/" in s


def universo(cripto: list[str]) -> dict[str, str]:
    """Símbolo → mercado. `cripto`: pares que Alpaca deja operar hoy; solo contra dólares y sin las atadas a otra cosa."""
    out = {s: g for g, ss in BOLSA.items() for s in ss}
    for s in sorted(cripto):
        base, _, contra = s.partition("/")
        if contra == "USD" and base not in ESTABLES:
            out[s] = "memecoins" if base in MEMES else "coins"
    return out


def costo(s: str, grupo: str, medido: dict | None = None) -> float:
    """Por lado, en fracción."""
    m = ((medido or {}).get(s) or {}).get("media_dif_pb")
    if m is None:
        return COSTO_PB[grupo] * 1e-4
    return (max(m, 0.5) + (COMISION_CRIPTO if es_cripto(s) else 0.5)) * 1e-4


def comision(s: str) -> float:
    """Por lado, en fracción, sobre un precio de verdad: el llenado ya trae dentro la diferencia entre compra y venta."""
    return (COMISION_CRIPTO if es_cripto(s) else 0.5) * 1e-4


def velas_rotas(cierre: np.ndarray) -> bool:
    """¿Hay un salto de `SALTO` o más en una sola vela de las que miden lo normal? Las lecturas y el freno salen absurdos."""
    c = cierre[-VOL - 1:]
    return bool((np.abs(np.diff(np.log(c))) > SALTO).any())


# ---------------------------------------------------------------- lo que dice el gráfico
def _media(c: pd.Series, n: int) -> np.ndarray:
    return c.rolling(n).mean().to_numpy()


def leer(alto: np.ndarray, cierre: np.ndarray, n: int) -> dict:
    """Todas las lecturas a la vez, para cada vela ya cerrada. La fila t no usa nada posterior a t."""
    s, h = pd.Series(cierre), pd.Series(alto)
    r = np.log(s / s.shift(1))
    normal = (r.rolling(VOL).std() * np.sqrt(n)).to_numpy()  # lo que recorre en un plazo
    rapida, lenta, larga = _media(s, max(n // 2, 3)), _media(s, n), _media(s, 4 * n)
    previo, atras = h.shift(1).to_numpy(), pd.Series(larga).shift(n).to_numpy()
    tope = h.shift(1).rolling(n).max().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        z = np.log(cierre / lenta) / normal
        gira = cierre > previo
        sube = (cierre > larga) & (larga > atras)
        entra = {"tendencia": (cierre > rapida) & (rapida > lenta) & (lenta > larga),
                 "ruptura": cierre > tope,
                 "rebote": (pd.Series(z).shift(1).to_numpy() < -1.0) & gira,
                 "retroceso": sube & (pd.Series(cierre < lenta).shift(1, fill_value=False).to_numpy()) & gira}
        nunca = np.zeros(len(cierre), bool)
        sale = {"tendencia": rapida < lenta, "ruptura": cierre < lenta, "rebote": z > 0, "retroceso": cierre < larga, "moneda": nunca}
    return {"normal": normal, "entra": entra, "sale": sale}


def salida(op: dict, precio: float, velas: int, rota: bool) -> str | None:
    """Por qué se cierra ahora, o None si sigue."""
    if precio >= op["objetivo"]:
        return "llegó a su objetivo"
    if precio <= op["freno"]:
        return "tocó su freno"
    if velas >= op["vence"]:
        return "se le acabó el plazo"
    return "el gráfico dejó de darle la razón" if rota else None


def niveles(precio: float, normal: float) -> tuple[float, float]:
    return precio * float(np.exp(OBJETIVO * normal)), precio * float(np.exp(-FRENO * normal))


def paga(normal: float, lado: float) -> bool:
    """¿El objetivo da para cubrir varias veces el costo de entrar y salir?"""
    return bool(np.isfinite(normal)) and normal > 0 and np.exp(OBJETIVO * normal) - 1 >= VECES_COSTO * 2 * lado


def moneda(s: str, plazo: str, vela: str) -> bool:
    return zlib.crc32(f"{s}|{plazo}|{vela}".encode()) / 2**32 < AZAR


# ---------------------------------------------------------------- cuánto poner
def razon(lectura: str, plazo: str) -> str:
    return f"{lectura} {plazo}"


def memoria(ops: list[dict]) -> dict:
    """Lo que enseñó cada razón, en general y en cada mercado, con las operaciones cerradas. Un día vale una observación."""
    m: dict = {}
    for o in sorted((o for o in ops if o.get("neto_pb") is not None and o.get("plazo")), key=lambda o: o["cerrada"]):
        cuentas.cerrar_memoria(m, o["cerrada"][:10])
        cuentas.recordar(m, razon(o["lectura"], o["plazo"]), o["grupo"], o["cerrada"][:10], o["neto_pb"], o["neto_pb"] > 0)
    if m:
        cuentas.cerrar_memoria(m, "9999")
    return m


def confianza(mem: dict, lectura: str, plazo: str, grupo: str, inclina: int) -> float:
    """Tamaño relativo: más si esa razón viene ganando en ese mercado, menos si pierde o si el cerebro ve lo contrario."""
    e = cuentas.esperado(mem, razon(lectura, plazo), grupo)
    por_memoria = float(np.clip(1 + (e - cuentas.PREVIA_PB) / 20, 0.25, 1.75))
    return por_memoria * {1: 1.25, 0: 1.0, -1: 0.5}[inclina]


def porcion(grupo: str, uni: dict[str, str], capital: float) -> float:
    """Dólares que le tocan a un activo de ese mercado. Si un mercado no tiene activos, su parte queda en efectivo."""
    return capital * PARTES[grupo] / sum(g == grupo for g in uni.values())


def monto(lectura: str, grupo: str, uni: dict[str, str], capital: float) -> float:
    p = porcion(grupo, uni, capital)
    return p * PRESENCIA if lectura == "presencia" else p * (TOPE - PRESENCIA) / NORMALES


# ---------------------------------------------------------------- el dinero que nadie usa
def fuerza(alto: np.ndarray, cierre: np.ndarray) -> float | None:
    """Cuánto le saca el precio a su media larga, en movimientos normales. None si no viene subiendo a plazo largo."""
    n = PLAZOS["larga"]
    if len(cierre) < HISTORIA:
        return None
    x = leer(alto, cierre, n)
    f = float(np.log(cierre[-1] / cierre[-4 * n:].mean()) / x["normal"][-1])
    return f if x["entra"]["tendencia"][-1] and np.isfinite(f) else None


def destinos(fuerzas: dict[str, float | None], relleno: str = RELLENO) -> dict[str, float]:
    """Símbolo → parte del dinero libre. Lo que no encuentra un activo subiendo va a SPY."""
    if relleno == "SPY":
        return {"SPY": 1.0}
    suben = sorted((s for s, f in fuerzas.items() if f is not None), key=lambda s: -fuerzas[s])[:MEJORES]
    out = {s: 1 / MEJORES for s in suben}
    if len(suben) < MEJORES:
        out["SPY"] = out.get("SPY", 0.0) + 1 - len(suben) / MEJORES
    return out


def partir(o: dict, q: float, nuevo: str) -> dict:
    """Separa `q` de una operación en otra igual, para poder cerrar solo esa parte."""
    parte = q / o["cantidad"]
    sale = o | {"id": nuevo, "cantidad": q, "usd_entrada": round(o["usd_entrada"] * parte, 2)}
    o |= {"cantidad": o["cantidad"] - q, "usd_entrada": round(o["usd_entrada"] * (1 - parte), 2)}
    return sale


# ---------------------------------------------------------------- historia: la misma regla, vela por vela
def simular(entra: np.ndarray, rota: np.ndarray, normal: np.ndarray, cierre: np.ndarray, ejecuta: np.ndarray, n: int,
            lado: float) -> list[tuple[int, int, float]]:
    """(vela de entrada, vela de salida, ganancia neta). Se decide con la vela cerrada t y se compra o vende a `ejecuta[t]`,
    un precio posterior. Lo que siga abierto al final se cierra ahí."""
    abiertas: list[tuple[int, dict]] = []
    hechas, ultima, fin = [], -(10**9), len(cierre) - 2
    posible = entra & np.isfinite(normal) & np.isfinite(ejecuta)
    for t in range(len(cierre) - 1):
        if abiertas:
            sigue = []
            for t0, op in abiertas:
                if t == fin or salida(op, cierre[t], t - t0, bool(rota[t])):
                    hechas.append((t0, t, ejecuta[t] / op["precio"] * (1 - lado) / (1 + lado) - 1))
                else:
                    sigue.append((t0, op))
            abiertas = sigue
        if posible[t] and t < fin and len(abiertas) < POR_LECTURA and t - ultima >= n // 2 and paga(normal[t], lado):
            obj, fre = niveles(ejecuta[t], normal[t])
            abiertas.append((t, {"precio": ejecuta[t], "objetivo": obj, "freno": fre, "vence": VENCE * n}))
            ultima = t
    return hechas


# ---------------------------------------------------------------- el libro
def abiertas(ops: list[dict], reales: bool = True) -> list[dict]:
    return [o for o in ops if o.get("cerrada") is None and (not reales or not o.get("control"))]


def en_libro(ops: list[dict]) -> dict[str, float]:
    q: dict[str, float] = defaultdict(float)
    for o in abiertas(ops):
        q[o["simbolo"]] += o["cantidad"]
    return dict(q)


def conciliar(ops: list[dict], cuenta: dict[str, float], tolerancia: float = 0.01) -> tuple[list[str], dict[str, float]]:
    """La cuenta manda. Si tiene menos que el libro, las operaciones de ese activo se achican en proporción (la comisión de
    cripto se cobra en la moneda, por eso pasa siempre un poco). Si tiene más, devuelve lo que sobra para venderlo."""
    avisos, sobra, libro = [], {}, en_libro(ops)
    for s in sorted(set(libro) | set(cuenta)):
        hay, debe = max(cuenta.get(s, 0.0), 0.0), libro.get(s, 0.0)
        if hay < debe:
            for o in abiertas(ops):
                if o["simbolo"] == s:
                    o["cantidad"] *= hay / debe
                    if not hay:
                        o |= {"cerrada": o["abierta"], "por_que_cerro": "no llegó a la cuenta", "anulada": True}
            if hay < debe * (1 - tolerancia):
                avisos.append(f"{s}: la cuenta tiene menos que mi libro; ajusté el libro")
        elif hay > debe * (1 + tolerancia) + 1e-9:
            sobra[s] = hay - debe
            avisos.append(f"{s}: la cuenta tiene más que mi libro; vendo lo que sobra")
    return avisos, sobra


def cerrar(o: dict, precio: float, hora: str, motivo: str, lado: float) -> None:
    """`lado`: costo supuesto para el control, que no manda órdenes. Las de verdad pagan solo la comisión."""
    o |= {"cerrada": hora, "precio_salida": precio, "por_que_cerro": motivo}
    calificar(o, lado if o.get("control") else comision(o["simbolo"]))


def calificar(o: dict, lado: float) -> None:
    neto = o["precio_salida"] / o["precio"] * (1 - lado) / (1 + lado) - 1
    o |= {"neto_pb": round(1e4 * neto, 1), "usd": round(neto * o["precio"] * o["cantidad"], 4)}
