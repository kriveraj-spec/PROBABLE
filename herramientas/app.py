"""La app de PROBABLE en tu navegador, conectada al mercado. Solo lee: no manda órdenes.

    uv run python -m herramientas.app                      # la abre en http://127.0.0.1:8765 (o doble clic en herramientas/app.cmd)
    uv run python -m herramientas.app exportar CARPETA     # una foto fija para publicarla (sin velas si no hay claves)

La página está en `app/`. Las velas y el último precio vienen de Alpaca con las claves de `.env`, que nunca salen del servidor.
La mente se vuelve a leer de GitHub cada 5 minutos. Solo atiende a este equipo."""

from __future__ import annotations

import json
import os
import shutil
import sys
import threading
import time
import webbrowser
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pandas as pd

from herramientas import mente as hm
from probable import interfaz, mente
from probable.dias import UNIVERSO

RAIZ = Path(__file__).resolve().parents[1]
APP = RAIZ / "app"
PUERTO = 8765
CADA_MENTE, CADA_VELAS, CADA_PRECIO = 300, 60, 5  # segundos
TIPOS = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json"}


def leer_mente() -> mente.Saber:
    d = hm._estado_git()
    try:
        s = mente.conocer(RAIZ, d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    hm.sentir(s)
    return s


class Mercado:
    """Velas y precio de Alpaca. SIP hasta hace 16 minutos (lo que permite el plan gratis) e IEX para lo último."""

    def __init__(self) -> None:
        from alpaca.data.historical import StockHistoricalDataClient
        self.cli = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])

    def velas(self, a: str, plazo: str, ahora: datetime) -> list[list]:
        from alpaca.data.enums import Adjustment, DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        corta = plazo in interfaz.MARCOS
        marco = TimeFrame(15, TimeFrameUnit.Minute) if corta else TimeFrame.Day
        corte = ahora - timedelta(minutes=16)

        def pedir(ini: datetime, fin: datetime, feed: DataFeed) -> pd.DataFrame:
            b = self.cli.get_stock_bars(StockBarsRequest(symbol_or_symbols=a, timeframe=marco, start=ini, end=fin, feed=feed,
                                                         adjustment=Adjustment.ALL)).data.get(a, [])
            return pd.DataFrame([{"timestamp": x.timestamp, "fecha": x.timestamp.astimezone(mente.NY).date(), "open": x.open, "high": x.high,
                                  "low": x.low, "close": x.close, "volume": x.volume} for x in b])
        d = pedir(interfaz.desde(plazo, ahora), corte, DataFeed.SIP)
        if corta and len(d):  # las velas que el plan gratis aún no da en SIP
            nuevas = pedir(d.timestamp.iloc[-1] + timedelta(minutes=15), ahora, DataFeed.IEX)
            d = pd.concat([d, nuevas], ignore_index=True) if len(nuevas) else d
        return interfaz.velas(d, interfaz.MARCOS.get(plazo))

    def precio(self, a: str) -> dict:
        from alpaca.data.enums import DataFeed
        from alpaca.data.requests import StockLatestTradeRequest
        t = self.cli.get_stock_latest_trade(StockLatestTradeRequest(symbol_or_symbols=a, feed=DataFeed.IEX))[a]
        return {"precio": float(t.price), "hora": t.timestamp.isoformat()}


class Central:
    """Guarda lo último de la mente y del mercado para no pedirlo de más."""

    def __init__(self, mercado: Mercado | None, saber=leer_mente) -> None:
        self.mercado, self._leer = mercado, saber
        self.s, self.visto = saber(), time.monotonic()
        self.guardado: dict[tuple, tuple[float, object]] = {}
        self.candado = threading.Lock()

    def refrescar(self) -> None:
        self.s, self.visto = self._leer(), time.monotonic()

    def cuidar(self) -> None:
        while True:
            time.sleep(CADA_MENTE)
            try:
                self.refrescar()
            except Exception as e:  # noqa: BLE001 - se queda con lo último leído y la página dice de cuándo es
                print(f"No pude releer la mente: {e}")

    def _una_vez(self, clave: tuple, vida: float, hacer):
        with self.candado:
            x = self.guardado.get(clave)
        if x and time.monotonic() - x[0] < vida:
            return x[1]
        v = hacer()
        with self.candado:
            self.guardado[clave] = (time.monotonic(), v)
        return v

    def datos(self) -> dict:
        return self._una_vez(("datos", self.visto), 60, lambda: interfaz.estado(self.s, datetime.now(UTC))) | {
            "vivo": True, "mercado": self.mercado is not None}

    def velas(self, a: str, plazo: str) -> list[list]:
        return self._una_vez(("velas", a, plazo), CADA_VELAS, lambda: self.mercado.velas(a, plazo, datetime.now(UTC)))

    def precio(self, a: str) -> dict:
        return self._una_vez(("precio", a), CADA_PRECIO, lambda: self.mercado.precio(a))

    def preguntar(self, q: str) -> dict:
        r = mente.responder(self.s, q[:500], datetime.now(UTC))
        return {k: r[k] for k in ("respuesta", "confianza", "evidencia")}


