"""Sonda temporal 7: textos."""
import base64
import json
import zlib

from herramientas import fuentes_publicas as fp

B = "https://extapps2.oge.gov/201/Presiden.nsf/PAS+Index/"
print("== API")
o = {}
for u in ("20A6220DE9740AF085258EB400334364/$FILE/Donald-J-Trump-11.01.2026-278T%20optimized%20version.pdf", "0BDCCCE7DE13AEFA85258E8A002DE2B5/$FILE/Donald-J-Trump.09.17.2026-278T.pdf",
          "E590116FC9631E9885258E7A002DE209/$FILE/Donald-J-Trump-09.8.2026-278T.pdf"):
    try:
        o[u[:8]] = fp.texto_pdf(B + u)
        print(u[:8], len(o[u[:8]]))
    except Exception as e:
        print(u[:8], type(e).__name__, e)
try:
    o["sec"] = [(x["ticker"], x["title"]) for x in json.loads(fp.bajar("https://www.sec.gov/files/company_tickers.json")).values()]
    print("sec", len(o["sec"]))
except Exception as e:
    print("sec", type(e).__name__, e)
t = base64.b64encode(zlib.compress(json.dumps(o).encode(), 9)).decode()
for i in range(0, len(t), 3000):
    print("BLOB", t[i:i + 3000])
