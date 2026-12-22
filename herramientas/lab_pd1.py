"""LAB-PD1. Simulación sin credenciales. python -m herramientas.lab_pd1 CARPETA_SIP."""

import argparse
import hashlib
import json
import math
from datetime import datetime, time
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

from investigacion.flujos01.datos import INV, horarios, leer
from investigacion.flujos01.inferencia import BLOQUES, mensual

URL = (
    "https://www.treasurydirect.gov/TA_WS/securities/search?format=json"
    "&startDate=2016-01-01&endDate=2024-12-31&fieldName=auctionDate&type="
)
ANOMALAS = {"2019-06-21", "2019-11-05", "2021-12-02"}
BASES = (
    (
        "primaryDealerBidsAccepted",
        "directParticipantBidsAccepted",
        "indirectParticipantBidsAccepted",
    ),
    (
        "primaryDealersCompetitiveParAwarded",
        "directBiddersCompetitiveParAwarded",
        "indirectBiddersCompetitiveParAwarded",
    ),
)
COSTE = 2.82


def cuota(fila):
    for campos in BASES:
        if any(fila.get(k) in ("", None) for k in campos):
            continue
        try:
            xs = [float(fila[k]) for k in campos]
        except (ValueError, TypeError):
            return None
        if all(math.isfinite(x) and x >= 0 for x in xs) and 0 < sum(xs) < math.inf:
            return xs[0] / sum(xs)
        return None
    return None


def publicacion(r):
    fecha = r["competitiveAuctionCloseDate"][:10]
    if r["competitiveAuctionCloseTime"] != "01:00 PM":
        return None
    try:
        marca = datetime.fromisoformat(r["updatedTimestamp"])
    except (ValueError, TypeError, KeyError):
        return None
    if marca.tzinfo or str(marca.date()) != fecha or not time(13) <= marca.time() <= time(13, 30):
        return None
    return cuota(r)


def universo(h):
    a = pd.read_csv(INV / "flujo_anuncios_tesoro.csv")
    x = a.loc[a.tipo.eq("nominal") & ~a.fecha.isin(ANOMALAS)].copy()
    x.index = pd.DatetimeIndex(x.fecha)
    if not x.index.is_unique or not x.index.isin(h.index).all():
        raise ValueError("Calendario incompatible")
    return x.loc[h.loc[x.index].market_close.dt.hour.eq(16), ["plazo"]].sort_index()


def descargar(x):
    grupos = {}
    for grupo in ("Note", "Bond"):
        with urlopen(
            Request(URL + grupo, headers={"User-Agent": "Mozilla/5.0 (PROBABLE)"}), timeout=60
        ) as respuesta:
            filas = json.load(respuesta)
        for r in filas:
            dia = pd.Timestamp(r["competitiveAuctionCloseDate"][:10])
            if not 2016 <= dia.year <= 2024:
                raise ValueError("Fecha de subasta fuera de protocolo")
            if (
                dia not in x.index
                or r["type"] == "TIPS"
                or r["securityType"] not in ("Note", "Bond")
            ):
                continue
            if r["originalSecurityTerm"] == f"{x.at[dia, 'plazo']}-Year":
                grupos.setdefault(dia, []).append(r)
    return x.assign(
        cuota=[
            publicacion(grupos[d][0]) if len(grupos.get(d, [])) == 1 else np.nan for d in x.index
        ]
    )


def predecir(x):
    if (
        not x.index.is_unique
        or not x.index.is_monotonic_increasing
        or not x.index.year.isin(range(2016, 2025)).all()
    ):
        raise ValueError("Cronología inválida")
    z = x.dropna(subset=["cuota"]).copy()
    if not z.cuota.between(0, 1).all():
        raise ValueError("Cuota inválida")
    z["mediana"] = z.groupby("plazo").cuota.transform(lambda c: c.shift().rolling(6).median())
    z["lado"] = np.sign(z.mediana - z.cuota)
    return z


