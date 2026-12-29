"""Sonda temporal 4."""
import json
import re

import requests

B = "https://extapps2.oge.gov/201/Presiden.nsf/"
H = {"User-Agent": "Mozilla/5.0 PROBABLE investigacion"}


def g(u):
    try:
        r = requests.get(u if u.startswith("http") else B + u, headers=H, timeout=90)
        return r.status_code, r.text
    except requests.RequestException as e:
        return 0, str(e)


print("== API")
s, t = g("https://extapps2.oge.gov/web/OGE.nsf/Officials%20Individual%20Disclosures%20Search%20Collection?OpenForm")
i = t.find('"columns"')
print(re.sub(r"\s+", " ", t[i:i + 3500]))
A = "API.xsp/v3/rest?draw=1&start=0&length=%d&search%%5Bvalue%%5D=%s&search%%5Bregex%%5D=false&order%%5B0%%5D%%5Bcolumn%%5D=0&order%%5B0%%5D%%5Bdir%%5D=desc"
cols = "".join(f"&columns%5B{k}%5D%5Bdata%5D={c}&columns%5B{k}%5D%5Bsearchable%5D=true&columns%5B{k}%5D%5Borderable%5D=true&columns%5B{k}%5D%5Bsearch%5D%5Bvalue%5D=" for k, c in enumerate(("docDate", "name", "agency", "title", "type")))
for q in ("Trump", "Trump%2C%20Donald"):
    s, t = g(A % (40, q) + cols)
    print("--", q, s, len(t), t[:6000])
