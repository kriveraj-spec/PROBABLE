"""Decisor integral «integral-v1» (LAB-T8, protocolo en investigacion/LAB_T8.md): junta TODO lo que PROBABLE ya
sabe y decide como los traders que sobreviven (informe coordinacion/Aprender_de_traders.md):

1. Ventaja: suma de las señales validadas activas (calibraciones/senales_validadas.json), encogida a la mitad.
2. Costo: solo apuesta si la ventaja supera el costo de ida y vuelta (L39). Si no, se queda quieto («paso»).
3. Noticias (no validadas): no suman ventaja, pero vetan una apuesta si dicen fuerte lo contrario.
4. Riesgo: el rango vigente (p05–p95) da la volatilidad; tamaño = 1/4 de Kelly, tope 1 (L40).
5. Freno: si sus últimas sesiones con apuestas pierden de forma clara (t ≤ −2), para una sesión y revisa (L43).

No manda órdenes: compite en la liga y explica cada decisión."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from probable import calendario, intradia

CALIBRACION = RAIZ / "calibraciones" / "senales_validadas.json"
Z90 = 3.29  # ancho de un intervalo 5–95 % en desviaciones típicas


def cargar(ruta: Path = CALIBRACION) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def _sesiones(desde: str, hasta: str) -> list[date]:
    from herramientas.lab45 import sesiones
    return sesiones(desde, hasta)


def activas(t: pd.DataFrame, fomc: set[date], subastas_previa: pd.Series | None = None) -> pd.DataFrame:
    """Qué señal está activa en cada fila (1/0). La de subastas la da la regla congelada subastas-v1 (o la columna
    que pase un estudio histórico)."""
    if t.empty:
        return pd.DataFrame(index=t.index)
    fechas = sorted({pd.Timestamp(f).date() for f in t.fecha})
    ses = _sesiones(str(fechas[0] - pd.Timedelta(days=10)), str(fechas[-1] + pd.Timedelta(days=10)))
    siguiente = {d: ses[i + 1] for i, d in enumerate(ses[:-1])}
    fin = [(pd.Timestamp(i) + intradia.VELA) for i in t.inicio]  # hora de la decisión (cierre de la vela)
    dia = [pd.Timestamp(f).date() for f in t.fecha]
    hora = np.array([x.hour * 60 + x.minute for x in fin])
    dia_fed = np.array([d in fomc for d in dia]) & (hora <= 12 * 60)  # la ventana de 2 h termina a más tardar 14:00
    vispera = np.array([siguiente.get(d) in fomc for d in dia]) & (hora >= 14 * 60)
    out = pd.DataFrame({"deriva": 1.0, "fomc_previa": (dia_fed | vispera).astype(float)}, index=t.index)
    out["subastas_previa"] = 0.0 if subastas_previa is None else (subastas_previa != 0).astype(float).to_numpy()
    return out


def ventaja(t: pd.DataFrame, act: pd.DataFrame, cal: dict) -> pd.Series:
    """Ventaja esperada (en fracción) por fila: suma firmada de las señales activas para ese activo, encogida."""
    v = pd.Series(0.0, index=t.index)
    for s in cal["senales"]:
        if s["id"] not in act:
            continue
        aplica = t.activo.isin(s["activos"]).to_numpy() & (act[s["id"]].to_numpy() > 0)
        v[aplica] += s["signo"] * s["pb_2h"] * 1e-4
    return v * cal["encogimiento"]


def decidir(t: pd.DataFrame, act: pd.DataFrame, noticias: pd.Series, cal: dict | None = None) -> pd.DataFrame:
    """Dirección, tamaño y razón por fila, con el freno por racha aplicado sesión a sesión."""
    cal = cal or cargar()
    v = ventaja(t, act, cal)
    costo = t.costo.astype(float)
    sigma = ((t.p95.astype(float) - t.p05.astype(float)) / Z90).where(lambda s: s > 0)
    apta = np.isfinite(sigma) & np.isfinite(costo) & costo.ge(0) & np.isfinite(v)
    if "valido" in t:
        apta &= t.valido.eq(True).fillna(False)
    d = pd.Series(np.where(apta & (v.abs() > costo), np.sign(v), 0.0), index=t.index)
    razon = pd.Series(np.where(d != 0, "ventaja supera el costo", "ventaja no cubre el costo: paso"), index=t.index)
    razon[~apta] = "ventana, rango o costo inválido"
    veto = (d != 0) & (np.sign(noticias) == -d) & (noticias.abs() >= cal["veto_noticias"])
    d[veto], razon[veto] = 0.0, "noticias fuertes en contra: paso"
    kelly = ((v.abs() - costo) / sigma**2).fillna(0.0)
    tam = (cal["fraccion_kelly"] * kelly).clip(0, 1).where(d != 0, 0.0)
    # Freno: mira solo sesiones anteriores ya cerradas de sus propias apuestas.
    fr = cal["freno"]
    neto_por_sesion: list[float] = []
    for fecha in sorted(t.fecha.unique()):
        ult = neto_por_sesion[-fr["sesiones"]:]
        if len(ult) >= fr["min_sesiones"]:
            sd = float(np.std(ult, ddof=1))
            tt = np.mean(ult) / (sd / np.sqrt(len(ult))) if sd > 0 else np.sign(np.mean(ult)) * np.inf
            if tt <= fr["t"]:
                sel = (t.fecha == fecha) & (d != 0)
                d[sel], tam[sel], razon[sel] = 0.0, 0.0, "freno: racha de pérdidas, paso y revisión"
                neto_por_sesion.clear()  # para una sola sesión: después vuelve a juntar historia desde cero
                continue
        sel = (t.fecha == fecha) & (d != 0) & t.r.notna()
        if sel.any():
            neto_por_sesion.append(float((d[sel] * t.r[sel] - costo[sel]).mean()))
    return pd.DataFrame({"dir": d, "tamano": tam, "ventaja_pb": 1e4 * v, "costo_pb": 1e4 * costo, "razon": razon})


def votos(t: pd.DataFrame, rasgos: list[dict], subastas_v1: pd.Series, fomc: set | None = None) -> tuple[pd.Series, dict]:
    from herramientas.forzado import puntaje_noticias
    fomc = fomc if fomc is not None else set(calendario.FOMC) | set(calendario.proximas())
    x = decidir(t, activas(t, fomc, subastas_v1), puntaje_noticias(t, rasgos))
    m = x.dir != 0
    extra = {"tamano_medio": round(float(x.tamano[m].mean()), 3) if m.any() else 0.0,
             "frenos": int((x.razon.str.startswith("freno")).sum()),
             "vetos_noticias": int((x.razon.str.startswith("noticias")).sum())}
    if m.any() and t.r[m].notna().any():
        mm = m & t.r.notna()
        extra["neto_ponderado_pb"] = round(1e4 * float(((x.dir * t.r - t.costo) * x.tamano)[mm].sum() / x.tamano[mm].sum()), 2) \
            if x.tamano[mm].sum() > 0 else 0.0
    return x.dir, extra
