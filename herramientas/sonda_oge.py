"""Sonda temporal 2."""
import json

import requests

B = "https://extapps2.oge.gov/201/Presiden.nsf/"
H = {"User-Agent": "Mozilla/5.0 PROBABLE investigacion"}
for u in ("PAS+Index?ReadViewEntries&OutputFormat=JSON&ExpandView&Count=5000", "PAS+Index?ReadViewEntries&OutputFormat=JSON&StartKey=Trump&Count=40&ExpandView"):
    r = requests.get(B + u, headers=H, timeout=120)
    print("== API", u, r.status_code, len(r.content))
    try:
        v = json.loads(r.text, strict=False)["viewentry"]
    except ValueError as e:
        print(e, r.text[:500])
        continue
    print(len(v))
    i = [k for k, x in enumerate(v) if "Trump, Donald" in json.dumps(x)]
    print(i[:3])
    for x in v[i[0]:i[0] + 5] if i else []:
        print(json.dumps(x)[:1500])
r = requests.head(B + "PAS+Index/20A6220DE9740AF085258EB400334364/$FILE/Donald-J-Trump-11.01.2026-278T%20optimized%20version.pdf", headers=H, timeout=60)
print(dict(r.headers))
r = requests.get("https://www.sec.gov/files/company_tickers.json", headers={"User-Agent": "PROBABLE investigacion research@probable.invalid"}, timeout=60)
print(r.status_code, r.text[:300])
from herramientas import fuentes_publicas as fp
import io, zipfile, re
from datetime import date
