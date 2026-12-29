"""Miles de cuentas simuladas (LAB-MC1): 4.000 caminos fijos y 1.000 monedas, con varias operaciones a la vez por mercado.
Solo LEE precios de Alpaca: no manda órdenes, no toca la cuenta paper ni la rama `estado-paper`.

    uv run python -m herramientas.miles vivo                # tras cada vuelta de las cuentas; queda en la rama `cuentas`
    uv run python -m herramientas.miles vivo --mundo cripto # cripto y memecoins, a cualquier hora (también: global)
    uv run python -m herramientas.miles ensayo --mundo global # la última sesión completa, con precios reales, sin publicar nada
    uv run python -m herramientas.miles historia CARPETA    # hasta 2024 (nunca pide 2025+)

En vivo no guarda posiciones: los caminos están fijos en el código, así que repetir la sesión con las velas ya cerradas da
siempre lo mismo. Cada lectura se anota en la vela en que habla, antes de saber qué pasa."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas import cripto
from herramientas import cuentas as hc
from probable import cuentas as cu
from probable import miles as mi
from probable import mundos
from probable.intradia import ZONA

VIVO_DESDE = date(2026, 12, 29)  # la primera sesión posterior a fijar los caminos


@dataclass(frozen=True)
class Caso:
    """Un mundo, con sus archivos y el corte entre aprender y examen."""

    u: mi.Mundo
    lab: str
    corte: str
    titulo: str
    desde: date = VIVO_DESDE
    nivel: float = 0.05  # en LAB-MC2 son dos mundos: la mitad para cada uno
    carpeta: Path | None = None  # en el ensayo, el informe va aparte

    @property
    def cola(self) -> str:
        return "" if self.u is mi.BOLSA else f"_{self.u.nombre}"

    @property
    def historia(self) -> Path:
        return hc.RAIZ / "calibraciones" / f"miles_historia{self.cola}.npz"

    @property
    def informe(self) -> Path:
        return (self.carpeta or hc.RAIZ / "coordinacion") / f"Miles{self.cola}.md"

    @property
    def resultados(self) -> Path:
        return hc.RAIZ / "investigacion" / f"LAB_{self.lab}{self.cola}_resultados.md"

    def dia(self, fecha: str) -> Path:
        return hc.SALIDA / f"miles{self.cola}_{fecha}.npz"

    def casos(self, fecha: str) -> Path:
        return hc.SALIDA / f"miles{self.cola}_casos_{fecha}.jsonl"

    def sesiones(self, desde: date, hasta: date) -> pd.DataFrame:
        if self.u is not mundos.CRIPTO:
            return hc.sesiones(desde, hasta)
        d = pd.date_range(desde, hasta + timedelta(days=1), freq="D", tz=ZONA)  # de medianoche a medianoche de Nueva York
        return pd.DataFrame({"market_open": d[:-1], "market_close": d[1:]}, index=d[:-1].tz_localize(None))

    @property
    def grupos(self) -> tuple[slice, slice]:
        return slice(0, self.u.base), slice(self.u.base, None)


CASOS = {"bolsa": Caso(mi.BOLSA, "MC1", "2022-01-01", "la bolsa"), "cripto": Caso(mundos.CRIPTO, "MC2", "2023-01-01", "cripto y memecoins", date(2026, 12, 30), 0.025),
         "global": Caso(mundos.GLOBAL, "MC2", "2022-01-01", "materias primas, monedas, bonos, países y sectores", date(2026, 12, 30), 0.025)}
LADOS = ("al alza", "a la baja")


def spy_diario(m: cu.Mercado, filas: list[np.ndarray], dias: list[int]) -> np.ndarray:
    c = m.x["c"][:, 0]
    return np.nan_to_num(np.array([c[filas[d][-1]] / c[filas[d - 1][-1]] - 1 if d else 0.0 for d in dias]))


# ---------------------------------------------------------------- en vivo
def _velas(ahora: datetime, k: Caso) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Velas de 5 minutos ya cerradas, sesiones y barras diarias. Las sesiones anteriores se piden una vez al día."""
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    s = k.sesiones(hoy - timedelta(days=45), hoy).iloc[-(cu.PREVIAS + 8):]
    abre = s.market_open.iloc[-1].tz_convert("UTC").to_pydatetime()
    carpeta = hc.RAIZ / "datos" / "cuentas_vivo"
    carpeta.mkdir(parents=True, exist_ok=True)
    antes, dd = carpeta / f"previas{k.cola}_{hoy}.parquet", carpeta / f"diarias{k.cola}_{hoy}.parquet"

    def bajar(a: datetime, b: datetime) -> pd.DataFrame:
        return cripto.velas(k.u.activos, a, b) if k.u is mundos.CRIPTO else hc.barras(a, b, "iex", simbolos=k.u.activos)
    if not antes.exists():
        bajar(s.market_open.iloc[0].tz_convert("UTC").to_pydatetime(), abre).to_parquet(antes, index=False)
    if not dd.exists():
        d = cripto.diarias(k.u.activos, hoy) if k.u is mundos.CRIPTO else hc.diarias(ahora - timedelta(days=700), ahora - timedelta(minutes=20), k.u.activos)
        d.loc[d.fecha < hoy].to_parquet(dd, index=False)
    nuevas = hc._cargar(ahora)[0] if k.u is mi.BOLSA else bajar(abre, ahora)
    v = pd.concat([pd.read_parquet(antes), nuevas], ignore_index=True).drop_duplicates(["symbol", "timestamp"], keep="last")
    v = v.loc[(v.timestamp >= s.market_open.iloc[0]) & (v.timestamp + cu.VELA <= pd.Timestamp(ahora))]
    return v.reset_index(drop=True), s, pd.read_parquet(dd)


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


