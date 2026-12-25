"""Cinco contrastes registrados en LAB-M03. No usa el experimentador ni escribe en su estado."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from scipy.optimize import brentq
from scipy.stats import binom

from investigacion.mente03.datos import CACHE, FIN, INICIO, RAIZ, bono, descargar, french, oficiales

DIRECTORIO = RAIZ / "investigacion" / "mente03"
TRAMOS = {"diseno": (2016, 2021), "juicio": (2022, 2024)}
FAMILIA = ("BCE", "BoE", "Europa", "Japon", "Gotobi")


def sesiones(k):
    return mcal.get_calendar(k).schedule(INICIO, FIN).index


def gotobi(jpx):
    if not jpx.is_monotonic_increasing or not jpx.is_unique:
        raise ValueError("Se requiere calendario ordenado")
    dias = pd.date_range("2016-01-01", FIN)
    nominal = dias[dias.day % 5 == 0]
    pos = jpx.searchsorted(nominal, side="right") - 1
    if pos.min() < 0 or jpx.max() != pd.Timestamp("2024-12-30"):
        raise ValueError("Calendario JPX truncado")
    return jpx[pos].unique()


def sensibilidad(n):
    """Diferencia en puntos sobre 50% para potencia 80%, alfa 1%, iid."""
    critico = int(binom.ppf(0.99, n, 0.5)) + 1
    if critico > n:
        return None
    p = brentq(lambda q: binom.sf(critico - 1, n, q) - 0.8, 0.5, 1.0)
    return float(100 * (p - 0.5))


def candidatos(lse, jpx):
    dias = pd.date_range("2016-01-01", FIN)
    calendarios = {
        "Gotobi": gotobi(jpx),
        "Plata": lse[lse.year >= 2016],
        "Nomina": dias[dias.day_of_week.isin([2, 4])],
        "Pensiones": dias[(dias.month % 2 == 0) & (dias.day == 15)],
        "Carbono": dias[(dias.month == 4) & (dias.day == 30) & (dias.year < 2024)].append(
            pd.DatetimeIndex(["2024-09-30"])
        ),
    }
    return {
        k: {
            "total": len(v),
            "juicio": int(sum(v.year >= 2022)),
            "min_pp": sensibilidad(int(sum(v.year >= 2022))),
        }
        for k, v in calendarios.items()
    }


def p_mensual(diferencias):
    if diferencias.empty:
        return 1.0
    bloques = diferencias.groupby(diferencias.index.to_period("M")).sum().to_numpy()
    bloques = bloques[abs(bloques) > 1e-12]
    n = len(bloques)
    if n <= 16:
        signos = 2 * ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1) - 1
        return float(np.mean(signos @ bloques >= bloques.sum() - 1e-12))
    rng = np.random.default_rng(20261223)
    extremos = 0
    for _ in range(20):
        signos = 2 * rng.integers(0, 2, (5000, n)) - 1
        extremos += int(np.sum(signos @ bloques >= bloques.sum() - 1e-12))
    return (1 + extremos) / 100001


def holm(p):
    if set(p) != set(FAMILIA) or not all(0 <= x <= 1 for x in p.values()):
        raise ValueError("Familia incompleta o p inválido")
    resultado = {}
    maximo = 0.0
    for i, k in enumerate(sorted(p, key=p.get)):
        maximo = max(maximo, p[k] * (len(p) - i))
        resultado[k] = min(maximo, 1.0)
    return resultado


def cociente(x, fin, inicio):
    return x.reindex(fin) / x.reindex(inicio).set_axis(fin) - 1


def emparejar(r, eventos, excluir):
    """Cada fecha tiene el mismo peso aunque haya diferente número de controles."""
    grupo = [r.index.to_period("M"), r.index.day_of_week]
    control = r.mask(r.index.isin(excluir))
    base = control.gt(0).astype(float).where(control.notna())
    return pd.DataFrame(
        {
            "r": r,
            "base": base.groupby(grupo).transform("mean"),
            "r_base": control.groupby(grupo).transform("mean"),
        }
    ).reindex(eventos)


def vispera(s, precios, fechas, ambos, ini, fin):
    a, b, d = s[:-2], s[1:-1], s[2:]
    ok = (a.year >= ini) & (d.year <= fin)
    r = cociente(precios, b[ok], a[ok]).set_axis(d[ok])
    return emparejar(r, fechas, ambos)


def divisas(jpx, precio, ini, fin):
    previo = jpx[:-1]
    dia = jpx[1:]
    salto = np.where(dia.day_of_week == 0, 3, 1)
    ok = (previo.year >= ini) & (dia.year <= fin) & ((dia - previo).days == salto)
    r = cociente(precio, dia[ok], previo[ok])
    todos = gotobi(jpx)
    return emparejar(r, todos[(todos.year >= ini) & (todos.year <= fin)], todos)


def fin_mes(s, accion, deuda, ini, fin):
    """No desplazar cierres por huecos ni usar la entrada al calcular la señal."""
    filas = {}
    for mes in pd.period_range(f"{ini}-01", f"{fin}-12", freq="M"):
        dias = s[s.to_period("M") == mes]
        anterior = s[s.to_period("M") == mes - 1]
        if len(dias) < 7 or anterior.empty:
            raise ValueError("Calendario incompleto")
        fechas = [anterior[-1], dias[-7], dias[-6], dias[-1]]
        a = accion.reindex(fechas).to_numpy()
        b = deuda.reindex(fechas).to_numpy()
        lado = np.sign(b[1] / b[0] - a[1] / a[0])
        r = a[3] / a[2] - b[3] / b[2]
        filas[dias[-1]] = (lado * r if lado != 0 else np.nan, float(r > 0), r)
    return pd.DataFrame.from_dict(filas, orient="index", columns=["r", "base", "r_base"])


def metricas(df, coste):
    if df.empty:
        return {"n": 0}
    r = df.r * 10000
    return {
        "n": len(r),
        "aciertos": int((r > 0).sum()),
        "acierto": float((r > 0).mean()),
        "control": float(df.base.mean()),
        "neto_pb": float(r.mean() - coste),
        "base_neto_pb": float(df.r_base.mean() * 10000 - coste),
        "doble_pb": float(r.mean() - 2 * coste),
    }


def resumir(tabla, coste, comunes=None):
    if not tabla.index.is_unique or tabla.empty:
        raise ValueError("Calendario vacío o duplicado")
    d = tabla.dropna()
    if not np.isfinite(d.to_numpy()).all():
        raise ValueError("Resultado no finito")
    r = metricas(d, coste)
    r.update(
        {
            "coste_pb": coste,
            "calendario": len(tabla),
            "cobertura": len(d) / len(tabla),
            "p": p_mensual((d.r > 0).astype(float) - d.base),
            "anual": {str(y): metricas(g, coste) for y, g in d.groupby(d.index.year)},
            "omitidas": tabla.index.difference(d.index).strftime("%Y-%m-%d").tolist(),
        }
    )
    if comunes is not None:
        r["sin_compartidas"] = metricas(d.loc[~d.index.isin(comunes)], coste)
    return r


def decidir(res):
    for tabla in res.values():
        for k, v in holm({k: r["p"] for k, r in tabla.items()}).items():
            tabla[k]["holm"] = v
    return {
        k: bool(
            res["juicio"][k]["holm"] < 0.05
            and all(
                r["n"] >= 18
                and r["cobertura"] >= 0.8
                and r["acierto"] > r["control"]
                and r["neto_pb"] > 0
                for r in [t[k] for t in res.values()]
            )
        )
        for k in FAMILIA
    }


def ejecutar(datos):
    fx, y_eur, y_jp = oficiales()
    eu, jp = french(datos, "Europe"), french(datos, "Japan")
    cambio = fx.JPY / fx.USD
    xetr, lse, jpx = [sesiones(k) for k in ["XETR", "LSE", "JPX"]]
    bancos = pd.read_csv(DIRECTORIO / "bancos.csv", index_col="fecha", parse_dates=["fecha"])
    comunes = bancos.index[bancos.index.duplicated()]
    out = {}
    for nombre, (ini, fin) in TRAMOS.items():
        tabla = {}
        for k, s in (("BCE", xetr), ("BoE", lse)):
            fechas = bancos.loc[bancos.banco == k].loc[str(ini) : str(fin)].index
            tabla[k] = resumir(vispera(s, eu, fechas, bancos.index, ini, fin), 6, comunes)
        tabla["Europa"] = resumir(fin_mes(xetr, eu / fx.USD, bono(y_eur, True), ini, fin), 12)
        tabla["Japon"] = resumir(fin_mes(jpx, jp * cambio, bono(y_jp, False), ini, fin), 12)
        tabla["Gotobi"] = resumir(divisas(jpx, cambio, ini, fin), 3)
        out[nombre] = tabla
    aprobadas = decidir(out)
    series = {"europe": eu, "japan": jp, "fx": fx, "aaa": y_eur, "jgb": y_jp}
    return {
        "tramos": out,
        "pasa": aprobadas,
        "planificacion": candidatos(lse, jpx),
        "sha256": {
            k: hashlib.sha256(x.to_csv(lineterminator="\n").encode()).hexdigest()
            for k, x in series.items()
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("datos", type=Path)
    p.add_argument("--descargar", action="store_true")
    args = p.parse_args()
    if args.descargar:
        descargar()
    resultado = ejecutar(args.datos)
    (CACHE / "resultado.json").write_text(
        json.dumps(resultado, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n"
    )
    for t, tabla in resultado["tramos"].items():
        for k, r in tabla.items():
            print(t, k, {c: round(v, 5) for c, v in r.items() if isinstance(v, (int, float))})
    print(resultado["pasa"], resultado["planificacion"])


if __name__ == "__main__":
    main()