def retornos(carpeta, h):
    p = carpeta / "tlt_15m_sip_20160101_20250101.parquet"
    b = leer(p, "timestamp", columnas=["timestamp", "symbol", "open", "close"]).set_index(
        "timestamp"
    )
    if set(b.symbol) != {"TLT"} or not b.index.is_unique:
        raise ValueError("Serie incorrecta o duplicada")
    return ventana(b, h)


def ventana(b, h):
    completo = h.market_close - h.market_open == pd.Timedelta(minutes=390)
    a = b.open.reindex(h.market_open + pd.Timedelta(minutes=270)).to_numpy()
    z = b.close.reindex(h.market_close - pd.Timedelta(minutes=15)).to_numpy()
    ok = completo & np.isfinite(a) & np.isfinite(z) & (a > 0) & (z > 0)
    return pd.Series((z / np.where(ok, a, np.nan) - 1) * 10000, index=h.index)


def medir(x, r):
    z = predecir(x)
    salida = {}
    for nombre, (ini, fin) in BLOQUES.items():
        b = z.loc[str(ini) : str(fin)]
        lados = b.lado.dropna()
        lados = lados[lados != 0]
        cambios = r.reindex(lados.index).dropna()
        signo = lados.loc[cambios.index]
        n = len(signo)
        acierta = (signo * cambios > 0).astype(int)
        base = (cambios > 0).astype(int)
        neto = signo * cambios - COSTE
        salida[nombre] = {
            "calendario": len(x.loc[str(ini) : str(fin)]),
            "publicaciones": len(b),
            "calentamiento": int(b.lado.isna().sum()),
            "empates": int((b.lado == 0).sum()),
            "pronosticos": len(lados),
            "n": n,
            "cobertura": n / max(1, len(lados)),
            "aciertos": int(acierta.sum()),
            "siempre_sube": int(base.sum()),
            "cortos": int((signo < 0).sum()),
            "aciertos_cortos": int(acierta[signo < 0].sum()),
            "neto_pb": float(neto.mean()) if n else None,
            "doble_pb": float(neto.mean() - COSTE) if n else None,
            "anual": {
                str(y): {
                    "n": len(t),
                    "aciertos": int(acierta.loc[t.index].sum()),
                    "base": int(base.loc[t.index].sum()),
                    "neto_pb": float(t.mean()),
                }
                for y, t in neto.groupby(neto.index.year)
            },
        }
        if nombre == "juicio":
            salida[nombre]["p_holm"] = mensual(acierta - base)
    salida["pasa"] = bool(
        all(
            m["n"] >= 30
            and m["cobertura"] >= 0.90
            and m["aciertos"] > m["siempre_sube"]
            and m["neto_pb"] > 0
            for m in salida.values()
        )
        and salida["juicio"]["p_holm"] < 0.05
    )
    return salida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument(
        "--publicaciones", type=Path, help="Copia pública de cuotas para réplica sin red"
    )
    a = parser.parse_args()
    h = horarios()
    x = universo(h)
    if a.publicaciones:
        d = pd.read_csv(
            a.publicaciones,
            parse_dates=["fecha"],
            index_col="fecha",
            converters={"cuota": lambda x: float(x) if x else np.nan},
        )
        if not d.plazo.equals(x.plazo):
            raise ValueError("Muestra de referencia distinta")
    else:
        d = descargar(x)
    carpeta = INV.parent / "salidas" / "pd1"
    carpeta.mkdir(parents=True, exist_ok=True)
    d.to_csv(carpeta / "cuotas.csv", index_label="fecha", lineterminator="\n")
    r = retornos(a.carpeta, h)
    resultado = medir(d, r)
    resultado["sha256_retornos"] = hashlib.sha256(
        r.to_csv(lineterminator="\n").encode()
    ).hexdigest()
    contenido = json.dumps(resultado, indent=2, ensure_ascii=False, allow_nan=False)
    (carpeta / "resultado.json").write_text(contenido + "\n", encoding="utf8")
    print(contenido)


if __name__ == "__main__":
    main()
