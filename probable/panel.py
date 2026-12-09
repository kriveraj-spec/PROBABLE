"""Panel visual local: qué se probó, qué falló y por qué, el veredicto del cerebro y la vigilancia
del cambio de mes. Un único HTML sin dependencias ni red. Uso:
    uv run python -m probable.panel          # escribe salidas/panel.html y lo abre"""

from __future__ import annotations

import html
import json
import webbrowser
from datetime import date, datetime
from pathlib import Path

from probable.cerebro import FASES, PREVIA, Registro, decision, probabilidad
from probable.vigencia import aviso_temporal, fecha_lima

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "salidas" / "panel.html"
NOMBRE_FASE = {"diseno": "Diseño", "validacion": "Validación", "prueba_final": "Prueba final"}
# Decisión → (icono, etiqueta, clase de color). El color nunca va solo: siempre icono + texto.
ESTADOS = {
    "descartar": ("✕", "Descartada", "mal"),
    "seguir investigando": ("…", "Abierta", "neutro"),
    "candidata: siguiente fase pre-registrada": ("→", "Candidata", "aviso"),
    "vigilar en simulación": ("✓", "Vigilar en simulación", "bien"),
}

CSS = """
:root{--fondo:#f7f7f5;--sup:#fff;--tinta:#1f1f1f;--tenue:#666;--linea:#e2e2e2;--serie:#257de0;
--bien:#0a8a1f;--aviso:#9a6a00;--mal:#c83232}
@media (prefers-color-scheme:dark){:root{--fondo:#111;--sup:#191919;--tinta:#eee;--tenue:#a0a0a0;
--linea:#333;--serie:#338ced;--bien:#0aac23;--aviso:#fbb315;--mal:#e05555}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;
background:var(--fondo);color:var(--tinta)}main{max-width:1080px;margin:auto;padding:28px 20px 60px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:34px 0 10px}.tenue{color:var(--tenue)}
a{color:var(--serie)}
.tarjetas{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:18px}
.tarjeta{background:var(--sup);border:1px solid var(--linea);border-radius:10px;padding:14px 16px}
.tarjeta b{display:block;font-size:22px;font-weight:600}.tarjeta span{color:var(--tenue);font-size:13px}
.caja{background:var(--sup);border:1px solid var(--linea);border-radius:10px;padding:16px;overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:8px 10px;
border-bottom:1px solid var(--linea);vertical-align:top}th{color:var(--tenue);font-weight:500}
td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.est{white-space:nowrap;font-weight:500}.est i{font-style:normal;display:inline-block;width:1.2em}
.bien{color:var(--bien)}.aviso{color:var(--aviso)}.mal{color:var(--mal)}.neutro{color:var(--tenue)}
svg text{fill:var(--tenue);font-size:12px}svg .eje{stroke:var(--linea)}svg .barra{fill:var(--serie)}
svg .ref{stroke:var(--tenue);stroke-dasharray:3 3}svg .fila:hover .barra{opacity:.75}
details{margin-top:6px}summary{cursor:pointer;color:var(--tenue)}
"""


def _pct(x: float) -> str:
    return f"{100 * x:.1f} %"


def grafico_probabilidad(r: Registro) -> str:
    """Barras horizontales (una serie): probabilidad prudente de ventaja real por hipótesis."""
    hs = list(r.hipotesis.values())
    ancho, izq, alto_fila, arriba = 760, 120, 26, 26
    util = ancho - izq - 60
    alto = arriba + alto_fila * len(hs) + 28

    def x(p: float) -> float:
        return izq + util * p

    partes = [(f'<svg viewBox="0 0 {ancho} {alto}" width="100%" role="img" '
              'aria-label="Probabilidad prudente de ventaja real por hipótesis">')]
    for p, txt in ((0, "0 %"), (0.5, "50 %: umbral para vigilar"), (1, "100 %")):
        ancla = "start" if p == 0 else ("middle" if p < 1 else "end")
        partes.append(f'<line class="eje" x1="{x(p)}" x2="{x(p)}" y1="{arriba - 6}" y2="{alto - 22}"/>'
                      f'<text x="{x(p)}" y="{alto - 6}" text-anchor="{ancla}">{txt}</text>')
    partes.append(f'<line class="ref" x1="{x(PREVIA)}" x2="{x(PREVIA)}" y1="{arriba - 6}" y2="{alto - 22}"/>'
                  f'<text x="{x(PREVIA) + 4}" y="{arriba - 12}">previa escéptica {_pct(PREVIA)}</text>')
    for i, h in enumerate(hs):
        p = probabilidad(h)
        y = arriba + i * alto_fila
        w = max(util * p, 2)
        partes.append(
            f'<g class="fila"><title>{html.escape(h.id)}: {_pct(p)} · {html.escape(h.estado)}</title>'
            f'<rect x="{izq}" y="{y}" width="{util}" height="{alto_fila - 4}" fill="transparent"/>'
            f'<text x="{izq - 8}" y="{y + 16}" text-anchor="end">{html.escape(h.id)}</text>'
            f'<rect class="barra" x="{izq}" y="{y + 5}" width="{w:.1f}" height="{alto_fila - 14}" rx="3"/>'
            f'<text x="{max(izq + w, x(PREVIA)) + 6:.1f}" y="{y + 16}">{_pct(p)}</text></g>')
    partes.append("</svg>")
    return "".join(partes)


