"""Experimentos H en adelante. Sólo simulación histórica aislada, sin credenciales."""

import argparse
import hashlib
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mc

from herramientas.cx04 import leer, presupuesto

COSTE=1.18e-4
SORTEOS=20000


def aprender(r):
    """Índice de cada fila = fecha del resultado. Se decide dos cierres antes."""
    s=r.pow(2).rolling(20).mean().pow(.5).shift(2)
    perdida=-r/s.where(s>0)
    q=perdida.shift(2).rolling(126,min_periods=63).quantile(.9)
    return (s.where(s>0)*q).clip(lower=0)


def dimensionar(q,tope=.01):
    if not math.isfinite(tope) or tope<=0:
        raise ValueError("Presupuesto inválido")
    w=pd.Series(0.,index=q.index)
    for nivel in (.25,.50,.75,1.):
        w.loc[(q>=0)&(nivel*q<=tope)]=nivel
    return w


def vetar(r,q):
    exceso=(-r>q).where(q.notna()&r.notna()).astype(float)
    return exceso.shift(2).rolling(10).sum()>=3


def negociar(antes,objetivo,c=COSTE):
    """Compra positiva y venta negativa, ambas sobre capital anterior al coste."""
    cambio=objetivo-antes
    return cambio/(1+c*objetivo*np.sign(cambio))


def cartera(r,w,c=COSTE,*,liquidar=True):
    """Pesos tras costes, forma (..., días). No hace falta aproximar la rotación."""
    r=np.asarray(r,dtype=float)
    w=np.asarray(w,dtype=float)
    if (r.ndim!=1 or w.ndim not in (1,2) or w.shape[-1]!=len(r) or not len(r)
        or not np.isfinite(r).all() or (r<=-1).any() or not ((w>=0)&(w<=1)).all() or not 0<=c<1):
        raise ValueError("Cartera fuera de dominio")
    bruto=w*r
    deriva=w*(1+r)/(1+bruto)
    antes=np.zeros_like(w)
    antes[...,1:]=deriva[...,:-1]
    giro=np.abs(negociar(antes,w,c))
    pasos=np.log1p(-c*giro)+np.log1p(bruto)
    if liquidar:
        pasos[...,-1]+=np.log1p(-c*deriva[...,-1])
    return pasos


NIVELES=np.arange(5)/4


def sombras(r):
    """Cinco historiales diarios. El último día del archivo no lleva coste especial."""
    w=np.broadcast_to(NIVELES[:,None],(5,len(r)))
    neto=cartera(np.asarray(r),w,liquidar=False)
    return (neto-2*np.maximum(0.,-np.expm1(neto)-.01)).T


def grupos(q):
    return np.where(q.isna(),-1,np.searchsorted([.01,.02],q))


def elegir(r,q):
    """Diario de K. La información que vence hoy no afecta a la elección en curso."""
    if not r.index.equals(q.index) or r.iloc[1:].isna().any():
        raise ValueError("Historias incompatibles")
    utilidad=sombras(r.iloc[1:])
    memoria=[deque(maxlen=126) for _ in range(3)]
    contexto=grupos(q)
    objetivos=dimensionar(q).to_numpy(copy=True)
    n=np.zeros(len(q),dtype=int)
    for t,grupo in enumerate(contexto):
        # La primera fila de r carece de retorno. La fila j de utilidad corresponde a r[j+1].
        if t>=3 and contexto[t-2]>=0:
            memoria[contexto[t-2]].append(utilidad[t-3])
        if grupo<0:
            continue
        casos=memoria[grupo]
        n[t]=len(casos)
        if n[t]>=20:
            valor=np.mean(casos,axis=0)-COSTE*np.abs(NIVELES-objetivos[t-1])
            objetivos[t]=NIVELES[np.argmax(valor)]
    return pd.DataFrame({"r":r,"q":q,"w":objetivos,"grupo":contexto,"recuerdos":n})


def mantener(r,peso):
    """Mismas comisiones. Comprar una vez y liquidar al final."""
    valor=np.cumprod(1+r)*peso
    riqueza=(1-peso+valor)/(1+COSTE*peso)
    riqueza[-1]-=valor[-1]*COSTE/(1+COSTE*peso)
    return np.diff(np.log(np.r_[1.,riqueza]))


def estadisticas(log):
    v=np.exp(np.r_[0.,log.cumsum()])
    r=np.expm1(log)
    return dict(neto=100*(v[-1]-1),caida=100*(1-v/np.maximum.accumulate(v)).max(),
                vol=100*r.std()*np.sqrt(252),peor=100*r.min(),
                cola=100*np.sort(r)[:math.ceil(.05*len(r))].mean(),perdidas=int(sum(r<-.01)))


