"""Práctica de predicciones (LAB-PR1): PROBABLE predice muchos activos y plazos, se califica sola y aprende. No opera ni manda órdenes.

Uso: uv run python -m herramientas.practica vivo            (en la sesión: 10:30, 12:30 y 14:30 de Nueva York)
     uv run python -m herramientas.practica historia CARPETA (LAB-PR1, 2016–2024 a ciegas)"""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas import cuentas as h
from herramientas.red import reintentar
from probable import practica as pr
from probable import practica_archivos as archivos
from probable import practica_control as control

INICIO, FIN = date(2016, 1, 4), date(2024, 12, 31)
JUICIO = "2022-01-01"
RESULTADOS = h.RAIZ / "investigacion" / "LAB_PR1_resultados.md"
MEMORIA = h.RAIZ / "calibraciones" / "practica.json"  # lo aprendido en 2016–2024: pesos, sin precios
HERRAMIENTAS = h.RAIZ / "calibraciones" / "practica_herramientas.json"  # aciertos de cada herramienta por activo y plazo
ESTADO = h.SALIDA / "practica_estado.json"
PREDICCIONES = h.SALIDA / "practica.jsonl"
INFORME = h.RAIZ / "coordinacion" / "Practica.md"
HISTORIA = (*pr.ACCIONES, *pr.FONDOS)
# En vivo se añaden las que más se mueven hoy. En la historia no están: se sabe que subieron mucho y engañarían la medida.
DE_HOY = ("NVDA", "AAPL", "MSFT", "AMD", "TSLA", "META", "NFLX", "AVGO", "FCX", "SCCO")
# Otras grandes del S&P 500 a fines de 2015, de memoria y sin mirar rendimientos. Fuera: las ya vistas y las que cambiaron de símbolo.
NUEVAS = ("MO", "PM", "BA", "HON", "UNP", "MCD", "SBUX", "NKE", "LLY", "ABBV", "ABT", "BMY", "MDT", "USB", "GS", "MS", "AXP", "BLK", "AIG", "TXN", "QCOM",
          "ADBE", "CRM", "CVS", "LOW", "COST", "TGT", "CAT", "LMT", "UPS", "COP", "EOG", "OXY", "DUK", "SO", "NEE", "ACN", "MA", "TMO", "MDLZ", "CL", "F", "GM", "SPG")
VIVO = (*pr.ACCIONES, *NUEVAS, *DE_HOY, *pr.FONDOS, "SMH")
TARDE = timedelta(minutes=20)


def _grupo(activos: tuple[str, ...]) -> np.ndarray:
    return np.array([1 if a in (*pr.FONDOS, "SMH") else 0 for a in activos])