def tabla_hipotesis(r: Registro) -> str:
    filas = []
    for h in r.hipotesis.values():
        icono, etiqueta, clase = ESTADOS.get(decision(h), ("·", decision(h), "neutro"))
        fases = []
        for f in FASES:
            if f in h.fases:
                e = h.fases[f]
                marca = "pasó" if e.supera() else "no pasó"
                fases.append(f"{NOMBRE_FASE[f]}: {marca} (p = {e.p:.3g}, umbral {e.umbral:.3g})")
        nota = next((h.fases[f].nota for f in reversed(FASES) if f in h.fases and h.fases[f].nota), "")
        doc = (f'<a href="../{html.escape(h.documento)}">{html.escape(h.documento)}</a>'
               if h.documento else "")
        detalle = (f"<details><summary>Por qué</summary>{html.escape(nota)}<br>{doc}</details>"
                   if nota or doc else "")
        filas.append(
            f"<tr><td><b>{html.escape(h.id)}</b><br><span class='tenue'>{html.escape(h.familia)}</span></td>"
            f"<td>{html.escape(h.descripcion)}<br><span class='tenue'>Información: "
            f"{html.escape(h.informacion)} · {html.escape(h.frecuencia)}</span>{detalle}</td>"
            f"<td>{'<br>'.join(fases) or 'sin resultados'}</td>"
            f"<td class='num'>{_pct(probabilidad(h))}</td>"
            f"<td class='est {clase}'><i>{icono}</i>{etiqueta}</td></tr>")
    return ("<table><thead><tr><th>Hipótesis</th><th>Qué prueba</th><th>Fases</th>"
            "<th>Prob.</th><th>Decisión</th></tr></thead><tbody>" + "".join(filas) + "</tbody></table>")


def bloque_vigilancia() -> str:
    from herramientas import vigilar_tom
    from probable import monitor
    try:
        _, sigma = vigilar_tom.referencias()
    except (OSError, KeyError, ValueError) as exc:  # sin datos de Stooq: se informa, no se inventa σ
        return f"<p class='tenue'>No se pudo calcular la σ histórica ({html.escape(str(exc))}).</p>"
    v = monitor.Vigilancia("LAB-6-TOM", vigilar_tom.DELTA, sigma)
    v.cargar(vigilar_tom.LEDGER)
    res = v.resumen()
    n = res["observaciones"]
    a, b, llr = res["limite_a_favor"], res["limite_en_contra"], res["log_lr"]
    ancho, izq, util = 760, 20, 720

    def x(valor: float) -> float:
        return izq + util * (min(max(valor, b), a) - b) / (a - b)

    svg = (f'<svg viewBox="0 0 {ancho} 72" width="100%" role="img" aria-label="Evidencia acumulada">'
           f'<line class="eje" x1="{izq}" x2="{izq + util}" y1="32" y2="32" stroke-width="6"/>'
           f'<line class="ref" x1="{x(0):.1f}" x2="{x(0):.1f}" y1="20" y2="44"/>'
           f'<circle cx="{x(llr):.1f}" cy="32" r="7" class="barra" stroke="var(--sup)" stroke-width="2"/>'
           f'<text x="{izq}" y="64">en contra: archivar ({b:.2f})</text>'
           f'<text x="{x(0):.1f}" y="12" text-anchor="middle">sin evidencia (0)</text>'
           f'<text x="{izq + util}" y="64" text-anchor="end">a favor: proponer prueba final ({a:.2f})</text></svg>')
    media = "—" if n == 0 else f"{100 * res['exceso_medio']:+.3f} %"
    return (f"<p>Hipótesis vigilada: <b>cambio de mes −4/+3</b> (promedio de 8 ETF de acciones). "
            f"Solo cuentan cambios de mes desde el {monitor.INICIO_VIGILANCIA:%d/%m/%Y}; no se opera.</p>"
            f"<div class='tarjetas'><div class='tarjeta'><b>{n}</b><span>cambios de mes registrados</span></div>"
            f"<div class='tarjeta'><b>{media}</b><span>exceso medio observado "
            f"(previsto {100 * vigilar_tom.DELTA:.2f} %)</span></div>"
            f"<div class='tarjeta'><b>{llr:.2f}</b><span>evidencia acumulada (log de razón de verosimilitud)</span></div>"
            f"<div class='tarjeta'><b>≈ {monitor.meses_esperados(vigilar_tom.DELTA, sigma):.0f}</b>"
            f"<span>meses esperados para decidir</span></div></div>"
            f"<div class='caja' style='margin-top:12px'>{svg}</div>"
            f"<p><b>Estado:</b> {html.escape(res['estado'])}.</p>")


