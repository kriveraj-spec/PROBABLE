"""LAB-T3: posiciones extremas de los especuladores (informe COT de la CFTC) y la semana siguiente.
Idea de Larry Williams y Stephen Briese (índice COT); protocolo en investigacion/LAB_T3.md.
Uso: uv run python -m herramientas.labt3 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import io
import sys
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import FIN, INICIO, cierres, holm, probar

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_T3_resultados.md"
URL = "https://www.cftc.gov/files/dea/history/{}_{}.zip"
ANIOS = range(2012, 2025)
SEMANAS = 156  # ventana del índice COT (3 años, como Williams)
EXTREMO = 10  # ≤ 10 o ≥ 90 del índice
# activo: (archivo, código de contrato CFTC, columna de largos, columna de cortos, nombre)
MERCADOS = {
    "SPY": ("fut_fin_txt", "13874A", "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All",
            "fondos apalancados en el E-mini S&P 500"),
    "TLT": ("fut_fin_txt", "020601", "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All",
            "fondos apalancados en el bono del Tesoro a 30 años"),
    "GLD": ("fut_disagg_txt", "088691", "M_Money_Positions_Long_All", "M_Money_Positions_Short_All",
            "gestores de dinero en el oro de COMEX"),
}


def descargar(archivo: str) -> pd.DataFrame:
    partes = []
    for a in ANIOS:
        pedido = urllib.request.Request(URL.format(archivo, a), headers={"User-Agent": "Mozilla/5.0 (investigacion PROBABLE)"})
        with urllib.request.urlopen(pedido, timeout=120) as r, zipfile.ZipFile(io.BytesIO(r.read())) as z:
            partes.append(pd.read_csv(z.open(z.namelist()[0]), low_memory=False))
    return pd.concat(partes, ignore_index=True)


def neto(tabla: pd.DataFrame, codigo: str, largo: str, corto: str) -> pd.Series:
    """Neto de la categoría por fecha de posición (martes), una fila por semana."""
    col_fecha = next(c for c in tabla.columns if "YYYY-MM-DD" in c)
    t = tabla.loc[tabla["CFTC_Contract_Market_Code"].astype(str).str.strip() == codigo]
    s = pd.Series((t[largo].astype(float) - t[corto].astype(float)).to_numpy(),
                  index=pd.to_datetime(t[col_fecha]).dt.date)
    return s.groupby(level=0).last().sort_index()


def indice_cot(n: pd.Series, semanas: int = SEMANAS) -> pd.Series:
    """0 = el neto más bajo de las últimas `semanas`, 100 = el más alto (incluye la semana actual)."""
    lo, hi = n.rolling(semanas, min_periods=semanas).min(), n.rolling(semanas, min_periods=semanas).max()
    return (100 * (n - lo) / (hi - lo)).where(hi > lo)


def semanas(cierre: pd.Series, idx: pd.Series) -> pd.DataFrame:
    """Posición del martes, publicada el viernes 15:30 ET: se entra al cierre de la primera sesión después de
    ese viernes (lunes, o martes si es feriado) y se sale 5 sesiones después."""
    dias = list(cierre.index)
    filas = []
    for martes, v in idx.dropna().items():
        viernes = martes + pd.Timedelta(days=3)
        k = next((j for j, d in enumerate(dias) if d > viernes), None)
        if k is None or k + 5 >= len(dias):
            continue
        filas.append({"entrada": dias[k], "indice": v, "r": cierre.iloc[k + 5] / cierre.iloc[k] - 1})
    return pd.DataFrame(filas).set_index("entrada")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in MERCADOS:
            cc[b.symbol.iloc[0]] = cierres(b)
    ini, fin = date.fromisoformat(INICIO), date.fromisoformat(FIN)
    tablas = {a: descargar(a) for a in {m[0] for m in MERCADOS.values()}}
    res, filas_t, n_cot = {}, {}, {}
    for activo, (archivo, codigo, largo, corto, nombre) in MERCADOS.items():
        n = neto(tablas[archivo], codigo, largo, corto)
        n_cot[activo] = len(n)
        s = semanas(cc[activo].sort_index(), indice_cot(n))
        s = s[(s.index >= ini) & (s.index < fin)]
        extremos = s[(s.indice <= EXTREMO) | (s.indice >= 100 - EXTREMO)]
        # Contrario: tras especuladores muy cortos (índice bajo) se espera subida; muy largos, bajada.
        marca = extremos.indice <= EXTREMO
        res[activo] = probar(extremos.r, marca, 1)
        filas_t[activo] = (nombre, s, extremos, marca)
    pasa = holm({a: x["p"] for a, x in res.items()})
    texto = ["# LAB-T3 · resultados", "",
             "Generado por `herramientas/labt3.py` con el protocolo de `investigacion/LAB_T3.md` (fusionado antes de la corrida).",
             f"Informes COT de la CFTC {ANIOS[0]}–{ANIOS[-1]} (índice de {SEMANAS} semanas), semanas de 5 sesiones 2016–2024. Holm sobre 3.", "",
             "| activo | especuladores | semanas | extremo corto | extremo largo | media tras extremo corto (pb) | tras extremo largo (pb) | diferencia (pb) | p | ¿pasa? |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for a, x in res.items():
        nombre, s, _, m = filas_t[a]
        texto.append(f"| {a} | {nombre} | {len(s)} | {int(m.sum())} | {int((~m).sum())} | {x['evento_pb']:+.1f} | "
                     f"{x['resto_pb']:+.1f} | {x['dif_pb']:+.1f} | {x['p']:.4f} | {'sí' if pasa[a] else 'no'} |")
    texto += ["", "Diferencia positiva = la semana tras especuladores muy cortos rinde más que tras muy largos (lectura contraria).",
              "Descriptivo, todas las semanas: correlación entre el índice COT y la semana siguiente:",
              *[f"- {a}: {np.corrcoef(filas_t[a][1].indice, filas_t[a][1].r)[0, 1]:+.3f} ({n_cot[a]} informes)" for a in res], ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
