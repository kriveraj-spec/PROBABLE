import time,sys
from datetime import date,datetime,timedelta,UTC
import numpy as np
from herramientas import operaciones as op
from probable import footprint as fp
for s in ("BTCUSDT","ETHUSDT"):
    for d in (date(2018,6,4),date(2020,6,3),date(2021,5,19),date(2022,10,12),date(2023,3,1),date(2024,6,5)):
        a=time.time(); r=op.binance_dia(s,d); b=time.time()
        print(s,d,None if r is None else len(r),f"{b-a:.1f}s", None if r is None else f"tick={np.mean(fp.regla_tick(r.precio.to_numpy())==r.lado):.3f} tickvol={np.average(fp.regla_tick(r.precio.to_numpy())==r.lado,weights=r.cantidad):.3f}",flush=True)
        if r is not None:
            a=time.time(); h=fp.construir(r.t.to_numpy(),r.precio.to_numpy(),r.cantidad.to_numpy(),r.lado.to_numpy(),fp.paso_redondo(r.precio.iloc[0]*.004),np.datetime64(d),96); fp.lecturas(h); print("  huella",h.compra.shape,f"{time.time()-a:.1f}s")
t=datetime.now(UTC).replace(second=0,microsecond=0)
try:
    r=op.binance_vivo("BTCUSDT",t-timedelta(minutes=15),t); print("vivo",len(r),r.t.min(),r.t.max(),flush=True)
except Exception as e: print("vivo falla",repr(e)[:200])
for s,ini in (("SPY",datetime(2024,6,5,14,0,tzinfo=UTC)),("NVDA",datetime(2024,6,5,14,0,tzinfo=UTC))):
    a=time.time(); r=op.acciones(s,ini,ini+timedelta(minutes=30)); print(s,"ops 30min",len(r),f"{time.time()-a:.0f}s")
    a=time.time(); q=op.cotizaciones(s,ini,ini+timedelta(minutes=5)); print(s,"cot 5min",len(q),f"{time.time()-a:.0f}s")
    r=r[r.t<q.t.max()]; i=np.searchsorted(q.t.to_numpy(),r.t.to_numpy(),"left")-1; ok=i>=0; r=r[ok]; i=i[ok]
    lr=fp.lee_ready(r.precio.to_numpy(),q.bid.to_numpy()[i],q.ask.to_numpy()[i]); g=(lr!=0)&(r.lado!=0)
    print(s,"tick vs lee-ready",np.mean(lr[g]==r.lado[g]),"por vol",np.average(lr[g]==r.lado[g],weights=r.cantidad[g]))
r=op.acciones("SPY",t-timedelta(minutes=33),t-timedelta(minutes=17)); print("SPY sip reciente",len(r),r.cantidad.sum())
r2=op.acciones("SPY",t-timedelta(minutes=33),t-timedelta(minutes=17),feed="iex"); print("SPY iex",len(r2),r2.cantidad.sum())
