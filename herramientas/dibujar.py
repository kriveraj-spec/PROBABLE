"""Dibujante diario (LAB-DB1): cuatro veces por sesión dibuja cómo podrían seguir 79 gráficos, lo anota antes de que
pase, y cuando se conoce el resultado mide el parecido, le pone causa al fallo y corrige al aprendiz. Solo lee precios
(Alpaca SIP gratuito, 15 min de retraso). No manda órdenes, no toca la cuenta paper y no vota en el consejo.

    uv run python -m herramientas.dibujar          # dibuja lo que toque y califica lo que ya venció

Escribe (rama `dibujante` en la nube). Los recorridos van en % desde el precio de partida: no se publican precios,
y lo que pasó se guarda redondeado a una décima de movimiento normal: es un dibujo, no una serie de datos.
- `salidas/dibujos/ultimo.json`: la última previsión de cada activo y plazo, para la interfaz y las cuentas simuladas.
- `salidas/dibujos/previsiones/AAAA-MM-DD.jsonl`: cada previsión, escrita una sola vez.
- `salidas/dibujos/notas/AAAA-MM-DD.jsonl`: su nota, por la sesión en que venció. `aprendiz.json`: lo que lleva aprendido.
- `coordinacion/Dibujos.md`: el informe para leer."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from herramientas.lab4 import RAIZ
from herramientas.observador import RETRASO, _barras, sesiones
from probable import dibujante as db
from probable import ojos
from probable.intradia import VELA, ZONA

CALIBRACION = RAIZ / "calibraciones" / "dibujante.json"
SALIDA = RAIZ / "salidas" / "dibujos"
INFORME = RAIZ / "coordinacion" / "Dibujos.md"
MEMORIA = 130  # sesiones de velas que necesita (la tendencia de 120 días)
TARDE = timedelta(minutes=75)  # pasada esa demora ya no se dibuja: sería ver parte de la respuesta
EXPERTOS = ("frecuencia", "riesgo", "lineal", "red")
MUESTRA = 5  # dibujos que se publican por previsión
GRUPOS = {"lo agitado que está": ["vol_hoy", "vol_larga", "abs_ap", "abs_v26"], "el volumen": ["vrel", "vrel_dia"],
          "el recorrido de las últimas velas": ["v1", "v2", "v3", "v4", "v6", "v8", "ap", "dvwap", "sitio", "mecha_alta", "mecha_baja", "cuerpo"],
          "lo que hizo desde ayer": ["v10", "v13", "v16", "v20", "v26", "gap"],
          "la tendencia de días y semanas": ["d2", "d3", "d5", "d10", "d20", "d40", "d60", "d120", "alto20", "bajo20", "puesto5", "puesto20"],
          "el mercado entero": ["spy_vol_hoy", "spy_vol_larga", "spy_ap", "spy_v26", "spy_d5", "spy_d20", "amplitud", "amplitud_ayer"],
          "la fecha": ["lunes", "viernes", "cambio_mes"]}


def leer(ruta: Path) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def anotar(ruta: Path, filas: list[dict]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in filas)


def cargar_aprendiz(c: dict, estado: dict | None) -> db.Aprendiz:
    e = estado or c["aprendiz"]
    ap = db.Aprendiz(np.array(c["vocabulario"], np.float32), EXPERTOS, "frecuencia", e["paso"], e["olvido"])
    w = dict(zip(e["expertos"], e["w"], strict=True))
    ap.w = np.array([w[x] for x in EXPERTOS])
    if estado is None:  # el laboratorio usó también los gráficos parecidos, que aquí no caben: su peso pasa a la base
        ap.w[EXPERTOS.index("riesgo")] += w.get("parecidos", 0.0)
    ap.b, ap.tam, ap.rum = np.array(e["b"]), dict(e["tam"]), dict(e["rum"])
    return ap


def foto(ap: db.Aprendiz, hasta: str) -> dict:
    return {"expertos": list(ap.expertos), "w": np.round(ap.w, 5).tolist(), "b": np.round(ap.b, 5).tolist(), "paso": ap.paso, "olvido": ap.olvido,
            "tam": {a: round(x, 5) for a, x in ap.tam.items()}, "rum": {a: round(x, 5) for a, x in ap.rum.items()}, "hasta": hasta}


def opiniones(c: dict, t: pd.DataFrame) -> dict[str, np.ndarray]:
    """Lo mismo que `dibujante.prever`, sin la biblioteca de gráficos parecidos."""
    f = db.leer_frecuencias({(a, int(k)): np.array(v) for (a, k), v in ((x.split("|"), v) for x, v in c["frecuencia"].items())}, t)
    return {"frecuencia": f, **{n: db.frenar(f, db.leer_red(c["redes"][n], t[db.AGITACION if n == "riesgo" else db.RASGOS].to_numpy(np.float32)),
                                             c["frenos"][n]) for n in EXPERTOS[1:]}}


def porques(c: dict, ap: db.Aprendiz, t: pd.DataFrame, p: np.ndarray) -> list[list[str]]:
    """Por qué cada previsión es la que es: se tapa una parte del gráfico y se mira cuánto cambian el tamaño y el rumbo."""
    voc, act = np.array(c["vocabulario"]), t.activo.to_numpy()
    tam, fin = np.sqrt((voc**2).mean(axis=1)), voc[:, -1]
    efectos = []
    for cols in GRUPOS.values():
        q = ap.opinar(opiniones(c, t.assign(**dict.fromkeys(cols, 0.0))), act)
        efectos.append(((p - q) @ tam, (p - q) @ fin))
    e = np.array(efectos)  # grupos × (tamaño, rumbo) × filas
    nombres, out = list(GRUPOS), []
    for i in range(len(t)):
        frases = []
        for g, d in sorted(((g, d) for g in range(len(nombres)) for d in (0, 1)), key=lambda x: -abs(e[x[0], x[1], i]))[:3]:
            x = e[g, d, i]
            if abs(x) >= 0.01:
                frases.append(f"{nombres[g]}: {('más' if x > 0 else 'menos') + ' movimiento' if d == 0 else 'algo más hacia ' + ('arriba' if x > 0 else 'abajo')}")
        out.append(frases or ["nada fuera de lo normal: manda lo que suele ocurrir a esta hora"])
    return out


def horas(ses: pd.DataFrame, i: int, k: int, plazo: str) -> list[pd.Timestamp] | None:
    """Cierre de cada punto del recorrido. None si alguna de esas sesiones no es entera o falta en el calendario."""
    lejos = 1 if plazo == "dia" else db.SESIONES
    s = ses.iloc[i:i + lejos + 1]
    if len(s) <= lejos or ((s.market_close - s.market_open) != pd.Timedelta(hours=6.5)).any():
        return None
    if plazo == "dia":
        return [s.market_open.iloc[0] + (j + 1) * VELA for j in range(k + 1, db.V)] + [s.market_open.iloc[1] + (j + 1) * VELA for j in range(k + 1)]
    return [s.market_open.iloc[d] + (j + 1) * VELA for d in range(1, lejos + 1) for j in db.PUNTOS_SEMANA]


def dibujar(cal: dict, aprendices: dict[str, db.Aprendiz], paneles: list[ojos.Panel], ses: pd.DataFrame, fecha: pd.Timestamp, k: int,
            ahora: datetime) -> list[dict]:
    prf = np.array(cal["perfil"])
    t = db.tabla(paneles, prf)
    t = t.loc[(t.fecha == fecha) & (t.k == k)].reset_index(drop=True)
    i = ses.index.get_loc(fecha)
    out = []
    for plazo, c in cal["plazos"].items():
        cuando = horas(ses, i, k, plazo)
        if t.empty or cuando is None or (plazo == "semana" and k != db.V - 1):
            continue
        ps, ap, voc = opiniones(c, t), aprendices[plazo], np.array(c["vocabulario"])
        p = ap.opinar(ps, t.activo.to_numpy())
        por = porques(c, ap, t, p)
        eses = {}
        for x in paneles:
            r = db.recorridos(x, prf, plazo)
            eses[x.activo] = r["s"][(x.fechas[r["i"]] == fecha) & (r["k"] == k)]
        for j, a in enumerate(t.activo):
            s = float(eses[a][0])
            orden = np.argsort(-p[j])[:MUESTRA]
            out.append({"id": f"{a}-{plazo}-{fecha.date()}-{k}", "creado": ahora.isoformat(timespec="seconds"), "activo": a, "plazo": plazo,
                        "sesion": str(fecha.date()), "k": k, "desde": (ses.market_open.iloc[i] + (k + 1) * VELA).tz_convert("UTC").isoformat(),
                        "vence": cuando[-1].tz_convert("UTC").isoformat(), "normal_pct": round(100 * s, 4), "s": round(s, 7), "p": np.round(p[j], 4).tolist(),
                        "expertos": {e: np.round(ps[e][j], 4).tolist() for e in EXPERTOS}, "porque": por[j],
                        "sube": round(float(p[j] @ (voc[:, -1] > 0)), 3),
                        "espera_pct": round(100 * s * float(p[j] @ voc[:, -1]), 4),
                        "horas": [h.tz_convert("UTC").strftime("%Y-%m-%dT%H:%MZ") for h in cuando],
                        "dibujos": [{"n": int(o), "nombre": db.nombre(voc[o]), "p": round(float(p[j][o]), 3),
                                     "camino_pct": np.round(100 * np.expm1(voc[o] * s), 3).tolist()} for o in orden]})
    return out


def calificar(cal: dict, aprendices: dict[str, db.Aprendiz], paneles: list[ojos.Panel], ses: pd.DataFrame, pendientes: list[dict],
              corte: datetime, hasta: str) -> tuple[list[dict], str]:
    """Pone nota a las previsiones cuya última sesión ya cerró y corrige al aprendiz, sesión a sesión y en orden."""
    prf, dias_ = np.array(cal["perfil"]), [str(x.date()) for x in ses.index]
    lugar = {d: i for i, d in enumerate(dias_)}
    vence = {x["id"]: lugar[x["sesion"]] + (1 if x["plazo"] == "dia" else db.SESIONES) for x in pendientes if x["sesion"] in lugar}
    reales = {}
    for plazo in cal["plazos"]:
        for p in paneles:
            r = db.recorridos(p, prf, plazo)
            for j in np.flatnonzero(np.isfinite(r["z"]).all(axis=1) & np.isfinite(r["zn"]).all(axis=1)):
                reales[p.activo, plazo, str(p.fechas[r["i"][j]].date()), int(r["k"][j])] = (r["z"][j] * r["s"][j], r["zn"][j] * r["s"][j])
    notas = []
    for v in sorted(set(vence.values())):
        if v >= len(ses) or ses.market_close.iloc[v] > pd.Timestamp(corte):
            continue
        for plazo, c in cal["plazos"].items():
            voc = np.array(c["vocabulario"], np.float32)
            lote = [x for x in pendientes if vence.get(x["id"]) == v and x["plazo"] == plazo and (x["activo"], plazo, x["sesion"], x["k"]) in reales]
            if not lote:
                continue
            real, noche = (np.array([reales[x["activo"], plazo, x["sesion"], x["k"]][n] / x["s"] for x in lote]) for n in (0, 1))
            spy_s = {(x["sesion"], x["k"]): x["s"] for x in lote if x["activo"] == "SPY"}
            spy = np.array([reales["SPY", plazo, x["sesion"], x["k"]][0] / spy_s[x["sesion"], x["k"]]
                            if x["activo"] != "SPY" and (x["sesion"], x["k"]) in spy_s else np.zeros(real.shape[1]) for x in lote])
            p, y = np.array([x["p"] for x in lote]), db.cual(real.astype(np.float32), voc)
            top = voc[p.argmax(axis=1)]
            causa, _ = db.causas(real, top, noche, spy, np.array([c["lazo"].get(x["activo"], 0.0) for x in lote]))
            for j, x in enumerate(lote):
                cuenta = np.array([pd.Timestamp(h) > pd.Timestamp(x["creado"]) for h in x["horas"]])  # solo lo que aún no había pasado
                par = [float((np.abs(real[j] - voc[o]) <= db.CERCA)[cuenta].mean()) for o in np.argsort(-p[j])[:3]]
                bien = par[0] >= db.PARECIDO
                notas.append({"id": x["id"], "activo": x["activo"], "plazo": plazo, "sesion": x["sesion"], "k": x["k"], "vencio": dias_[v],
                              "parecido": round(par[0], 3), "mejor_de_tres": round(max(par), 3),
                              "quieto": round(float((np.abs(real[j]) <= db.CERCA)[cuenta].mean()), 3), "acerto": bien,
                              "dijo": db.nombre(top[j]), "salio": db.nombre(voc[y[j]]), "n_salio": int(y[j]), "p_salio": round(float(p[j, y[j]]), 4),
                              "sorpresa": round(float(db.perdida(p[[j]], y[[j]])[0]), 4),
                              "sorpresa_base": round(float(-np.log(max(x["expertos"]["frecuencia"][y[j]], 1e-9))), 4),
                              "causa": None if bien else str(causa[j]), "dijo_pct": np.round(100 * np.expm1(top[j] * x["s"]), 3).tolist(),
                              "real_pct": np.round(100 * np.expm1(np.round(real[j], 1) * x["s"]), 3).tolist()})
            aprendices[plazo].corregir({e: np.array([x["expertos"][e] for x in lote]) for e in EXPERTOS}, np.array([x["activo"] for x in lote]), y)
        hasta = dias_[v]
    return notas, hasta


def marcador(notas: list[dict]) -> dict:
    out = {}
    for plazo in db.PLAZOS:
        n = pd.DataFrame([x for x in notas if x["plazo"] == plazo])
        if len(n):
            out[plazo] = {"dibujos": len(n), "sesiones": int(n.sesion.nunique()), "parecido": round(float(n.parecido.mean()), 3),
                          "quieto": round(float(n.quieto.mean()), 3), "acierto": round(float(n.acerto.mean()), 3),
                          "acierto_quieto": round(float((n.quieto >= db.PARECIDO).mean()), 3), "mejor_de_tres": round(float(n.mejor_de_tres.mean()), 3),
                          "sorpresa": round(float(n.sorpresa.mean()), 4), "sorpresa_base": round(float(n.sorpresa_base.mean()), 4),
                          "causas": {k: round(float(v), 3) for k, v in n.causa.dropna().value_counts(normalize=True).items()}}
    return out


def informe(r: dict) -> str:
    L = ["# Cómo cree PROBABLE que seguirán los gráficos (simulación)", "",
         ("Generado por `herramientas/dibujar.py`. Cada previsión reparte probabilidad entre 12 dibujos posibles y se anota antes de que pase. "
          f"**No es una señal de compra o venta** y no vota en el consejo. La probabilidad {db.AVISO}."), ""]
    if r["marcador"]:
        L += ["## Cómo le va", "", "| plazo | dibujos | sesiones | parecido | línea quieta | acierto | línea quieta | sorpresa | base |", "|---|---|---|---|---|---|---|---|---|"]
        for p, m in r["marcador"].items():
            L.append(f"| {'sesión' if p == 'dia' else 'semana'} | {m['dibujos']} | {m['sesiones']} | {100 * m['parecido']:.0f} % | {100 * m['quieto']:.0f} % | {100 * m['acierto']:.0f} % | "
                     f"{100 * m['acierto_quieto']:.0f} % | {m['sorpresa']:.3f} | {m['sorpresa_base']:.3f} |")
        L += ["", "Parecido: velas a medio movimiento normal o menos del dibujo más probable. Acierto: 70 % o más. Menos sorpresa es mejor.", "", "## Qué falló", ""]
        for p, m in r["marcador"].items():
            L.append(f"- {'Sesión' if p == 'dia' else 'Semana'}: " + ", ".join(f"{db.CAUSAS[k]} {100 * v:.0f} %" for k, v in m["causas"].items()) + ".")
    else:
        L += ["Aún no venció ninguna previsión."]
    L += ["", "## Últimos dibujos", "", "| activo | plazo | más probable | segundo | termina arriba | por qué |", "|---|---|---|---|---|---|"]
    for x in r["previsiones"]:
        a, b = x["dibujos"][:2]
        L.append(f"| {x['activo']} | {'sesión' if x['plazo'] == 'dia' else 'semana'} | {a['nombre']} ({100 * a['p']:.0f} %) | {b['nombre']} ({100 * b['p']:.0f} %) | "
                 f"{100 * x['sube']:.0f} % | {'; '.join(x['porque'])} |")
    return "\n".join(L) + "\n"


def correr(ahora: datetime, bajar=None) -> dict | None:
    corte = ahora - RETRASO + timedelta(seconds=60)
    hoy = pd.Timestamp(ahora).tz_convert(ZONA).date()
    ses = sesiones(hoy - timedelta(days=230), hoy + timedelta(days=15))
    ses.index = pd.DatetimeIndex(ses.index).tz_localize(None)
    # El último momento de dibujar cuyos datos ya llegaron.
    momentos = [(f, k, s.market_open + (k + 1) * VELA) for f, s in ses.iloc[-20:].iterrows() for k in db.HORAS]
    f, k, cierre = [m for m in momentos if m[2] <= pd.Timestamp(corte)][-1]
    ruta = SALIDA / "previsiones" / f"{f.date()}.jsonl"
    # El dibujo del cierre vale hasta que abra la sesión siguiente: en medio no hay velas de sesión que se puedan ver.
    limite = ses.market_open.iloc[ses.index.get_loc(f) + 1] if k == db.V - 1 else cierre + TARDE
    toca = pd.Timestamp(ahora) <= limite and not any(x["k"] == k for x in leer(ruta))
    pasadas = [x for r in sorted((SALIDA / "previsiones").glob("*.jsonl"))[-12:] for x in leer(r)]
    notas = [x for r in sorted((SALIDA / "notas").glob("*.jsonl")) for x in leer(r)]
    vistas = {x["id"] for x in notas}
    cerradas = [str(x.date()) for x, s in ses.iterrows() if s.market_close <= pd.Timestamp(corte)]
    pendientes = [x for x in pasadas if x["id"] not in vistas]
    vencidas = [x for x in pendientes if sum(c > x["sesion"] for c in cerradas) >= (1 if x["plazo"] == "dia" else db.SESIONES)]
    if not toca and not vencidas:
        print("Nada que dibujar ni que calificar todavía.")
        return None
    cal = json.loads(CALIBRACION.read_text(encoding="utf-8"))
    inicio = ses.index[ses.index <= f][-MEMORIA:][0].tz_localize(ZONA).tz_convert("UTC")
    b = (bajar or _barras)("15Min", inicio.strftime("%Y-%m-%dT%H:%M:%SZ"), corte.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
    b = b.loc[b.timestamp + VELA <= pd.Timestamp(corte)]
    cortas = {x.date() for x, s in ses.iterrows() if s.market_close - s.market_open < pd.Timedelta(hours=6)}
    paneles = [ojos.panel(g, a, cortas) for a, g in b.groupby("symbol")]
    ruta_ap = SALIDA / "aprendiz.json"
    estado = json.loads(ruta_ap.read_text(encoding="utf-8")) if ruta_ap.exists() else {}
    aprendices = {p: cargar_aprendiz(c, estado.get(p)) for p, c in cal["plazos"].items()}
    hasta = next(iter(estado.values()))["hasta"] if estado else ""
    nuevas, hasta = calificar(cal, aprendices, paneles, ses, vencidas, corte, hasta)
    for v in sorted({x["vencio"] for x in nuevas}):
        anotar(SALIDA / "notas" / f"{v}.jsonl", [x for x in nuevas if x["vencio"] == v])
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta_ap.write_text(json.dumps({p: foto(a, hasta) for p, a in aprendices.items()}, ensure_ascii=False) + "\n", encoding="utf-8")
    ruta_u = SALIDA / "ultimo.json"
    previo = json.loads(ruta_u.read_text(encoding="utf-8"))["previsiones"] if ruta_u.exists() else []
    hechas = dibujar(cal, aprendices, paneles, ses, f, k, datetime.now(UTC) if bajar is None else ahora) if toca else []
    anotar(ruta, hechas)
    ult = {(x["activo"], x["plazo"]): x for x in previo} | {(x["activo"], x["plazo"]): {n: v for n, v in x.items() if n not in ("expertos", "p", "s")} for x in hechas}
    r = {"version": cal["version"], "cuando": ahora.isoformat(timespec="seconds"),
         "limites": "Previsión de recorridos en simulación. Son probabilidades, no órdenes; no vota en el consejo.",
         "marcador": marcador(notas + nuevas), "previsiones": [ult[x] for x in sorted(ult)], "ultimas_notas": (notas + nuevas)[-400:]}
    ruta_u.write_text(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    INFORME.write_text(informe(r), encoding="utf-8")
    print(f"{len(hechas)} previsiones nuevas y {len(nuevas)} calificadas.")
    return r


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(RAIZ / ".env")
    correr(datetime.now(UTC))


if __name__ == "__main__":
    main()