def atender(central: Central, puerto: int = PUERTO) -> ThreadingHTTPServer:
    class Pedido(BaseHTTPRequestHandler):
        def _dar(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", f"{tipo}; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(cuerpo)

        def _json(self, x: object, codigo: int = 200) -> None:
            self._dar(codigo, json.dumps(x, ensure_ascii=False).encode(), "application/json")

        def do_GET(self) -> None:
            n = self.server.server_address[1]
            if self.headers.get("Host") not in (f"127.0.0.1:{n}", f"localhost:{n}"):  # otra página no puede leerla con un nombre de dominio prestado
                return self._json({"error": "solo este equipo"}, 403)
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            a, partes = q.get("a", ""), u.path.strip("/").split("/")
            try:
                if u.path == "/datos.json":
                    return self._json(central.datos())
                if partes[0] == "velas" and len(partes) == 2:
                    a = partes[1].removesuffix(".json")
                if partes[0] in ("velas", "precio"):
                    if a not in UNIVERSO:
                        return self._json({"error": "no sigo ese activo"}, 404)
                    if central.mercado is None:
                        return self._json({"error": "faltan las claves de Alpaca en .env"}, 503)
                    return self._json(central.precio(a) if partes[0] == "precio" else central.velas(a, q.get("plazo", "D")))
                if u.path == "/preguntar":
                    return self._json(central.preguntar(q.get("q", "")))
            except Exception as e:  # noqa: BLE001 - la página muestra que falló y sigue con lo que tiene
                print(f"{u.path}: {type(e).__name__}: {e}")
                return self._json({"error": "no pude leer esa fuente ahora"}, 502)
            f = APP / (partes[0] or "index.html")
            if len(partes) == 1 and f.is_file() and f.suffix in TIPOS:
                return self._dar(200, f.read_bytes(), TIPOS[f.suffix])
            return self._json({"error": "no existe"}, 404)

        def log_message(self, *_: object) -> None:
            pass

    return ThreadingHTTPServer(("127.0.0.1", puerto), Pedido)


def exportar(carpeta: Path, central: Central) -> int:
    """Foto fija: la página, lo que piensa la mente y, si hay claves, las velas diarias. Los precios tienen licencia: la carpeta
    no va a Git."""
    (carpeta / "velas").mkdir(parents=True, exist_ok=True)
    for f in APP.iterdir():
        if f.suffix in TIPOS:
            shutil.copy(f, carpeta / f.name)
    d = central.datos() | {"vivo": False}
    (carpeta / "datos.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    if central.mercado:
        for x in d["activos"]:
            (carpeta / "velas" / f"{x['a']}.json").write_text(json.dumps(central.velas(x["a"], "D")), encoding="utf-8")
    return len(d["activos"])


def main() -> None:
    from dotenv import load_dotenv
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(RAIZ / ".env")
    hay = os.getenv("ALPACA_API_KEY") and os.getenv("ALPACA_SECRET_KEY")
    if not hay:
        print("Sin claves de Alpaca en .env: la app abre, pero sin velas ni precio en vivo.")
    print("Leyendo la mente de PROBABLE…")
    central = Central(Mercado() if hay else None)
    if sys.argv[1:2] == ["exportar"]:
        print(f"{exportar(Path(sys.argv[2]), central)} activos exportados.")
        return
    threading.Thread(target=central.cuidar, daemon=True).start()
    servidor = atender(central)
    url = f"http://127.0.0.1:{PUERTO}"
    print(f"PROBABLE está en {url}. Para cerrarla: Ctrl+C.")
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
