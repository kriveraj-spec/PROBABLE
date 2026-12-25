"""LAB-CX1 · ¿Salir a efectivo cuando acciones y bonos caen juntos distingue días malos? 1962–2015.

    uv run python -m herramientas.labcx1 datos

Lleva la idea de Codex (CX04-B) a décadas que ninguna vuelta miró: años setenta, 1987, 1994, 2000 y 2008. Protocolo en
investigacion/LAB_CX1.md, subido antes de correr. Mercado y letras del Tesoro de Kenneth French; bono a la par a 10 años
con el rendimiento a 10 años del informe H.15 de la Reserva Federal (el mismo que FRED llama DGS10). Datos gratuitos, nada de 2025 en adelante y sin órdenes.
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd

from probable import memoria_larga as ml

RAIZ = Path(__file__).resolve().parents[1]
H15 = "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip"
DIEZ = "RIFLGFCY10_N.B"  # la serie diaria que FRED publica como DGS10; FRED no responde a los servidores de GitHub
DESDE = pd.Timestamp("1962-01-01")
JUICIO, MITAD = ("1962", "2015"), pd.Timestamp("1989-01-01")
LADO, ESTRES = 1.18e-4, 5e-4
NIVEL = 0.05
PLAZO = 20


def datos(carpeta: Path) -> pd.DataFrame:
    f = ml._french(carpeta, "MKT", DESDE)
    oro = ml._french(carpeta, "I49", DESDE)["Gold"]
    y = rendimiento(ml._bajar(H15, carpeta / "h15.zip"))
    return armar(f["Mkt-RF"] + f["RF"], f["RF"], y, oro)


def rendimiento(paquete: bytes) -> pd.Series:
    """Rendimiento diario a 10 años, en fracción, del paquete SDMX. −9999 marca los feriados."""
    v = {}
    with zipfile.ZipFile(io.BytesIO(paquete)) as z, z.open(next(n for n in z.namelist() if n.endswith("_data.xml"))) as f:
        dentro = False
        for evento, e in ET.iterparse(f, events=("start", "end")):
            tipo = e.tag.rsplit("}", 1)[-1]
            if tipo == "Series" and evento == "start":
                dentro = e.get("SERIES_NAME") == DIEZ
            elif tipo == "Obs" and evento == "end" and dentro:
                v[e.get("TIME_PERIOD")] = float(e.get("OBS_VALUE"))
            elif tipo == "Series" and evento == "end":
                e.clear()
    s = pd.Series(v).set_axis(pd.to_datetime(list(v))).sort_index()
    s = s[s > -99].loc[DESDE:ml.CORTE] / 100
    if len(s) < 15000:
        raise ValueError(f"H.15 incompleto: {len(s)} días de {DIEZ}")
    return s


def armar(mkt: pd.Series, rf: pd.Series, y: pd.Series, oro: pd.Series) -> pd.DataFrame:
    """Retornos diarios. Los días de bolsa sin dato del Tesoro repiten el último rendimiento conocido (hasta 5)."""
    y1 = y.reindex(mkt.index, method="ffill", limit=5)
    y0 = y1.shift(1)
    v = (1 + y1 / 2) ** -20
    bono = (y0 / y1) * (1 - v) + v - 1 + y0 / 252
    return pd.DataFrame({"accion": mkt, "efectivo": rf, "bono": bono, "oro": oro.reindex(mkt.index)})


def alarma(d: pd.DataFrame, con_oro: bool) -> np.ndarray:
    """Para el retorno del día i (de cierre i−1 a cierre i) solo se usan cierres hasta i−2, como en CX04."""
    pierde = np.log1p(d[["accion", "bono", "oro"]]).rolling(PLAZO).sum() < 0
    pareja = d.oro if con_oro else d.accion
    a = pierde.accion & pierde.bono & (pareja.rolling(PLAZO).corr(d.bono) > 0)
    if con_oro:
        a &= pierde.oro
    return a.shift(2, fill_value=False).to_numpy(bool)


def ventaja(fuera: np.ndarray, x: np.ndarray, lado: float) -> float:
    """Riqueza logarítmica de más frente a no salir nunca. `x` = efectivo menos acciones, en logaritmo."""
    cambios = int(np.abs(np.diff(np.r_[0, fuera.astype(int), 0])).sum())
    return float(x[fuera].sum() + cambios * np.log1p(-lado))


def giros(fuera: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Ganancia bruta de cada giro circular del calendario de salidas (el giro 0 es el real). Todos pagan lo mismo."""
    n = len(x)
    return np.fft.irfft(np.fft.rfft(x) * np.conj(np.fft.rfft(fuera.astype(float))), n)


