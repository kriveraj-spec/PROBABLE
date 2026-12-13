"""LAB-T2: la liquidez de la Fed y la semana siguiente (protocolo en investigacion/LAB_T2.md).
Idea de Druckenmiller («lo que mueve al mercado en conjunto es la liquidez, la Reserva Federal»).
Uso: uv run python -m herramientas.labt2 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import io
import sys
import time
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
    for intento in range(5):  # FRED a veces tarda en responder a los servidores de GitHub
        try:
            with urllib.request.urlopen(pedido, timeout=120) as r:
                df = pd.read_csv(io.StringIO(r.read().decode()))
            break
        except (TimeoutError, OSError) as e:
            print(f"FRED {codigo}: intento {intento + 1} falló ({e})")
            time.sleep(20 * (intento + 1))
    else:
        raise SystemExit(f"FRED {codigo} no respondió tras 5 intentos")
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


def publicacion(miercoles: date) -> date:
    """Día del H.4.1: el jueves, o el viernes si el jueves es feriado federal (Acción de Gracias, Navidad…).
    Sale a las 16:30 ET, después del cierre: solo se puede usar desde la sesión siguiente."""
    from pandas.tseries.holiday import USFederalHolidayCalendar
    jue = miercoles + pd.Timedelta(days=1)
    feriados = set(USFederalHolidayCalendar().holidays(str(jue - pd.Timedelta(days=7)), str(jue + pd.Timedelta(days=7))).date)
    return jue + pd.Timedelta(days=1) if jue in feriados else jue


def semanas(cierre: pd.Series, liq: pd.DataFrame) -> pd.DataFrame:
    """Rendimiento de 5 sesiones desde el cierre de la primera sesión posterior al día de publicación de cada H.4.1,
    con el signo del cambio semanal de cada medida de liquidez (ya publicado al entrar)."""
    dias = list(cierre.index)
    filas = []
    for i, mie in enumerate(liq.index):
        if i == 0:
            continue
        pub = publicacion(mie)
        k = next((j for j, d in enumerate(dias) if d > pub), None)
        if k is None or k + 5 >= len(dias):
            continue
        filas.append({"entrada": dias[k], "r": cierre.iloc[k + 5] / cierre.iloc[k] - 1,
                      "walcl_sube": liq.walcl.iloc[i] > liq.walcl.iloc[i - 1],
                      "neta_sube": liq.neta.iloc[i] > liq.neta.iloc[i - 1]})
    return pd.DataFrame(filas).set_index("entrada")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    liq = liquidez(serie_fred("WALCL"), serie_fred("WDTGAL"), serie_fred("RRPONTSYD"))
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
             f"Semanas de 5 sesiones desde la primera sesión tras cada H.4.1, 2016–2024, promedio de {', '.join(INDICES)}. FRED: WALCL, WDTGAL, RRPONTSYD. Holm sobre 2.", "",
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
