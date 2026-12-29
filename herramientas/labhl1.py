"""LAB-HL1, paso previo: ¿cuánta historia gratis da Hyperliquid por cuenta? Solo cobertura; no mira ni imprime ganancias.

Uso: uv run python -m herramientas.labhl1 CARPETA_DATOS"""

from __future__ import annotations

import json
import random
import sys
import time
import urllib.error
import urllib.request

import pandas as pd

INFO = "https://api.hyperliquid.xyz/info"
TABLA = "https://stats-data.hyperliquid.xyz/Mainnet/{}"
SELLO = pd.Timestamp("2025-01-01")


def pedir(url: str, cuerpo: dict | None = None):
    for i in range(5):
        try:
            r = urllib.request.Request(url, json.dumps(cuerpo).encode() if cuerpo else None, {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=90) as f:
                return json.loads(f.read())
        except (urllib.error.URLError, TimeoutError):
            if i == 4:
                raise
            time.sleep(10 * (i + 1))
    return None


def dia(ms: float) -> pd.Timestamp:
    return pd.Timestamp(ms, unit="ms")


def cuentas(filas: list[dict], n: int) -> None:
    antes, tope, vacias, puntos, inicio = 0, 0, 0, [], []
    for f in random.Random(1).sample(filas, n):
        x = f["ethAddress"]
        v = pedir(INFO, {"type": "userFillsByTime", "user": x, "startTime": 0})
        h = dict(pedir(INFO, {"type": "portfolio", "user": x})).get("allTime", {}).get("accountValueHistory", [])
        vacias += not v
        if v:
            t = min(k["time"] for k in v)
            inicio.append(dia(t))
            antes += dia(t) < SELLO
            tope += len(v) >= 2000
        if h:
            puntos.append((dia(h[0][0]), len(h), sum(dia(k[0]) < SELLO for k in h)))
        time.sleep(1.2)
    print(f"datos cuentas: {n} al azar; con operaciones visibles antes de 2025: {antes}; sin ninguna: {vacias}; con 2.000 o más: {tope}")
    print("datos primera operación visible por trimestre:", pd.Series(inicio).dt.to_period("Q").value_counts().sort_index().to_dict() if inicio else {})
    p = pd.DataFrame(puntos, columns=["desde", "puntos", "antes"])
    print("datos curva de cuenta: desde", p.desde.dt.to_period("Q").value_counts().sort_index().to_dict(), "mediana de puntos", p.puntos.median(), "mediana antes de 2025", p.antes.median())


def bovedas(n: int) -> None:
    v = pedir(TABLA.format("vaults"))
    print("datos bóvedas", len(v), "campos", sorted(v[0]), sorted(v[0]["summary"]))
    t = pd.DataFrame([k["summary"] for k in v])
    t["nace"] = pd.to_datetime(t.createTimeMillis, unit="ms")
    print("datos bóvedas nacidas por trimestre hasta 2024:", t[t.nace < SELLO].groupby(t.nace.dt.to_period("Q")).isClosed.agg(["size", "sum"]).to_dict("index"))
    viejas = t[t.nace < SELLO]
    for cerrada, g in viejas.groupby("isClosed"):
        filas = []
        for x in g.vaultAddress.sample(min(n, len(g)), random_state=1):
            d = pedir(INFO, {"type": "vaultDetails", "vaultAddress": x})
            if d:
                h = dict(d["portfolio"])["allTime"]["pnlHistory"]
                filas.append((len(h), sum(dia(k[0]) < SELLO for k in h), pd.Series([k[0] for k in h]).diff().median() / 864e5))
            time.sleep(1.2)
        q = pd.DataFrame(filas, columns=["puntos", "antes", "paso"])
        print("datos bóvedas", "cerradas" if cerrada else "abiertas", len(g), "miradas", len(q), "mediana puntos", q.puntos.median(), "antes de 2025", q.antes.median(), "días entre puntos", round(q.paso.median(), 1))


def main(_: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filas = pedir(TABLA.format("leaderboard"))["leaderboardRows"]
    print("datos tabla de cuentas", len(filas), "campos", sorted(filas[0]), flush=True)
    cuentas(filas, 100)
    sys.stdout.flush()
    bovedas(40)


if __name__ == "__main__":
    main(sys.argv[1])
