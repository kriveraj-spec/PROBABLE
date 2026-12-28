"""Miles de cuentas simuladas (LAB-MC1): 4.000 caminos fijos y 1.000 monedas, con varias operaciones a la vez por mercado.
Solo LEE precios de Alpaca: no manda órdenes, no toca la cuenta paper ni la rama `estado-paper`.

    uv run python -m herramientas.miles vivo                # tras cada vuelta de las cuentas; queda en la rama `cuentas`
    uv run python -m herramientas.miles historia CARPETA    # 2016–2024 (nunca pide 2025+)

En vivo no guarda posiciones: los caminos están fijos en el código, así que repetir la sesión con las velas ya cerradas da
siempre lo mismo. Cada lectura se anota en la vela en que habla, antes de saber qué pasa."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas import cuentas as hc
from probable import cuentas as cu
from probable import miles as mi
from probable.intradia import ZONA

HISTORIA = hc.RAIZ / "calibraciones" / "miles_historia.npz"
INFORME = hc.RAIZ / "coordinacion" / "Miles.md"
RESULTADOS = hc.RAIZ / "investigacion" / "LAB_MC1_resultados.md"
VIVO_DESDE = date(2026, 12, 29)  # la primera sesión posterior a fijar los caminos
CORTE = "2022-01-01"
LADOS = ("al alza", "a la baja")
CON_TOPE, LIBRES = slice(0, mi.BASE), slice(mi.BASE, None)


def spy_diario(m: cu.Mercado, filas: list[np.ndarray], dias: list[int]) -> np.ndarray:
    c = m.x["c"][:, 0]
    return np.nan_to_num(np.array([c[filas[d][-1]] / c[filas[d - 1][-1]] - 1 if d else 0.0 for d in dias]))


# ---------------------------------------------------------------- en vivo
def _velas(ahora: datetime) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Las velas que ya bajaron las cuentas más las sesiones anteriores, que se piden una vez al día."""
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    v, _ = hc._cargar(ahora)
    s = hc.sesiones(hoy - timedelta(days=45), hoy).iloc[-(cu.PREVIAS + 8):]
    ruta = hc.RAIZ / "datos" / "cuentas_vivo" / f"previas_{hoy}.parquet"
    if not ruta.exists():
        hc.barras(s.market_open.iloc[0].tz_convert("UTC").to_pydatetime(), s.market_open.iloc[-1].tz_convert("UTC").to_pydatetime(), "iex").to_parquet(ruta, index=False)
    v = pd.concat([pd.read_parquet(ruta), v], ignore_index=True).drop_duplicates(["symbol", "timestamp"], keep="last")
    return v.loc[v.timestamp >= s.market_open.iloc[0]].reset_index(drop=True), s


def dibujos() -> list[dict]:
    """Previsiones vigentes del dibujante (rama `dibujante`). Si no están, las cuentas siguen sin ellas."""
    try:
        subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "+refs/heads/dibujante:refs/remotes/origin/dibujante"], cwd=hc.RAIZ, check=True, capture_output=True, timeout=60)
        x = json.loads(subprocess.run(["git", "show", "origin/dibujante:salidas/dibujos/ultimo.json"], cwd=hc.RAIZ, check=True, capture_output=True, timeout=30).stdout)
        return [p for p in (x if isinstance(x, list) else x["previsiones"]) if p.get("plazo") == "dia"]
    except (subprocess.SubprocessError, OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def dibujo_de(ps: list[dict], activo: str, cuando: pd.Timestamp) -> dict | None:
    """La última previsión de ese activo escrita antes de decidir y aún sin vencer."""
    v = [p for p in ps if p["activo"] == activo and pd.Timestamp(p["creado"]) <= cuando < pd.Timestamp(p["vence"])]
    return max(v, key=lambda p: pd.Timestamp(p["creado"])) if v else None


def anotar(m: cu.Mercado, d: int, filas: list[np.ndarray], sen: dict, hasta: int, espera: np.ndarray, ruta: Path) -> int:
    """Añade los casos nuevos: qué lectura habló, hacia dónde, qué espera y qué dice el dibujo. Los ya escritos no se tocan."""
    ya = set()
    if ruta.exists():
        ya = {(x["porque"], x["lado"], x["activo"]) for x in map(json.loads, ruta.read_text(encoding="utf-8").splitlines())}
    vela, _ = mi.casos(m, d, filas, np.stack(list(sen.values())))
    nuevos, ps = [], None
    for g, z, a in np.argwhere((vela >= 0) & (vela + filas[d][0] <= hasta)):
        clave = (list(sen)[g], LADOS[z], cu.ACTIVOS[a])
        if clave in ya:
            continue
        ps = dibujos() if ps is None else ps
        t = m.cierres[filas[d][vela[g, z, a]]]
        p = dibujo_de(ps, clave[2], t)
        va = None if p is None else round(100 * float(p["sube"]))
        nuevos.append({"hora": t.isoformat(), "anotado": datetime.now(UTC).isoformat(timespec="seconds"), "porque": clave[0], "lado": clave[1], "activo": clave[2],
                       "espera_pb": [round(float(q), 1) for q in espera[g, z]], "dibujo_id": p and p["id"], "dibujo_sube_pct": va,
                       "dibujo_de_acuerdo": None if va is None or va == 50 else (va > 50) == (z == 0)})
    if nuevos:
        with ruta.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in nuevos)
    return len(nuevos)


