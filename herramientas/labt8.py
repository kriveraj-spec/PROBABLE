"""LAB-T8: ensayo histórico del decisor integral (protocolo en investigacion/LAB_T8.md).
Reproduce las decisiones de las 10:00 a las 14:00 en 2016–2024 con SIP (sin noticias: no hay historia sin
contaminar) y mide qué aporta cada regla de los traders: costo, Kelly y freno.
Uso: uv run python -m herramientas.labt8 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import integral
from herramientas.lab45 import FIN, INICIO, sesiones
from herramientas.liga_direccion import FRANJAS
from probable import calendario, intradia

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_T8_resultados.md"
ACTIVOS = ("SPY", "QQQ", "IWM", "DIA", "TLT")
PASOS = 8  # 2 h en velas de 15 min


def tabla_historica(barras: pd.DataFrame, activo: str) -> pd.DataFrame:
    s = intradia.sesion(barras).sort_values("inicio")
    piv = s.pivot_table(index="fecha", columns="franja", values="close")
    filas = []
    for f in FRANJAS:
        if f + PASOS not in piv:
            continue
        r = piv[f + PASOS] / piv[f] - 1
        ini = s.loc[s.franja == f].set_index("fecha")["inicio"]
        filas.append(pd.DataFrame({"fecha": [str(d.date()) for d in r.index], "franja": f, "r": r.to_numpy(),
                                   "inicio": ini.reindex(r.index).to_numpy()}))
    t = pd.concat(filas).dropna().sort_values("inicio").reset_index(drop=True)
    # Rango a 2 h sin mirar el futuro: desviación de las ventanas de las 20 sesiones anteriores.
    por_dia = t.groupby("fecha").r.apply(lambda x: float(np.mean(x**2)))
    sig = np.sqrt(por_dia.rolling(20, min_periods=10).mean().shift(1))
    s_ = t.fecha.map(sig)
    t["p05"], t["p95"] = -integral.Z90 / 2 * s_, integral.Z90 / 2 * s_
    t["activo"], t["costo"] = activo, intradia.costo_ida_vuelta(activo)
    return t.dropna(subset=["p05"])


def marcas_subastas(t: pd.DataFrame) -> pd.Series:
    fechas = [date.fromisoformat(x) for x in json.loads((RAIZ / "calibraciones" / "subastas_tesoro.json")
                                                         .read_text(encoding="utf-8"))["fechas"]]
    ses = sesiones()
    pos = {d: i for i, d in enumerate(ses)}
    marcadas = set()
    for f in fechas:
        if f in pos:
            marcadas.update(str(d) for d in ses[max(0, pos[f] - 4): pos[f] + 1])
    return pd.Series(np.where((t.activo == "TLT") & t.fecha.isin(marcadas), -1.0, 0.0), index=t.index)


def resumen(t: pd.DataFrame, x: pd.DataFrame, nombre: str, ponderar: bool) -> dict:
    m = x.dir != 0
    if not m.any():
        return {"variante": nombre, "apuestas": 0}
    w = x.tamano[m] if ponderar else pd.Series(1.0, index=x.index[m])
    neto = (x.dir[m] * t.r[m] - t.costo[m]) * w
    # Sesiones sin apuestas cuentan con 0: si no, el Sharpe anualizado trataría unos pocos días como todo el año.
    por_dia = neto.groupby(t.fecha[m]).sum().reindex(sorted(t.fecha.unique()), fill_value=0.0)
    eq = por_dia.cumsum()
    bloques = {}
    for nb, i, f in (("2016–19", "2016", "2020"), ("2020–21", "2020", "2022"), ("2022–24", "2022", "2025")):
        sel = (t.fecha[m] >= i) & (t.fecha[m] < f)
        bloques[nb] = round(1e4 * float(neto[sel].sum() / max(w[sel].sum(), 1e-12)), 2) if sel.any() else None
    return {"variante": nombre, "apuestas": int(m.sum()), "sesiones": int(t.fecha[m].nunique()),
            "acierto_%": round(100 * float((x.dir[m] * t.r[m] > 0).mean()), 1),
            "neto_pb_por_unidad": round(1e4 * float(neto.sum() / w.sum()), 2),
            "sharpe_anual": round(float(por_dia.mean() / por_dia.std() * np.sqrt(252)), 2) if por_dia.std() > 0 else None,
            "peor_caida_pb": round(1e4 * float((eq - eq.cummax()).min()), 1), **bloques}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    partes = []
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in ACTIVOS:
            partes.append(tabla_historica(b, b.symbol.iloc[0]))
    t = pd.concat(partes).sort_values(["activo", "inicio"]).reset_index(drop=True)
    t = t[(t.fecha >= INICIO) & (t.fecha < FIN)].reset_index(drop=True)
    cal = integral.cargar()
    act = integral.activas(t, set(calendario.FOMC), marcas_subastas(t))
    sin_noticias = pd.Series(0.0, index=t.index)
    sin_freno = {**cal, "freno": {**cal["freno"], "t": -np.inf}}
    completo = integral.decidir(t, act, sin_noticias, cal)
    variantes = [
        resumen(t, completo, "integral-v1 completo (Kelly + freno)", True),
        resumen(t, completo, "mismas apuestas, tamaño fijo", False),
        resumen(t, integral.decidir(t, act, sin_noticias, sin_freno), "sin freno (Kelly)", True),
        resumen(t, pd.DataFrame({"dir": np.where(t.activo != "TLT", 1.0, 0.0), "tamano": 1.0}, index=t.index),
                "siempre sube, sin filtro de costo (índices)", False),
    ]
    # Sin filtro de costo: apuesta al signo de la ventaja aunque no lo cubra.
    v = integral.ventaja(t, act, cal)
    variantes.append(resumen(t, pd.DataFrame({"dir": np.sign(v), "tamano": 1.0}, index=t.index),
                             "todas las señales sin filtro de costo", False))
    cols = ["variante", "apuestas", "sesiones", "acierto_%", "neto_pb_por_unidad", "sharpe_anual", "peor_caida_pb",
            "2016–19", "2020–21", "2022–24"]
    filas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    filas += ["| " + " | ".join("—" if r.get(c) is None else str(r.get(c)) for c in cols) + " |" for r in variantes]
    razones = completo.razon.value_counts()
    texto = ["# LAB-T8 · resultados (ensayo de integración)", "",
             ("Generado por `herramientas/labt8.py` con el protocolo de `investigacion/LAB_T8.md`. Decisiones de las 10:00 a las 14:00 (NY), "
             f"{', '.join(ACTIVOS)}, 2016–2024, SIP. **Dentro de muestra:** las ventajas de la Fed y de las subastas se midieron en estos "
             "mismos años, así que esto prueba que las piezas encajan y cuánto aporta cada regla, no que haya ventaja nueva. "
             "La prueba real es la liga en vivo."), "", *filas, "",
             "Neto por unidad = neto medio tras costos por apuesta (ponderado por el tamaño cuando corresponde), en pb.", "",
             "Qué decidió el integral en cada ventana:", "",
             *[f"- {k}: {v}" for k, v in razones.items()], ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
