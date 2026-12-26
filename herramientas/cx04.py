"""Laboratorio privado, sin conexión. Protocolo en investigacion/CX04.md."""

import argparse
import hashlib
import io
import itertools
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mc


def cortar(f):
    yield next(f)
    for row in f:
        fecha = row.partition(b",")[0]
        if fecha > b"2024-12-31":
            raise ValueError("Falta el corte")
        if fecha >= b"2016-01-01":
            yield row
        if fecha == b"2024-12-31":
            return
    raise ValueError("Historia truncada")


def leer(d, k=1):
    calendario = mc.get_calendar("NYSE").valid_days("2016-01-01", "2024-12-31").tz_localize(None)
    panel = {}
    for a in ("spy", "gld", "tlt") + (("qqq",) if k in (5, 6, 7) else ()):
        with (d / "stooq" / f"{a}_us_d.csv").open("rb") as f:
            x = pd.read_csv(
                io.BytesIO(b"".join(cortar(f))), parse_dates=["Date"], index_col="Date"
            ).Close
        if not x.index.equals(calendario) or not np.isfinite(x).all() or x.min() <= 0:
            raise ValueError(f"{a}: revisar sesiones {calendario.difference(x.index)[:5]}")
        panel[a] = x
    return pd.DataFrame(panel)


def memoria(veto, precios):
    """Devuelve exposiciones y un diario auditable. Al cierre i sólo conocemos i−1."""
    w = np.ones(len(precios) - 1, dtype=int)
    ventana = deque(maxlen=5)
    diario = []
    inicio = None
    for i, sale in enumerate(veto[: len(w)]):
        # Registrar el regreso de ayer. Nunca usar el cierre de ejecución de hoy.
        if inicio is not None and not veto[i - 1]:
            ahorro = float(np.log(precios[inicio] / precios[i - 1]) + 2 * np.log1p(-0.000118))
            diario[-1].update(fin=i - 1, ahorro=ahorro)
            ventana.append(ahorro)
            inicio = None
        if sale:
            if inicio is None:
                inicio = i
                aciertos = sum(z > 0 for z in ventana)
                aceptar = len(ventana) == 5 and aciertos >= 3 and sum(ventana) > 0
                diario.append(
                    {
                        "inicio": i,
                        "positivos": aciertos,
                        "previos": len(ventana),
                        "saldo": sum(ventana),
                        "aceptar": aceptar,
                    }
                )
            w[i] = int(not diario[-1]["aceptar"])
    return w, diario


def alerta(x):
    pasado = x.shift(1)
    cambios = pasado.pct_change(fill_method=None)
    pierde = pasado < pasado.shift(20)
    juntos = cambios.gld.rolling(20).corr(cambios.tlt) > 0
    return pierde.gld & pierde.tlt & juntos, pierde.spy


def posiciones(x, k):
    veto, baja = alerta(x)
    if k == 1:
        return (~veto).astype(int).to_numpy()[:-1]
    if k == 2:
        return (~(veto & baja)).astype(int).to_numpy()[:-1]
    if k == 3:
        return memoria(veto.to_numpy(), x.spy.to_numpy())[0]
    raise ValueError(k)


def argumentos(datos):
    if datos.shape != (63, 2):
        raise ValueError("Se necesitan los 63 retornos anteriores")
    friccion = -2 * (np.log1p(-0.000118) + np.log1p(-0.0003))
    exceso = np.log1p(datos[:, 1]) - np.log1p(datos[:, 0])
    propone = bool(np.sort(exceso)[:-2].sum() > friccion)
    a, b = np.sqrt(np.mean(np.minimum(datos, 0) ** 2, axis=0))
    return propone, bool(b > 1.25 * a)


def cuota(x, obligatoria=True):
    w = np.ones(len(x) - 1, dtype=int)
    r = x[["spy", "qqq"]].pct_change(fill_method=None).to_numpy()
    bloques = []
    veces = [0, 0, 0]
    for ii in x.groupby(x.index.to_period("M")).indices.values():
        if ii[0] < 64 or len(ii) < 17:
            continue
        opciones = [ii[j] for j in (1, 6, 11)]
        bloques.append(opciones)
        for j, i in enumerate(opciones):
            if j == 2 and not obligatoria:
                break
            if j == 2 or argumentos(r[i - 63 : i]) == (True, False):
                w[i : i + 5] = 2
                veces[j] += 1
                break
    return w, bloques, veces


