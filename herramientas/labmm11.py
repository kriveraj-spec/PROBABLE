"""LAB-MM11: los fondos cerrados que no son municipales, ¿también vuelven a su valor? (protocolo en investigacion/LAB_MM11.md)

La misma regla de LAB-MM10 en otros fondos, con seis ataques escritos antes de correr. 2025+ sellado.
Uso: uv run python -m herramientas.labmm11 CARPETA_DATOS. Con SONDEO definido cuenta fondos y fechas, sin rendimientos."""

from __future__ import annotations

import io
import itertools
import json
import os
import re
import sys
import time
from datetime import date

import pandas as pd

from herramientas.lab76 import bloque
from herramientas.labmm1 import resumir
from herramientas.labmm3 import RAIZ
from herramientas.labmm8 import archivo
from herramientas.labmm9 import CORTE, LISTA, MUNICIPAL, NO_CERRADO, yahoo
from herramientas.labmm10 import HISTORIA, MITADES, baratos, fechas, periodos
from herramientas.labmm10b import MESES_BETA, SEMANA, limpiar, tranquilo
from probable.adaptador_comparador import calendario_nyse

RESULTADOS = RAIZ / "investigacion" / "LAB_MM11_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labmm11_resumen.json"
NOMBRE = re.compile(r"\b(?:FUNDS?|FD|TRUST|TR|INCOME|CLOSED|TERM|SHS OF BENEFICIAL|BENEFICIAL INTEREST)\b", re.IGNORECASE)
FUERA = {"VGM", "VTN"}  # municipales con el nombre cortado; lo mostró el sondeo
MINIMO, SALTO = 40, 0.25  # fondos por mes; salto de un día entre precio y valor que delata una división de acciones mal ajustada
RAZON = (0.5, 2.0)  # fuera de aquí, el símbolo «X…X» no es el valor de ese fondo
REFERENCIA = "SPY"
BASE = "comprar el 20 % más barato, contra la media del grupo"
A1, A2, A3 = "A1 costo doble", "A2 sin eneros ni crisis", "A3 entrar una semana después"
A4, A5, A6 = "A4 sin valores raros", "A5 descontando lo que se mueve con SPY", "A6 solo contra fondos de riesgo parecido"


# ---------------- reglas ----------------

def candidatos(texto: str) -> dict[str, str]:
    """Nombres de NYSE o AMEX que pueden ser fondos cerrados no municipales. Lo confirma que Yahoo publique su valor diario."""
    d = pd.read_csv(io.StringIO(texto), sep="|" if "|" in texto.split("\n", 1)[0] else ",", dtype=str)
    n = d.issueName.fillna("")
    bien = (d.marketClassCode.isin({"NYSE", "AMEX"}) & n.str.contains(NOMBRE) & ~n.str.contains(MUNICIPAL) & ~n.str.contains(NO_CERRADO)
            & ~n.str.contains("ROYALTY", case=False) & ~d.symbolCode.isin(FUERA)
            & d.symbolCode.str.fullmatch(r"[A-Z]{1,4}", na=False))
    return dict(sorted(zip(d.symbolCode[bien], n[bien], strict=True)))


def senales(precio: pd.DataFrame, valor: pd.DataFrame, senal: date) -> pd.Series:
    """Como LAB-MM10, sin los fondos cuya distancia dio un salto de más de 25 % en un día dentro de la ventana."""
    z = baratos(precio, valor, senal)
    d = (precio[z.index] / valor[z.index]).loc[lambda x: x.index <= senal].iloc[-HISTORIA - 1:]
    return z[(d.ffill().pct_change(fill_method=None).abs().max() <= SALTO)[z.index]]


def mitad(alta: bool):
    """Solo la mitad de los fondos cuyo valor se movió más (o menos) en la ventana de la señal."""
    def elegir(precio: pd.DataFrame, valor: pd.DataFrame, senal: date) -> pd.Series:
        z = senales(precio, valor, senal)
        s = valor[z.index].loc[lambda x: x.index <= senal].iloc[-HISTORIA - 1:].pct_change(fill_method=None).std()
        return z[(s > s.median()) == alta]
    return elegir


def sin_mercado(k: pd.DataFrame, spy: pd.Series) -> pd.Series:
    """Baratos menos grupo, sin la parte que se movió con SPY en los 12 meses anteriores (con menos de 12, no se quita nada)."""
    x = k.bajos - k.media
    m = pd.Series([spy[b] / spy[a] - 1 for a, b in itertools.pairwise([*k.fecha, k.salida.iloc[-1]])], index=k.index)
    beta = (x.rolling(MESES_BETA).cov(m) / m.rolling(MESES_BETA).var()).shift(1).fillna(0.0)
    return x - beta * m


def evento(k: pd.DataFrame, x: pd.Series, veces: float = 1.0) -> pd.DataFrame:
    neto = x - veces * k.costo_bajos
    return pd.DataFrame({"fecha": k.fecha, "neto": neto, "x": neto, "costo": veces * k.costo_bajos})


def ataques(k: pd.DataFrame, a: pd.DataFrame, p: pd.DataFrame, v: pd.DataFrame, spy: pd.Series,
            ses: list[date]) -> dict[str, pd.DataFrame]:
    tarde, limpio = periodos(a, p, v, ses, SEMANA, senales), periodos(a, p, limpiar(v), ses, 1, senales)
    base = evento(k, k.bajos - k.media)
    quieta, movida = (evento(m, m.bajos - m.media) for m in (periodos(a, p, v, ses, 1, mitad(alta)) for alta in (False, True)))
    pareja = quieta.assign(**{c: (quieta[c] + movida[c]) / 2 for c in ("neto", "x", "costo")})
    return {A1: evento(k, k.bajos - k.media, 2.0), A2: base[[tranquilo(d) for d in base.fecha]].reset_index(drop=True),
            A3: evento(tarde, tarde.bajos - tarde.media), A4: evento(limpio, limpio.bajos - limpio.media),
            A5: evento(k, sin_mercado(k, spy)), A6: pareja}


