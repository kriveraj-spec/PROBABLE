"""LAB-45: eventos del calendario del mercado (vencimiento de opciones y feriados) — protocolo en
investigacion/LAB45.md. Uso: uv run python -m herramientas.lab45 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from probable import intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB45_resultados.md"
INDICES = ("SPY", "QQQ", "IWM", "DIA")
INICIO, FIN = "2016-01-01", "2025-01-01"
REPLICAS, SEMILLA = 10000, 20261213
HIPOTESIS = {  # nombre: (signo esperado frente al resto de días, descripción)
    "semana_vencimiento": (1, "semana del vencimiento mensual de opciones (lunes a viernes)"),
    "semana_siguiente": (-1, "semana siguiente al vencimiento"),
    "vispera_feriado": (1, "sesión anterior a un feriado de bolsa entre semana"),
}


def sesiones(desde: str = "2015-12-01", hasta: str = "2025-01-31") -> list[date]:
    import pandas_market_calendars as mcal
    return [d.date() for d in mcal.get_calendar("XNYS").schedule(desde, hasta).index]


def marcas(ses: list[date]) -> pd.DataFrame:
    """Para cada sesión: ¿semana de vencimiento?, ¿semana siguiente?, ¿víspera de feriado entre semana?"""
    s = set(ses)
    venc = set()
    for y in range(2015, 2026):
        for m in range(1, 13):
            d = date(y, m, 15)
            d += timedelta(days=(4 - d.weekday()) % 7)  # tercer viernes: primer viernes desde el día 15
            while d not in s and d.month == m and d > date(y, m, 1):  # feriado (Viernes Santo): sesión anterior
                d -= timedelta(days=1)
            if d in s:
                venc.add(d)
    lunes = {v - timedelta(days=v.weekday()) for v in venc}
    filas = []
    for i, d in enumerate(ses):
        semana = d - timedelta(days=d.weekday())
        siguiente = d + timedelta(days=1)
        while siguiente.weekday() >= 5:
            siguiente += timedelta(days=1)
        filas.append({"fecha": d, "semana_vencimiento": semana in lunes,
                      "semana_siguiente": (semana - timedelta(days=7)) in lunes,
                      "vispera_feriado": siguiente not in s and i + 1 < len(ses)})
    return pd.DataFrame(filas)


def cierres(barras: pd.DataFrame) -> pd.Series:
    s = intradia.sesion(barras).sort_values("inicio")
    c = s.groupby("fecha").close.last()
    c.index = [d.date() for d in pd.to_datetime(c.index)]
    return c


def probar(r: pd.Series, marca: pd.Series, signo: int) -> dict:
    """Diferencia de medias diarias (evento − resto) en la dirección esperada; bootstrap de dos muestras, unilateral."""
    ev, resto = r[marca].to_numpy(), r[~marca].to_numpy()
    dif = signo * (ev.mean() - resto.mean())
    rng = np.random.default_rng(SEMILLA)
    be = ev[rng.integers(0, len(ev), (REPLICAS, len(ev)))].mean(1)
    br = resto[rng.integers(0, len(resto), (REPLICAS, len(resto)))].mean(1)
    return {"n": len(ev), "evento_pb": 1e4 * ev.mean(), "resto_pb": 1e4 * resto.mean(), "dif_pb": 1e4 * dif,
            "p": float(np.mean(signo * (be - br) <= 0)), "sube_%": 100 * float((ev > 0).mean())}


def holm(ps: dict[str, float], alfa: float = 0.05) -> dict[str, bool]:
    orden, pasa, k = sorted(ps, key=ps.get), {}, len(ps)
    seguir = True
    for i, h in enumerate(orden):
        seguir = seguir and ps[h] < alfa / (k - i)
        pasa[h] = seguir
    return pasa


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in INDICES:
            cc[b.symbol.iloc[0]] = cierres(b)
    r = pd.DataFrame(cc).sort_index().pct_change().mean(axis=1)
    r = r[(r.index >= date.fromisoformat(INICIO)) & (r.index < date.fromisoformat(FIN))].dropna()
    m = marcas(sesiones()).set_index("fecha").reindex(r.index).fillna(False).astype(bool)
    res = {h: probar(r, m[h], s) for h, (s, _) in HIPOTESIS.items()}
    pasa = holm({h: x["p"] for h, x in res.items()})
    bloques = (("2016–19", "2016-01-01", "2020-01-01"), ("2020–21", "2020-01-01", "2022-01-01"),
               ("2022–24", "2022-01-01", "2025-01-01"))
    texto = ["# LAB-45 · resultados", "",
             "Generado por `herramientas/lab45.py` con el protocolo de `investigacion/LAB45.md` (fusionado antes de la corrida).",
             f"Media diaria de SPY, QQQ, IWM y DIA, {len(r)} sesiones 2016–2024. Holm sobre las 3 hipótesis.", "",
             "| hipótesis | días | media evento (pb) | resto (pb) | diferencia esperada (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |",
             "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for h, x in res.items():
        por = []
        for _, i, f in bloques:
            sel = (r.index >= date.fromisoformat(i)) & (r.index < date.fromisoformat(f))
            rb, mb = r[sel], m.loc[sel, h]
            por.append(f"{1e4 * HIPOTESIS[h][0] * (rb[mb].mean() - rb[~mb].mean()):+.1f}")
        texto.append(f"| {HIPOTESIS[h][1]} | {x['n']} | {x['evento_pb']:+.1f} | {x['resto_pb']:+.1f} | {x['dif_pb']:+.1f} | "
                     f"{x['sube_%']:.0f} % | {x['p']:.4f} | {'sí' if pasa[h] else 'no'} | {' | '.join(por)} |")
    texto += ["", "Diferencia esperada: positiva si el evento va en la dirección de la hipótesis. Por bloque, la misma diferencia.", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