# ---------------------------------------------------------------- datos
def bajar(activos: tuple[str, ...], a: datetime, b: datetime, feed: str, pausa: float, marco: str = "30Min") -> pd.DataFrame:
    partes, pagina = [], None
    while True:
        d = reintentar(lambda pagina=pagina: h._pedir("/v2/stocks/bars", {
            "symbols": ",".join(activos), "timeframe": marco, "start": a.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": b.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "feed": feed, "adjustment": "all", "limit": 10000, **({"page_token": pagina} if pagina else {})}, pausa), intentos=6)
        partes += [pd.DataFrame(x)[["t", "o", "h", "l", "c", "v"]].assign(symbol=s) for s, x in (d.get("bars") or {}).items() if x]
        pagina = d.get("next_page_token")
        if not pagina:
            break
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=["t", "o", "h", "l", "c", "v", "symbol"])


def datos(b: pd.DataFrame, s: pd.DataFrame, activos: tuple[str, ...], hasta: pd.Timestamp | None = None) -> pr.Datos:
    """Ordena las velas en sesión × vela × activo. `hasta`: descarta las velas que aún no cerraron en ese momento."""
    t = pd.to_datetime(b.t, utc=True)
    if hasta is not None:
        b, t = b.loc[t + pd.Timedelta(minutes=30) <= hasta], t[t + pd.Timedelta(minutes=30) <= hasta]
    lugar = {}
    for i, (ab, ci) in enumerate(zip(s.market_open, s.market_close, strict=True)):
        for j, m in enumerate(pd.date_range(ab, ci, freq="30min", inclusive="left").tz_convert("UTC")):
            lugar[m] = i * pr.VELAS + j
    fila = t.map(lugar)
    col = b.symbol.map({a: i for i, a in enumerate(activos)})
    v = (fila.notna() & col.notna()).to_numpy()
    f, k = fila[v].astype(int).to_numpy(), col[v].astype(int).to_numpy()
    campos = []
    for c in ("o", "c", "h", "l", "v"):
        x = np.full((len(s) * pr.VELAS, len(activos)), np.nan)
        x[f, k] = b[c].to_numpy(float)[v]
        campos.append(x.reshape(len(s), pr.VELAS, len(activos)))
    return pr.Datos([str(x.date()) for x in s.index], activos, _grupo(activos), *campos)


# ---------------------------------------------------------------- LAB-PR1
def medir(d: pr.Datos, P: np.ndarray, Y: np.ndarray) -> dict:
    """Aciertos por sesión del modelo y de «siempre lo mismo», y del 20 % de predicciones más seguras."""
    out = {}
    S = len(d.fechas)
    for i, plazo in enumerate(pr.PLAZOS):
        for q, pregunta in enumerate(pr.PREGUNTAS):
            p, y = P[..., i, q].reshape(S, -1), Y[..., i, q].reshape(S, -1)
            v = np.isfinite(p) & np.isfinite(y)
            hit = np.where(v, np.sign(p - 0.5) == y, np.nan)
            si = np.array([np.nansum(np.where(v[s], y[s], np.nan)) if v[s].any() else 0.0 for s in range(S)])
            previa = np.r_[0.0, np.cumsum(si)[:-1]]
            n = pr.DIAS[plazo]  # la mayoría solo cuenta lo ya vencido
            previa = np.r_[np.zeros(n), previa[: S - n]] if n else previa
            fija = np.ones(S) if pregunta == "sube" else np.where(previa >= 0, 1.0, -1.0)
            base = np.where(v, fija[:, None] == y, np.nan)
            seguro = np.full(S, np.nan)
            fuerza = np.where(v, np.abs(p - 0.5), np.nan)
            for s in range(60, S):
                antes = fuerza[max(0, s - 250) : s]
                if np.isfinite(antes).any():
                    seguro[s] = np.nanquantile(antes, 0.8)
            top = v & (fuerza >= seguro[:, None])
            out[plazo, pregunta] = {"hit": hit, "base": base, "top": top, "n": v.sum(1)}
    return out


def _media_sesion(x: np.ndarray) -> np.ndarray:
    n = np.isfinite(x).sum(1)
    return np.where(n > 0, np.nansum(x, 1) / np.maximum(n, 1), np.nan)


def tabla(d: pr.Datos, X: np.ndarray, P: np.ndarray, Y: np.ndarray) -> str:
    rng = np.random.default_rng(h.SEMILLA)
    f = np.array(d.fechas)
    juicio = f >= JUICIO
    M = medir(d, P, Y)
    filas, ps = [], {}
    for (plazo, pregunta), m in M.items():
        dif = _media_sesion(m["hit"] - m["base"])
        x = dif[juicio & np.isfinite(dif)]
        p, lo, hi = h._p(x, rng, bloque=max(5, 2 * pr.DIAS[plazo]))
        ps[plazo, pregunta] = p
        top = np.where(m["top"], m["hit"], np.nan)[juicio]
        tb = np.where(m["top"], m["base"], np.nan)[juicio]
        filas.append([plazo, pregunta, int(m["n"][juicio].sum()), np.nanmean(m["hit"][juicio]), np.nanmean(m["base"][juicio]), x.mean(), lo, hi, p, np.nanmean(top), np.nanmean(tb)])
    pasan, orden = set(), sorted(ps, key=ps.get)
    for k, c in enumerate(orden):
        if ps[c] > 0.05 / (len(ps) - k):
            break
        pasan.add(c)
    nombre = {"sube": "¿sube o baja?", "gana": "¿le gana a su grupo?"}
    L = ["# LAB-PR1 · PROBABLE practica a ciegas en muchos activos y plazos", "", "Generado por `herramientas/practica.py historia`. Vive 2016–2024 en orden: aprende solo de lo que ya venció y después predice. Se juzga 2022–2024.", "",
         f"**{np.isfinite(P[..., 0]).sum() * 2:,} predicciones** en {len(d.activos)} activos, escuchando {len(pr.HERRAMIENTAS)} herramientas de gráficos ({len(pr.GRAFICOS)}, en velas de 30 minutos y diarias) y {len(pr.MEDIDAS) - 1} medidas del precio.", "",
         f"**Veredicto (Holm, {len(ps)} pruebas al 5 %):** " + ("pasa " + ", ".join(f"«{nombre[q]}» a {p}" for p, q in orden if (p, q) in pasan) if pasan else "no pasa ninguna") + ".", "",
         "| plazo | pregunta | predicciones | acierto | siempre lo mismo | diferencia (puntos) | IC 90 % | p | acierto cuando está más segura (20 %) | siempre lo mismo ahí |", "|---|---|---:|---:|---:|---:|---|---:|---:|---:|"]
    for plazo, q, n, a, b, x, lo, hi, p, t, tb in filas:
        L.append(f"| {plazo} | {nombre[q]} | {n:,} | {100 * a:.1f} % | {100 * b:.1f} % | {100 * x:+.2f} | {100 * lo:+.2f} a {100 * hi:+.2f} | {p:.3f} | {100 * t:.1f} % | {100 * tb:.1f} % |")
    anos = sorted({y[:4] for y in f})
    L += ["", "## ¿Sube con la práctica? Diferencia con «siempre lo mismo» por año, en puntos", "", "| plazo | pregunta | " + " | ".join(anos) + " |", "|---|---|" + "---:|" * len(anos)]
    for (plazo, q), m in M.items():
        v = [np.nanmean((m["hit"] - m["base"])[np.char.startswith(f, y)]) if np.isfinite(m["hit"][np.char.startswith(f, y)]).any() else np.nan for y in anos]
        L.append(f"| {plazo} | {nombre[q]} | " + " | ".join("–" if np.isnan(z) else f"{100 * z:+.1f}" for z in v) + " |")
    L += ["", "## Acierto por activo en 2022–2024 (descriptivo)", "", "Entre paréntesis, la diferencia con «siempre lo mismo». Con unas 2.200 predicciones por casilla, el azar solo ya mueve unos 2 puntos.", "",
          "| activo | " + " | ".join(f"{'sube' if q == 'sube' else 'gana'} {p}" for p, q in M) + " |", "|---|" + "---:|" * len(M)]
    A = len(d.activos)
    for i, a in enumerate(d.activos):
        c = []
        for m in M.values():
            x, b = (m[z].reshape(len(f), -1, A)[juicio][..., i] for z in ("hit", "base"))
            c.append(f"{100 * np.nanmean(x):.0f} % ({100 * np.nanmean(x - b):+.0f})")
        L.append(f"| {a} | " + " | ".join(c) + " |")
    return "\n".join(L) + "\n" + tabla_herramientas(d, X, Y)


def aciertos(d: pr.Datos, X: np.ndarray, Y: np.ndarray, filas: np.ndarray) -> np.ndarray:
    """[herramienta o medida, activo, plazo, pregunta, (veces que opinó, acertó, acertaba decir siempre «sí»)]."""
    out = np.zeros((len(pr.RASGOS), len(d.activos), len(pr.PLAZOS), len(pr.PREGUNTAS), 3))
    y = Y[filas]
    for k in range(1, len(pr.RASGOS)):
        x = np.nan_to_num(np.sign(X[filas][..., k]))[..., None, None]
        v = (x != 0) & np.isfinite(y)
        out[k] = np.stack([v.sum((0, 1)), ((x == y) & v).sum((0, 1)), ((y > 0) & v).sum((0, 1))], -1)
    return out


def tabla_herramientas(d: pr.Datos, X: np.ndarray, Y: np.ndarray) -> str:
    """Cada herramienta por su cuenta, y si a las que les fue bien en 2016–2021 les siguió yendo bien después."""
    f = np.array(d.fechas)
    antes, luego = aciertos(d, X, Y, f < JUICIO), aciertos(d, X, Y, f >= JUICIO)
    HERRAMIENTAS.write_text(json.dumps({"rasgos": list(pr.RASGOS), "activos": list(d.activos), "plazos": list(pr.PLAZOS), "preguntas": list(pr.PREGUNTAS),
                                        "columnas": ["opinó", "acertó", "acertaba decir siempre sí"], "2016-2021": antes.astype(int).tolist(),
                                        "2022-2024": luego.astype(int).tolist()}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return texto_herramientas(antes, luego)


def texto_herramientas(antes: np.ndarray, luego: np.ndarray) -> str:
    def ventaja(t: np.ndarray) -> np.ndarray:  # puntos sobre decir siempre lo mismo en esos mismos momentos
        n, ok, si = t[..., 0], t[..., 1], t[..., 2]
        with np.errstate(all="ignore"):
            return np.where(n >= 100, 100 * (ok - np.stack([si[..., 0], np.maximum(si, n - si)[..., 1]], -1)) / n, np.nan)

    a, b = ventaja(antes), ventaja(luego)
    v = np.isfinite(a) & np.isfinite(b)
    mejores = v & (a >= np.nanquantile(np.where(v, a, np.nan), 0.9))
    L = ["", "## Cada herramienta por su cuenta (descriptivo)", "",
         f"Son {len(pr.RASGOS) - 1} herramientas y medidas × {antes.shape[1]} activos × {len(pr.PLAZOS)} plazos × 2 preguntas. Detalle en `calibraciones/practica_herramientas.json`.", "",
         (f"**¿Lo que funcionó sigue funcionando?** El 10 % de combinaciones con mejor acierto en 2016–2021 ({mejores.sum():,}) sacaba {a[mejores].mean():+.1f} puntos sobre decir siempre lo mismo; en 2022–2024 sacó {b[mejores].mean():+.1f}. "
         f"Todas las demás, {b[v & ~mejores].mean():+.1f}. Correlación entre los dos periodos: {np.corrcoef(a[v], b[v])[0, 1]:+.2f}."), "",
         "Puntos de acierto sobre decir siempre lo mismo, sumando activos: 2016–2021 → 2022–2024. Negativo: peor que no pensar.", "",
         "| herramienta | " + " | ".join(f"{'sube' if q == 'sube' else 'gana'} {p}" for p in pr.PLAZOS for q in pr.PREGUNTAS) + " |", "|---|" + "---:|" * 10]
    A, B = ventaja(antes.sum(1)), ventaja(luego.sum(1))
    media = np.where(np.isfinite(B), B, 0).sum((1, 2)) / np.maximum(np.isfinite(B).sum((1, 2)), 1)
    for k in np.argsort(-np.where(np.isfinite(B).any((1, 2)), media, -99)[1:]) + 1:
        L.append(f"| {pr.RASGOS[k]} | " + " | ".join("–" if not np.isfinite(A[k, i, q] + B[k, i, q]) else f"{A[k, i, q]:+.1f} → {B[k, i, q]:+.1f}" for i in range(5) for q in range(2)) + " |")
    return "\n".join(L) + "\n"


def historia(carpeta: Path) -> None:
    load_dotenv(h.RAIZ / ".env")
    carpeta.mkdir(parents=True, exist_ok=True)
    d = datos(bajar_historia(carpeta / "practica_30m.parquet", HISTORIA), h.sesiones(INICIO, FIN), HISTORIA)
    X = pr.rasgos(d)
    Y = pr.verdad(d, pr.resultados(d))
    P, m = pr.practicar(X, Y)
    MEMORIA.parent.mkdir(exist_ok=True)
    MEMORIA.write_text(json.dumps(m.estado()), encoding="utf-8")
    RESULTADOS.write_text(tabla(d, X, P, Y), encoding="utf-8")
    print(RESULTADOS.read_text(encoding="utf-8"))


def bajar_historia(ruta: Path, activos: tuple[str, ...]) -> pd.DataFrame:
    if not ruta.exists():
        def tramo(q: tuple[int, int]) -> pd.DataFrame:
            y, k = q
            x = bajar(activos[k::3], datetime(y, 1, 1), datetime(y, 12, 31, 23), "sip", 0.5)
            print(f"{datetime.now(UTC):%H:%M} velas {y}, grupo {k + 1} de 3: {len(x):,}", flush=True)
            return x

        # Alpaca tarda unos 10 s por página de 30 minutos; tres a la vez siguen siendo menos de una petición por segundo.
        with ThreadPoolExecutor(3) as ex:
            partes = list(ex.map(tramo, [(y, k) for y in range(INICIO.year, FIN.year + 1) for k in range(3)]))
        pd.concat(partes, ignore_index=True).to_parquet(ruta, index=False)
    return pd.read_parquet(ruta)


# ---------------------------------------------------------------- en vivo
def _leer(ruta: Path) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def cierres_exactos(d, calendario):
    """El último precio disponible puede pertenecer a una vela anterior al cierre."""
    duracion = (calendario.market_close - calendario.market_open) / pd.Timedelta(minutes=30)
    if (list(calendario.index.date.astype(str)) != list(d.fechas) or
            not duracion.between(1, pr.VELAS).all() or (duracion % 1 != 0).any()):
        raise ValueError("Calendario incompatible con las velas")
    ultimo = d.ci[np.arange(len(d.fechas)), duracion.to_numpy(int) - 1]
    return np.where(np.isfinite(ultimo) & (ultimo > 0), ultimo, np.nan)


def calificar(filas: list[dict], d: pr.Datos, terminadas: set[str], cierres=None) -> list[tuple[int, list[dict]]]:
    """Completa los resultados ya vencidos. Devuelve las tandas (plazo, filas de un mismo día) que acaban de vencer, para aprender de ellas."""
    dia, col = {f: i for i, f in enumerate(d.fechas)}, {a: i for i, a in enumerate(d.activos)}
    cierre = pr._ultimo(d.ci) if cierres is None else cierres
    vela = {v: k for k, v in pr.MOMENTOS.items()}
    nuevas: dict[tuple[int, str], list[dict]] = {}
    tandas: dict[tuple[str, str], list[dict]] = {}
    for r in filas:
        tandas.setdefault((r["fecha"], r["hora"]), []).append(r)
    # Una tanda histórica parcialmente aprendida conserva su peso anterior.
    # Completar sus etiquetas sin aplicar otro voto ni otro paso de olvido.
    previas = {(pr.PLAZOS.index(p), r["fecha"]) for r in filas for p in r["real"]}
    for (fecha, hora), rs in tandas.items():
        s, b = dia.get(fecha), vela[hora]
        if s is None:
            continue
        for i, (plazo, n) in enumerate(pr.DIAS.items()):
            if any(plazo in r["real"] for r in rs):
                if not all(plazo in r["real"] for r in rs):
                    raise ValueError(f"Tanda parcialmente calificada: {fecha} {hora} {plazo}")
                continue
            # Igual que pr.practicar: no aprender a media sesión. Agrupar todos
            # los turnos de emisión aunque el proceso se ejecute a horas distintas.
            if s + n >= len(d.fechas) or d.fechas[s + n] not in terminadas:
                continue
            if plazo == "cierre":
                sale = cierre[s]
            elif plazo == "1 hora":
                sale = d.ap[s, b + 3]
            else:
                sale = d.ap[s + n, b + 1]
            sale = np.where(np.isfinite(sale) & (sale > 0), sale, np.nan)
            # Si hubo un split o un dividendo, Alpaca reajusta la historia: el cierre de la víspera, guardado al predecir, dice cuánto.
            ajuste = [cierre[s - 1, col[r["activo"]]] / r["ayer"] if s and r["activo"] in col else np.nan for r in rs]
            ret = np.array([sale[col[r["activo"]]] / (r["precio"] * k) - 1 if r["activo"] in col else np.nan for r, k in zip(rs, ajuste, strict=True)])
            rel = pr._menos_grupo(ret[None], _grupo(tuple(r["activo"] for r in rs)))[0]
            for r, x, z in zip(rs, ret, rel, strict=True):
                r.setdefault("vencimiento", {})[plazo] = d.fechas[s + n]
                r["real"][plazo] = [None if not np.isfinite(q) or q == 0 else int(np.sign(q)) for q in (x, z)]
            if (i, fecha) not in previas:
                nuevas.setdefault((i, fecha), []).extend(rs)
    return [(i, rs) for (i, _), rs in sorted(nuevas.items(), key=lambda q: q[0][1])]


def marcador(filas: list[dict]) -> dict:
    """Aciertos en vivo por pregunta y plazo, y por activo."""
    out: dict = {"plazos": {}, "activos": {}, "herramientas": {}, "dias": len({r["fecha"] for r in filas})}
    for r in filas:
        for i, plazo in enumerate(pr.PLAZOS):
            for q, pregunta in enumerate(pr.PREGUNTAS):
                y = (r["real"].get(plazo) or [None, None])[q]
                if y is None:
                    continue
                p = r["p"][i][q]
                ok = (p > 0.5 and y > 0) or (p < 0.5 and y < 0)
                for c in (out["plazos"].setdefault(f"{pregunta}|{plazo}", {"n": 0, "ok": 0, "si": 0, "dias": set()}),
                          out["activos"].setdefault(r["activo"], {"n": 0, "ok": 0, "si": 0, "dias": set()})):
                    c["n"] += 1
                    c["ok"] += ok
                    c["si"] += y > 0
                    c["dias"].add(r["fecha"])
                for k in range(1, len(pr.RASGOS)):
                    if r["x"][k]:
                        c = out["herramientas"].setdefault(f"{pr.RASGOS[k]}|{pregunta}|{plazo}", {"n": 0, "ok": 0, "si": 0, "dias": set()})
                        c["n"] += 1
                        c["ok"] += (r["x"][k] > 0) == (y > 0)
                        c["si"] += y > 0
                        c["dias"].add(r["fecha"])
    for g in ("plazos", "activos", "herramientas"):
        for c in out[g].values():
            c["dias"] = len(c["dias"])
    return out


def informe(filas: list[dict], m: dict, ahora: datetime) -> str:
    nombre = {"sube": "¿sube o baja?", "gana": "¿le gana a su grupo?"}
    n = sum(c["n"] for c in m["plazos"].values())
    L = ["# PROBABLE practica: predicciones en muchos activos y plazos", "", f"Actualizado {pd.Timestamp(ahora).tz_convert(h.LIMA):%d-%m %H:%M} Lima. Son predicciones para aprender: no abren operaciones ni usan dinero.", "",
         f"Lleva {len(filas) * len(pr.PLAZOS) * 2:,} predicciones escritas y {n:,} ya calificadas en {m['dias']} sesiones.", ""]
    L += control.tabla(filas)
    if n:
        L += ["## Acierto acumulado por predicción (incluye el histórico)", "",
              "| pregunta | plazo | calificadas | sesiones | acierto |", "|---|---|---:|---:|---:|"]
        for q in pr.PREGUNTAS:
            for p in pr.PLAZOS:
                c = m["plazos"].get(f"{q}|{p}")
                if c:
                    L.append(f"| {nombre[q]} | {p} | {c['n']:,} | {c['dias']} | {100 * c['ok'] / c['n']:.1f} % |")
        L += ["", "Con menos de unas 60 sesiones esto todavía es ruido: los activos de un mismo día se mueven juntos y cuentan casi como una sola prueba.", ""]
        a = sorted(m["activos"].items(), key=lambda q: -q[1]["ok"] / q[1]["n"])
        L += ["## Por activo", "", "| activo | calificadas | acierto |", "|---|---:|---:|", *(f"| {k} | {c['n']} | {100 * c['ok'] / c['n']:.0f} % |" for k, c in a), ""]
        t: dict[str, list[int]] = {}
        for k, c in m["herramientas"].items():
            q = t.setdefault(k.split("|")[0], [0, 0, 0])
            for i, z in enumerate((c["n"], c["ok"], c["si"] if "|sube|" in k else max(c["si"], c["n"] - c["si"]))):
                q[i] += z
        L += ["## Por herramienta", "", "Cada una predice sola cuando ve algo. La última columna usa como referencia retrospectiva siempre sube o la mayoría observada al final frente al grupo. Solo es descriptiva.", "",
              "| herramienta | calificadas | acierto | diferencia (puntos) |", "|---|---:|---:|---:|",
              *(f"| {k} | {n:,} | {100 * ok / n:.0f} % | {100 * (ok - si) / n:+.1f} |" for k, (n, ok, si) in sorted(t.items(), key=lambda q: -(q[1][1] - q[1][2]) / q[1][0])), ""]
    ultima = [r for r in filas if (r["fecha"], r["hora"]) == (filas[-1]["fecha"], filas[-1]["hora"])] if filas else []
    if ultima:
        t = sorted(((abs(r["p"][i][q] - 0.5), r, p, g, r["p"][i][q]) for r in ultima for i, p in enumerate(pr.PLAZOS) if p not in r["real"] for q, g in enumerate(pr.PREGUNTAS)), key=lambda z: -z[0])[:12]
        if not t:
            return "\n".join(L) + "\n"
        L += [f"## Pronósticos pendientes de la última tanda ({ultima[0]['fecha']}, {ultima[0]['hora']})", "", "| activo | plazo | dice | probabilidad |", "|---|---|---|---:|"]
        for _, r, p, g, x in t:
            dice = ("sube" if x > 0.5 else "baja") if g == "sube" else ("le gana a su grupo" if x > 0.5 else "queda debajo de su grupo")
            if x == 0.5:
                dice = "sin dirección"
            L.append(f"| {r['activo']} | {p} | {dice} | {100 * max(x, 1 - x):.0f} % |")
    return "\n".join(L) + "\n"


def precios_validos(trades, inicio, escrito):
    """La operación observada debe pertenecer al turno y existir al emitir."""
    if not inicio <= escrito <= inicio + TARDE:
        return {}
    precios = {}
    for activo, q in trades.items():
        try:
            t, p = pd.Timestamp(q["t"]), float(q["p"])
            if t.tzinfo is not None and inicio <= t <= escrito and np.isfinite(p) and p > 0:
                precios[activo] = p
        except (TypeError, KeyError, ValueError, OverflowError):
            continue
    return precios


def vivo(ahora: datetime | None = None) -> bool:
    """Si toca, predice; al cierre, califica. Cada predicción queda escrita con el precio visto después de decidir."""
    load_dotenv(h.RAIZ / ".env")
    reloj_real = ahora is None
    ahora = ahora or datetime.now(UTC)
    ny = pd.Timestamp(ahora).tz_convert(h.ZONA)
    s = h.sesiones(ny.date() - timedelta(days=50), ny.date())
    if s.empty or s.index[-1].date() != ny.date():
        return False
    hoy = str(ny.date())
    e, filas = archivos.cargar(ESTADO, PREDICCIONES)
    control.validar(filas)
    cerrado = ny >= s.market_close.iloc[-1]
    toca = None
    for v in pr.MOMENTOS.values():
        m = pd.Timestamp(f"{hoy} {v}", tz=h.ZONA)
        if m <= ny <= m + TARDE and m + pd.Timedelta(minutes=30) < s.market_close.iloc[-1] and not any(r["fecha"] == hoy and r["hora"] == v for r in filas):
            toca = v
    if not toca and not (cerrado and e.get("calificado") != hoy):
        return False
    medianoche = pd.Timestamp(hoy, tz=h.ZONA).tz_convert("UTC").to_pydatetime()
    b = pd.concat([bajar(VIVO, s.market_open.iloc[0].tz_convert("UTC").to_pydatetime(), medianoche, "sip", 0.3), bajar(VIVO, medianoche, ahora, "iex", 0.3)], ignore_index=True)
    diarias = {a: x.assign(fecha=pd.to_datetime(x.t).dt.tz_convert(h.ZONA).dt.date.astype(str)).loc[lambda q: q.fecha < hoy].set_index("fecha")
                  .rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})[["open", "high", "low", "close", "volume"]]
               for a, x in (bajar(VIVO, medianoche - timedelta(days=600), medianoche, "sip", 0.3, "1Day").groupby("symbol") if toca else ())}
    # Para calificar basta la apertura de una vela en curso; para los rasgos solo valen las cerradas.
    d = datos(b, s, VIVO)
    maestro = pr.Maestro.desde(e["maestro"]) if e.get("maestro") else pr.Maestro.desde(json.loads(MEMORIA.read_text(encoding="utf-8"))) if MEMORIA.exists() else pr.Maestro()
    terminadas = set(d.fechas[:-1]) | ({hoy} if cerrado else set())
    cierres = cierres_exactos(d, s)
    for i, rs in calificar(filas, d, terminadas, cierres):
        maestro.aprender(i, np.array([r["x"] for r in rs]), np.array([[np.nan if q is None else q for q in r["real"][pr.PLAZOS[i]]] for r in rs], float))
    if toca:
        base_gana = control.referencia(filas, hoy)
        j = list(pr.MOMENTOS.values()).index(toca)
        x = pr.rasgos(datos(b, s, VIVO, pd.Timestamp(f"{hoy} {toca}", tz=h.ZONA)), diarias)[-1, j]
        p = maestro.predecir(x)
        d2 = reintentar(lambda: h._pedir("/v2/stocks/trades/latest", {"symbols": ",".join(VIVO), "feed": "iex"}))
        escrito = datetime.now(UTC) if reloj_real else ahora
        inicio = pd.Timestamp(f"{hoy} {toca}", tz=h.ZONA)
        precio = precios_validos(d2.get("trades", {}), inicio, escrito)
        ayer = cierres[-2]
        for i, a in enumerate(VIVO):
            if np.isfinite(x[i]).all() and a in precio and np.isfinite(ayer[i]) and ayer[i] > 0:
                filas.append({"fecha": hoy, "hora": toca, "base_gana": base_gana, "escrito": escrito.isoformat(timespec="seconds"), "activo": a, "precio": precio[a], "ayer": float(ayer[i]),
                              "p": np.round(p[i], 4).tolist(), "x": np.round(x[i], 2).tolist(), "real": {}})
    h.SALIDA.mkdir(parents=True, exist_ok=True)
    estado = {"calificado": hoy if cerrado else e.get("calificado"), "maestro": maestro.estado()}
    archivos.guardar(ESTADO, PREDICCIONES, estado, filas)
    INFORME.write_text(informe(filas, marcador(filas), ahora), encoding="utf-8")
    print(f"práctica {hoy} {toca or 'cierre'}: {len(filas)} filas", flush=True)
    return True


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("orden", choices=["vivo", "historia"])
    p.add_argument("carpeta", nargs="?", type=Path)
    a = p.parse_args(argv)
    if a.orden == "historia":
        historia(a.carpeta)
    else:
        vivo()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
