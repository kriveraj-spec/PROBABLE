"""Experimentador autónomo de la mente (neurona 11). Dos pasos, para que el pre-registro quede probado en Git:

    uv run python -m herramientas.experimentador preregistrar [--presupuesto 60]
    uv run python -m herramientas.experimentador probar CARPETA_DATOS
    uv run python -m herramientas.experimentador sombra-agendar      # con el pre-registro, antes de los precios
    uv run python -m herramientas.experimentador sombra-calificar    # después, con cierres recientes

`preregistrar` elige la tanda con la curiosidad de la mente y la escribe en salidas/experimentos_preregistro.json
(sin tocar precios). `probar` carga las barras diarias SIP 2016–2024 (2025+ sellado), corre el protocolo fijo de
probable/experimentador.py, agrega los resultados a salidas/experimentos_mente.jsonl, actualiza
salidas/experimentador_estado.json y escribe coordinacion/Experimentos.md. `sombra-*` sigue hacia adelante lo que la
mente encontró (probable/sombra_mente.py) en salidas/sombra_mente.jsonl. No opera ni cambia el libro paper.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from probable import experimentador as ex
from probable import flujo
from probable import libro_mente as lm
from probable import memoria_larga as ml
from probable import retador as rt
from probable import sombra_mente as sm

RAIZ = Path(__file__).resolve().parents[1]
ESTADO = RAIZ / "salidas" / "experimentador_estado.json"
PREREG = RAIZ / "salidas" / "experimentos_preregistro.json"
LIBRO = RAIZ / "salidas" / "experimentos_mente.jsonl"
INFORME = RAIZ / "coordinacion" / "Experimentos.md"
SOMBRA = RAIZ / "salidas" / "sombra_mente.jsonl"
LIBRO_P = RAIZ / "salidas" / "libro_mente.jsonl"
ESTADO_P = RAIZ / "salidas" / "libro_mente_estado.json"
DIARIO = RAIZ / "coordinacion" / "Diario_PROBABLE.md"
HILO = RAIZ / "coordinacion" / "Hilo.md"
CUADERNO = RAIZ / "coordinacion" / "Lo_que_se.md"
LAB_ML1 = RAIZ / "calibraciones" / "labml1.json"
NY = ZoneInfo("America/New_York")


def _estado() -> dict:
    try:
        e = json.loads(ESTADO.read_text(encoding="utf-8"))
        e = e if e.get("version") == ex.VERSION else ex.estado_vacio()
    except (OSError, ValueError):
        e = ex.estado_vacio()
    e["larga"] = _larga(e)
    return e


def _larga(estado: dict) -> dict:
    """Lo que la memoria larga ya juzgó. La primera vez parte de LAB-ML1, así ninguna idea se juzga dos veces."""
    vacia = {"pruebas": 0, "rechazos": [], "ideas": {}}
    if estado.get("larga"):
        return estado["larga"]
    try:
        return json.loads(LAB_ML1.read_text(encoding="utf-8")).get("larga", vacia)
    except (OSError, ValueError):
        return vacia


def _libro() -> list[dict]:
    if not LIBRO.exists():
        return []
    return ex.vigente([json.loads(x) for x in LIBRO.read_text(encoding="utf-8").splitlines() if x.strip()], _estado())


def _objetar():
    """La memoria de la mente objeta ideas que ya fallaron (no las prohíbe: el protocolo nuevo decide)."""
    try:
        from probable import mente
        s = mente.conocer(RAIZ, RAIZ)
        return lambda texto: mente.ya_probado(s, texto)
    except Exception:  # noqa: BLE001 - sin memoria, elige solo por curiosidad
        return None


def _estado_p(ahora: datetime) -> dict:
    try:
        e = json.loads(ESTADO_P.read_text(encoding="utf-8"))
        return e if e.get("version") == lm.VERSION else lm.estado_vacio(ahora)
    except (OSError, ValueError):
        return lm.estado_vacio(ahora)


def _anotar_p(filas: list[dict]) -> None:
    LIBRO_P.parent.mkdir(parents=True, exist_ok=True)
    with LIBRO_P.open("a", encoding="utf-8") as f:
        for r in filas:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _estudiar(est: dict, ahora: datetime) -> str:
    """Lee lo que se sumó al proyecto desde anoche, repasa un tema y reescribe su cuaderno. Leer no cambia ningún peso."""
    try:
        from probable import escuela, mente
        s = mente.conocer(RAIZ, RAIZ)
        frase = escuela.noche(est, s, ahora.astimezone(NY).date(), RAIZ)
        CUADERNO.parent.mkdir(parents=True, exist_ok=True)
        CUADERNO.write_text(escuela.cuaderno(s, RAIZ), encoding="utf-8")
        return frase
    except Exception as e:  # noqa: BLE001 - estudiar nunca debe impedir que decida su libro
        print(f"::warning::no pude estudiar: {type(e).__name__}: {e}")
        return ""


def libro_decidir(ahora: datetime) -> list[dict]:
    """De madrugada, tras anotar la sombra: revisa sus ideas, decide sus órdenes simuladas y escribe su diario."""
    est = _estado_p(ahora)
    regs = sm.leer(SOMBRA)
    try:
        ultima = json.loads(PREREG.read_text(encoding="utf-8")).get("preregistrado")
    except (OSError, ValueError):
        ultima = None
    eventos = lm.vigilarse(est, ahora, ultima)
    eventos += lm.revisar_ideas(est, sm.candidatos(_libro(), _estado()), lm.sombra_por_id(regs),
                                _estado().get("robustez", {}), ahora, _larga(_estado())["ideas"])
    decididas = {r["clave"] for r in lm.leer(LIBRO_P) if r.get("tipo") in ("orden", "espera")}
    anotadas = [r for r in regs if r["tipo"] == "anotada" and r["clave"] not in decididas]
    eventos += lm.decidir(est, anotadas, ahora)
    est["aprendi"] = lm.aprendizaje(_libro(), _larga(_estado())["ideas"], regs, ahora.astimezone(NY).date().isoformat())
    est["estudie"] = _estudiar(est, ahora)
    eventos.append(lm.diario(est, eventos, ahora))
    _anotar_p(eventos)
    lm.guardar(ESTADO_P, est)
    _escribir_diario(est)
    print(f"Libro de PROBABLE: {sum(e['tipo'] == 'orden' for e in eventos)} orden(es) nuevas; valor US${est['valor']:,.2f}")
    return eventos


def libro_cerrar(ahora: datetime) -> list[dict]:
    """Después de calificar la sombra: cierra sus órdenes, se alimenta (energía) y ajusta su tamaño."""
    est = _estado_p(ahora)
    regs = sm.leer(SOMBRA)
    cal = {r["clave"]: r for r in regs if r["tipo"] == "calificada"}
    previos = [r for r in lm.leer(LIBRO_P) if r.get("tipo") == "cierre"]
    cierres = lm.cerrar(est, cal, ahora)
    hoy = ahora.date().isoformat()
    calificadas = [r for r in regs if r["tipo"] == "calificada"]
    # Cada calificación la alimenta una sola vez, aunque la corrida se repita o una noche falle (el archivo solo crece).
    vistas = est.get("sombra_vista", sum(r.get("calificada_en", hoy) < hoy for r in calificadas))
    nuevas_cal = calificadas[vistas:]
    est["sombra_vista"] = len(calificadas)
    antes = est.get("energia", lm.ENERGIA_INICIAL)
    d = lm.alimentar(est, nuevas_cal, cierres)
    eventos = list(cierres)
    if d:
        eventos.append({"tipo": "energia", "registrada": ahora.isoformat(timespec="seconds"), "antes": antes,
                        "ahora": est["energia"], "motivo": "lo que anoté antes acertó" if d > 0 else
                        "lo que anoté antes falló"})
    if any(c.get("resultado") in ("acierto", "fallo") for c in cierres):  # sin órdenes nuevas no hay nada que aprender
        eventos += lm.ajustar(est, previos + cierres, ahora)
    if eventos:
        eventos.append(lm.diario(est, eventos, ahora))
    _anotar_p(eventos)
    lm.guardar(ESTADO_P, est)
    _escribir_diario(est)
    return eventos


def _escribir_diario(est: dict) -> None:
    DIARIO.parent.mkdir(parents=True, exist_ok=True)
    DIARIO.write_text("# Diario de PROBABLE\n\nEscrito por ella cada noche (`probable/libro_mente.py`). Dinero ficticio; "
                      "no toca la cuenta paper ni lo que corre en vivo.\n\n" + lm.seccion(est, lm.leer(LIBRO_P)),
                      encoding="utf-8")


def preregistrar(presupuesto: int | None, ahora: datetime) -> list[dict]:
    from probable import dias, habilidades
    semilla = int(ahora.strftime("%Y%m%d%H%M"))  # con hora y minuto: cada tanda del día elige distinto
    if presupuesto is None:  # lo decide su energía
        presupuesto = lm.presupuesto(_estado_p(ahora))
    estado = _estado()
    if "verif" not in estado:  # estado anterior: aprende de todo lo ya verificado antes de elegir
        ex.reconstruir_aprendizaje(estado, _libro())
    presupuesto -= int(flujo.PARTE * presupuesto)  # lo que falta lo gasta siguiendo el hilo de lo que encuentre (`seguir`)
    pedidos = habilidades.pendientes(RAIZ, estado, list(dias.UNIVERSO))
    regs = ex.preregistrar(list(dias.UNIVERSO), estado, presupuesto, ahora, semilla, _objetar(), pedidos)
    _guardar_prereg(regs, ahora, semilla, presupuesto)
    return regs


def _guardar_prereg(regs: list[dict], ahora: datetime, semilla: int, presupuesto: int) -> None:
    PREREG.parent.mkdir(parents=True, exist_ok=True)
    PREREG.write_text(json.dumps({"preregistrado": ahora.isoformat(timespec="seconds"), "semilla": semilla, "presupuesto": presupuesto,
                                  "tanda": regs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Pre-registrados {len(regs)} experimentos en {PREREG.relative_to(RAIZ)}")


def seguir(ahora: datetime) -> list[dict]:
    """Deja escritas las preguntas que le nacieron de los resultados anteriores. Sin preguntas no escribe nada."""
    previo, estado = json.loads(PREREG.read_text(encoding="utf-8")), _estado()
    total = previo.get("presupuesto", 0) / (1 - flujo.PARTE)
    semilla = previo["semilla"] + 1
    regs = flujo.tomar(estado, int(flujo.PARTE * total / flujo.VUELTAS), ahora.isoformat(timespec="seconds"), semilla)
    if regs:
        _guardar_prereg(regs, ahora, semilla, previo["presupuesto"])
        ESTADO.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    else:
        print("Sin preguntas pendientes")
    return regs


def mercado(carpeta: Path) -> ex.Mercado:
    import pandas as pd

    from herramientas import lab65
    from herramientas.lab39 import costo
    b = lab65.barras(carpeta)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp("2025-01-01", tz="UTC")]  # 2025+ sellado
    b = b.assign(fecha=pd.to_datetime(b.timestamp, utc=True).dt.tz_convert("America/New_York").dt.date)
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    return ex.Mercado(c, {a: costo(a) for a in c.columns})


def retar(libro: list[dict], ideas: dict[str, dict], ids: list[str], viejo: ex.Mercado, real: ex.Mercado) -> None:
    """Lo recién confirmado pasa por los siete ataques de LAB-RT1: solo puede quitarle una idea al libro, no sumarle."""
    especs = {r["id"]: r["espec"] for r in libro if r.get("espec")}
    for i in ids:
        senal = rt.de_espec(ex.Espec(**especs[i])) if ideas[i]["veredicto"] == "confirmada" and i in especs else None
        if senal:
            r = rt.atacar(senal, viejo, real)
            ideas[i]["resistencia"] = r["resistencia"]
            print("Retador: " + rt.frase(r))


def juzgar_largo(libro: list[dict], estado: dict, real: ex.Mercado, carpeta: Path, semilla: int,
                 mercado_fn=ml.mercado) -> list[dict]:
    """Lo que pasó el diseño esta noche se mide también en 1994–2015 (LAB-ML1). Si las fuentes no responden, esas
    ideas quedan pendientes para la noche siguiente; nada de lo demás se detiene."""
    if all(r["id"] in estado["larga"]["ideas"] for r in ml.pendientes(libro)):
        return []
    try:
        viejo = mercado_fn(carpeta / "memoria_larga")
    except Exception as err:  # noqa: BLE001 - fuente externa caída: se reintenta mañana
        print(f"::warning::memoria larga sin datos ({type(err).__name__}: {err}); se reintenta en la próxima tanda")
        return []
    nuevas = ml.revisar(libro, estado, viejo, ml.parecido(viejo, real), semilla, real)
    for x in nuevas:
        print(f"Memoria larga: {x['id']} {x['veredicto']} (p {x['p_conjunta']:.4f}, nivel {x['nivel']:.5f})")
    retar(libro, estado["larga"]["ideas"], [x["id"] for x in nuevas], viejo, real)
    return nuevas


def probar(carpeta: Path, ahora: datetime) -> None:
    p = json.loads(PREREG.read_text(encoding="utf-8"))
    estado = _estado()
    if "verif" not in estado:
        ex.reconstruir_aprendizaje(estado, _libro())
    m = mercado(carpeta)
    nuevos, estado = ex.probar(m, estado, p["tanda"], p["semilla"])
    nacen = flujo.seguir(estado, nuevos, [a for a in m.cierres.columns if m.cierres[a].notna().sum() > 500])
    print(f"Preguntas nuevas que me dejó: {len(nacen)}")
    HILO.write_text(flujo.informe(estado["flujo"], ahora.strftime("%Y-%m-%d %H:%M")), encoding="utf-8")
    nuevos += ex.metaanalisis(m, estado, ahora, p["semilla"])
    for i, x in ex.corregir(m, estado, _libro(), p["semilla"]).items():
        print(f"Corrección (LAB-AUD1): {i} {x['veredicto_antes']} -> {x['veredicto']}")
    libro = ex.vigente(_libro(), estado) + nuevos
    juzgar_largo(libro, estado, m, carpeta, p["semilla"])
    ex.robustez(m, estado, libro)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8")
    with LIBRO.open("a", encoding="utf-8") as f:
        for r in nuevos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    INFORME.write_text(ex.informe(libro, estado, nuevos, ahora) + "\n" + sm.seccion(sm.leer(SOMBRA)) + "\n"
                       + lm.seccion(_estado_p(ahora), lm.leer(LIBRO_P)), encoding="utf-8")
    r = ex.resumen(libro)
    print(f"Probados {len(nuevos)}; en total {r['probados']}, pasan diseño {r['pasan_diseno']}, "
          f"pasan verificación {r['pasan_verificacion']}")


def _agregar(filas: list[dict]) -> None:
    SOMBRA.parent.mkdir(parents=True, exist_ok=True)
    with SOMBRA.open("a", encoding="utf-8") as f:
        for r in filas:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def sombra_agendar(ahora: datetime, mercado_fn=None) -> list[dict]:
    """De madrugada, antes de abrir: anota las señales de las próximas sesiones con la regla congelada. Las que dependen de un
    momento del mercado se miran con los cierres de hasta ayer."""
    hoy = ahora.astimezone(NY).date()
    desde = (hoy - timedelta(days=70)).replace(day=1)  # meses completos al inicio (inicio de mes bien calculado)
    ses = sm.sesiones_nyse(desde, hoy + timedelta(days=75))
    regs = sm.leer(SOMBRA)
    ya = {r["clave"] for r in regs if r["tipo"] == "anotada"}
    cands = sm.candidatos(_libro(), _estado())
    momentos: dict[str, list[date]] = {}
    if de_momento := [e for e, _ in cands if e.evento in ex.ESTADOS]:
        try:
            m = (mercado_fn or cierres_recientes)(sorted(set(ex.CONTEXTO).union(*map(ex.activos_de, de_momento))), ahora)
            momentos = {e.id: m.anclas(e.evento, e.activo)[-5:] for e in de_momento}
        except Exception as err:  # noqa: BLE001 - sin precios, las que tienen fecha se anotan igual
            print(f"::warning::sin precios para los momentos del mercado ({type(err).__name__}: {err})")
    nuevas = sm.agendar(cands, ses, sm.calendarios_futuros(ses), hoy, ahora, ya, momentos=momentos)
    _agregar(nuevas)
    print(f"Sombra: {len(nuevas)} señal(es) nuevas anotadas para las próximas {sm.HORIZONTE} sesiones")
    return nuevas


def cierres_recientes(activos: list[str], ahora: datetime):
    """Cierres diarios SIP ajustados desde 2016 hasta ayer, solo para calificar señales ya anotadas."""
    import pandas as pd
    from alpaca.data.enums import Adjustment, DataFeed
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from herramientas.lab39 import costo
    cliente = StockHistoricalDataClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"))
    hoy = ahora.astimezone(NY).date()
    partes = []
    for i in range(0, len(activos), 20):
        pedido = StockBarsRequest(symbol_or_symbols=activos[i:i + 20], timeframe=TimeFrame.Day,
                                  start=datetime(2016, 1, 1, tzinfo=UTC),
                                  end=datetime.combine(hoy, datetime.min.time(), NY),  # solo velas cerradas
                                  feed=DataFeed.SIP, adjustment=Adjustment.ALL)
        partes.append(cliente.get_stock_bars(pedido).df.reset_index())
    b = pd.concat(partes, ignore_index=True)
    b = b.assign(fecha=pd.to_datetime(b.timestamp, utc=True).dt.tz_convert(NY).dt.date)
    c = b.pivot_table(index="fecha", columns="symbol", values="close").sort_index()
    return ex.Mercado(c.loc[c.index < hoy], {a: costo(a) for a in c.columns})


def sombra_calificar(ahora: datetime, mercado_fn=cierres_recientes) -> list[dict]:
    regs = sm.leer(SOMBRA)
    hechas = {r["clave"] for r in regs if r["tipo"] == "calificada"}
    hoy = ahora.astimezone(NY).date()
    listas = [r for r in regs if r["tipo"] == "anotada" and r["clave"] not in hechas
              and date.fromisoformat(r["salida"]) < hoy]
    if not listas:
        print("Sombra: nada que calificar todavía")
        return []
    activos = sorted(set(ex.CONTEXTO).union(*(ex.activos_de(ex.Espec(**r["espec"])) for r in listas)))
    nuevas = [{**c, "calificada_en": ahora.date().isoformat()}
              for c in sm.calificar(listas, hechas, mercado_fn(activos, ahora))]
    _agregar(nuevas)
    print(f"Sombra: {len(nuevas)} señal(es) calificadas")
    return nuevas


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("preregistrar")
    a.add_argument("--presupuesto", default="auto", help="número o «auto» (según su energía)")
    b = sub.add_parser("probar")
    b.add_argument("carpeta", type=Path)
    sub.add_parser("seguir")
    sub.add_parser("sombra-agendar")
    sub.add_parser("sombra-calificar")
    sub.add_parser("libro-decidir")
    sub.add_parser("libro-cerrar")
    args = ap.parse_args()
    ahora = datetime.now(UTC)
    if args.cmd == "preregistrar":
        preregistrar(None if args.presupuesto == "auto" else int(args.presupuesto), ahora)
    elif args.cmd == "probar":
        probar(args.carpeta, ahora)
    elif args.cmd == "seguir":
        sys.exit(0 if seguir(ahora) else 3)  # 3: no quedan preguntas
    elif args.cmd == "sombra-agendar":
        sombra_agendar(ahora)
    elif args.cmd == "sombra-calificar":
        sombra_calificar(ahora)
    elif args.cmd == "libro-decidir":
        libro_decidir(ahora)
    else:
        libro_cerrar(ahora)


if __name__ == "__main__":
    main()