def dias_guardados() -> dict[str, dict[str, np.ndarray]]:
    return {p.stem.removeprefix("miles_"): dict(np.load(p)) for p in sorted(hc.SALIDA.glob("miles_20*.npz"))}


def vivo(ahora: datetime | None = None) -> bool:
    load_dotenv(hc.RAIZ / ".env")
    ahora = ahora or datetime.now(UTC)
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    if hoy < VIVO_DESDE or not HISTORIA.exists():
        print("Las miles de cuentas aún no empiezan.")
        return True
    v, s = _velas(ahora)
    m = cu.mercado(v, s, None, hc._cargar_diarias(ahora))
    filas = [np.flatnonzero(m.dia == d) for d in range(len(s))]
    hechas = np.flatnonzero(m.cierres <= pd.Timestamp(ahora))
    hasta, H = int(hechas[-1]), dict(np.load(HISTORIA))
    sen = mi.senales(m)
    q = mi.caminos(tuple(sen))
    if len(q) != H["sumas"].shape[1] or list(sen) != list(H["nombres"]):
        raise ValueError("los caminos cambiaron: la historia ya no corresponde")
    hc.SALIDA.mkdir(parents=True, exist_ok=True)
    guardados, S = dias_guardados(), np.stack(list(sen.values()))
    dias = [d for d in range(cu.PREVIAS + 2, len(s)) if s.index[d].date() >= VIVO_DESDE]
    falta = [d for d in dias if s.index[d].date().isoformat() not in guardados]
    if not falta:
        return True
    r = mi.correr(m, list(range(falta[0] - 2, len(s))), hasta)
    spy, hoy_ = spy_diario(m, filas, falta), None
    for d, y in zip(falta, spy, strict=True):
        i, fecha = d - falta[0] + 2, s.index[d].date().isoformat()
        x = {"usd": r["usd"][i].astype(np.float32), "ops": r["ops"][i].astype(np.int16), "spy": np.float32(y), "porques": mi.por_sesion(mi.casos(m, d, filas, S, hasta if d == len(s) - 1 else None)[1])}
        if hasta >= filas[d][-1]:  # sesión terminada: queda fija
            np.savez_compressed(hc.SALIDA / f"miles_{fecha}.npz", **x)
        guardados[fecha], hoy_ = x, {k: z[i] for k, z in r.items()}
    if filas[-1][0] <= hasta and s.index[-1].date() == hoy:
        anotar(m, len(s) - 1, filas, sen, hasta, H["espera"], hc.SALIDA / f"miles_casos_{hoy}.jsonl")
    R = resumen(guardados, H, q, hoy_)
    R["hora_lima"] = hc._lima(m.cierres[hasta].isoformat(), "%d-%m %H:%M")
    (hc.SALIDA / "miles.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    INFORME.write_text(informe(R), encoding="utf-8")
    print(R["frase"], flush=True)
    return True


def resumen(dias: dict[str, dict], H: dict, q: mi.Caminos, hoy: dict) -> dict:
    xs = [dias[k] for k in sorted(dias)]
    usd, ops, spy = np.stack([x["usd"] for x in xs]).astype(float), np.stack([x["ops"] for x in xs]).astype(float), np.array([float(x["spy"]) for x in xs])
    w, wl = (mi.caminata(usd[:, g], spy, ops[:, g], q.moneda[g], H["sumas"][:, g]) for g in (CON_TOPE, LIBRES))
    total, n = usd.sum(0), ops.sum(0)
    con, mon = ~q.moneda & ~q.libre & (n > 0), q.moneda & ~q.libre & (n > 0)
    g = [*w["grupos"][-1], *(mi.BASE + wl["grupos"][-1])]
    mejor = int(np.argmax(np.where(con, total, -np.inf)))
    por = np.sum([x["porques"] for x in xs], axis=0)
    filas = []
    for i, nom in enumerate(q.nombres):
        for z, lado in enumerate(LADOS):
            c, ok, suma = por[i, z, 1]
            if c:
                filas.append({"porque": nom, "lado": lado, "casos": int(c), "cumplio": ok / c, "movio_pb": suma / c, "esperaba_pb": H["espera"][i, z, 1], "historia": H["cumple"][i, z, 1]})
    c, ok = por[:, :, 1, 0].sum(), por[:, :, 1, 1].sum()

    def v(k: np.ndarray) -> float:
        return 100 * (total[k] > 0).mean() if k.any() else 0.0
    lote = mi.lotes(q)

    def rinde(k: np.ndarray) -> float:
        return 1e4 * total[k].sum() / max((n[k] * lote[k]).sum(), 1.0)
    gemelas = np.arange(len(q)) < mi.N_LIBRES
    libres = q.libre & ~q.moneda
    frase = (f"{int((n > 0).sum()):,} cuentas operaron en {len(xs)} sesion{'es' if len(xs) > 1 else ''}. Va ganando el {v(con):.0f} % de los caminos con razones y el {v(mon):.0f} % de las que tiran "
             f"una moneda. Las 40 elegidas van US$ {w['elegidas'].sum():+.2f} por cada 1.000; las monedas elegidas igual, US$ {w['monedas'].sum():+.2f}; SPY, US$ {1000 * spy.sum():+.2f}.").replace(",", ".", 1)
    return {"cuando": datetime.now(UTC).isoformat(timespec="seconds"), "frase": frase, "sesiones": len(xs), "ronda": len(w["grupos"]),
            "elegidas_usd": w["elegidas"].sum(), "elegidas_propio_usd": w["propio"].sum(), "monedas_usd": w["monedas"].sum(), "spy_usd": 1000 * spy.sum(),
            "ganan_pct": v(con), "ganan_monedas_pct": v(mon), "libres": {"operaciones": int(n[libres].sum()), "rinde_pb": rinde(libres), "rinde_gemelas_pb": rinde(gemelas), "elegidas_usd": wl["elegidas"].sum(), "monedas_usd": wl["monedas"].sum(),
                       "usado_medio": hoy["usado"][libres].mean(), "usado_max": hoy["usado"][libres].max()},
            "operaciones_hoy": int(hoy["ops"].sum()), "abiertas_ahora": int(hoy["siguen"].sum()), "junto_max": int(hoy["junto"].max()),
            "mejor": {"cuenta": mi.nombre(mejor), "que": q.describir(mejor), "usd": total[mejor], "mejor_moneda_usd": total[mon].max() if mon.any() else 0.0},
            "elegidas": [{"cuenta": mi.nombre(i), "que": q.describir(i), "usd": total[i], "hoy": usd[-1, i], "operaciones": int(n[i]), "junto": int(hoy["junto"][i])} for i in g],
            "cumple_pct": 100 * ok / c if c else None, "casos": int(c), "porques": sorted(filas, key=lambda x: (-x["casos"] * (x["cumplio"] - 0.5) / max(x["casos"], 1) ** 0.5))}


def informe(r: dict) -> str:
    b, b2 = r["mejor"], r["libres"]
    L = [f"# Miles de cuentas · {r['hora_lima']} de Lima (simulación)", "", ("Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, "
         "costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md))."), "", r["frase"], "",
         f"Hoy: {r['operaciones_hoy']:,} operaciones, {r['abiertas_ahora']:,} siguen abiertas, hasta {r['junto_max']} a la vez en un mismo mercado.".replace(",", ".", 2), "",
         "## ¿Suerte o acierto?", "", f"- La mejor de todas es {b['cuenta']}, US$ {b['usd']:+.2f}: {b['que']}. La mejor moneda, sin saber nada, va US$ {b['mejor_moneda_usd']:+.2f}.",
         "- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.",
         f"- Ronda {r['ronda']}: las elegidas llevan US$ {r['elegidas_usd']:+.2f}; quitando lo que les dio la bolsa, US$ {r['elegidas_propio_usd']:+.2f}.", "",
         "## ¿Conviene entrar todas las veces que quiera?", "",
         (f"Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan {b2['operaciones']:,} operaciones y dejan {b2['rinde_pb']:+.2f} pb por dólar operado, costos incluidos. Las mismas cuentas "
          f"con tope dejan {b2['rinde_gemelas_pb']:+.2f}. Hoy cada libre llegó a tener abiertos US$ {b2['usado_medio']:,.0f} en promedio y la que más, US$ {b2['usado_max']:,.0f}.").replace(",", "."),
         f"Las 10 libres elegidas llevan US$ {b2['elegidas_usd']:+.2f} cada una; las monedas libres elegidas igual, US$ {b2['monedas_usd']:+.2f}.", "", "## Las 40 elegidas y las 10 libres elegidas", "", "| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |", "|---|---|---:|---:|---:|---:|"]
    L += [f"| {x['cuenta']} | {x['que']} | {x['usd']:+.2f} | {x['hoy']:+.2f} | {x['operaciones']} | {x['junto']} |" for x in r["elegidas"]]
    L += ["", "## ¿Se cumplió el porqué?", "", ("Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió "
          "la bolsa y sin contar costos. Adivinar da cerca de 50 %."), ""]
    if r["casos"]:
        L += [f"En total se cumplió el {r['cumple_pct']:.0f} % de {r['casos']:,} casos.".replace(",", "."), "", "| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |", "|---|---|---:|---:|---:|---:|---:|"]
        P = r["porques"]
        L += [f"| {x['porque']} | {x['lado']} | {x['casos']} | {100 * x['cumplio']:.0f} % | {100 * x['historia']:.1f} % | {x['esperaba_pb']:+.1f} | {x['movio_pb']:+.1f} |" for x in (P if len(P) <= 24 else P[:12] + P[-12:])]
    else:
        L.append("Todavía no hay casos.")
    L += ["", f"Van {r['sesiones']} sesiones en vivo. Antes de 60 no se concluye nada."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- historia 2016–2024
_M: cu.Mercado | None = None


def _tramo(dias: list[int]) -> tuple[dict, np.ndarray]:
    filas = [np.flatnonzero(_M.dia == d) for d in range(_M.dia[-1] + 1)]
    S = np.stack(list(mi.senales(_M).values()))
    r = mi.correr(_M, [d for d in (dias[0] - 2, dias[0] - 1) if d >= 0] + dias)
    P = np.stack([mi.por_sesion(mi.casos(_M, d, filas, S)[1]) for d in dias])
    return {k: v[-len(dias):].astype(np.float32) for k, v in r.items()}, P


def estudiar(m: cu.Mercado, fechas: list[str], procesos: int = 4) -> tuple[str, dict]:
    global _M
    _M = m
    dias = list(range(cu.PREVIAS + 2, len(fechas)))
    trozos = [list(x) for x in np.array_split(dias, max(1, len(dias) // 120))]
    with get_context("fork").Pool(procesos) as p:
        partes = p.map(_tramo, trozos, chunksize=1)
    r = {k: np.concatenate([x[0][k] for x in partes]).astype(float) for k in partes[0][0]}
    P = np.concatenate([x[1] for x in partes])
    filas = [np.flatnonzero(m.dia == d) for d in range(len(fechas))]
    sen = tuple(mi.senales(m))
    q, spy = mi.caminos(sen), spy_diario(m, filas, dias)
    f = np.array(fechas)[dias]
    i = int((f < CORTE).sum())
    w, wl = (mi.caminata(r["usd"][i:, g], spy[i:], r["ops"][i:, g], q.moneda[g], mi.sumas(r["usd"][:i, g], spy[:i], r["ops"][:i, g])) for g in (CON_TOPE, LIBRES))
    with np.errstate(invalid="ignore", divide="ignore"):
        casos = P[..., 0].sum(0)
        espera, cumple = np.nan_to_num(P[..., 2].sum(0) / casos), np.nan_to_num(P[..., 1].sum(0) / casos)
    H = {"sumas": mi.sumas(r["usd"], spy, r["ops"]), "nombres": np.array(sen), "espera": espera.astype(np.float32), "cumple": cumple.astype(np.float32)}
    return tabla(r, P, w, wl, q, f, i), H


def tabla(r: dict, P: np.ndarray, w: dict, wl: dict, q: mi.Caminos, f: np.ndarray, i: int) -> str:
    rng = np.random.default_rng(mi.SEMILLA)
    pr = {"H1, las elegidas ganan aparte de lo que da SPY": w["propio"], "H2, las elegidas ganan dinero tras costos": w["elegidas"],
          "H3, las elegidas superan a las monedas elegidas igual": w["propio"] - w["monedas_propio"]}
    ps = {k: hc._p(10 * x, rng) for k, x in pr.items()}
    L = ["# LAB-MC1 · miles de cuentas, resultados", "", "Generado por `herramientas/miles.py historia`. Costos incluidos. 1 pb = 0,01 % del capital de la cuenta.", "",
         f"Aprendizaje: {f[0]} a {f[i - 1]} ({i} sesiones). Examen: {f[i]} a {f[-1]} ({len(f) - i} sesiones), con las 40 elegidas de nuevo cada 20 sesiones usando solo lo anterior.", "", "| prueba | pb por sesión | IC 90 % | p |", "|---|---:|---|---:|"]
    L += [f"| {k} | {10 * pr[k].mean():+.2f} | {lo:+.2f} a {hi:+.2f} | {p:.3f} |" for k, (p, lo, hi) in ps.items()]
    ok = all(p <= 0.05 for p, _, _ in ps.values())
    L += ["", f"**Veredicto (hacen falta las tres al 5 %): {'pasa' if ok else 'no pasa'}.**", "", "## Elegidas por año", "", "| año | elegidas | aparte de SPY | monedas elegidas |", "|---|---:|---:|---:|"]
    for y in ("2022", "2023", "2024"):
        k = np.char.startswith(f[i:].astype(str), y)
        L.append(f"| {y} | {10 * w['elegidas'][k].mean():+.2f} | {10 * w['propio'][k].mean():+.2f} | {10 * w['monedas'][k].mean():+.2f} |")
    con, mon = ~q.moneda & ~q.libre, q.moneda & ~q.libre
    tot, n = r["usd"].sum(0), r["ops"].sum(0)
    a, b = r["usd"][:i].sum(0), r["usd"][i:].sum(0)
    L += ["", "## La suerte, en números", "", "| | caminos con razones | monedas |", "|---|---:|---:|"]

    def par(k: str, fn) -> str:
        return f"| {k} | {fn(con & (n > 0))} | {fn(mon & (n > 0))} |"
    L += [par("cuentas que operaron", lambda k: f"{int(k.sum())}"), par("ganan en 2022–2024", lambda k: f"{100 * (b[k] > 0).mean():.1f} %"),
          par("ganan en los dos periodos", lambda k: f"{100 * ((a[k] > 0) & (b[k] > 0)).mean():.1f} %"),
          par("la mejor en 2016–2021 (US$ por 1.000)", lambda k: f"{a[k].max():+.0f}"), par("esa misma en 2022–2024", lambda k: f"{b[np.argmax(np.where(k, a, -np.inf))]:+.0f}"),
          par("parecido entre un periodo y el otro (correlación)", lambda k: f"{np.corrcoef(a[k], b[k])[0, 1]:+.2f}"),
          par("neto por sesión, media (pb)", lambda k: f"{10 * r['usd'][:, k].mean():+.2f}"), par("antes de costos (pb)", lambda k: f"{10 * r['bruto'][:, k].mean():+.2f}")]
    L += ["", "## ¿Sirve abrir varias a la vez en un mismo mercado?", "", "Descriptivo. Las cuentas no son gemelas exactas, pero el sorteo reparte todo lo demás.", "", "| tope por mercado | cuentas | ganan | neto por sesión (pb) | operaciones por sesión | neto por dólar operado (pb) | peor caída media |", "|---:|---:|---:|---:|---:|---:|---:|"]
    lote = mi.lotes(q)
    for j, t in enumerate(mi.TOPES[:-1]):
        k = con & (n > 0) & (q.tope == j)
        ac = np.cumsum(r["usd"][:, k], axis=0)
        cae = (ac - np.maximum.accumulate(np.maximum(ac, 0), axis=0)).min(0)
        L.append(f"| {t} | {int(k.sum())} | {100 * (tot[k] > 0).mean():.0f} % | {10 * r['usd'][:, k].mean():+.2f} | {r['ops'][:, k].mean():.1f} | {1e4 * tot[k].sum() / (n[k] * lote[k]).sum():+.2f} | US$ {cae.mean():.0f} |")
    L += _libres(r, wl, q, i, lote)
    L += ["", "## Por forma de salir", "", "| salida | cuentas | ganan | neto por sesión (pb) |", "|---|---:|---:|---:|"]
    for j, y in enumerate(mi.SALIDAS):
        k = con & (n > 0) & (q.salida == j)
        L.append(f"| {y.nombre} | {int(k.sum())} | {100 * (tot[k] > 0).mean():.0f} % | {10 * r['usd'][:, k].mean():+.2f} |")
    L += ["", "## ¿Se cumple el porqué?", "", "A las 2 horas, aparte de lo que se movió la bolsa y antes de costos (la ida y vuelta cuesta unos 4 pb). La unidad es la sesión. Descriptivo.", "",
          "| porqué | hacia dónde | casos | se cumplió 2016–21 | 2022–24 | se movió 2016–21 (pb) | 2022–24 (pb) | t 2022–24 |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    X = []
    for g, nom in enumerate(q.nombres):
        for z, lado in enumerate(LADOS):
            u, v = P[:i, g, z, 1], P[i:, g, z, 1]
            if u[:, 0].sum() < 100 or v[:, 0].sum() < 100:
                continue
            y = v[v[:, 0] > 0]
            y = y[:, 2] / y[:, 0]
            X.append((u[:, 2].sum() / u[:, 0].sum(), (f"| {nom} | {lado} | {int(u[:, 0].sum() + v[:, 0].sum())} | {100 * u[:, 1].sum() / u[:, 0].sum():.1f} % | {100 * v[:, 1].sum() / v[:, 0].sum():.1f} % | "
                      f"{u[:, 2].sum() / u[:, 0].sum():+.1f} | {v[:, 2].sum() / v[:, 0].sum():+.1f} | {y.mean() / y.std() * len(y) ** 0.5:+.1f} |")))
    L += [x[1] for x in sorted(X, key=lambda x: -x[0])]
    ult = w["grupos"][-1]
    L += ["", "## Las 10 primeras de la última ronda", "", "| cuenta | qué hace | 2016–21 (US$) | 2022–24 (US$) |", "|---|---|---:|---:|"]
    L += [f"| {mi.nombre(j)} | {q.describir(j)} | {a[j]:+.0f} | {b[j]:+.0f} |" for j in ult[:10]]
    return "\n".join(L) + "\n"


def _libres(r: dict, wl: dict, q: mi.Caminos, i: int, lote: np.ndarray) -> list[str]:
    """Las gemelas sin tope, por dólar operado: entrar más veces, ¿rinde más?"""
    rng = np.random.default_rng(mi.SEMILLA)
    pone = r["ops"] * lote
    noches = np.array([y.noches for y in mi.SALIDAS])[q.salida]
    en_uso = r["usado"] + np.where(noches >= 1, np.vstack([np.zeros((1, len(q))), r["usado"][:-1]]), 0) + np.where(noches >= 2, np.vstack([np.zeros((2, len(q))), r["usado"][:-2]]), 0)
    L = ["", "## Las cuentas libres: entrar todas las veces que quieran, sin límite de dinero", "", "Mismos caminos, con y sin tope. Las libres ponen US$ 100 en cada entrada.", "",
         "| grupo | operaciones por sesión | neto por dólar operado (pb), 2016–21 | 2022–24 | dinero en uso, máximo medio | peor caída media |", "|---|---:|---:|---:|---:|---:|"]
    x = np.arange(len(q))
    grupos = {"1.000 caminos con tope": x < mi.N_LIBRES, "los mismos, libres": q.libre & ~q.moneda,
              "500 monedas con tope": (x >= mi.N_CAMINOS) & (x < mi.N_CAMINOS + mi.N_MONEDAS_LIBRES), "las mismas, libres": q.libre & q.moneda}
    for n, k in grupos.items():
        ac = np.cumsum(r["usd"][:, k], axis=0)
        cae = (ac - np.maximum.accumulate(np.maximum(ac, 0), axis=0)).min(0).mean()
        a, b = (1e4 * r["usd"][h][:, k].sum() / pone[h][:, k].sum() for h in (slice(0, i), slice(i, None)))
        L.append(f"| {n} | {r['ops'][:, k].mean():.1f} | {a:+.2f} | {b:+.2f} | US$ {en_uso[:, k].max(0).mean():,.0f} | US$ {cae:,.0f} |")
    con, sin = grupos["1.000 caminos con tope"], grupos["los mismos, libres"]
    d = 1e4 * (r["usd"][i:, sin].sum(1) / np.maximum(pone[i:, sin].sum(1), 1) - r["usd"][i:, con].sum(1) / np.maximum(pone[i:, con].sum(1), 1))
    p, lo, hi = hc._p(d, rng)
    e, m = wl["propio"], wl["monedas_propio"]
    p1, p3 = hc._p(e, rng)[0], hc._p(e - m, rng)[0]
    p2 = hc._p(wl["elegidas"], rng)[0]
    return [*L, "", f"- **H4, entrar sin tope rinde más por dólar que con tope (2022–2024):** {d.mean():+.2f} pb, IC 90 % {lo:+.2f} a {hi:+.2f}, p {p:.3f}. {'Pasa' if p <= 0.05 else 'No pasa'}.",
            (f"- Las 10 libres elegidas cada 20 sesiones: US$ {wl['elegidas'].mean():+.2f} por sesión cada una (p {p2:.3f}); aparte de SPY, US$ {e.mean():+.2f} (p {p1:.3f}); "
            f"contra monedas libres elegidas igual, US$ {(e - m).mean():+.2f} (p {p3:.3f}). Descriptivo.")]


def historia(carpeta: Path) -> None:
    load_dotenv(hc.RAIZ / ".env")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    carpeta.mkdir(parents=True, exist_ok=True)
    s = hc.sesiones(date(2016, 1, 4), hc.FIN)
    m = cu.mercado(hc.bajar_velas(carpeta / "miles_5m.parquet", date(2016, 1, 1), hc.FIN), s, None, hc.diarias(datetime(2016, 1, 1), datetime(2024, 12, 31, 23)))
    print(f"mercado listo: {m.x['c'].shape}", flush=True)
    texto, H = estudiar(m, [d.date().isoformat() for d in s.index])
    np.savez_compressed(HISTORIA, **H)
    RESULTADOS.write_text(texto, encoding="utf-8")
    print(texto)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("que", choices=["vivo", "historia"])
    ap.add_argument("carpeta", nargs="?", default="datos")
    a = ap.parse_args(argv)
    if a.que == "historia":
        historia(Path(a.carpeta))
        return 0
    return 0 if vivo() else 1


if __name__ == "__main__":
    raise SystemExit(main())
