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
for u in ["PAS+Index?ReadViewEntries&OutputFormat=JSON&ExpandView&Count=1000"] + [f"PAS+Index?ReadViewEntries&OutputFormat=JSON&StartKey={k}&Count=1000&ExpandView" for k in ("Pr", "Tr", "The", "White", "J")]:
    s, t = g(u)
    print(u, s, len(t), "Trump:", len(re.findall("Trump", t)), re.findall(r"[^{}]{0,200}Trump[^{}]{0,200}", t)[:3], [m for m in re.findall(r'"0": "([^\[<"]{5,90})', t)][-1:])
for u in ("https://extapps2.oge.gov/201/Presiden.nsf?ReadViews", "https://extapps2.oge.gov/201/Presiden.nsf", "https://extapps2.oge.gov/201/Presiden.nsf/PAS+Index?OpenView",
          "President?ReadViewEntries&OutputFormat=JSON", "PAS%20Index?SearchView&Query=Trump&Count=50"):
    s, t = g(u)
    print("--", u, s, len(t), "Trump:", len(re.findall("Trump", t)), sorted(set(re.findall(r"""(?:href|url|ajax|src)\W{1,4}["']([^"']{8,160})""", t)))[:60])
