"""LAB-R8: el calendario de energía de un blog, en años que su autor no miró (protocolo en investigacion/LAB_R8.md).

G1 siete compras o ventas de un mes entero, siempre las mismas: gasolina en feb y may, gas en abr, ago y dic, petróleo en jun y nov.
G2 lo mismo, solo si el VIX se movió el día previo hacia donde dice el autor.
Futuros de NYMEX que publica la EIA, hasta 2011; el autor miró desde 2012. 2025+ sellado. Uso: uv run python -m herramientas.labr8 CARPETA_DATOS"""

from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas.lab45 import holm
from herramientas.labr4 import historico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB_R8_resultados.md"
RESUMEN = RAIZ / "calibraciones" / "labr8_resumen.json"
PET, NG = "https://www.eia.gov/dnav/pet/hist/", "https://www.eia.gov/dnav/ng/hist/"
# Producto → pares (primer contrato, segundo contrato). La gasolina sin plomo dejó paso a la RBOB en 2006.
SERIES = {
    "petroleo": ((f"{PET}rclc1D.htm", f"{PET}rclc2D.htm"),),
    "gas": ((f"{NG}rngc1D.htm", f"{NG}rngc2D.htm"),),
    "gasolina": ((f"{PET}eer_epmr_pe1_y35ny_dpgD.htm", f"{PET}eer_epmr_pe2_y35ny_dpgD.htm"),
                 (f"{PET}eer_epmrr_pe1_y35ny_dpgD.htm", f"{PET}eer_epmrr_pe2_y35ny_dpgD.htm")),
}
# Mes → (producto, lado, hacia dónde se movió el VIX el día previo según el autor)
CALENDARIO = {2: ("gasolina", 1, -1), 4: ("gas", 1, -1), 5: ("gasolina", 1, -1), 6: ("petroleo", 1, 1),
              8: ("gas", 1, 1), 11: ("petroleo", -1, 1), 12: ("gas", -1, -1)}
# (primera mitad, segunda mitad, años que el autor ya miró)
TRAMOS = ((date(1983, 1, 1), date(2001, 1, 1)), (date(2001, 1, 1), date(2012, 1, 1)), (date(2012, 1, 1), date(2025, 1, 1)))
COSTO = 0.0020
PRUEBAS_ACUMULADAS = 51
G1, G2 = "G1 calendario de energía", "G2 calendario con filtro del VIX"
MESES = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def bajar(url: str, ruta: Path) -> bytes:
    """Sin hacerse pasar por un navegador (la EIA lo rechaza) y con una pausa entre páginas."""
    if not ruta.exists():
        time.sleep(3)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "*/*"}), timeout=90) as f:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(f.read())
    return ruta.read_bytes()


def leer_eia(texto: str) -> pd.Series:
    """Tabla semanal de la EIA: «1983 Apr- 4 to Apr- 8» y cinco celdas, de lunes a viernes."""
    fechas, valores = [], []
    for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", texto, re.DOTALL | re.IGNORECASE):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", fila, re.DOTALL | re.IGNORECASE)]
        m = re.match(r"(\d{4})\s+([A-Z][a-z]{2})-\s*(\d+)\s+to", c[0]) if c else None
        if not m or m[2] not in MESES:
            continue
        lunes = pd.Timestamp(int(m[1]), MESES[m[2]], int(m[3]))
        for k, v in enumerate(c[1:6]):
            if re.fullmatch(r"-?[\d,]*\.?\d+", v):
                fechas.append(lunes + pd.Timedelta(days=k))
                valores.append(float(v.replace(",", "")))
    s = pd.Series(valores, pd.DatetimeIndex(fechas), dtype=float).sort_index()
    if s.empty or s.index.has_duplicates or lunes_malos(s):
        raise ValueError("la tabla de la EIA no tiene el formato esperado")
    return s


def lunes_malos(s: pd.Series) -> bool:
    return bool((s.index.dayofweek > 4).any())


def cierre_de_mes(c: pd.Series) -> pd.Series:
    """Último precio de cada mes, solo si es del último o penúltimo día hábil: antes de eso el contrato puede ser otro."""
    g = c.groupby(c.index.to_period("M"))
    dia = g.apply(lambda x: x.index[-1])
    limite = pd.DatetimeIndex(dia.index.to_timestamp(how="end").normalize() + pd.Timedelta(days=1)) - 2 * pd.offsets.BDay()
    return g.last()[(pd.DatetimeIndex(dia) >= limite)]


def mensual(c1: pd.Series, c2: pd.Series) -> pd.Series:
    """Rendimiento de un mes entero con UN mismo contrato: el segundo al cierre del mes previo es el primero al cierre de este."""
    a, b = cierre_de_mes(c1), cierre_de_mes(c2)
    meses = pd.period_range(min(a.index[0], b.index[0]), max(a.index[-1], b.index[-1]), freq="M")
    return (a.reindex(meses) / b.reindex(meses).shift(1) - 1).dropna()


def vix_previo(vix: pd.Series) -> pd.Series:
    """Para cada mes, el movimiento del VIX en la penúltima sesión del mes anterior: el día previo a comprar al cierre."""
    d = vix.diff()
    return d.groupby(d.index.to_period("M")).apply(lambda x: x.iloc[-2] if len(x) > 1 else np.nan).shift(1, freq="M")


