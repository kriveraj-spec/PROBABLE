"""Compara los diarios de Stooq con los de Alpaca SIP (ajustados) en 2016–2024. Uso:
    uv run python -m herramientas.auditar_stooq"""

import warnings

import pandas as pd

from herramientas.lab4 import RAIZ, SIMBOLOS
from probable import g01, stooq
from probable import laboratorio as lab


def main() -> None:
    warnings.filterwarnings("ignore", category=FutureWarning)
    filas = []
    for s in SIMBOLOS:
        st = stooq.leer(s)
        b = g01.sesion_regular(pd.read_parquet(RAIZ / "datos" / f"{s.lower()}_15m_sip_20160101_20250101.parquet"))
        al = lab.diario(b)
        al.index = pd.to_datetime(al.index)
        comun = st.index.intersection(al.index)
        rs, ra = st["cierre"].pct_change().loc[comun], al["cierre"].pct_change().loc[comun]
        d = (rs - ra).dropna().abs()
        ap = (st["apertura"] / st["cierre"].shift()).loc[comun] - (al["apertura"] / al["cierre"].shift()).loc[comun]
        filas.append({"ETF": s, "desde": st.index[0].date(), "sesiones Stooq": len(st),
                      "faltan vs Alpaca": len(al.index.difference(st.index)),
                      "sobran vs Alpaca": len(st.index[st.index >= al.index[0]].difference(al.index)),
                      "corr. rend.": rs.corr(ra), "dif. mediana pb": 1e4 * d.median(),
                      "días dif > 10 pb": int((d > 0.001).sum()),
                      "brecha apertura dif. mediana pb": 1e4 * ap.dropna().abs().median()})
    t = pd.DataFrame(filas).set_index("ETF")
    print(t.round(4).to_string())
    (RAIZ / "salidas" / "auditoria_stooq.txt").write_text(t.round(4).to_string(), encoding="utf-8")


if __name__ == "__main__":
    main()