def periodo(w):
    for p in range(1,len(w)+1):
        if len(w)%p==0 and np.array_equal(w[p:],w[:-p]):
            return p
    raise ValueError("Vector vacío")


def sesiones(datos):
    from herramientas.integridad_sip import leer_rango,sesion_historica
    b=leer_rango(datos/"spy_15m_sip_20160101_20250101.parquet","2025-01-01")
    if set(b.symbol)!={"SPY"}:
        raise ValueError("Símbolo inesperado")
    s=sesion_historica(b,"2025-01-01")
    h=mc.get_calendar("NYSE").schedule("2016-01-01","2024-12-31")
    n=(h.market_close-h.market_open)//pd.Timedelta(minutes=15)
    g=s.groupby("fecha")
    if not g.size().equals(n) or not np.array_equal(g.cumcount(),s.franja):
        raise ValueError("Calendario incompleto o barras desordenadas")
    return s


def dos_horas(s,spy):
    from probable import intradia
    from herramientas.lab25 import realizada
    perfil=intradia.perfil(s[s.fecha<"2016-04-01"])
    previa=realizada(s)[1].shift()/100
    rv=intradia.rv_sesion(s).loc[s.franja.eq(6)]
    rv.index=s.loc[s.franja.eq(6),"fecha"]
    precios=s.pivot(index="fecha",columns="franja",values="close")
    if not precios.index.equals(spy.index) or not rv.index.equals(spy.index):
        raise ValueError("Sesiones SIP distintas de SPY")
    completa=precios[25].notna()
    sigma=intradia.sigma_en_curso(previa.reindex(spy.index),rv,perfil.loc[:6].sum())
    escala=pd.Series(sigma,index=spy.index)*math.sqrt(perfil.loc[9:16].sum()/252)
    intra=(precios[16]/precios[8]-1).where(completa,0.)
    validas=completa&(spy.index>="2016-04-01")
    pasado=(-intra/escala.where(escala>0))[validas].shift()
    q=escala*pasado.rolling(126,min_periods=63).quantile(.9).clip(lower=0)
    w=dimensionar(q,.004).where(completa,1.)
    return pd.DataFrame({"r":spy.pct_change(fill_method=None),"q":q,"w":w,
                         "intra":intra,"completa":completa})


def pausa(r,intra,w,c=COSTE):
    if (not np.isfinite(intra).all() or (intra<=-1).any()
        or not ((w>=0)&(w<=1)).all()):
        raise ValueError("Ventana o tamaño inválidos")
    despues=w*(1+intra)/(1+w*intra)
    pasos=np.log1p(r)-np.log1p(intra)+np.log1p(w*intra)
    pasos+=np.log1p(-c*np.abs(negociar(1.,w,c)))
    pasos+=np.log1p(-c*np.abs(negociar(despues,1.,c)))
    pasos[...,0]-=np.log1p(c)
    pasos[...,-1]+=np.log1p(-c)
    return pasos


def azar(anios,r,w,k,observado,intra=None,completa=None):
    rng=np.random.default_rng(26100+k)
    bloques=[]
    posibles=1
    for anio in np.unique(anios):
        ii=np.flatnonzero((anios==anio) if completa is None else (anios==anio)&completa)
        if not len(ii):
            continue
        posibles*=periodo(w[ii])
        bloques.append((ii,rng.integers(len(ii),size=SORTEOS)))
    sims=[]
    for inicio in range(0,SORTEOS,256):
        m=np.broadcast_to(w,(min(256,SORTEOS-inicio),len(w))).copy()
        for ii,g in bloques:
            m[:,ii]=w[ii[(np.arange(len(ii))-g[inicio:inicio+256,None])%len(ii)]]
        caminos=cartera(r,m) if intra is None else pausa(r,intra,m)
        sims.extend(caminos.sum(axis=1))
    null=np.array(sims)
    mejores=int(np.sum(null>=observado-1e-12))
    return {"azar":float(100*np.median(np.expm1(null))),"p":(1+mejores)/(1+SORTEOS),
            "igualan":mejores,"posibles":posibles}


