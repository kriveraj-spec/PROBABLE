"""Sonda temporal 3."""
import json
import re

import requests

B = "https://extapps2.oge.gov/201/Presiden.nsf/"
H = {"User-Agent": "Mozilla/5.0 PROBABLE investigacion"}
for u in ("PAS+Index?ReadViewEntries&OutputFormat=JSON&StartKey=Trump&Count=60&ExpandView",
          "PAS+Index?ReadViewEntries&OutputFormat=JSON&Start=1001&ExpandView&Count=1000"):
    r = requests.get(B + u, headers=H, timeout=120)
    print("== API", u, r.status_code, len(r.content))
    v = json.loads(r.text, strict=False)["viewentry"]
    print(len(v), json.dumps(v[1])[:1200])
    for x in v[:60]:
        t = " | ".join(re.sub(r"<[^>]*>", " ", str(list(e.values())[-1].get("0", list(e.values())[-1])) if isinstance(list(e.values())[-1], dict) else "") for e in x["entrydata"])
        print(x["@position"], t[:200])
r = requests.get(B + "PAS%20Index?SearchView&Query=Trump&Count=50", headers=H, timeout=60)
print("BUSCA", re.findall(r'href="([^"]*FILE[^"]*)"', r.text)[:5], len(r.text), re.findall(r"ajax[^;]{0,300}", r.text)[:3], [x for x in re.findall(r'(?:src|url)[=:]\s*["\']([^"\']+)', r.text)][-15:])