def episodios(fuera: np.ndarray, x: np.ndarray) -> np.ndarray:
    b = np.diff(np.r_[0, fuera.astype(int), 0])
    return np.array([x[i:j].sum() for i, j in zip(np.flatnonzero(b == 1), np.flatnonzero(b == -1), strict=True)])


def caida(r: np.ndarray) -> float:
    v = np.exp(np.r_[0, r.cumsum()])
    return float((1 - v / np.maximum.accumulate(v)).max())


def leer(d: pd.DataFrame, fuera: np.ndarray) -> dict:
    a, e = np.log1p(d.accion.to_numpy()), np.log1p(d.efectivo.to_numpy())
    x = e - a
    g, n, k = giros(fuera, x), len(x), int(fuera.sum())
    ep = np.sort(episodios(fuera, x))[::-1]
    # Sin las cinco mejores, el azar también se queda sin esos días: cada salida se mide contra su propia duración.
    ep_azar = np.sort(episodios(fuera, x - x.mean()))[::-1]
    return {
        "sesiones": n, "dias_fuera": k, "salidas": len(ep),
        "p": float((g >= g[0] - 1e-9).mean()),
        "pb_por_dia_fuera": round(1e4 * x[fuera].mean(), 2) if k else 0.0,
        "pb_por_dia_cualquiera": round(1e4 * x.mean(), 2),
        "mejor_que_azar_pct": round(100 * float(g[0] - k * x.mean()), 2),
        "mejor_que_azar_sin_5_salidas_pct": round(100 * float(ep_azar[5:].sum()), 2),
        "contra_no_salir_pct": round(100 * ventaja(fuera, x, LADO), 2),
        "contra_no_salir_estres_pct": round(100 * ventaja(fuera, x, ESTRES), 2),
        "caida_max_pct": round(100 * caida(np.where(fuera, e, a)), 1), "caida_max_sin_salir_pct": round(100 * caida(a), 1),
    }


def estudio(d: pd.DataFrame) -> dict:
    out: dict = {}
    for h, con_oro in (("H1", False), ("H2", True)):
        t = d.dropna() if con_oro else d.drop(columns="oro").dropna().assign(oro=0.0)
        f = pd.Series(alarma(t, con_oro), index=t.index)
        tramos = {"juicio": slice(*JUICIO), "mitad_1": slice(JUICIO[0], MITAD - pd.Timedelta(days=1)),
                  "mitad_2": slice(MITAD, JUICIO[1]), "2016-2021": slice("2016", "2021"), "2022-2024": slice("2022", "2024")}
        out[h] = {k: leer(t.loc[s], f.loc[s].to_numpy()) for k, s in tramos.items()}
        j = t.loc[tramos["juicio"]]
        fj = f.loc[tramos["juicio"]]
        x = np.log1p(j.efectivo) - np.log1p(j.accion)
        decada = (j.index.year // 10) * 10
        out[h]["por_decada"] = {str(k): {"dias": int(fj[decada == k].sum()),
                                         "contra_no_salir_pct": round(100 * float(x[(decada == k) & fj].sum()), 2)}
                                for k in sorted(set(decada))}
    orden = sorted(("H1", "H2"), key=lambda h: out[h]["juicio"]["p"])
    sigue = True
    for i, h in enumerate(orden):
        sigue = sigue and out[h]["juicio"]["p"] <= NIVEL / (2 - i)
        j, mitades = out[h]["juicio"], [out[h]["mitad_1"], out[h]["mitad_2"]]
        avisa = sigue and all(m["mejor_que_azar_pct"] > 0 for m in mitades) and j["mejor_que_azar_sin_5_salidas_pct"] > 0
        util = (avisa and all(m["contra_no_salir_estres_pct"] > 0 for m in mitades)
                and j["caida_max_pct"] < j["caida_max_sin_salir_pct"])
        out[h]["veredicto"] = "pasa" if util else "mixto" if avisa else "no_pasa"
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    r = estudio(datos(Path(sys.argv[1] if len(sys.argv) > 1 else "datos") / "labcx1"))
    texto = json.dumps(r, ensure_ascii=False, indent=1)
    (RAIZ / "investigacion" / "LAB_CX1_resultados.json").write_text(texto + "\n", encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
