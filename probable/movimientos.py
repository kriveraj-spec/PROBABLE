"""Movimientos públicos de grandes inversores, directivos y congresistas: cómo se leen los documentos oficiales.

Solo lectura de textos (sin red): quién es quién, qué compró o vendió y cuándo se hizo público. Lo usan el laboratorio
(`herramientas/labt4.py`), el seguidor diario (`herramientas/movimientos.py`) y la mente. La fecha que manda es siempre
la de publicación: antes de ese día nadie de fuera podía copiar nada."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from collections.abc import Callable
from datetime import date, datetime

# Nombre conocido → cómo aparece quien declara en EDGAR. Listas fijadas el 27-dic-2026, antes de ver resultados.
FONDOS = {
    "Warren Buffett": r"^BERKSHIRE HATHAWAY INC",
    "Bill Ackman": r"^PERSHING SQUARE",
    "Stanley Druckenmiller": r"^DUQUESNE FAMILY OFFICE",
    "George Soros": r"^SOROS FUND MANAGEMENT",
    "David Tepper": r"^APPALOOSA (MANAGEMENT )?L\.?P",
    "Dan Loeb": r"^THIRD POINT LLC",
    "Carl Icahn": r"^ICAHN CARL",
    "Seth Klarman": r"^BAUPOST GROUP",
    "David Einhorn": r"^(GREENLIGHT CAPITAL INC|DME CAPITAL MANAGEMENT)",
    "Michael Burry": r"^SCION ASSET MANAGEMENT",
    "Chase Coleman": r"^TIGER GLOBAL MANAGEMENT",
    "Philippe Laffont": r"^COATUE MANAGEMENT",
    "Stephen Mandel": r"^LONE PINE CAPITAL",
    "Andreas Halvorsen": r"^VIKING GLOBAL INVESTORS",
    "Paul Tudor Jones": r"^TUDOR INVESTMENT CORP",
    "Ray Dalio": r"^BRIDGEWATER ASSOCIATES",
    "Nelson Peltz": r"^TRIAN FUND MANAGEMENT",
    "Cathie Wood": r"^ARK INVESTMENT MANAGEMENT",
    "Li Lu": r"^HIMALAYA CAPITAL MANAGEMENT",
    "Chris Hohn": r"^TCI FUND MANAGEMENT",
}
ACTIVISTAS = {
    "Elliott (Paul Singer)": r"^ELLIOTT (ASSOCIATES|INVESTMENT MANAGEMENT|INTERNATIONAL)",
    "Starboard (Jeff Smith)": r"^STARBOARD VALUE",
    "Carl Icahn": r"^ICAHN CARL",
    "Bill Ackman": r"^PERSHING SQUARE",
    "Dan Loeb": r"^THIRD POINT",
    "ValueAct": r"^(VALUEACT|VA PARTNERS)",
    "Nelson Peltz": r"^TRIAN FUND MANAGEMENT",
    "JANA Partners": r"^JANA PARTNERS",
    "Corvex": r"^CORVEX MANAGEMENT",
    "Sachem Head": r"^SACHEM HEAD",
    "Engaged Capital": r"^ENGAGED CAPITAL",
    "Engine Capital": r"^ENGINE CAPITAL",
    "Land & Buildings": r"^LAND & BUILDINGS",
    "Ancora": r"^ANCORA (ADVISORS|ALTERNATIVES|CATALYST|HOLDINGS|MERLIN)",
    "Legion Partners": r"^LEGION PARTNERS",
    "David Einhorn": r"^(GREENLIGHT CAPITAL|DME CAPITAL)",
    "Glenview": r"^GLENVIEW CAPITAL",
    "John Paulson": r"^PAULSON & CO",
    "Blue Harbour": r"^BLUE HARBOUR",
    "Marcato": r"^MARCATO CAPITAL",
    "Impactive": r"^IMPACTIVE CAPITAL",
    "Warren Buffett": r"^BERKSHIRE HATHAWAY INC",
}
FORMAS_13D = ("SC 13D", "SCHEDULE 13D")
TRUMP = "Donald Trump"
AMBOS = "compra y vende"
SUBE, BAJA = "apuesta a que sube", "apuesta a que baja"
AVISO = "Es información pública y atrasada: la anoto y la califico, pero no la uso para decidir."


def persona(nombre: str, lista: dict[str, str]) -> str | None:
    n = re.sub(r"[,.]", "", nombre.upper()).strip()
    return next((quien for quien, patron in lista.items() if re.search(patron.replace(r"\.?", ""), n)), None)


def indice(texto: str) -> list[tuple[str, str, str, date, str]]:
    """Filas (formulario, nombre, CIK, fecha, archivo) de un índice `form.idx` de EDGAR, trimestral o diario."""
    filas = []
    for x in texto.splitlines():
        m = re.match(r"(\S.*?)\s{2,}(\S.*?)\s{2,}(\d+)\s+(\d{4}-?\d{2}-?\d{2})\s+(edgar/\S+)", x)
        if m:
            filas.append((m[1], m[2], m[3], datetime.strptime(m[4].replace("-", ""), "%Y%m%d").date(), m[5]))
    return filas


def cusip_valido(c: str) -> bool:
    """El noveno carácter de un CUSIP es un dígito de control: sirve para no confundirlo con otro código."""
    if not re.fullmatch(r"[0-9A-Z]{8}\d", c):
        return False
    suma = 0
    for i, x in enumerate(c[:8]):
        v = int(x) if x.isdigit() else ord(x) - 55
        v *= 1 + i % 2
        suma += v // 10 + v % 10
    return (10 - suma % 10) % 10 == int(c[8])


def cartera_13f(texto: str) -> tuple[date | None, dict[str, dict]]:
    """Fecha de la foto y acciones declaradas {CUSIP: {empresa, valor, titulos, peso}}, sin opciones ni bonos."""
    m = re.search(r"<(?:\w+:)?periodOfReport>\s*(\d{2})-(\d{2})-(\d{4})", texto)
    periodo = date(int(m[3]), int(m[1]), int(m[2])) if m else None
    if periodo is None and (m := re.search(r"CONFORMED PERIOD OF REPORT:\s*(\d{8})", texto)):
        periodo = datetime.strptime(m[1], "%Y%m%d").date()
    tabla = re.search(r"<(?:\w+:)?informationTable\b.*?</(?:\w+:)?informationTable>", texto, re.DOTALL)
    out: dict[str, dict] = {}
    if not tabla:
        return periodo, out
    limpio = re.sub(r"<(/?)\w+:", r"<\1", tabla[0])
    limpio = re.sub(r"<informationTable\b[^>]*>", "<informationTable>", limpio, count=1)
    for it in ET.fromstring(limpio).iter("infoTable"):
        def campo(ruta: str, it=it) -> str:
            return (it.findtext(ruta) or "").strip()
        if campo("putCall") or campo("shrsOrPrnAmt/sshPrnamtType").upper() != "SH":
            continue
        c = campo("cusip").upper().zfill(9)
        x = out.setdefault(c, {"empresa": campo("nameOfIssuer"), "valor": 0.0, "titulos": 0.0})
        x["valor"] += float(campo("value").replace(",", "") or 0)
        x["titulos"] += float(campo("shrsOrPrnAmt/sshPrnamt").replace(",", "") or 0)
    total = sum(x["valor"] for x in out.values())
    for x in out.values():
        x["peso"] = x["valor"] / total if total else 0.0
    return periodo, out


def cambios_13f(antes: dict[str, dict], ahora: dict[str, dict], minimo: float = 0.01) -> list[dict]:
    """Qué cambió entre dos fotos. Solo lo que pesa al menos `minimo` de la cartera en una de las dos."""
    out = []
    for c in sorted(antes.keys() | ahora.keys()):
        a, b = antes.get(c), ahora.get(c)
        peso = max((a or {}).get("peso", 0.0), (b or {}).get("peso", 0.0))
        if peso < minimo:
            continue
        if a is None:
            que = "compra nueva"
        elif b is None:
            que = "vende todo"
        else:
            r = b["titulos"] / a["titulos"] - 1 if a["titulos"] else 0.0
            que = "aumenta" if r >= 0.2 else "reduce" if r <= -0.2 else ""
        if que:
            x = b or a
            out.append({"cusip": c, "empresa": x["empresa"], "que": que, "peso": (b or {"peso": 0.0})["peso"]})
    return sorted(out, key=lambda x: -x["peso"])


def cusip_13d(texto: str) -> str | None:
    """CUSIP de la empresa en un 13D: el primero con dígito de control correcto cerca de la palabra CUSIP."""
    m = re.search(r"<(?:\w+:)?issuerCusip(?:Number)?>\s*([0-9A-Za-z]{9})\s*<", texto)
    if m and cusip_valido(m[1].upper()):
        return m[1].upper()
    plano = re.sub(r"&nbsp;|&#160;|<[^>]*>", " ", texto).upper()
    codigo = re.compile(r"(?<![0-9A-Z])[0-9A-Z]{6}[\s-]*[0-9A-Z]{2}[\s-]*\d(?![0-9A-Z])")

    def buenos(trozo: str) -> list[str]:
        limpios = (re.sub(r"[\s-]", "", x) for x in codigo.findall(trozo))
        return [x for x in limpios if cusip_valido(x) and sum(d.isdigit() for d in x) >= 4]

    for m in re.finditer(r"CUSIP", plano):
        if antes := buenos(plano[max(0, m.start() - 160):m.start()]):  # «037833100 (CUSIP Number)»
            return antes[-1]
        if despues := buenos(plano[m.end():m.end() + 160]):  # «CUSIP No. 037833100»
            return despues[0]
    return None


def indice_camara(xml: bytes) -> list[dict]:
    """Declaraciones de operaciones (tipo P) del índice anual de la Cámara de Representantes."""
    out = []
    for m in ET.fromstring(xml).iter("Member"):
        def campo(n: str, m=m) -> str:
            return (m.findtext(n) or "").strip()
        if campo("FilingType") != "P" or not campo("FilingDate"):
            continue
        out.append({"quien": " ".join(f"{campo('First')} {campo('Last')}".replace("Honorable", "").split()), "distrito": campo("StateDst"),
                    "publicado": datetime.strptime(campo("FilingDate"), "%m/%d/%Y").date(), "doc": campo("DocID")})
    return out


# Una operación: «Apple Inc. (AAPL) [ST] P 01/05/2022 01/06/2022 $1,001 - $15,000». Los PDF cambian mayúsculas al azar
# («(aMd)») y los de antes de 2018 no traen la etiqueta del tipo de activo.
_FECHAS = r"([PSEpse])\s*(?:\(partial\))?\s*(\d{2}/\d{2}/\d{4})\s*\d{2}/\d{2}/\d{4}\s*(?:Over\s*)?\$\s*([\d,]+)"
_OPERACION = re.compile(r"\(\s*([A-Za-z][A-Za-z.\-/]{0,6})\s*\)\s*(?:\[([A-Za-z]{2})\])?\s*" + _FECHAS)


def operaciones_camara(texto: str) -> list[dict]:
    """Compras y ventas de acciones de una declaración electrónica: solo las que llevan símbolo pegado a la operación y no
    dicen ser otra cosa (bonos, opciones, fondos)."""
    out = []
    for m in _OPERACION.finditer(re.sub(r"\s+", " ", texto.replace("\x00", ""))):
        simbolo, clase, lado, operado, monto = m.groups()
        lado = lado.upper()
        if (clase or "ST").upper() != "ST" or lado == "E":
            continue
        try:
            dia = datetime.strptime(operado, "%m/%d/%Y").date()
        except ValueError:
            continue
        out.append({"simbolo": simbolo.upper().replace("/", ".").replace("-", "."), "que": "compra" if lado == "P" else "vende",
                    "operado": dia, "monto_min": int(monto.replace(",", ""))})
    return out


def sin_leer_camara(texto: str) -> int:
    """Cuántas operaciones marcadas como acciones ([ST]) no se pudieron leer: para saber qué se pierde."""
    t = re.sub(r"\s+", " ", texto.replace("\x00", ""))
    leidas = sum((m[2] or "").upper() == "ST" for m in _OPERACION.finditer(t))
    return max(0, len(re.findall(r"\[ST\]", t, re.IGNORECASE)) - leidas)


def compra_directivo(texto: str) -> dict | None:
    """Compras en bolsa con su dinero (código P) de un consejero u oficial en un formulario 4. None si no hay."""
    m = re.search(r"<ownershipDocument>.*?</ownershipDocument>", texto, re.DOTALL)
    if not m:
        return None
    d = ET.fromstring(m[0])
    if (d.findtext("documentType") or "").strip() != "4":
        return None
    duenos, puesto = [], ""
    for o in d.iter("reportingOwner"):
        r = o.find("reportingOwnerRelationship")
        roles = {c for c in ("isDirector", "isOfficer") if r is not None and (r.findtext(c) or "").strip().lower() in ("1", "true")}
        if roles:
            duenos.append((o.findtext("reportingOwnerId/rptOwnerName") or "").strip())
            puesto = puesto or ((r.findtext("officerTitle") or "").strip() if "isOfficer" in roles else "consejero")
    if not duenos:
        return None
    valor, dias = 0.0, []
    for t in d.iter("nonDerivativeTransaction"):
        if (t.findtext("transactionCoding/transactionCode") or "").strip() != "P":
            continue
        try:
            valor += (float(t.findtext("transactionAmounts/transactionShares/value") or 0)
                      * float(t.findtext("transactionAmounts/transactionPricePerShare/value") or 0))
        except ValueError:
            continue
        dias.append((t.findtext("transactionDate/value") or "")[:10])
    simbolo = (d.findtext("issuer/issuerTradingSymbol") or "").strip().upper()
    if not valor or not re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", simbolo):
        return None
    return {"quien": duenos[0].title(), "puesto": puesto, "simbolo": simbolo,
            "empresa": (d.findtext("issuer/issuerName") or "").strip(), "monto": valor,
            "operado": min((x for x in dias if x), default="")}


# ---------------------------------------------------------------- informes 278-T del presidente (Oficina de Ética, OGE)
# Son PDF escaneados: el texto sale con letras cambiadas («lourchaso» = purchase, «9124/2026» = 9/24/2026). Lo que no se
# entiende no se adivina: se cuenta como no leído.
_IMPORTE_OGE = re.compile(r"[$Ss]\s?[\dIlDOos][\dIlDOos,. ]*\s*[-•–—].*$")
_BONO = re.compile(r"%|\bDUE\b|\bB/E\b|\bREV\b|\bNOTES?\b|\bBONDS?\b(?! (ETF|INDEX))|\bPFD\b|\bTREAS", re.IGNORECASE)
_TRAMOS = {1001: 15000, 15001: 50000, 50001: 100000, 100001: 250000, 250001: 500000, 500001: 1000000, 1000001: 5000000,
           5000001: 25000000, 25000001: 50000000}  # el formulario solo deja marcar uno de estos rangos
_SOBRAN = (r"\b(INCORPORATED|INC|CORPORATION|CORP|CORPORATIO|COMPANY|COMPANIES|COS|CO|LIMITED|LTD|PLC|LP|LLC|SA|NV|AG|SE|NEW|REIT|COM|THE|"
           r"CLASS|CL ?[A-C]|[A-C]|HOLDINGS|HOLDING|HLDGS|HLDG|GROUP|GRP|TRUST|DEL|DE|ADR|SPONSORED|IN|COR|SHS|SHARES|F|IRELAND|SERIES|GR|OH|OHIO|HL|TR|N|NON VOTING|STOCK)\b")
_ABREVIADO = {"NATL": "NATIONAL", "INTL": "INTERNATIONAL", "LABS": "LABORATORIES", "MATLS": "MATERIALS", "FINL": "FINANCIAL", "MTRS": "MOTORS",
              "MKTS": "MARKETS", "SYS": "SYSTEMS", "SVCS": "SERVICES", "SVC": "SERVICE", "TECH": "TECHNOLOGY", "TECHS": "TECHNOLOGIES", "PETE": "PETROLEUM",
              "MTN": "MOUNTAIN", "ENTMT": "ENTERTAINMENT", "PHARMACEUTIC": "PHARMACEUTICALS", "CAP": "CAPITAL", "MGMT": "MANAGEMENT", "RES": "RESOURCES",
              "INDS": "INDUSTRIES", "AMER": "AMERICA", "COMMUNICATN": "COMMUNICATIONS", "SOLUTION": "SOLUTIONS", "PPTYS": "PROPERTIES", "PWR": "POWER",
              "ELEC": "ELECTRIC", "GEN": "GENERAL", "PRODS": "PRODUCTS", "BANCORPORATION": "BANCORP", "FINANCIALS": "FINANCIAL", "CTLS": "CONTROLS", "WHSL": "WHOLESALE",
              "INSTRS": "INSTRUMENTS", "CORO": "CORP", "CORN": "CORP", "CORE": "CORP", "GROUO": "GROUP", "COS": "COMPANIES", "PMTS": "PAYMENTS", "PTS": "PARTS", "RUBR": "RUBBER",
              "ELECTRS": "ELECTRONICS", "RLTY": "REALTY", "MED": "MEDICAL", "INVT": "INVESTMENT", "NTNL": "NATIONAL"}
# lo que el informe llama de otra manera que la SEC
_ALIAS = {"IBM": "IBM", "GEAEROSPACE": "GE", "GOOGLE": "GOOGL", "DRHORTON": "DHI", "INTERNATIONALBUSINESSMACHS": "IBM", "ATANDT": "T"}


def indice_oge(r: dict, quien: str) -> list[dict]:
    """Informes de operaciones de esa persona en la respuesta del buscador de la OGE."""
    out = []
    for x in r.get("data", []):
        m = re.search(r"href='([^']*/PAS\+Index/([0-9A-F]{32})/[^']*)'[^>]*>\s*278 Transaction", x.get("type", ""))
        if m and x.get("name", "").startswith(quien):
            out.append({"doc": m[2], "enlace": m[1], "publicado": date.fromisoformat(x["docDate"][:10])})
    return sorted(out, key=lambda x: x["publicado"], reverse=True)


def _lado_oge(p: str) -> str | None:
    if "x" in p.lower() or sum(c.islower() for c in p) < 3:  # «exchange» es un canje; las mayúsculas son el nombre
        return None
    p = p.lower()
    if re.fullmatch(r"\W?[s$][ao][l1it][eo]", p):
        return "vende"
    return "compra" if len(p) >= 6 and re.search(r"rch|urc|n:h|rcn|rcl|r?dlase|cha[s$]|r[^a-z]*[ct]?[:,<>][^a-z]*ha|r[ae][>]a", p) else None


def _fecha_oge(p: str, publicado: date) -> date | None:
    """La fecha, con «/» leída como 1 o 7 si hace falta. None si no hay una sola lectura posible en el último año."""
    p = p.translate(str.maketrans("OoIl", "0011"))
    dias = set()
    for patron in (r"(\d{1,2})/(\d{1,2})/(20\d\d)", r"(\d{1,2})[/17](\d{1,2})/(20\d\d)", r"(\d{1,2})/(\d{1,2})[17](20\d\d)", r"(\d{1,2})1(\d{1,2})1(20\d\d)"):
        if m := re.match(patron, p):
            try:
                d = date(int(m[3]), int(m[1]), int(m[2]))
            except ValueError:
                continue
            if 0 <= (publicado - d).days <= 366:
                dias.add(d)
    return dias.pop() if len(dias) == 1 else None


def _monto_oge(t: str) -> int | None:
    """El mínimo del rango. Basta con que uno de los dos extremos se lea bien."""
    lados = []
    for x in re.split(r"[-•–—]+", t)[:2]:
        x = re.sub(r"^\s*[$Ss]", "", x.strip()).translate(str.maketrans("DOoQIlisS", "000011155"))
        lados.append(int(n) if (n := re.sub(r"\D", "", x)) else 0)
    return next((a for a, b in _TRAMOS.items() if lados[0] == a or (len(lados) > 1 and lados[1] == b)), None)


def operaciones_oge(texto: str, publicado: date) -> tuple[list[dict], int]:
    """Operaciones de un 278-T que no son bonos, y cuántos renglones con importe no se pudieron leer."""
    out, sin_leer = [], 0
    for linea in texto.replace("\x00", "").splitlines():
        x = re.sub(r"^.*\bAmount\s+(?=\S+ )", "", " ".join(linea.split()))
        if not (importe := _IMPORTE_OGE.search(x)):
            continue
        monto = _monto_oge(importe[0])
        partes = x[:importe.start()].split()
        # «12 NVIDIA CORP purchase 9/24/2026 No»: manda la última palabra que se lee como compra o venta
        i = next((n for n in range(len(partes) - 1, 0, -1) if _lado_oge(partes[n])), None)
        nombre = " ".join(partes[:i])
        if _BONO.search(nombre) or (monto is None and i is None):
            continue
        nombre = re.sub(r"^(\d{1,4}[Tn.·]*|[nlIOoSs]{1,3})\s+([•.]\s)?(?=\S)", "", nombre)
        nombre = re.sub(r"\s+[\[|Il1•.\-]$", "", nombre)
        if i is None or not re.search(r"[A-Za-z]{2}", nombre):
            sin_leer += 1
            continue
        out.append({"empresa": nombre, "que": _lado_oge(partes[i]), "operado": _fecha_oge("".join(partes[i + 1:]), publicado), "monto_min": monto})
    return out, sin_leer


def clave_empresa(nombre: str) -> str:
    """Nombre sin adornos ni letras que el escáner confunde: dos nombres con la misma clave son la misma empresa."""
    n = re.sub(r"/[A-Z]{2,3}/?|\\[A-Z]{2,3}\\?", " ", nombre.upper()).replace("&", " AND ").replace("'", "").replace(".COM", " COM")
    n = " ".join(_ABREVIADO.get(p, p) for p in re.sub(r"[^A-Z0-9]+", " ", n).split())
    n = re.sub(r"\bAND\b", " ", re.sub(_SOBRAN, " ", n)) if len(re.sub(_SOBRAN + "| ", "", n)) >= 2 else n
    return n.replace(" ", "").translate(str.maketrans("1L0DQ8526", "IIOOOBSZG"))


def juntar_oge(ops: list[dict], simbolo: Callable[[str], str | None]) -> tuple[list[dict], int]:
    """Una línea por empresa (la misma sale muchas veces: son varias cuentas). Si en el informe la compró y la vendió, lo dice
    así y no cuenta como compra. Devuelve también cuántas operaciones quedaron sin empresa reconocida."""
    juntas: dict[str, dict] = {}
    sin_nombre = 0
    for o in ops:
        if not (s := simbolo(o["empresa"])):
            sin_nombre += 1
            continue
        x = juntas.setdefault(s, {"activo": s, "lados": set(), "monto": 0, "veces": 0, "dias": []})
        x["lados"].add(o["que"])
        x["monto"] += o["monto_min"] or 0
        x["veces"] += 1
        x["dias"] += [o["operado"]] if o["operado"] else []
    return [{"activo": x["activo"], "que": x["lados"].pop() if len(x["lados"]) == 1 else AMBOS, "monto": x["monto"], "veces": x["veces"],
             "operado": min(x["dias"], default=None)} for x in juntas.values()], sin_nombre


def _distancia(a: str, b: str, tope: int) -> int:
    """Letras que hay que cambiar, poner o quitar para pasar de un nombre al otro; deja de contar al pasar de `tope`."""
    fila = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nueva = [i]
        for j, y in enumerate(b, 1):
            nueva.append(min(fila[j] + 1, nueva[-1] + 1, fila[j - 1] + (x != y)))
        if min(nueva) > tope:
            return tope + 1
        fila = nueva
    return fila[-1]


class Nombres:
    """Nombre → símbolo, con la lista de empresas de la SEC [(símbolo, nombre)], que trae primero la acción principal."""

    def __init__(self, lista: list[tuple[str, str]]):
        self.por_clave: dict[str, str] = {}
        for s, n in lista:
            self.por_clave.setdefault(clave_empresa(n), s)
        self.por_letras = {"".join(sorted(c)): s for c, s in reversed(self.por_clave.items())}
        self.por_clave |= {clave_empresa(k): s for k, s in _ALIAS.items()}

    def simbolo(self, nombre: str) -> str | None:
        nombre = re.sub(r"\s+J\.?P\.? MORGAN SECURITIES.*$", "", nombre, flags=re.IGNORECASE)
        k = clave_empresa(nombre)
        if re.search(r"\bETF\b|\bINDEX\b|\bFUND\b", nombre.upper()) or len(k) < 2:
            return None
        # el escáner pega el final: «NETFLIXINC», «CIENACORP»
        for c in (k, *(k.removesuffix(z) for z in ("INC", "CORP", "COINC", "ITD", "CO", "CIA", "PIC", "INCNEW", "NEW") if k.endswith(z) and len(k) > len(z) + 2)):
            if c in self.por_clave:
                return self.por_clave[c]
        # el formulario corta los nombres largos: vale si empieza igual, es larga y solo hay una empresa así
        iguales = {s for c, s in self.por_clave.items() if len(k) >= 10 and c.startswith(k)}
        if len(iguales) == 1:
            return iguales.pop()
        # mismas palabras en otro orden: «CHARLES SCHWAB», «SCHWAB CHARLES»
        if len(k) >= 7 and (s := self.por_letras.get("".join(sorted(k)))):
            return s
        # unas pocas letras mal leídas, no de más ni de menos: vale si es larga y ninguna otra empresa se le parece tanto
        tope = min(3, len(k) // 6, len(clave_empresa(nombre.split()[0])) // 3)
        cerca = {s for c, s in self.por_clave.items() if len(k) >= 8 and tope and abs(len(c) - len(k)) <= (len(k) >= 12) and c[0] == k[0] and _distancia(c, k, tope) <= tope}
        return cerca.pop() if len(cerca) == 1 else None


# ---------------------------------------------------------------- cómo lo cuenta PROBABLE
FUENTES = {"13F": "Grandes fondos", "13D": "Activistas", "directivo": "Directivos", "congreso": "Congresistas", "presidente": "Presidente Trump",
           "cripto": "Traders de cripto"}
NOTAS = {"presidente": ("Según la Casa Blanca, esas cuentas las manejan gestores externos con programas que siguen índices. Los informes salen semanas "
                        "después y solo dan rangos: va el mínimo. Copiarlo no está probado."),
         "cripto": ("Son las 20 cuentas que más habían ganado en Hyperliquid el día que fijé la lista. Haber ganado antes no prueba que sigan ganando: "
                    "las comparo con 20 cuentas al azar.")}
_DE_QUE = {"13F": r"13 ?f|fondos?\b|traders?|inversion(ista|or)", "13D": r"13 ?d|activista", "directivo": r"directivo|insider|ejecutivo|formulario 4",
           "congreso": r"congres|politic|camara|representante|senador", "presidente": r"trump|presidente",
           "cripto": r"hyperliquid|cripto|bitcoin"}


def _dinero(x: float | None) -> str:
    return "" if not x else f"US${x / 1e6:,.1f} millones" if x >= 1e6 else f"US${x:,.0f}"


def frase(x: dict) -> str:
    """Un movimiento en una línea: quién, qué, cuánto, cuándo operó y cuándo se supo."""
    activo = x.get("activo") or x.get("empresa") or "?"
    empresa = f" ({x['empresa']})" if x.get("activo") and x.get("empresa") else ""
    puesto = f", {x['puesto']}," if x.get("puesto") else ""
    if x["que"] == "entra con más de 5 %":
        hecho = f"declaró más del 5 % de {activo}{empresa}"
    else:
        hecho = f"{x['que']} {activo}{empresa}"
    if x["fuente"] == "13F" and x.get("peso"):
        hecho += f", {100 * x['peso']:.1f} % de su cartera"
    elif x.get("monto"):
        hecho += f", {'al menos ' if x['fuente'] in ('congreso', 'presidente') else ''}{_dinero(x['monto'])}"
    operado = f"operó {x['operado'] if str(x['operado']).startswith('antes') else ('desde el ' if x['fuente'] == 'presidente' else 'el ') + str(x['operado'])}, " if x.get("operado") else ""
    if x["fuente"] == "cripto":
        return f"{x['quien']} {hecho} (lo vi en su cuenta el {x['publicado']})"
    return f"{x['quien']}{puesto} {hecho} ({operado}publicado el {x['publicado']})"


def _marcador(m: dict) -> str:
    partes, cripto = [], ""
    for f, plazos in m.items():
        if f.startswith("cripto"):
            continue
        p = max(plazos, key=int)
        x = plazos[p]
        partes.append(f"{FUENTES[f].lower()}: {x['compras']} compras a {p} sesiones, {x['media_%']:+.2f} % contra SPY en promedio, "
                      f"le ganan {x['ganan_%']} de cada 100")
    if comunes := sorted(m.get("cripto", {}).keys() & m.get("cripto_azar", {}).keys(), key=int):
        a, b = (m[f][comunes[-1]] for f in ("cripto", "cripto_azar"))
        cripto = (f" Traders de cripto a {comunes[-1]} días: {a['media_%']:+.2f} % por apuesta en {a['compras']}; cuentas al azar: "
                  f"{b['media_%']:+.2f} % en {b['compras']}.")
    return "Copiarlos desde que lo vi, por ahora: " + "; ".join(partes) + "." + cripto if partes else cripto.strip() or (
        "Todavía no hay compras vistas a tiempo que hayan cumplido 5 sesiones, así que no tengo marcador propio.")


def contar(r: dict, pregunta: str, ahora: datetime) -> list[str]:
    """Responde por persona, activo o tipo de fuente; sin pista, lo más grande de cada fuente. Siempre con su veredicto."""
    rec = r.get("recientes") or []
    if not rec:
        return ["Todavía no puedo ver los movimientos de otros: su lector aún no ha corrido o no pude leerlo."]
    q = pregunta.lower().translate(str.maketrans("áéíóú", "aeiou"))
    palabras = set(re.findall(r"[a-z]{4,}", q))
    if "trump" in palabras:
        palabras.discard("donald")  # hay congresistas que se llaman igual
    por_persona = [x for x in rec if palabras & set(re.findall(r"[a-z]{4,}", x["quien"].lower()))]
    simbolos = set(re.findall(r"\b[A-Z]{1,5}\b", pregunta)) & {x.get("activo") for x in rec}
    nombrados = {quien for lista in (FONDOS, ACTIVISTAS) for quien in lista if palabras & set(re.findall(r"[a-z]{4,}", quien.lower()))}
    tipos = [f for f, patron in _DE_QUE.items() if re.search(patron, q)]
    if "cripto" in tipos and not re.search(r"13 ?f|fondos?\b", q):  # «traders de cripto» no pregunta por los grandes fondos
        tipos = [f for f in tipos if f != "13F"]
    if simbolos:
        elegidos, titulo = [x for x in rec if x.get("activo") in simbolos], ", ".join(sorted(simbolos))
    elif por_persona:
        elegidos, titulo = por_persona, ", ".join(sorted({x["quien"] for x in por_persona}))
    elif nombrados:
        cart = r.get("carteras") or {}
        return [*(f"La última cartera de {n} (cerró el {cart[n]['cierre']}, publicada el {cart[n]['publicado']}) no trae cambios grandes."
                  if n in cart else f"No tengo un movimiento publicado reciente de {n}." for n in sorted(nombrados)), AVISO]
    else:
        elegidos, titulo = [], ""
        for f in tipos or FUENTES:
            de_f = [x for x in rec if x["fuente"] == f and (f != "13F" or x["que"] == "compra nueva")]
            elegidos += sorted(de_f, key=lambda x: (x["publicado"] if tipos else "", x.get("monto") or 0, x.get("peso") or 0),
                               reverse=True)[:8 if tipos else 3]
    out = [f"Lo último que se hizo público{f' de {titulo}' if titulo else ''}:"] if elegidos else ["No veo nada reciente de ese tipo."]
    out += [f"- {frase(x)}." for x in elegidos[:10]]
    if len(elegidos) > 10:
        out.append(f"Y {len(elegidos) - 10} más en coordinacion/Movimientos.md (rama movimientos).")
    out += [NOTAS[f] for f in NOTAS if any(x["fuente"] == f for x in elegidos[:10])]
    dias = (ahora - datetime.fromisoformat(r["generado"])).days
    if dias >= 3:
        out.append(f"Ojo: mi lector corrió por última vez hace {dias} días.")
    if r.get("fallas"):
        out.append("No pude leer esta vez: " + ", ".join(r["fallas"]) + ".")
    return [*out, _marcador(r.get("marcador") or {}), AVISO]


def informe(r: dict) -> str:
    L = ["# Movimientos públicos de grandes inversores, directivos y congresistas", "",
         f"Actualizado {r['generado'][:16].replace('T', ' ')} UTC. Fuentes gratis: SEC, Cámara de Representantes y Oficina de Ética (OGE) de EE. UU., y Hyperliquid.", "",
         f"**{AVISO}** " + _marcador(r.get("marcador") or {}), ""]
    if r.get("fallas"):
        L += ["No se pudo leer esta vez: " + ", ".join(r["fallas"]) + ".", ""]
    notas = {"13F": ("Lo que cambió en su última cartera publicada. Es una foto de fin de trimestre que sale hasta 45 días después; "
                     "no muestra apuestas a la baja. Entre paréntesis, cuánto pesa hoy en su cartera."),
             "13D": "Quien pasa del 5 % de una empresa y quiere influir debe avisar en pocos días. Últimos 30 días.",
             "directivo": "Compras en bolsa con su dinero, desde US$500.000. Últimos 30 días.",
             "congreso": "Declaraciones electrónicas. Tienen hasta 45 días para avisar y solo dan un rango; aquí va el mínimo. Últimos 30 días."}
    p = r.get("presidente") or {}
    notas["presidente"] = NOTAS["presidente"] + (
        f" Último [informe]({p['enlace']}), publicado el {p['publicado']}: {p['leidas']} operaciones que no son bonos; {p['sin_nombre']} son fondos o "
        f"empresas que no reconocí y {p['sin_leer']} renglones no se pudieron leer (es un escaneo)." if p else "")
    notas["cripto"] = NOTAS["cripto"] + " Solo apuestas nuevas de al menos una cuarta parte de su cuenta. Últimos 30 días."
    for f, nombre in FUENTES.items():
        x = [y for y in r["recientes"] if y["fuente"] == f]
        L += [f"## {nombre}", "", notas[f], ""]
        if f == "13F":
            for quien in sorted({y["quien"] for y in x}):
                L += [f"- **{quien}** (publicado el {next(y['publicado'] for y in x if y['quien'] == quien)}): " + "; ".join(
                    f"{y['que']} {y.get('activo') or y['empresa']}" + (f" ({100 * y['peso']:.1f} %)" if y["peso"] else "")
                    for y in x if y["quien"] == quien) + "."]
            if quietos := sorted((r.get("carteras") or {}).keys() - {y["quien"] for y in x}):
                L.append(f"- Sin cambios grandes en su última cartera: {', '.join(quietos)}.")
        else:
            L += [f"- {frase(y)}." + ("" if f == "presidente" else f" [documento]({y['enlace']})") for y in x[:40]]
            if len(x) > 40:
                L.append(f"- Y {len(x) - 40} más en `salidas/movimientos.jsonl`.")
        L += [""] if x else ["Nada en el periodo.", ""]
    return "\n".join(L)
