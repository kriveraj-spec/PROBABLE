"""LAB-11: lector de mercado propio (investigacion/LAB11.md).

Modelos que "leen el gráfico" (la secuencia de los últimos 60 rendimientos diarios) y deciden si
el activo sube o baja en los próximos h días (h = 1 o 5). Se entrenan a gran escala sobre ~65
series diarias: 49 industrias de EE. UU., mercados de EE. UU. y 4 regiones, 8 divisas, petróleo y
2 bonos del Tesoro. El walk-forward avanza por bloques de 3 años, con purga y embargo.

- GBM: boosting sobre rasgos técnicos (tendencia a varios plazos, volatilidad, posición en el
  rango de 60 días) y clase de activo.
- CNN: red convolucional 1D sobre la secuencia normalizada (lectura del "gráfico").
- LSTM: red recurrente sobre la misma secuencia.
- ENSAMBLE: promedio de las tres probabilidades.

Operación: en cada día de decisión se opera solo el 20 % de activos con mayor confianza
|p − 0,5|, en la dirección del modelo y con peso inverso a la volatilidad. La base es Gu, Kelly y
Xiu (2020) y Jiang, Kelly y Xiu (2023); la disciplina de purga y embargo, López de Prado (2018).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from probable import french, lab5, lab7, lab8

VENTANA = 60
HORIZONTES = (1, 5)
EMBARGO_DIAS = 10  # días hábiles entre el fin de la etiqueta más reciente y el bloque de prueba
FRACCION_OPERADA = 0.20
SEMILLA = 20261208
CLASES = ("industria", "mercado", "divisa", "materia", "bono")
COSTO_OTROS = 0.0003  # por lado: ETF de divisas, petróleo y bonos (supuesto prudente)


# --- Datos -----------------------------------------------------------------------------------

def _diario_bono(tasa_pct: pd.Series, anos: float) -> pd.Series:
    y = tasa_pct.dropna() / 100
    r = [lab8.retorno_bono(a, b, anos, mes=1 / 252) for a, b in zip(y.iloc[:-1], y.iloc[1:], strict=True)]
    return pd.Series(r, index=y.index[1:])


def panel_diario() -> tuple[pd.DataFrame, dict[str, str], dict[str, float]]:
    """Rendimientos diarios (fecha × activo), clase y costo por lado de cada activo, hasta 2024."""
    r, clase, costo = {}, {}, {}
    ind = french.industrias(49, faltantes="nan")
    for c in ind:
        r[f"IND_{c}"], clase[f"IND_{c}"], costo[f"IND_{c}"] = ind[c], "industria", lab5.COSTO_SECTOR
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    r["MER_EEUU"], clase["MER_EEUU"], costo["MER_EEUU"] = f["Mkt-RF"] + f["RF"], "mercado", lab5.COSTO_MERCADO
    for nombre, region in lab8.REGIONES.items():
        g = french.leer(f"{region}_3_Factors_Daily_CSV.zip", None)
        r[nombre], clase[nombre], costo[nombre] = g["Mkt-RF"] + g["RF"], "mercado", lab5.COSTO_SECTOR
    for nombre, (serie, inv) in lab8.DIVISAS.items():
        p = lab7.fred(serie).dropna()
        p = 1 / p if inv else p
        r[nombre], clase[nombre], costo[nombre] = p.pct_change().iloc[1:], "divisa", COSTO_OTROS
    wti = lab7.fred("DCOILWTICO").dropna()
    wti = wti.where(wti > 0).dropna()
    r["WTI"], clase["WTI"], costo["WTI"] = wti.pct_change().iloc[1:], "materia", COSTO_OTROS
    for nombre, (serie, anos) in lab8.BONOS.items():
        r[nombre], clase[nombre], costo[nombre] = _diario_bono(lab7.fred(serie), anos), "bono", COSTO_OTROS
    df = pd.DataFrame(r).sort_index()
    df = df.loc[df.index <= pd.Timestamp("2024-12-31")]
    return df, clase, costo


# --- Muestras ----------------------------------------------------------------------------------

@dataclass
class Muestras:
    secuencia: np.ndarray  # (N, VENTANA) rendimientos de la ventana / su desviación
    rasgos: np.ndarray  # (N, k) rasgos técnicos y clase
    etiqueta: dict[int, np.ndarray]  # h → 1 si sube en los próximos h días, NaN si no se conoce
    futuro: dict[int, np.ndarray]  # h → rendimiento acumulado de los próximos h días
    fecha: np.ndarray  # día de decisión (cierre)
    fin_etiqueta: dict[int, np.ndarray]  # h → último día que usa la etiqueta
    activo: np.ndarray
    sigma: np.ndarray  # volatilidad diaria de la ventana


NOMBRES_RASGOS = ["mom_1", "mom_5", "mom_20", "mom_60", "log_vol", "vol_20_60", "rango_60",
                  *[f"es_{c}" for c in CLASES]]


def muestras(r: pd.DataFrame, clase: dict[str, str], ventana: int = VENTANA,
             horizontes: tuple[int, ...] = HORIZONTES) -> Muestras:
    """Una muestra por activo y día con ventana completa. Todo lo de entrada usa días ≤ t."""
    sec, ras, fechas, activos, sig = [], [], [], [], []
    et = {h: [] for h in horizontes}
    fu = {h: [] for h in horizontes}
    fin = {h: [] for h in horizontes}
    for a in r.columns:
        # Cada activo en su propio calendario: en el panel unido, un feriado de otro mercado
        # aparece como hueco y anulaba todas las ventanas de 60 días que lo contenían.
        serie = r[a].dropna()
        x = serie.to_numpy(dtype=float)
        dias = serie.index.to_numpy()
        n = len(x)
        if n <= ventana + max(horizontes):
            continue
        idx = np.arange(ventana - 1, n)  # día de decisión t: la ventana termina en t
        w = np.lib.stride_tricks.sliding_window_view(x, ventana)
        ok = ~np.isnan(w).any(axis=1)
        w, idx = w[ok], idx[ok]
        s = w.std(axis=1)
        bueno = s > 0
        w, idx, s = w[bueno], idx[bueno], s[bueno]
        if len(idx) == 0:
            continue
        z = w / s[:, None]
        cum = np.cumsum(np.log1p(w), axis=1)
        mom = {k: cum[:, -1] - (cum[:, -k - 1] if k < ventana else 0) for k in (1, 5, 20, 60)}
        rango = (cum[:, -1] - cum.min(axis=1)) / np.maximum(cum.max(axis=1) - cum.min(axis=1), 1e-12)
        s20 = w[:, -20:].std(axis=1)
        filas = np.column_stack([mom[1] / s, mom[5] / (s * np.sqrt(5)), mom[20] / (s * np.sqrt(20)),
                                 mom[60] / (s * np.sqrt(60)), np.log(s * np.sqrt(252)), s20 / s, rango,
                                 *[np.full(len(s), float(clase[a] == c)) for c in CLASES]])
        for h in horizontes:
            futuro = np.full(len(idx), np.nan)
            final = np.full(len(idx), np.datetime64("NaT", "ns"))
            valido = idx + h < n
            sel = idx[valido]
            if len(sel):
                bloque = np.stack([x[sel + k] for k in range(1, h + 1)], axis=1)
                futuro[valido] = np.where(np.isnan(bloque).any(axis=1), np.nan, np.prod(1 + bloque, axis=1) - 1)
                final[valido] = dias[sel + h]
            et[h].append(np.where(np.isnan(futuro), np.nan, (futuro > 0).astype(float)))
            fu[h].append(futuro)
            fin[h].append(final)
        sec.append(z.astype(np.float32))
        ras.append(filas.astype(np.float32))
        fechas.append(dias[idx])
        activos.append(np.full(len(idx), a, dtype=object))
        sig.append(s)
    return Muestras(np.concatenate(sec), np.concatenate(ras), {h: np.concatenate(v) for h, v in et.items()},
                    {h: np.concatenate(v) for h, v in fu.items()}, np.concatenate(fechas),
                    {h: np.concatenate(v) for h, v in fin.items()}, np.concatenate(activos), np.concatenate(sig))


def bloques(inicio: int, fin: int, anos: int = 3) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    return [(pd.Timestamp(f"{a}-01-01"), pd.Timestamp(f"{min(a + anos - 1, fin)}-12-31"))
            for a in range(inicio, fin + 1, anos)]


def indices_entrenamiento(m: Muestras, h: int, inicio_prueba: pd.Timestamp) -> np.ndarray:
    """Muestras cuya etiqueta terminó al menos EMBARGO_DIAS hábiles antes del bloque de prueba."""
    limite = np.datetime64(inicio_prueba - pd.tseries.offsets.BDay(EMBARGO_DIAS))
    return np.where(~np.isnan(m.etiqueta[h]) & (m.fin_etiqueta[h] < limite))[0]


# --- Modelos -----------------------------------------------------------------------------------

def _red(tipo: str):
    import torch
    nn = torch.nn

    class CNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.c = nn.Sequential(nn.Conv1d(1, 32, 5, padding=2), nn.ReLU(), nn.Conv1d(32, 32, 5, padding=2),
                                   nn.ReLU(), nn.MaxPool1d(2), nn.Conv1d(32, 16, 3, padding=1), nn.ReLU())
            # Se aplana conservando la posición: en un gráfico importa qué tan reciente es cada patrón.
            self.f = nn.Sequential(nn.Flatten(), nn.Dropout(0.2), nn.Linear(16 * (VENTANA // 2), 32), nn.ReLU(),
                                   nn.Linear(32, 1))

        def forward(self, x):
            return self.f(self.c(x.unsqueeze(1))).squeeze(1)

    class LSTM(nn.Module):
        def __init__(self):
            super().__init__()
            self.l = nn.LSTM(1, 32, batch_first=True)
            self.f = nn.Sequential(nn.Dropout(0.2), nn.Linear(32, 1))

        def forward(self, x):
            out, _ = self.l(x.unsqueeze(2))
            return self.f(out[:, -1]).squeeze(1)

    return {"CNN": CNN, "LSTM": LSTM}[tipo]()


def entrenar_red(tipo: str, x: np.ndarray, y: np.ndarray, epocas: int = 2, lote: int = 4096,
                 dispositivo: str | None = None):
    import torch
    torch.manual_seed(SEMILLA)
    disp = dispositivo or ("cuda" if torch.cuda.is_available() else "cpu")
    red = _red(tipo).to(disp)
    opt = torch.optim.AdamW(red.parameters(), lr=1e-3, weight_decay=1e-4)
    perdida = torch.nn.BCEWithLogitsLoss()
    xt = torch.from_numpy(np.clip(x, -10, 10).astype(np.float32)).to(disp)
    yt = torch.from_numpy(y.astype(np.float32)).to(disp)
    gen = torch.Generator(device="cpu").manual_seed(SEMILLA)
    red.train()
    for _ in range(epocas):
        orden = torch.randperm(len(xt), generator=gen).to(disp)
        for i in range(0, len(xt), lote):
            b = orden[i:i + lote]
            opt.zero_grad()
            loss = perdida(red(xt[b]), yt[b])
            loss.backward()
            opt.step()
    red.eval()
    return red, disp


def predecir_red(red, disp: str, x: np.ndarray, lote: int = 65536) -> np.ndarray:
    import torch
    out = []
    with torch.no_grad():
        for i in range(0, len(x), lote):
            xb = torch.from_numpy(np.clip(x[i:i + lote], -10, 10).astype(np.float32)).to(disp)
            out.append(torch.sigmoid(red(xb)).cpu().numpy())
    return np.concatenate(out) if out else np.array([])


def entrenar_gbm(x: np.ndarray, y: np.ndarray):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=200,
                                          l2_regularization=1.0, early_stopping=False,
                                          random_state=SEMILLA).fit(x, y)


MODELOS = ("GBM", "CNN", "LSTM")
VARIANTES = (*MODELOS, "ENSAMBLE")


def walk_forward(m: Muestras, h: int, tramos: list[tuple[pd.Timestamp, pd.Timestamp]],
                 epocas: int = 2, dispositivo: str | None = None) -> pd.DataFrame:
    """Probabilidades fuera de muestra de subir en h días, por bloque de prueba."""
    salida = []
    for ini, fin in tramos:
        tr = indices_entrenamiento(m, h, ini)
        te = np.where((m.fecha >= np.datetime64(ini)) & (m.fecha <= np.datetime64(fin)))[0]
        if len(tr) == 0 or len(te) == 0:
            continue
        y = m.etiqueta[h][tr]
        p = {"GBM": entrenar_gbm(m.rasgos[tr], y).predict_proba(m.rasgos[te])[:, 1]}
        for tipo in ("CNN", "LSTM"):
            red, disp = entrenar_red(tipo, m.secuencia[tr], y, epocas=epocas, dispositivo=dispositivo)
            p[tipo] = predecir_red(red, disp, m.secuencia[te])
        d = pd.DataFrame({"fecha": m.fecha[te], "activo": m.activo[te], "sigma": m.sigma[te],
                          "futuro": m.futuro[h][te], "bloque": str(ini.year), **p})
        d["ENSAMBLE"] = d[list(MODELOS)].mean(axis=1)
        salida.append(d)
    return pd.concat(salida, ignore_index=True)


# --- Operación ---------------------------------------------------------------------------------

def posiciones(pr: pd.DataFrame, modelo: str, h: int, fraccion: float = FRACCION_OPERADA) -> pd.DataFrame:
    """Pesos (día de decisión × activo): el 20 % más confiado de cada día de decisión, en la
    dirección del modelo, inverso a la volatilidad y con suma de |pesos| = 1. Con h > 1 solo se
    decide cada h días del calendario de decisiones."""
    dias = np.sort(pr["fecha"].unique())
    d = pr.loc[pr["fecha"].isin(set(dias[::h]))].copy()
    d["conf"] = (d[modelo] - 0.5).abs()
    d["rank"] = d.groupby("fecha")["conf"].rank(ascending=False, method="first")
    d["n"] = d.groupby("fecha")["conf"].transform("size")
    d = d.loc[d["rank"] <= np.maximum(1, np.floor(fraccion * d["n"]))]
    d["w"] = np.sign(d[modelo] - 0.5) / d["sigma"]
    d["w"] = d["w"] / d.groupby("fecha")["w"].transform(lambda w: w.abs().sum())
    return d.pivot(index="fecha", columns="activo", values="w").fillna(0.0)


def rendimiento(w: pd.DataFrame, r: pd.DataFrame, costo: dict[str, float], h: int,
                rf: pd.Series | None = None) -> pd.DataFrame:
    """Rendimiento diario neto en exceso de la tasa libre de riesgo: los pesos decididos al
    cierre de t rigen de t+1 a t+h. La exposición neta (suma de pesos) paga o cobra rf."""
    r = r.loc[r.index >= w.index.min(), w.columns]
    pos = w.reindex(r.index)
    pos = pos.ffill(limit=h - 1) if h > 1 else pos
    pos = pos.fillna(0.0)
    vigente = pos.shift(1).fillna(0.0)  # posición tomada al cierre anterior
    bruto = (vigente * r.fillna(0.0)).sum(axis=1)
    if rf is not None:
        bruto = bruto - vigente.sum(axis=1) * rf.reindex(bruto.index).fillna(0.0)
    c = pd.Series(costo).reindex(pos.columns).fillna(COSTO_OTROS)
    rot = pos.diff().abs()
    rot.iloc[0] = pos.iloc[0].abs()
    costo_dia = (rot * c).sum(axis=1).shift(1).fillna(0.0)
    out = pd.DataFrame({"bruto": bruto, "costo": costo_dia})
    out["neto"] = out["bruto"] - out["costo"]
    return out.iloc[1:]
