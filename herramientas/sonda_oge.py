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
s, t = g("PAS%20Filings%20by%20Date?ReadViewEntries&OutputFormat=JSON&Count=30&ExpandView")
print(s, len(t), len(re.findall("Trump", t)), t[:1500])
s, t = g("https://extapps2.oge.gov/web/OGE.nsf/Officials%20Individual%20Disclosures%20Search%20Collection?OpenForm")
print("COLECCION", s, len(t), "Trump:", len(re.findall("Trump", t)))
for m in re.finditer(r"(?i)ajax|DataTable\(|API\.xsp|rest\b", t):
    print("...", re.sub(r"\s+", " ", t[max(0, m.start() - 150):m.start() + 500]))
for x in set(re.findall(r'src="([^"]+)"', t)):
    if "oge.nsf" in x.lower() and "Javascript" in x:
        s2, t2 = g("https://extapps2.oge.gov" + x if x.startswith("/") else x)
        for m in re.finditer(r"API\.xsp|/rest", t2):
            print("JS", x, re.sub(r"\s+", " ", t2[max(0, m.start() - 200):m.start() + 300]))