def anotar(m: cu.Mercado, d: int, filas: list[np.ndarray], sen: dict, hasta: int, espera: np.ndarray, ruta: Path, u: mi.Mundo) -> int:
    """Añade los casos nuevos: qué lectura habló, hacia dónde, qué espera y qué dice el dibujo. Los ya escritos no se tocan."""
    ya = set()
    if ruta.exists():
        ya = {(x["porque"], x["lado"], x["activo"]) for x in map(json.loads, ruta.read_text(encoding="utf-8").splitlines())}
    vela, _ = mi.casos(m, d, filas, np.stack(list(sen.values())), None, u)
    nuevos, ps = [], None
    for g, z, a in np.argwhere((vela >= 0) & (vela + filas[d][0] <= hasta)):
        clave = (list(sen)[g], LADOS[z], u.activos[a])
        if clave in ya:
            continue
        ps = dibujos() if ps is None else ps
        t = m.cierres[filas[d][vela[g, z, a]]]
        p = dibujo_de(ps, clave[2], t)
        va = None if p is None else round(100 * float(p["sube"]))
        nuevos.append({"hora": t.isoformat(), "anotado": datetime.now(UTC).isoformat(timespec="seconds"), "porque": clave[0], "lado": clave[1], "activo": clave[2],
                       "espera_pb": [round(float(q), 1) for q in espera[g, z]], "dibujo_id": p and p["id"], "dibujo_sube_pct": va,
                       "dibujo_de_acuerdo": None if va is None or va == 50 else bool((va > 50) == (z == 0))})
    if nuevos:
        texto = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in nuevos)  # entero antes de abrir: si falla, no queda a medias
        with ruta.open("a", encoding="utf-8") as f:
            f.write(texto)
    return len(nuevos)


def dias_guardados(k: Caso) -> dict[str, dict[str, np.ndarray]]:
    pre = k.dia("").stem
    return {p.stem.removeprefix(pre): dict(np.load(p)) for p in sorted(hc.SALIDA.glob(f"{pre}20*.npz"))}


