"""Laboratorio privado, sin conexión. Protocolo en investigacion/CX04.md."""

import argparse
import io
import json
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
    for a in ("spy", "gld", "tlt") + (("qqq",) if k==5 else ()):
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
    w = np.ones(len(precios)-1,dtype=int)
    ventana = deque(maxlen=5)
    diario = []
    inicio = None
    for i, sale in enumerate(veto[:len(w)]):
        # Registrar el regreso de ayer. Nunca usar el cierre de ejecución de hoy.
        if inicio is not None and not veto[i-1]:
            ahorro = float(np.log(precios[inicio]/precios[i-1]) + 2*np.log1p(-0.000118))
            diario[-1].update(fin=i-1, ahorro=ahorro)
            ventana.append(ahorro)
            inicio = None
        if sale:
            if inicio is None:
                inicio = i
                aciertos = sum(z>0 for z in ventana)
                aceptar = len(ventana)==5 and aciertos>=3 and sum(ventana)>0
                diario.append(dict(inicio=i, positivos=aciertos, previos=len(ventana),
                                   saldo=sum(ventana), aceptar=aceptar))
            w[i]=int(not diario[-1]["aceptar"])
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
    if k==3:
        return memoria(veto.to_numpy(),x.spy.to_numpy())[0]
    raise ValueError(k)


def debate(x):
    """Posiciones 1 SPY, 2 QQQ. El argumento y la objeción sólo ven cierres anteriores."""
    w=np.ones(len(x)-1,dtype=int)
    r=x[["spy","qqq"]].pct_change(fill_method=None).to_numpy()
    meses=x.index.to_period("M")
    estado=1
    friccion=-2*(np.log1p(-.000118)+np.log1p(-.0003))
    cuentas={"consultas":0,"propuestas":0,"rechazos_riesgo":0}
    for i in range(64,len(w)):
        if meses[i]!=meses[i-1]:
            datos=r[i-63:i]
            exceso=np.log1p(datos[:,1])-np.log1p(datos[:,0])
            propone=bool(np.sort(exceso)[:-2].sum()>friccion)
            a,b=np.sqrt(np.mean(np.minimum(datos,0)**2,axis=0))
            objeta=bool(b>1.25*a)
            cuentas["consultas"]+=1
            cuentas["propuestas"]+=int(propone)
            cuentas["rechazos_riesgo"]+=int(propone and objeta)
            estado=2 if propone and not objeta else 1
        w[i]=estado
    return w,cuentas


def libro(w, r, m=1):
    # Código 0 para efectivo. Comprar y vender cada pata una única vez.
    antes = np.r_[0, w[:-1]]
    coste = np.log1p(-m*np.array([0,.000118,.0003]))
    if r.ndim==1:
        bruto=w*r
    else:
        bruto=r[np.arange(len(w)),w-1]
    pasos=np.log1p(bruto)+(antes!=w)*(coste[antes]+coste[w])
    pasos[-1]+=coste[w[-1]]
    return pasos


def resumen(y):
    v = np.exp(np.r_[0, y.cumsum()])
    return [float(100 * (v[-1] - 1)), float(100 * (1 - v / np.maximum.accumulate(v)).max())]


def analogos(x, archivo):
    """El calendario es conocido. Ninguna consulta incluye su propio resultado."""
    w=np.ones(len(x)-1,dtype=int)
    meses=x.index.to_period("M")
    inicios=np.flatnonzero(~meses.duplicated())
    diario=[]
    for anterior,i in zip(inicios[1:-1],inicios[2:]):
        clave=tuple((x.iloc[i-1]>x.iloc[anterior-1]).tolist())
        previos=archivo.setdefault(clave,[])
        if previos and previos[-1][0]>=x.index[i]:
            raise ValueError("El recuerdo pertenece al presente o al futuro")
        valores=[a for _,a in previos]
        acepta=bool(len(valores)>=3 and np.median(valores)>0 and sum(valores)>0)
        fin=np.flatnonzero(meses==meses[i])[-1]
        if acepta:
            w[i:fin]=0
        # Calificación posterior al último cierre, disponible en el siguiente ciclo.
        ahorro=float(np.log(x.spy.iloc[i]/x.spy.iloc[fin])+2*np.log1p(-.000118))
        diario.append({"entrada":str(x.index[i].date()),"previos":len(valores),
                       "acepta":acepta,"positivo":ahorro>0})
        previos.append((x.index[fin],ahorro))
    return w, {"consultas":len(diario),"sin_tres":sum(d["previos"]<3 for d in diario),
               "vetos":sum(d["acepta"] for d in diario),
               "favorables":sum(d["acepta"] and d["positivo"] for d in diario)}


def medir(x, k, archivo=None):
    extra={}
    if k==5:
        w,extra=debate(x)
    elif k==4:
        w,extra=analogos(x,archivo)
    elif k==3:
        w, diario=memoria(alerta(x)[0].to_numpy(),x.spy.to_numpy())
        for elegido,nombre in [(True,"aceptados"),(False,"ignorados")]:
            episodios=[d for d in diario if d["aceptar"]==elegido]
            cerrados=[d["ahorro"] for d in episodios if "ahorro" in d]
            extra[nombre]={"n":len(episodios),"cerrados":len(cerrados),
                           "positivos":sum(z>0 for z in cerrados)}
    else:
        w=posiciones(x,k)
    r = x.spy.pct_change().to_numpy()[1:]
    if k==5:
        r=x[["spy","qqq"]].pct_change(fill_method=None).to_numpy()[1:]
        extra.update(qqq=resumen(libro(np.full_like(w,2),r)), cambios=int(np.count_nonzero(np.diff(w))), en_qqq=int(sum(w==2)))
    base = np.ones_like(w)
    a, b = libro(w, r), libro(base, r)
    giros = np.array([libro(np.roll(w, i), r).sum() for i in range(len(w))])
    dif = a - b
    estres = np.sort(dif)[:-5].sum()
    doble = (libro(w, r, 2) - libro(base, r, 2)).sum()
    propio, spy = resumen(a), resumen(b)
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
            propio[0] > max(0, spy[0]) and propio[1] < spy[1] and min(estres, doble) > 0
        ),
    }


def vuelta(x, k):
    archivo={}
    a, b = [medir(x.loc[i:j], k,archivo) for i, j in [("2016", "2021"), ("2022", "2024")]]
    alfa = 0.05 / (k * (k + 1))
    return {
        "diseno": a,
        "juicio": b,
        "alfa": alfa,
        "pasa": a["robusta"] and b["robusta"] and b["p"] < alfa,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("datos", type=Path)
    p.add_argument("k", type=int)
    args = p.parse_args()
    print(json.dumps(vuelta(leer(args.datos,args.k), args.k), allow_nan=False))