def medir(df,peso,k):
    r=df.r.to_numpy()
    w=df.w.to_numpy()
    intra=df.intra.to_numpy() if k==10 else None
    completa=df.completa.to_numpy() if k==10 else None
    a=cartera(r,w) if intra is None else pausa(r,intra,w)
    b=mantener(r,1.)
    ref=mantener(r,peso)
    ataque=cartera(r,w,2*COSTE) if intra is None else pausa(r,intra,w,2*COSTE)
    doble=ataque.sum()-cartera(r,np.ones_like(r),2*COSTE).sum()
    sin5=np.sort(a-b)[:-5].sum()
    act,spy,pasivo=map(estadisticas,[a,b,ref])
    control=azar(df.index.year.to_numpy(),r,w,k,a.sum(),intra,completa)
    extra={}
    supera=True
    if k==10:
        extra.update(ventanas=int(completa.sum()),pausas=int(sum(w<1)))
    if k==11:
        h=cartera(r,dimensionar(df.q).to_numpy())
        extra["relativo_h"]=float(100*np.expm1(a.sum()-h.sum()))
        extra["grupos"]={}
        for g,t in df.groupby("grupo"):
            espera=t.w.eq(0)
            extra["grupos"][str(g)]={"dias":len(t),"peso_pct":float(t.w.mean()*100),
                "esperas":int(espera.sum()),"evito":int((espera&t.r.lt(0)).sum()),
                "sin_memoria":int(t.recuerdos.lt(20).sum())}
    if k==9:
        h=dimensionar(df.q).to_numpy()
        sin_veto=cartera(r,h)
        cambio=w!=h
        extra.update(cambio=int(cambio.sum()),evito=int(sum(cambio&(r<0))),
            relativo_h=float(100*np.expm1((a-sin_veto).sum())))
        supera=act["caida"]<estadisticas(sin_veto)["caida"] and a.sum()>sin_veto.sum()
    return {"desde":str(df.index[0].date()),"hasta":str(df.index[-1].date()),
        "n":len(df),"pesos":{str(i):int(sum(w==i/100)) for i in (0,25,50,75,100)},
        "exposicion":float(w.mean()*100),"cambios":int(np.count_nonzero(np.diff(w))),
        "excede_q":int(sum(-(df.intra if k==10 else df.r)>df.q)),"sin5_rel":float(100*np.expm1(sin5)),
        "doble_rel":float(100*np.expm1(doble)),"regla":act,"spy":spy,"pasivo":pasivo,"efectivo":0.,
        "mejora_perdidas":act["perdidas"]<min(spy["perdidas"],pasivo["perdidas"]),
        **extra,
        "robusta":bool(supera and act["neto"]>max(0,spy["neto"],pasivo["neto"])
                      and act["caida"]<spy["caida"] and min(sin5,doble)>0),
        **control}


def preparar(spy,k):
    if (not spy.index.is_monotonic_increasing or not spy.index.is_unique
        or not spy.index.year.isin(range(2016,2025)).all()
        or not np.isfinite(spy).all() or (spy<=0).any()):
        raise ValueError("Serie o tramo inválido")
    r=spy.pct_change(fill_method=None)
    q=aprender(r)
    if k==11:
        return elegir(r,q)
    w=dimensionar(q)
    if k==9:
        w=w.mask(vetar(r,q),0.)
    elif k!=8:
        raise ValueError("Turno no registrado")
    return pd.DataFrame({"r":r,"q":q,"w":w})


def evaluar(df,k):
    cal=df.loc["2016"].dropna().iloc[:63]
    if len(cal)!=63 or cal.r.std()==0:
        raise ValueError("Calibración insuficiente")
    bruto=(1+cal.r)/(1+cal.intra)*(1+cal.w*cal.intra)-1 if k==10 else cal.w*cal.r
    peso=float(np.clip(bruto.std()/cal.r.std(),0,1))
    i=df.index.get_loc(cal.index[-1])
    diseno=medir(df.iloc[i+2:].loc[:"2021"],peso,k)
    juicio=medir(df.loc["2022":"2024"].iloc[1:],peso,k)
    limite=presupuesto(k,min(1+SORTEOS,juicio["posibles"]))
    return {"peso_pasivo":peso,"ultimo_cal":str(cal.index[-1].date()),
            "diseno":diseno,"juicio":juicio,**limite,
            "pasa":bool(limite["resolucion_suficiente"] and diseno["robusta"]
                and juicio["robusta"] and juicio["p"]<limite["alfa"])}


def laboratorio(datos,k):
    spy=leer(datos).spy
    if k==10:
        s=sesiones(datos)
        resultado=evaluar(dos_horas(s,spy),k)
        resultado["sha256_sip"]=hashlib.sha256(s[["inicio","close"]].to_csv(index=False,lineterminator="\n").encode()).hexdigest()
    else:
        resultado=evaluar(preparar(spy,k),k)
    resultado["sha256_spy"]=hashlib.sha256(spy.to_csv(lineterminator="\n").encode()).hexdigest()
    return resultado


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("datos",type=Path)
    p.add_argument("turno",type=int,choices=[8,9,10,11])
    args=p.parse_args()
    print(json.dumps(laboratorio(args.datos,args.turno),indent=2,allow_nan=False))