def vivo(ahora: datetime | None = None, mundo: str = "bolsa") -> bool:
    load_dotenv(hc.RAIZ / ".env")
    k, ahora = CASOS[mundo], ahora or datetime.now(UTC)
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    if hoy < k.desde or not k.historia.exists():
        print("Las miles de cuentas aún no empiezan.")
        return True
    v, s, dd = _velas(ahora, k)
    m = mi.mercado(v, s, dd, k.u)
    filas = [np.flatnonzero(m.dia == d) for d in range(len(s))]
    hechas = np.flatnonzero(m.cierres <= pd.Timestamp(ahora))
    hasta, H = int(hechas[-1]), dict(np.load(k.historia))
    sen = mi.senales(m, k.u)
    q = mi.caminos(tuple(sen), k.u)
    if len(q) != H["sumas"].shape[1] or list(sen) != list(H["nombres"]):
        raise ValueError("los caminos cambiaron: la historia ya no corresponde")
    hc.SALIDA.mkdir(parents=True, exist_ok=True)
    guardados, S = dias_guardados(k), np.stack(list(sen.values()))
    fechas = [x.date() for x in s.index]
    dias = [d for d in range(cu.PREVIAS + 2, len(s)) if fechas[d] >= k.desde and filas[d][0] <= hasta]
    falta = [d for d in dias if fechas[d].isoformat() not in guardados]
    if not falta:
        return True
    r = mi.correr(m, list(range(falta[0] - 2, falta[-1] + 1)), hasta, k.u)
    spy, hoy_, fijas = spy_diario(m, filas, falta), None, {}
    for d, y in zip(falta, spy, strict=True):
        i, fecha = d - falta[0] + 2, fechas[d].isoformat()
        x = {"usd": r["usd"][i].astype(np.float32), "ops": r["ops"][i].astype(np.int16), "spy": np.float32(y),
             "porques": mi.por_sesion(mi.casos(m, d, filas, S, hasta if d == len(s) - 1 else None, k.u)[1])}
        if hasta >= filas[d][-1]:  # sesión terminada: queda fija
            fijas[fecha] = x
        guardados[fecha], hoy_ = x, {n: z[i] for n, z in r.items()}
        anotar(m, d, filas, sen, hasta, H["espera"], k.casos(fecha), k.u)
    R = resumen(guardados, H, q, hoy_, k)
    R["hora_lima"] = hc._lima(m.cierres[hasta].isoformat(), "%d-%m %H:%M")
    (hc.SALIDA / f"miles{k.cola}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    k.informe.write_text(informe(R), encoding="utf-8")
    for fecha, x in fijas.items():  # al final: si algo de arriba falla, el intento siguiente rehace el día y su informe
        np.savez_compressed(k.dia(fecha), **x)
    print(R["frase"], flush=True)
    return True


def ensayo(mundo: str, ahora: datetime | None = None) -> None:
    """La última sesión completa, a media hora de abrir, a la mitad y al cierre, con precios y dibujos reales y todo escrito en una
    carpeta aparte. Falla si algo se traba o sale vacío. El 29-dic-2026 las cuentas se trabaron en la primera hora por algo que
    solo aparecía con dibujos de verdad."""
    global dibujos
    ahora, k, reales, salida = ahora or datetime.now(UTC), CASOS[mundo], dibujos, hc.SALIDA
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    s = k.sesiones(hoy - timedelta(days=10), hoy)
    s = s.loc[s.market_close < pd.Timestamp(ahora)].iloc[-1]
    abre, cierra = s.market_open, s.market_close
    ps = reales()
    con_dibujo = {p["activo"] for p in ps}
    print(f"Dibujos reales: {len(con_dibujo & set(k.u.activos))} de {len(k.u.activos)} activos; los demás llevan uno de muestra.", flush=True)
    ps += [{"id": f"muestra-{a}", "activo": a, "sube": 0.6} for a in k.u.activos if a not in con_dibujo]
    ps = [p | {"creado": "2000-01-01T00:00:00Z", "vence": "2100-01-01T00:00:00Z"} for p in ps]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            CASOS[mundo], hc.SALIDA = replace(k, desde=abre.tz_convert(ZONA).date(), carpeta=Path(tmp)), Path(tmp)
            dibujos = lambda: ps
            for t in (abre + pd.Timedelta(minutes=30), abre + (cierra - abre) / 2, cierra + pd.Timedelta(minutes=1)):
                reloj = time.monotonic()
                vivo(t.to_pydatetime().astimezone(UTC), mundo)
                r = json.loads((Path(tmp) / f"miles{k.cola}.json").read_text(encoding="utf-8"))
                print(f"{mundo} a las {t.isoformat()}: {r['operaciones_hoy']} operaciones, {time.monotonic() - reloj:.0f} s", flush=True)
            fecha = CASOS[mundo].desde.isoformat()
            casos = [json.loads(x) for x in CASOS[mundo].casos(fecha).read_text(encoding="utf-8").splitlines()]
            con = sum(x["dibujo_de_acuerdo"] is not None for x in casos)
            if not (r["operaciones_hoy"] and con and CASOS[mundo].dia(fecha).exists() and CASOS[mundo].informe.exists()):
                raise RuntimeError(f"el ensayo de {mundo} salió vacío: {r['operaciones_hoy']} operaciones, {len(casos)} casos, {con} con dibujo")
            print(f"Ensayo de {mundo} bien: {len(casos)} casos, {con} con dibujo.")
        finally:
            CASOS[mundo], hc.SALIDA, dibujos = k, salida, reales


AVISO = "> **Trabadas:**"


def trabada(mundo: str, error: str, ahora: datetime | None = None) -> None:
    """Lo dice arriba del informe, para que un informe viejo no parezca de ahora. La primera vuelta buena lo borra."""
    ruta = CASOS[mundo].informe
    viejo = ruta.read_text(encoding="utf-8") if ruta.exists() else f"# Miles de cuentas en {CASOS[mundo].titulo}\n"
    if AVISO in viejo:
        return
    hora = pd.Timestamp(ahora or datetime.now(UTC)).tz_convert("America/Lima").strftime("%d-%m %H:%M")
    ultima = next((x.strip() for x in reversed(error.splitlines()) if x.strip()), "sin mensaje (¿tardó demasiado?)")[:160]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(f"{AVISO} desde el {hora} de Lima no se actualizan y lo de abajo es viejo. Se vuelve a intentar en cada vuelta. `{ultima}`\n\n{viejo}", encoding="utf-8")


def resumen(dias: dict[str, dict], H: dict, q: mi.Caminos, hoy: dict, caso: Caso) -> dict:
    u = q.mundo
    xs = [dias[k] for k in sorted(dias)]
    usd, ops, spy = np.stack([x["usd"] for x in xs]).astype(float), np.stack([x["ops"] for x in xs]).astype(float), np.array([float(x["spy"]) for x in xs])
    w, wl = (mi.caminata(usd[:, g], spy, ops[:, g], q.moneda[g], H["sumas"][:, g]) for g in caso.grupos)
    total, n = usd.sum(0), ops.sum(0)
    con, mon = ~q.moneda & ~q.libre & (n > 0), q.moneda & ~q.libre & (n > 0)
    g = [*w["grupos"][-1], *(u.base + wl["grupos"][-1])]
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
    gemelas = np.arange(len(q)) < u.libres
    libres = q.libre & ~q.moneda
    frase = (f"{_miles(int((n > 0).sum()))} cuentas operaron en {len(xs)} sesion{'es' if len(xs) > 1 else ''}. Va ganando el {v(con):.0f} % de los caminos con razones y el {v(mon):.0f} % de las que tiran "
             f"una moneda. Las {len(w['grupos'][-1])} elegidas van US$ {w['elegidas'].sum():+.2f} por cada 1.000; las monedas elegidas igual, US$ {w['monedas'].sum():+.2f}; {u.vara}, US$ {1000 * spy.sum():+.2f}.")
    return {"mundo": caso.titulo, "vara": u.vara, "lab": caso.lab, "caminos": u.caminos, "monedas": u.monedas, "libres_n": u.libres, "libres_todas": u.libres + u.monedas_libres,
            "n_elegidas": len(w["grupos"][-1]), "n_libres": len(wl["grupos"][-1]), "cortos": u.cortos, "cuando": datetime.now(UTC).isoformat(timespec="seconds"), "frase": frase, "sesiones": len(xs), "ronda": len(w["grupos"]),
            "elegidas_usd": w["elegidas"].sum(), "elegidas_propio_usd": w["propio"].sum(), "monedas_usd": w["monedas"].sum(), "spy_usd": 1000 * spy.sum(),
            "ganan_pct": v(con), "ganan_monedas_pct": v(mon), "libres": {"operaciones": int(n[libres].sum()), "rinde_pb": rinde(libres), "rinde_gemelas_pb": rinde(gemelas), "elegidas_usd": wl["elegidas"].sum(), "monedas_usd": wl["monedas"].sum(),
                       "usado_medio": hoy["usado"][libres].mean(), "usado_max": hoy["usado"][libres].max()},
            "operaciones_hoy": int(hoy["ops"].sum()), "abiertas_ahora": int(hoy["siguen"].sum()), "junto_max": int(hoy["junto"].max()),
            "mejor": {"cuenta": mi.nombre(mejor, u), "que": q.describir(mejor), "usd": total[mejor], "mejor_moneda_usd": total[mon].max() if mon.any() else 0.0},
            "elegidas": [{"cuenta": mi.nombre(i, u), "que": q.describir(i), "usd": total[i], "hoy": usd[-1, i], "operaciones": int(n[i]), "junto": int(hoy["junto"][i])} for i in g],
            "cumple_pct": 100 * ok / c if c else None, "casos": int(c), "porques": sorted(filas, key=lambda x: (-x["casos"] * (x["cumplio"] - 0.5) / max(x["casos"], 1) ** 0.5))}


def _miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def informe(r: dict) -> str:
    b, b2 = r["mejor"], r["libres"]
    L = [f"# Miles de cuentas en {r['mundo']} · {r['hora_lima']} de Lima (simulación)", "", (f"Generado por `herramientas/miles.py`. {_miles(r['caminos'])} caminos distintos y {_miles(r['monedas'])} cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras {_miles(r['libres_todas'])} sin límite de dinero ni de operaciones, "
         f"costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_{r['lab']}.md))."), "", r["frase"], "",
         f"Hoy: {_miles(r['operaciones_hoy'])} operaciones nuevas. Con las que venían de sesiones anteriores, {_miles(r['abiertas_ahora'])} siguen abiertas, hasta {r['junto_max']} a la vez en un mismo mercado.", "",
         "## ¿Suerte o acierto?", "", f"- La mejor de todas es {b['cuenta']}, US$ {b['usd']:+.2f}: {b['que']}. La mejor moneda, sin saber nada, va US$ {b['mejor_moneda_usd']:+.2f}.",
         f"- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen {r['n_elegidas']} con todo lo anterior y solo cuenta lo que hacen después.",
         f"- Ronda {r['ronda']}: las elegidas llevan US$ {r['elegidas_usd']:+.2f}; quitando lo que les dio {r['vara']}, US$ {r['elegidas_propio_usd']:+.2f}.", "",
         "## ¿Conviene entrar todas las veces que quiera?", "",
         (f"Las {_miles(r['libres_n'])} cuentas libres ponen US$ 100 en cada entrada, sin tope. "
          + (f"Llevan {_miles(b2['operaciones'])} operaciones y dejan {b2['rinde_pb']:+.2f} pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan {b2['rinde_gemelas_pb']:+.2f}. " if b2["operaciones"] else "Todavía no han abierto operaciones nuevas. ")
          + f"Hoy cada libre llegó a tener abiertos US$ {_miles(round(b2['usado_medio']))} en promedio y la que más, US$ {_miles(round(b2['usado_max']))}."),
         f"Las {r['n_libres']} libres elegidas llevan US$ {b2['elegidas_usd']:+.2f} cada una; las monedas libres elegidas igual, US$ {b2['monedas_usd']:+.2f}.", "", "## Las elegidas", "", "| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |", "|---|---|---:|---:|---:|---:|"]
    L += [f"| {x['cuenta']} | {x['que']} | {x['usd']:+.2f} | {x['hoy']:+.2f} | {x['operaciones']} | {x['junto']} |" for x in r["elegidas"]]
    L += ["", "## ¿Se cumplió el porqué?", "", ("Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió "
          f"{r['vara']} y sin contar costos. Adivinar da cerca de 50 %."), ""]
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
_U: mi.Mundo = mi.BOLSA


def _tramo(dias: list[int]) -> tuple[dict, np.ndarray]:
    filas = [np.flatnonzero(_M.dia == d) for d in range(_M.dia[-1] + 1)]
    S = np.stack(list(mi.senales(_M, _U).values()))
    r = mi.correr(_M, [d for d in (dias[0] - 2, dias[0] - 1) if d >= 0] + dias, None, _U)
    P = np.stack([mi.por_sesion(mi.casos(_M, d, filas, S, None, _U)[1]) for d in dias])
    return {k: v[-len(dias):].astype(np.float32) for k, v in r.items()}, P


def correr_todo(m: cu.Mercado, fechas: list[str], k: Caso, procesos: int = 4) -> tuple[dict, np.ndarray, np.ndarray, np.ndarray]:
    """Todas las cuentas en todas las sesiones: lo de cada una, los casos de cada lectura, las fechas y la vara."""
    global _M, _U
    _M, _U = m, k.u
    dias = list(range(cu.PREVIAS + 2, len(fechas)))
    trozos = [list(x) for x in np.array_split(dias, max(1, len(dias) // 120))]
    with get_context("fork").Pool(procesos) as p:
        partes = p.map(_tramo, trozos, chunksize=1)
    r = {c: np.concatenate([x[0][c] for x in partes]).astype(float) for c in partes[0][0]}
    filas = [np.flatnonzero(m.dia == d) for d in range(len(fechas))]
    return r, np.concatenate([x[1] for x in partes]), np.array(fechas)[dias], spy_diario(m, filas, dias)


def estudiar(m: cu.Mercado, fechas: list[str], procesos: int = 4, k: Caso = CASOS["bolsa"]) -> tuple[str, dict]:
    r, P, f, spy = correr_todo(m, fechas, k, procesos)
    sen = tuple(mi.senales(m, k.u))
    q = mi.caminos(sen, k.u)
    i = int((f < k.corte).sum())
    w, wl = (mi.caminata(r["usd"][i:, g], spy[i:], r["ops"][i:, g], q.moneda[g], mi.sumas(r["usd"][:i, g], spy[:i], r["ops"][:i, g])) for g in k.grupos)
    with np.errstate(invalid="ignore", divide="ignore"):
        casos = P[..., 0].sum(0)
        espera, cumple = np.nan_to_num(P[..., 2].sum(0) / casos), np.nan_to_num(P[..., 1].sum(0) / casos)
    H = {"sumas": mi.sumas(r["usd"], spy, r["ops"]), "nombres": np.array(sen), "espera": espera.astype(np.float32), "cumple": cumple.astype(np.float32)}
    return tabla(r, P, w, wl, q, f, i, k), H


def tabla(r: dict, P: np.ndarray, w: dict, wl: dict, q: mi.Caminos, f: np.ndarray, i: int, caso: Caso = CASOS["bolsa"]) -> str:
    rng, u = np.random.default_rng(mi.SEMILLA), caso.u
    antes, examen = f"{f[0][:4]}–{f[i - 1][:4]}", f"{f[i][:4]}–{f[-1][:4]}"
    pr = {f"H1, las elegidas ganan aparte de lo que da {u.vara}": w["propio"], "H2, las elegidas ganan dinero tras costos": w["elegidas"],
          "H3, las elegidas superan a las monedas elegidas igual": w["propio"] - w["monedas_propio"]}
    ps = {k: hc._p(10 * x, rng) for k, x in pr.items()}
    L = [f"# LAB-{caso.lab} · miles de cuentas en {caso.titulo}, resultados", "", "Generado por `herramientas/miles.py historia`. Costos incluidos. 1 pb = 0,01 % del capital de la cuenta.", "",
         f"Aprendizaje: {f[0]} a {f[i - 1]} ({i} sesiones). Examen: {f[i]} a {f[-1]} ({len(f) - i} sesiones), con las {len(w['grupos'][-1])} elegidas de nuevo cada 20 sesiones usando solo lo anterior.", "", "| prueba | pb por sesión | IC 90 % | p |", "|---|---:|---|---:|"]
    L += [f"| {k} | {10 * pr[k].mean():+.2f} | {lo:+.2f} a {hi:+.2f} | {p:.3f} |" for k, (p, lo, hi) in ps.items()]
    ok = all(p <= caso.nivel for p, _, _ in ps.values())
    L += ["", f"**Veredicto (hacen falta las tres al {100 * caso.nivel:g} %): {'pasa' if ok else 'no pasa'}.**", "", "## Elegidas por año", "", f"| año | elegidas | aparte de {u.vara} | monedas elegidas |", "|---|---:|---:|---:|"]
    for y in np.unique([x[:4] for x in f[i:]]):
        k = np.char.startswith(f[i:].astype(str), y)
        L.append(f"| {y} | {10 * w['elegidas'][k].mean():+.2f} | {10 * w['propio'][k].mean():+.2f} | {10 * w['monedas'][k].mean():+.2f} |")
    con, mon = ~q.moneda & ~q.libre, q.moneda & ~q.libre
    tot, n = r["usd"].sum(0), r["ops"].sum(0)
    a, b = r["usd"][:i].sum(0), r["usd"][i:].sum(0)
    L += ["", "## La suerte, en números", "", "| | caminos con razones | monedas |", "|---|---:|---:|"]

    def par(k: str, fn) -> str:
        return f"| {k} | {fn(con & (n > 0))} | {fn(mon & (n > 0))} |"
    L += [par("cuentas que operaron", lambda k: f"{int(k.sum())}"), par(f"ganan en {examen}", lambda k: f"{100 * (b[k] > 0).mean():.1f} %"),
          par("ganan en los dos periodos", lambda k: f"{100 * ((a[k] > 0) & (b[k] > 0)).mean():.1f} %"),
          par(f"la mejor en {antes} (US$ por 1.000)", lambda k: f"{a[k].max():+.0f}"), par(f"esa misma en {examen}", lambda k: f"{b[np.argmax(np.where(k, a, -np.inf))]:+.0f}"),
          par("parecido entre un periodo y el otro (correlación)", lambda k: f"{np.corrcoef(a[k], b[k])[0, 1]:+.2f}"),
          par("neto por sesión, media (pb)", lambda k: f"{10 * r['usd'][:, k].mean():+.2f}"), par("antes de costos (pb)", lambda k: f"{10 * r['bruto'][:, k].mean():+.2f}")]
    L += ["", "## ¿Sirve abrir varias a la vez en un mismo mercado?", "", "Descriptivo. Las cuentas no son gemelas exactas, pero el sorteo reparte todo lo demás.", "", "| tope por mercado | cuentas | ganan | neto por sesión (pb) | operaciones por sesión | neto por dólar operado (pb) | peor caída media |", "|---:|---:|---:|---:|---:|---:|---:|"]
    lote = mi.lotes(q)
    for j, t in enumerate(mi.TOPES[:-1]):
        k = con & (n > 0) & (q.tope == j)
        ac = np.cumsum(r["usd"][:, k], axis=0)
        cae = (ac - np.maximum.accumulate(np.maximum(ac, 0), axis=0)).min(0)
        L.append(f"| {t} | {int(k.sum())} | {100 * (tot[k] > 0).mean():.0f} % | {10 * r['usd'][:, k].mean():+.2f} | {r['ops'][:, k].mean():.1f} | {1e4 * tot[k].sum() / (n[k] * lote[k]).sum():+.2f} | US$ {cae.mean():.0f} |")
    L += _libres(r, wl, q, i, lote, antes, examen)
    L += ["", "## Por forma de salir", "", "| salida | cuentas | ganan | neto por sesión (pb) |", "|---|---:|---:|---:|"]
    for j, y in enumerate(mi.SALIDAS):
        k = con & (n > 0) & (q.salida == j)
        L.append(f"| {y.nombre} | {int(k.sum())} | {100 * (tot[k] > 0).mean():.0f} % | {10 * r['usd'][:, k].mean():+.2f} |")
    L += ["", "## ¿Se cumple el porqué?", "", f"A las 2 horas, aparte de lo que se movió {u.vara} y antes de costos (la ida y vuelta cuesta unos {1e4 * np.median([u.costo(a) for a in u.activos]):.0f} pb). La unidad es la sesión. Descriptivo.", "",
          f"| porqué | hacia dónde | casos | se cumplió {antes} | {examen} | se movió {antes} (pb) | {examen} (pb) | t {examen} |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    X = []
    for g, nom in enumerate(q.nombres):
        for z, lado in enumerate(LADOS):
            v0, v = P[:i, g, z, 1], P[i:, g, z, 1]
            if v0[:, 0].sum() < 100 or v[:, 0].sum() < 100:
                continue
            y = v[v[:, 0] > 0]
            y = y[:, 2] / y[:, 0]
            X.append((v0[:, 2].sum() / v0[:, 0].sum(), (f"| {nom} | {lado} | {int(v0[:, 0].sum() + v[:, 0].sum())} | {100 * v0[:, 1].sum() / v0[:, 0].sum():.1f} % | {100 * v[:, 1].sum() / v[:, 0].sum():.1f} % | "
                      f"{v0[:, 2].sum() / v0[:, 0].sum():+.1f} | {v[:, 2].sum() / v[:, 0].sum():+.1f} | {y.mean() / y.std() * len(y) ** 0.5:+.1f} |")))
    L += [x[1] for x in sorted(X, key=lambda x: -x[0])]
    ult = w["grupos"][-1]
    L += ["", "## Las 10 primeras de la última ronda", "", f"| cuenta | qué hace | {antes} (US$) | {examen} (US$) |", "|---|---|---:|---:|"]
    L += [f"| {mi.nombre(j, u)} | {q.describir(j)} | {a[j]:+.0f} | {b[j]:+.0f} |" for j in ult[:10]]
    return "\n".join(L) + "\n"


def _libres(r: dict, wl: dict, q: mi.Caminos, i: int, lote: np.ndarray, antes: str, examen: str) -> list[str]:
    """Las gemelas sin tope, por dólar operado: entrar más veces, ¿rinde más?"""
    rng, u = np.random.default_rng(mi.SEMILLA), q.mundo
    pone = r["ops"] * lote
    L = ["", "## Las cuentas libres: entrar todas las veces que quieran, sin límite de dinero", "", "Mismos caminos, con y sin tope. Las libres ponen US$ 100 en cada entrada.", "",
         f"| grupo | operaciones por sesión | neto por dólar operado (pb), {antes} | {examen} | dinero en uso, máximo medio | peor caída media |", "|---|---:|---:|---:|---:|---:|"]
    x = np.arange(len(q))
    grupos = {"caminos con tope": x < u.libres, "los mismos, libres": q.libre & ~q.moneda,
              "monedas con tope": (x >= u.caminos) & (x < u.caminos + u.monedas_libres), "las mismas, libres": q.libre & q.moneda}
    for n, k in grupos.items():
        ac = np.cumsum(r["usd"][:, k], axis=0)
        cae = (ac - np.maximum.accumulate(np.maximum(ac, 0), axis=0)).min(0).mean()
        a, b = (1e4 * r["usd"][h][:, k].sum() / pone[h][:, k].sum() for h in (slice(0, i), slice(i, None)))
        L.append(f"| {n} | {r['ops'][:, k].mean():.1f} | {a:+.2f} | {b:+.2f} | US$ {r["usado"][:, k].max(0).mean():,.0f} | US$ {cae:,.0f} |")
    con, sin = grupos["caminos con tope"], grupos["los mismos, libres"]
    d = 1e4 * (r["usd"][i:, sin].sum(1) / np.maximum(pone[i:, sin].sum(1), 1) - r["usd"][i:, con].sum(1) / np.maximum(pone[i:, con].sum(1), 1))
    p, lo, hi = hc._p(d, rng)
    e, m = wl["propio"], wl["monedas_propio"]
    p1, p3 = hc._p(e, rng)[0], hc._p(e - m, rng)[0]
    p2 = hc._p(wl["elegidas"], rng)[0]
    return [*L, "", f"- **H4, entrar sin tope rinde más por dólar que con tope ({examen}):** {d.mean():+.2f} pb, IC 90 % {lo:+.2f} a {hi:+.2f}, p {p:.3f}. {'Pasa' if p <= 0.05 else 'No pasa'}.",
            (f"- Las {len(wl['grupos'][-1])} libres elegidas cada 20 sesiones: US$ {wl['elegidas'].mean():+.2f} por sesión cada una (p {p2:.3f}); aparte de {u.vara}, US$ {e.mean():+.2f} (p {p1:.3f}); "
            f"contra monedas libres elegidas igual, US$ {(e - m).mean():+.2f} (p {p3:.3f}). Descriptivo.")]


def mercado_historico(carpeta: Path, k: Caso) -> tuple[cu.Mercado, list[str]]:
    """Las velas hasta 2024, que se bajan una sola vez a `carpeta`, y las fechas de sus sesiones."""
    load_dotenv(hc.RAIZ / ".env")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"miles{k.cola}_5m.parquet"
    if k.u is mundos.CRIPTO:
        s = k.sesiones(date(2021, 1, 1), hc.FIN)
        v, d = cripto.historia(k.u.activos, date(2020, 12, 1), hc.FIN, ruta)
    else:
        s = k.sesiones(date(2016, 1, 4), hc.FIN)
        v = hc.bajar_velas(ruta, date(2016, 1, 1), hc.FIN, k.u.activos)
        d = hc.diarias(datetime(2016, 1, 1), datetime(2024, 12, 31, 23), k.u.activos)
    m = mi.mercado(v, s, d, k.u)
    print(f"mercado listo: {m.x['c'].shape}", flush=True)
    return m, [x.date().isoformat() for x in s.index]


def historia(carpeta: Path, mundo: str = "bolsa") -> None:
    k = CASOS[mundo]
    m, fechas = mercado_historico(carpeta, k)
    texto, H = estudiar(m, fechas, k=k)
    np.savez_compressed(k.historia, **H)
    k.resultados.write_text(texto, encoding="utf-8")
    print(texto)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("que", choices=["vivo", "ensayo", "trabada", "historia"])
    ap.add_argument("carpeta", nargs="?", default="datos")
    ap.add_argument("--mundo", choices=list(CASOS), default="bolsa")
    a = ap.parse_args(argv)
    if a.que == "historia":
        historia(Path(a.carpeta), a.mundo)
        return 0
    if a.que == "trabada":
        ruta = Path(a.carpeta)  # lo que dijo la vuelta que falló
        trabada(a.mundo, ruta.read_text(encoding="utf-8", errors="replace") if ruta.is_file() else "")
        return 0
    if a.que == "ensayo":
        ensayo(a.mundo)
        return 0
    return 0 if vivo(mundo=a.mundo) else 1


if __name__ == "__main__":
    raise SystemExit(main())