def medir(e: pd.DataFrame) -> dict:
    """Pasa si gana en total y en las dos mitades, con p < 0,05 en total."""
    r = {"total": resumir(e), "mitad1": resumir(bloque(e, MITADES[0])), "mitad2": resumir(bloque(e, MITADES[1]))}
    r["pasa"] = bool(not e.neto.isna().any() and min(r[t]["neto"] for t in ("total", "mitad1", "mitad2")) > 0 and r["total"]["p"] < 0.05)
    return r


def lectura(completo: bool, base: dict, bruto: dict, otros: dict[str, dict]) -> str:
    if not completo:
        return "faltan datos"
    if base["pasa"]:
        return "pasa y aguanta" if all(r["pasa"] for r in otros.values()) else "pasa, pero no aguanta los ataques"
    return "existe, pero no paga el costo" if bruto["pasa"] else "no"


# ---------------- datos (solo en el runner) ----------------

def tablas(lista: dict[str, str], ses: list[date]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Primero el valor: solo se bajan precios de los símbolos que lo tienen. Fuera los que no cuadran con su precio."""
    a, p, v = {}, {}, {}
    for s in lista:
        valor = yahoo(f"X{s}X", False)
        time.sleep(0.3)
        if valor.empty:
            continue
        visto = yahoo(s, False)
        if visto.empty or not RAZON[0] <= (visto / valor).median() <= RAZON[1]:
            continue
        v[s], p[s], a[s] = valor, visto, yahoo(s, True)
    return tuple(pd.DataFrame(t).reindex(ses) for t in (a, p, v))


def main(carpeta: str) -> None:
    del carpeta
    sys.stdout.reconfigure(encoding="utf-8")
    ses = [d for d in calendario_nyse(date(2007, 9, 10), date(2024, 12, 31)) if d < CORTE]
    lista = candidatos(archivo(LISTA))
    a, p, v = tablas(lista, ses)
    if os.getenv("SONDEO"):
        d = p / v - 1
        print(len(lista), "candidatos;", a.shape[1], "con precio y valor:", {s: lista[s][:40] for s in a})
        for s, _, _ in fechas(ses)[::12]:
            print(s, "con señal", len(baratos(p, v, s)), "sin saltos", len(senales(p, v, s)), "; distancia: mediana",
                  round(float(d.loc[s].median()), 3), "min", round(float(d.loc[s].min()), 3), "max", round(float(d.loc[s].max()), 3))
        c = (1 + d).pct_change(fill_method=None).abs()
        print("mínimo por mes:", min(len(senales(p, v, s)) for s, _, _ in fechas(ses)))
        print("saltos de la distancia > 25 %:", {s: int(n) for s, n in (c > SALTO).sum().items() if n})
        return
    k = periodos(a, p, v, ses, 1, senales)
    completo = len(k) == len(fechas(ses)) and k.n.min() >= MINIMO
    base, bruto = medir(evento(k, k.bajos - k.media)), medir(evento(k, k.bajos - k.media, 0.0))
    otros = {h: medir(e) for h, e in ataques(k, a, p, v, yahoo(REFERENCIA), ses).items()} if completo and base["pasa"] else {}
    lee = lectura(completo, base, bruto, otros)

    def linea(h: str, r: dict, juzga: bool = True) -> str:
        t = r["total"]
        return (f"| {h} | {t['n']} | {t['neto']:+.1f} | {t['error']:.1f} | {t['sin_mejor']:+.1f} | {t['peor']:+.0f} | {t['gana']:.0f} | "
                f"{t['p']:.4f} | {r['mitad1']['neto']:+.1f} | {r['mitad2']['neto']:+.1f} | {('sí' if r['pasa'] else 'no') if juzga else ''} |")
    txt = ["# LAB-MM11 · resultados", "",
           ("Generado por `herramientas/labmm11.py` con el protocolo de `investigacion/LAB_MM11.md` (subido antes de la corrida). "
            "En pb por mes, después de costos."), "",
           "| prueba | meses | neto | error | sin el mejor 10 % | peor | gana % | p | hasta jun 2017 | desde jul 2017 | pasa |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
           linea(BASE, base), linea("antes de costos", bruto, False), *(linea(h, r) for h, r in otros.items())]
    dato = {"candidatos": len(lista), "fondos": a.shape[1], "min_fondos": int(k.n.min()), "meses": len(k),
            "costo_pb": 1e4 * float(k.costo_bajos.mean())}
    txt += ["", f"**Lectura: {lee}.**", "", "## Datos", "",
            f"- Fondos con precio y valor en Yahoo: {a.shape[1]}. El mes con menos tuvo {dato['min_fondos']}.",
            f"- Costo medio por mes: {dato['costo_pb']:.1f} pb."]
    if not otros:
        txt += ["- Los ataques no se corrieron porque la prueba principal no pasó."]
    RESULTADOS.write_text("\n".join(txt) + "\n", encoding="utf-8")
    RESUMEN.write_text(json.dumps({"lectura": lee, "datos": dato, "base": base, "bruto": bruto, "ataques": otros},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos")