def condicionado(indice, w, r):
    """Iguales meses, operaciones y duración. Cambia sólo el día de entrada."""
    dif = np.log1p(r[:, 1]) - np.log1p(r[:, 0])
    valor = libro(w, r).sum()
    grupos = []
    meses = indice.to_period("M")
    for mes in meses[:-1][w == 2].unique():
        ii = np.flatnonzero(meses == mes)
        elegido = ii[:-1][w[ii[:-1]] == 2]
        if (
            len(elegido) != 5
            or elegido[0] <= ii[0]
            or elegido[-1] >= ii[-2]
            or not np.all(np.diff(elegido) == 1)
        ):
            raise ValueError("Bloque no comparable")
        grupos.append(np.array([dif[i : i + 5].sum() - dif[elegido].sum() for i in ii[1:-6]]))
    total = math.prod(map(len, grupos))
    if total <= 100000:
        saltos = np.array([sum(t) for t in itertools.product(*grupos)])
        correccion = 0
    else:
        rng = np.random.default_rng(26107)
        saltos = sum(rng.choice(g, 100000) for g in grupos)
        correccion = 1
    denom = len(saltos) + correccion
    return {
        "p_condicional": float((correccion + np.count_nonzero(saltos >= -1e-12)) / denom),
        "denominador": denom,
        "meses_activos": len(grupos),
        "exacto": not correccion,
        "azar_condicional": float(np.median(100 * np.expm1(valor + saltos))),
    }


def controles(bloques, r):
    # Cinco intervalos por bloque. Los tres calendarios tienen dos
    # transiciones interiores por mes. Sólo cambian los retornos.
    fijo = np.ones(len(r), dtype=int)
    for i, _, _ in bloques:
        fijo[i : i + 5] = 2
    if not bloques:
        raise ValueError("Sin oportunidades comparables")
    dif = np.log1p(r[:, 1]) - np.log1p(r[:, 0])
    valor = libro(fijo, r).sum()
    tabla = np.array([[dif[i : i + 5].sum() for i in b] for b in bloques])
    idx = np.random.default_rng(261).integers(0, 3, (10000, len(bloques)))
    giros = valor + (tabla[np.arange(len(bloques)), idx] - tabla[:, 0]).sum(axis=1)
    return float(np.expm1(valor) * 100), float(np.median(np.expm1(giros)) * 100)


def debate(x):
    """Posiciones 1 SPY, 2 QQQ. El argumento y la objeción sólo ven cierres anteriores."""
    w = np.ones(len(x) - 1, dtype=int)
    r = x[["spy", "qqq"]].pct_change(fill_method=None).to_numpy()
    meses = x.index.to_period("M")
    estado = 1
    cuentas = {"consultas": 0, "propuestas": 0, "rechazos_riesgo": 0}
    for i in range(64, len(w)):
        if meses[i] != meses[i - 1]:
            propone, objeta = argumentos(r[i - 63 : i])
            cuentas["consultas"] += 1
            cuentas["propuestas"] += int(propone)
            cuentas["rechazos_riesgo"] += int(propone and objeta)
            estado = 2 if propone and not objeta else 1
        w[i] = estado
    return w, cuentas


def libro(w, r, m=1):
    # Código 0 para efectivo. Comprar y vender cada pata una única vez.
    if r.ndim not in (1, 2) or (r.ndim == 2 and r.shape[1] != 2) or len(w) != len(r) or not len(w):
        raise ValueError("Longitudes o número de activos incorrectos")
    if not np.isin(w, [0, 1] if r.ndim == 1 else [1, 2]).all():
        raise ValueError("Activo sin cotización")
    antes = np.r_[0, w[:-1]]
    coste = np.log1p(-m * np.array([0, 0.000118, 0.0003]))
    if r.ndim == 1:
        bruto = w * r
    else:
        bruto = r[np.arange(len(w)), w - 1]
    pasos = np.log1p(bruto) + (antes != w) * (coste[antes] + coste[w])
    pasos[-1] += coste[w[-1]]
    return pasos


def resumen(y):
    v = np.exp(np.r_[0, y.cumsum()])
    return [float(100 * (v[-1] - 1)), float(100 * (1 - v / np.maximum.accumulate(v)).max())]


def analogos(x, archivo):
    """El calendario es conocido. Ninguna consulta incluye su propio resultado."""
    if archivo is None:
        archivo = {}
    w = np.ones(len(x) - 1, dtype=int)
    meses = x.index.to_period("M")
    inicios = np.flatnonzero(~meses.duplicated())
    diario = []
    # Nunca usar inicios[0] como referencia. Al restar 1 se leería el final del tramo.
    for anterior, i in itertools.pairwise(inicios[1:]):
        clave = tuple((x.iloc[i - 1] > x.iloc[anterior - 1]).tolist())
        previos = archivo.setdefault(clave, [])
        if any(d >= x.index[i] for d, _ in previos):
            raise ValueError("El recuerdo pertenece al presente o al futuro")
        valores = [a for _, a in previos]
        acepta = bool(len(valores) >= 3 and np.median(valores) > 0 and sum(valores) > 0)
        fin = np.flatnonzero(meses == meses[i])[-1]
        if acepta:
            w[i:fin] = 0
        # Calificación posterior al último cierre, disponible en el siguiente ciclo.
        ahorro = float(np.log(x.spy.iloc[i] / x.spy.iloc[fin]) + 2 * np.log1p(-0.000118))
        diario.append(
            {
                "entrada": str(x.index[i].date()),
                "previos": len(valores),
                "acepta": acepta,
                "positivo": ahorro > 0,
            }
        )
        previos.append((x.index[fin], ahorro))
    return w, {
        "consultas": len(diario),
        "sin_tres": sum(d["previos"] < 3 for d in diario),
        "vetos": sum(d["acepta"] for d in diario),
        "favorables": sum(d["acepta"] and d["positivo"] for d in diario),
    }