DECISIONES = RAIZ / "coordinacion" / "contexto" / "decisiones.jsonl"


def ultimas_decisiones(ruta: Path = DECISIONES) -> list[dict]:
    """La última decisión de cada asunto del historial del decisor (B3), en orden de aparición."""
    if not ruta.exists():
        return []
    ultimas: dict[str, dict] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            d = json.loads(linea)
            ultimas[d["asunto"]] = d
    return list(ultimas.values())


def bloque_decisiones(ds: list[dict], hoy: date | None = None) -> str:
    hoy = hoy or fecha_lima()
    if not ds:
        return "<p class='tenue'>Aún no hay decisiones: corre <code>uv run python -m herramientas.decidir</code>.</p>"
    filas = []
    for d in ds:
        if d["asunto"][:3] in ("G01", "LAB") and d["decision"] == "descartar":
            continue  # las hipótesis descartadas ya están en la tabla de abajo
        aviso = aviso_temporal(d["asunto"], d.get("datos_hasta", ""), hoy)
        if aviso:
            filas.append(f"<div class='caja'><b>{html.escape(d['asunto'])}</b><p>{html.escape(aviso)}</p></div>")
            continue
        partes = [("Predicción", d.get("prediccion")), ("Decisión simulada", d.get("decision_simulada")),
                  ("Resultado económico", d.get("resultado_economico"))]
        razones = "".join(f"<li><b>{k}:</b> {html.escape(v)}</li>" for k, v in partes if v)
        razones += "".join(f"<li>{html.escape(r)}</li>" for r in d["razones"])
        cambia = html.escape("; ".join(d["que_la_cambiaria"]))
        filas.append(f"<div class='caja'><b>{html.escape(d['asunto'])}</b><p><b>Decisión: {html.escape(d['decision'])}</b> "
                     f"<span class='tenue'>(datos hasta {html.escape(d['datos_hasta'])})</span></p>"
                     f"<ul>{razones}</ul><p class='tenue'>Qué la cambiaría: {cambia}.</p></div>")
    return "".join(filas)


def generar(r: Registro | None = None, vigilancia: bool = True, decisiones: list[dict] | None = None) -> str:
    r = r or Registro.cargar()
    hs = list(r.hipotesis.values())
    descartadas = sum(decision(h) == "descartar" for h in hs)
    mejor = max(hs, key=probabilidad) if hs else None
    finales = r.abiertas_en_final()
    reserva = (f"Pruebas finales registradas: {finales}." if finales else
               "El registro no contiene resultados de la prueba final.")
    cuerpo = [
        "<h1>PROBABLE · panel del cerebro</h1>",
        (f"<p class='tenue'>Generado el {datetime.now():%d/%m/%Y %H:%M}. Solo simulación: no hay dinero real "
        f"ni órdenes. {reserva}</p>"),
        "<div class='tarjetas'>",
        f"<div class='tarjeta'><b>{html.escape(r.veredicto().capitalize())}</b><span>veredicto global</span></div>",
        (f"<div class='tarjeta'><b>{len(hs)}</b><span>hipótesis registradas · "
        f"{r.variantes_totales()} variantes probadas</span></div>"),
        f"<div class='tarjeta'><b>{descartadas}</b><span>descartadas por el protocolo</span></div>",
        (f"<div class='tarjeta'><b>{html.escape(mejor.id)} · {_pct(probabilidad(mejor))}</b>"
         "<span>mayor estimación interna, incluso si se descartó</span></div>" if mejor else ""),
        "</div>",
        "<h2>Decisiones del cerebro y su porqué</h2>",
        bloque_decisiones(ultimas_decisiones() if decisiones is None else decisiones),
        "<h2>Estimación interna de ventaja</h2>",
        ("<p class='tenue'>No es una tasa de acierto calibrada. Parte de una previa del 5 % y se actualiza con cada fase. Para vigilar "
        "una idea en simulación hace falta ≥ 50 % y pasar la prueba final.</p>"),
        f"<div class='caja'>{grafico_probabilidad(r)}</div>",
        "<h2>Qué se probó y por qué falló</h2>",
        f"<div class='caja'>{tabla_hipotesis(r)}</div>",
    ]
    if vigilancia:
        cuerpo += ["<h2>Vigilancia en vivo del cambio de mes</h2>", bloque_vigilancia()]
    return ("<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>PROBABLE · panel</title><style>{CSS}</style></head><body><main>"
            + "".join(cuerpo) + "</main></body></html>")


def main() -> None:
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(generar(), encoding="utf-8")
    print(SALIDA)
    webbrowser.open(SALIDA.as_uri())


if __name__ == "__main__":
    main()