def operaciones(r: dict[str, pd.Series], vix: pd.Series | None = None) -> pd.DataFrame:
    """Una fila por mes operado. Exceso: además de costos, resta lo que da ese producto un mes cualquiera del mismo tramo."""
    filas = []
    previo = None if vix is None else vix_previo(vix)
    for a, b in TRAMOS:
        for mes, (prod, lado, hacia) in CALENDARIO.items():
            s = r[prod]
            f = np.array([p.to_timestamp().date() for p in s.index])
            s = s[(f >= a) & (f < b)]
            for p, v in s[s.index.month == mes].items():
                if previo is not None and np.sign(previo.get(p, np.nan)) != hacia:
                    continue
                filas.append((p.to_timestamp().date(), lado * v - COSTO, lado * (v - s.mean()) - COSTO, COSTO, f"{mes:02d} {prod}"))
    return pd.DataFrame(filas, columns=["fecha", "neto", "x", "costo", "caso"]).sort_values("fecha", ignore_index=True)


def veredicto(res: dict[str, dict]) -> dict[str, bool]:
    """Holm al 5 % sobre dos; la que no cumple sus condiciones entra con p = 1."""
    def bien(v: dict) -> bool:
        return v["mitad1"]["x"] > 0 and v["mitad2"]["x"] > 0 and v["juicio"]["neto"] > 0
    return holm({k: v["juicio"]["p"] if bien(v) else 1.0 for k, v in res.items()})


def por_caso(ev: pd.DataFrame) -> dict[str, dict]:
    nuevo = np.array([f < TRAMOS[2][0] for f in ev.fecha])
    return {c: {"n": int((nuevo & (ev.caso == c)).sum()), "antes": 1e4 * ev.neto[nuevo & (ev.caso == c)].mean(),
                "autor": 1e4 * ev.neto[~nuevo & (ev.caso == c)].mean()} for c in sorted(ev.caso.unique())}


def informe(res: dict[str, dict], casos: dict[str, dict], pasa: dict[str, bool]) -> str:
    t = ["# LAB-R8 · resultados: el calendario de energía en años que su autor no miró", "",
         ("Generado por `herramientas/labr8.py` con el protocolo de `investigacion/LAB_R8.md` (subido antes de la corrida). En pb "
          "por mes operado, con costos. «Exceso» resta además lo que da ese producto un mes cualquiera."), "",
         "| idea | años | casos | exceso | neto | gana | p |", "|---|---|---:|---:|---:|---:|---:|"]
    for k, v in res.items():
        for c, tramo in (("mitad1", "hasta 2000"), ("mitad2", "2001–2011"), ("juicio", "**hasta 2011, decide**"), ("autor", "2012–2024, ya visto por el autor")):
            a = v[c]
            t.append(f"| {k} | {tramo} | {a['n']} | {a['x']:+.0f} | {a['neto']:+.0f} | {a['gana']:.1f} % | {a['p']:.4f} |")
    dura = 0.05 / PRUEBAS_ACUMULADAS
    t += ["", "## Veredicto (Holm al 5 % sobre dos)", ""]
    for k, v in res.items():
        t.append(f"- {k}: **{'PASA' if pasa[k] else 'no pasa'}**"
                 + (f"; barra dura (p < {dura:.4f}): {'sí' if v['juicio']['p'] < dura else 'no'}" if pasa[k] else ""))
    t += ["", "## G1 mes por mes, neto (pb; solo describe)", "", "| mes y producto | casos hasta 2011 | hasta 2011 | 2012–2024 |", "|---|---:|---:|---:|"]
    t += [f"| {c} | {a['n']} | {a['antes']:+.0f} | {a['autor']:+.0f} |" for c, a in casos.items()]
    return "\n".join([*t, "", "## Datos", "", "- Futuros de NYMEX, primer y segundo contrato, diarios (EIA); VIX diario (Cboe)", ""])


def cargar(carpeta: Path) -> dict[str, pd.Series]:
    r = {}
    for prod, pares in SERIES.items():
        partes = []
        for par in pares:
            c = [leer_eia(bajar(u, carpeta / f"eia_{u.rsplit('/', 1)[1]}").decode("latin-1")) for u in par]
            partes.append(mensual(*c))
        r[prod] = pd.concat(partes)
        # Donde se cruzan las dos gasolinas manda la nueva.
        r[prod] = r[prod][~r[prod].index.duplicated(keep="last")].sort_index()
    return {k: v[v.index < pd.Period("2025-01", "M")] for k, v in r.items()}


def main(carpeta: str) -> None:
    from herramientas.labmm1 import indice_cboe
    sys.stdout.reconfigure(encoding="utf-8")
    r = cargar(Path(carpeta))
    vix = indice_cboe("VIX")  # ya sin 2025+
    vix.index = pd.DatetimeIndex(vix.index)
    todo, filtro = operaciones(r), operaciones(r, vix)
    res = {G1: historico(todo, TRAMOS), G2: historico(filtro, TRAMOS)}
    pasa, casos = veredicto(res), por_caso(todo)
    txt = informe(res, casos, pasa)
    RESULTADOS.write_text(txt, encoding="utf-8")
    RESUMEN.write_text(json.dumps({"pasa": pasa, "detalle": res, "casos": casos,
                                   "datos": {k: [str(v.index[0]), str(v.index[-1]), len(v)] for k, v in r.items()}},
                                  ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