def medir(x, k, archivo=None):
    extra = {}
    if k in (6, 7):
        w, bloques, veces = cuota(x, obligatoria=k == 6)
        extra["veces"] = veces
    elif k == 5:
        w, extra = debate(x)
    elif k == 4:
        w, extra = analogos(x, archivo)
    elif k == 3:
        w, diario = memoria(alerta(x)[0].to_numpy(), x.spy.to_numpy())
        for elegido, nombre in [(True, "aceptados"), (False, "ignorados")]:
            episodios = [d for d in diario if d["aceptar"] == elegido]
            cerrados = [d["ahorro"] for d in episodios if "ahorro" in d]
            extra[nombre] = {
                "n": len(episodios),
                "cerrados": len(cerrados),
                "positivos": sum(z > 0 for z in cerrados),
            }
    else:
        w = posiciones(x, k)
    r = x.spy.pct_change().to_numpy()[1:]
    if k in (5, 6, 7):
        r = x[["spy", "qqq"]].pct_change(fill_method=None).to_numpy()[1:]
        extra.update(
            qqq=resumen(libro(np.full_like(w, 2), r)),
            cambios=int(np.count_nonzero(np.diff(w))),
            en_qqq=int(sum(w == 2)),
        )
    base = np.ones_like(w)
    a, b = libro(w, r), libro(base, r)
    giros = np.array([libro(np.roll(w, i), r).sum() for i in range(len(w))])
    dif = a - b
    estres = np.sort(dif)[:-5].sum()
    doble = (libro(w, r, 2) - libro(base, r, 2)).sum()
    propio, spy = resumen(a), resumen(b)
    supera = True
    if k in (6, 7):
        meses = pd.Series(dif, index=x.index[:-1].to_period("M")).groupby(level=0).sum()
        sin_mes = float(np.expm1(dif.sum() - meses.max()) * 100)
        extra["sin_mes_rel"] = sin_mes
        if k == 6:
            fijo, azar_cuota = controles(bloques, r)
            extra.update(fijo=fijo, azar_cuota=azar_cuota)
            supera = propio[0] > max(fijo, azar_cuota) and sin_mes > 0
        else:
            extra.update(condicionado(x.index, w, r))
            supera = extra["meses_activos"] >= 12 and sin_mes > 0
    return {
        "regla": propio,
        "spy": spy,
        "efectivo": [0, 0],
        "azar": float(100 * np.expm1(np.median(giros))),
        "p": float(np.mean(giros >= a.sum() - 1e-12)),
        "n": len(w),
        "fuera": int(sum(w == 0)),
        **extra,
        "sin_cinco_pp_rel": float(100 * np.expm1(estres)),
        "doble_pp_rel": float(100 * np.expm1(doble)),
        "robusta": bool(
            supera and propio[0] > max(0, spy[0]) and propio[1] < spy[1] and min(estres, doble) > 0
        ),
    }


def presupuesto(k, n):
    """Resolución necesaria antes de gastar otro turno con giros de calendario."""
    if k < 1 or n < 1:
        raise ValueError("Turno y muestra deben ser positivos")
    alfa = 0.05 / (k * (k + 1))
    return {"alfa": alfa, "minimo_p": 1 / n, "resolucion_suficiente": 1 / n < alfa}


def vuelta(x, k):
    archivo = {}
    a, b = [medir(x.loc[i:j], k, archivo) for i, j in [("2016", "2021"), ("2022", "2024")]]
    limites = presupuesto(k, b.get("denominador", b["n"]))
    return {
        "diseno": a,
        "juicio": b,
        **limites,
        "pasa": limites["resolucion_suficiente"]
        and a["robusta"]
        and b["robusta"]
        and b.get("p_condicional", b["p"]) < limites["alfa"],
    }


def registro(datos):
    x = leer(datos, 6)
    resultados = {}
    for k, nombre in enumerate("ABCDEFG", 1):
        panel = x if k >= 5 else x.drop(columns="qqq")
        resultados[nombre] = vuelta(panel, k)
    return {
        "sha256": hashlib.sha256(x.to_csv(lineterminator="\n").encode()).hexdigest(),
        "vueltas": resultados,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("datos", type=Path)
    p.add_argument("k", type=int, choices=range(1, 8), nargs="?")
    args = p.parse_args()
    resultado = registro(args.datos) if args.k is None else vuelta(leer(args.datos, args.k), args.k)
    print(json.dumps(resultado, allow_nan=False, indent=2))
