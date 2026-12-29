"""Sonda temporal: ¿se pueden leer los informes de Trump en la oficina oficial (OGE)?"""
import io
import re

import requests
from pypdf import PdfReader

B = "https://extapps2.oge.gov/201/Presiden.nsf/"
H = {"User-Agent": "Mozilla/5.0 PROBABLE investigacion"}
for u in ("API.xsp/v2/rest?draw=1&start=0&length=20&search%5Bvalue%5D=Trump", "API.xsp/v2/rest", "PAS%20Index?SearchView&Query=Trump&Count=20",
          "PAS+Index?ReadViewEntries&OutputFormat=JSON&Count=5"):
    try:
        r = requests.get(B + u, headers=H, timeout=60)
        print("==", u, r.status_code, r.headers.get("content-type"), len(r.content), "\n", r.text[:1800])
    except requests.RequestException as e:
        print("==", u, e)
for u in ("20A6220DE9740AF085258EB400334364/$FILE/Donald-J-Trump-11.01.2026-278T%20optimized%20version.pdf",
          "0BDCCCE7DE13AEFA85258E8A002DE2B5/$FILE/Donald-J-Trump.09.17.2026-278T.pdf",
          "2BF91F890F718ACB85258E5B002DE16B/$FILE/Donald-J-Trump-08.12.2026-278T.pdf"):
    r = requests.get(B + "PAS+Index/" + u, headers=H, timeout=120)
    print("==", u, r.status_code, len(r.content))
    if r.ok:
        p = PdfReader(io.BytesIO(r.content))
        t = [x.extract_text() or "" for x in p.pages]
        print(len(t), "páginas; letras:", [len(x) for x in t][:8], "montos:", len(re.findall(r"\$[\d,]{4,}", "".join(t))))
        print(t[0][:1800], "\n--p3--\n", t[2][:2500])
