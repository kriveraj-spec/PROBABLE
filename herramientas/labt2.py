"""LAB-T2: la liquidez de la Fed y la semana siguiente (protocolo en investigacion/LAB_T2.md).
Idea de Druckenmiller («lo que mueve al mercado en conjunto es la liquidez, la Reserva Federal»).
Uso: uv run python -m herramientas.labt2 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import io
import sys
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from herramientas.lab45 import FIN, INICIO, cierres, holm, probar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_T2_resultados.md"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=2015-06-01&coed=2024-12-31"
INDICES = ("SPY", "QQQ", "IWM", "DIA")


def serie_fred(codigo: str) -> pd.Series:
    pedido = urllib.request.Request(FRED.format(codigo), headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        df = pd.read_csv(io.StringIO(r.read().decode()))
    df.columns = ["fecha", "valor"]
    s = pd.to_numeric(df.valor, errors="coerce")
    s.index = pd.to_datetime(df.fecha).dt.date
    return s.dropna()


def a_millones(s: pd.Series) -> pd.Series:
    """FRED da unas series en millones y otras en miles de millones: ninguna medida pasa de 10.000 miles de millones."""
    return s * 1000 if s.abs().max() < 1e4 else s


def liquidez(walcl: pd.Series, tga: pd.Series, rrp: pd.Series) -> pd.DataFrame:
    """Por cada miércoles (fecha del H.4.1): activos de la Fed y liquidez neta = activos − cuenta del Tesoro − repos
    inversos (en millones). Se publica el jueves 16:30 ET: se usa desde el cierre del viernes siguiente."""
    w, tga, rrp = a_millones(walcl), a_millones(tga), a_millones(rrp)
    rrp_mie = rrp.reindex(sorted(set(rrp.index) | set(w.index))).ffill().reindex(w.index).fillna(0.0)
    neta = w - tga.reindex(w.index) - rrp_mie
    return pd.DataFrame({"walcl": w, "neta": neta}).dropna()


def semanas(cierre: pd.Series, liq: pd.DataFrame) -> pd.DataFrame:
    """Rendimiento del cierre de la última sesión ≤ viernes tras cada miércoles al de la semana siguiente,
    con el signo del cambio semanal de cada medida de liquidez conocido antes de entrar."""
    dias = list(cierre.index)
    filas = []
    for mie in liq.index[1:]:
        vie = mie + pd.Timedelta(days=2)
        sig = vie + pd.Timedelta(days=7)
        a = [d for d in dias if d <= vie and d > mie]
        b = [d for d in dias if d <= sig and d > vie]
        if not a or not b:
            continue
        i = liq.index.get_loc(mie)
        filas.append({"entrada": a[-1], "r": cierre[b[-1]] / cierre[a[-1]] - 1,
                      "walcl_sube": liq.walcl.iloc[i] > liq.walcl.iloc[i - 1],
                      "neta_sube": liq.neta.iloc[i] > liq.neta.iloc[i - 1]})
    return pd.DataFrame(filas).set_index("entrada")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    liq = liquidez(serie_fred("WALCL"), serie_fred("WTREGEN"), serie_fred("RRPONTSYD"))
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in (*INDICES, "TLT"):
            cc[b.symbol.iloc[0]] = cierres(b)
    precios = pd.DataFrame(cc).sort_index()
    ini, fin = date.fromisoformat(INICIO), date.fromisoformat(FIN)
    precios = precios[(precios.index >= ini) & (precios.index < fin)]
    sem = {a: semanas(precios[a].dropna(), liq) for a in (*INDICES, "TLT")}
    idx = pd.DataFrame({a: sem[a].r for a in INDICES}).dropna().mean(axis=1)
    base = sem["SPY"].reindex(idx.index)
    hip = {"H1 liquidez neta": "neta_sube", "H2 activos de la Fed": "walcl_sube"}
    res = {h: probar(idx, base[c].astype(bool), 1) for h, c in hip.items()}
    pasa = holm({h: x["p"] for h, x in res.items()})
    texto = ["# LAB-T2 · resultados", "",
             "Generado por `herramientas/labt2.py` con el protocolo de `investigacion/LAB_T2.md` (fusionado antes de la corrida).",
             f"Semanas viernes→viernes, 2016–2024, promedio de {', '.join(INDICES)}. FRED: WALCL, WTREGEN, RRPONTSYD. Holm sobre 2.", "",
             "| hipótesis | semanas tras subida | media tras subida (pb) | media tras bajada (pb) | diferencia (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |",
             "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    bloques = (("2016-01-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2025-01-01"))
    for h, c in hip.items():
        x, m = res[h], base[c].astype(bool)
        por = []
        for i, f in bloques:
            sel = (idx.index >= date.fromisoformat(i)) & (idx.index < date.fromisoformat(f))
            por.append(f"{1e4 * (idx[sel & m.to_numpy()].mean() - idx[sel & ~m.to_numpy()].mean()):+.1f}")
        texto.append(f"| {h} | {x['n']} | {x['evento_pb']:+.1f} | {x['resto_pb']:+.1f} | {x['dif_pb']:+.1f} | "
                     f"{x['sube_%']:.0f} % | {x['p']:.4f} | {'sí' if pasa[h] else 'no'} | {' | '.join(por)} |")
    tlt = sem["TLT"]
    d = {c: 1e4 * (tlt.r[tlt[c]].mean() - tlt.r[~tlt[c]].mean()) for c in ("neta_sube", "walcl_sube")}
    texto += ["", (f"Descriptivo TLT (diferencia tras subida − tras bajada): liquidez neta {d['neta_sube']:+.1f} pb, "
                   f"activos {d['walcl_sube']:+.1f} pb."), ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
