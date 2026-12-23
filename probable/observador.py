"""Observador: mira los 79 gráficos a la vez, cuenta lo que ve en cada uno, dice qué espera y después se califica.

Usa la calibración de LAB-OJ1 (`calibraciones/ojos.json`, `probable.ojos`). Todo es descripción, estimación de rango y
de extremos: no da señales de compra o venta, no manda órdenes y no toca la cuenta paper.

Una **mirada** es lo que se ve de un activo al cierre de una vela de 15 min: máximo y mínimo del día con su hora, dónde
está el precio, tendencia en cuatro plazos, volumen, VWAP, soportes y resistencias, qué cambió desde la vela anterior,
y la predicción (¿ya se hicieron el máximo y el mínimo?, ¿entre qué valores terminarían?). El **conjunto** junta todas:
qué se mueve junto y qué activo se sale de lo normal frente a SPY."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from probable import graficos, intradia, ojos

LIMA = ZoneInfo("America/Lima")
SEGURO = 0.8
RARO = 2.5  # desvíos frente a lo que explicaría SPY
GRUPOS = {
    "índices": ["SPY", "QQQ", "IWM", "DIA"],
    "tecnología": ["XLK", "SMH", "AAPL", "MSFT", "NVDA", "GOOGL", "INTC", "AMD", "CSCO", "ORCL", "IBM"],
    "bancos": ["XLF", "KRE", "JPM", "BAC", "WFC", "GS", "MS", "C"],
    "energía": ["XLE", "XOM", "CVX", "USO"],
    "salud": ["XLV", "XBI", "JNJ", "PFE", "UNH", "MRK"],
    "consumo": ["XLP", "XLY", "PG", "KO", "PEP", "WMT", "HD", "COST", "MCD", "NKE", "SBUX", "AMZN", "TSLA"],
    "industria": ["XLI", "CAT", "DE", "BA", "GE", "MMM", "F", "GM"],
    "bonos": ["TLT", "IEF", "LQD"],
    "oro y mineras": ["GLD", "SLV", "GDX", "NEM"],
    "cobre": ["CPER", "FCX", "SCCO"],
    "otros países": ["EEM", "EFA", "FXI", "EWZ"],
}


def _hora(fecha: pd.Timestamp, vela: int, fin: bool = False) -> str:
    """Hora de Lima de la apertura (o cierre) de una vela."""
    t = pd.Timestamp(fecha).tz_localize(intradia.ZONA) + pd.Timedelta(minutes=570 + 15 * (vela + fin))
    return t.tz_convert(LIMA).strftime("%H:%M")


def _sentido(mov: float, tipico: float) -> str:
    if not np.isfinite(mov) or not np.isfinite(tipico) or tipico <= 0:
        return "sin datos"
    return "sube" if mov > 0.5 * tipico else "baja" if mov < -0.5 * tipico else "lateral"


def niveles(p: ojos.Panel, k: int, vwap: float, diarias: pd.DataFrame) -> list[tuple[float, str]]:
    """Precios que un chartista marcaría. `diarias`: high, low, close de sesiones ya terminadas, en orden."""
    out = [(vwap, "VWAP del día")]
    if len(diarias):
        u = diarias.iloc[-1]
        out += [(u.high, "máximo de ayer"), (u.low, "mínimo de ayer"), (u.close, "cierre de ayer")]
    for n, nombre in ((20, "20 sesiones"), (250, "52 semanas")):
        if len(diarias) >= n:
            d = diarias.iloc[-n:]
            out += [(d.high.max(), f"máximo de {nombre}"), (d.low.min(), f"mínimo de {nombre}")]
    # Giros de las últimas 3 sesiones (confirmados: dos velas a cada lado).
    h, lo = p.h[-3:].ravel(), p.lo[-3:].ravel()
    vale = np.isfinite(h)
    ph, pl = graficos._pivotes(h[vale], lo[vale])
    out += [(x, "techo reciente") for x in h[vale][ph]] + [(x, "piso reciente") for x in lo[vale][pl]]
    return [(float(x), n) for x, n in out if np.isfinite(x) and x > 0]


def cercano(ns: list[tuple[float, str]], precio: float, ancho: float, arriba: bool) -> dict | None:
    """El nivel más próximo de un lado y cuántos otros niveles coinciden con él (a menos de `ancho`)."""
    lado = [x for x in ns if (x[0] > precio if arriba else x[0] < precio)]
    if not lado:
        return None
    x, nombre = min(lado, key=lambda q: abs(q[0] - precio))
    return {"precio": x, "que": nombre, "coinciden": sum(abs(y - x) <= ancho for y, _ in ns)}


def cambios(p: ojos.Panel, k: int, vwap: np.ndarray, vrel: float, s_dia: float, ayer: pd.Series | None) -> list[str]:
    """Qué pasó en la última vela que no estaba en la anterior."""
    if k < 1:
        return []
    h, lo, c, o = p.h[-1], p.lo[-1], p.c[-1], p.o[-1]
    out = []
    hmax, lmin = np.max(h[:k]), np.min(lo[:k])
    if h[k] > hmax:
        out.append("hizo nuevo máximo del día")
    if lo[k] < lmin:
        out.append("hizo nuevo mínimo del día")
    if ayer is not None:
        if h[k] > ayer.high >= hmax:
            out.append("superó el máximo de ayer")
        if lo[k] < ayer.low <= lmin:
            out.append("perdió el mínimo de ayer")
    if (c[k] - vwap[k]) * (c[k - 1] - vwap[k - 1]) < 0:
        out.append("cruzó el VWAP hacia " + ("arriba" if c[k] > vwap[k] else "abajo"))
    if np.isfinite(vrel) and vrel >= 2:
        out.append(f"vela con {vrel:.1f} veces el volumen normal")
    if abs(np.log(c[k] / o[k])) > 2.5 * s_dia / np.sqrt(ojos.VELAS):
        out.append("vela grande " + ("verde" if c[k] > o[k] else "roja"))
    return out


def _prediccion(fila: pd.Series, lado: int, vista: str, banda: str) -> dict:
    """Probabilidades de que el extremo ya sea el del día y valores 10/50/90 % del extremo final, en precio."""
    final = [float(np.exp(lado * fila[f"{banda}{q}"])) for q in (10, 50, 90)]
    return {"hecho": float(fila[f"p_{vista}"]), "vistas": {v: float(fila[f"p_{v}"]) for v in ("hora", "distancia", "ojos")},
            "final": final}


def eleccion(cal: dict) -> tuple[str, str]:
    """Qué vista y qué banda son las principales, según el veredicto de LAB-OJ1 (no se elige a mano)."""
    v = cal["veredicto"]
    return ("ojos" if v["H2"]["pasa"] else "distancia"), ("q" if v["H3"]["pasa"] else "base")


def mirar(paneles: dict[str, ojos.Panel], diarias: dict[str, pd.DataFrame], cal: dict, fecha: pd.Timestamp,
          k: int) -> dict[str, dict]:
    """Una mirada por activo al cierre de la vela k de `fecha`. Solo activos con todas sus velas hasta k."""
    prf = np.array(cal["perfil"])
    vista, banda = eleccion(cal)
    listos = {a: p for a, p in paneles.items()
              if len(p.fechas) and p.fechas[-1] == fecha and np.isfinite(p.c[-1, :k + 1]).all()
              and np.isfinite(p.c[-1]).sum() == k + 1}
    tablas = {}
    for nombre, lado in ojos.LADOS.items():
        t = ojos.tabla(list(listos.values()), prf, lado, solo_ultima=True)
        if len(t):
            tablas[nombre] = ojos.mirar(t, cal["lados"][nombre]).set_index("activo", drop=False)
    out = {}
    for a, p in listos.items():
        h, lo, c, o = p.h[-1, :k + 1], p.lo[-1, :k + 1], p.c[-1, :k + 1], p.o[-1, :k + 1]
        d = diarias.get(a, pd.DataFrame(columns=["high", "low", "close"]))
        ayer = d.iloc[-1] if len(d) else None
        precio, i_max, i_min = float(c[-1]), int(np.argmax(h)), int(np.argmin(lo))
        s_dia = float(ojos.escalas(p, prf)[0][-1, k])
        cum = np.cumsum(p.v[-1, :k + 1])
        vwap = np.cumsum(p.vw[-1, :k + 1] * p.v[-1, :k + 1]) / np.where(cum > 0, cum, np.nan)
        vrel = float(np.exp(np.log(p.v[-1, k]) - np.log(ojos._mediana_previa(p, p.v)[-1, k]))) if p.v[-1, k] > 0 else np.nan
        cum_n = ojos._mediana_previa(p, np.cumsum(np.nan_to_num(p.v), axis=1))[-1, k]
        rangos = (np.nanmax(p.h[p.completa], axis=1) / np.nanmin(p.lo[p.completa], axis=1) - 1) if p.completa.any() else []
        m = {"activo": a, "precio": precio, "max": float(h.max()), "hora_max": _hora(fecha, i_max),
             "min": float(lo.min()), "hora_min": _hora(fecha, i_min),
             "posicion": float((precio - lo.min()) / (h.max() - lo.min())) if h.max() > lo.min() else 0.5,
             "rango": float(h.max() / lo.min() - 1), "rango_tipico": float(np.median(rangos)) if len(rangos) else None,
             "dia": float(precio / ayer.close - 1) if ayer is not None else None, "sesion": float(precio / o[0] - 1),
             "vwap": float(precio / vwap[-1] - 1), "volumen": float(cum[-1] / cum_n) if cum_n > 0 else None,
             "volumen_vela": vrel if np.isfinite(vrel) else None}
        cd = np.log(np.append(d.close.to_numpy(float), precio)) if len(d) else np.array([])
        vol = float(np.diff(cd)[-21:-1].std()) if len(cd) > 22 else np.nan
        una = np.log(precio / (c[-5] if k >= 4 else o[0]))
        m["tendencia"] = {
            "última hora": _sentido(una, s_dia * np.sqrt(min(k + 1, 4) / ojos.VELAS)),
            "hoy": _sentido(np.log(precio / o[0]), s_dia * np.sqrt((k + 1) / ojos.VELAS)),
            "semana": _sentido(cd[-1] - cd[-6], vol * 5**0.5) if len(cd) > 22 else "sin datos",
            "mes": _sentido(cd[-1] - cd[-21], vol * 20**0.5) if len(cd) > 22 else "sin datos"}
        ns = niveles(p, k, float(vwap[-1]), d)
        ancho = 0.1 * (s_dia if np.isfinite(s_dia) else 0.01) * precio
        m["resistencia"], m["soporte"] = cercano(ns, precio, ancho, True), cercano(ns, precio, ancho, False)
        m["cambios"] = cambios(p, k, vwap, vrel, s_dia, ayer)
        for nombre, lado in ojos.LADOS.items():
            if nombre in tablas and a in tablas[nombre].index:
                f = tablas[nombre].loc[a]
                m[f"pred_{nombre}"] = q = _prediccion(f, lado, vista, banda)
                # El extremo final nunca queda por dentro del que ya se hizo (ni por redondeo).
                q["final"] = [max(x, m["max"]) if lado > 0 else min(x, m["min"]) for x in q["final"]]
                m[f"pred_{nombre}"]["porque"] = [ojos.NOMBRES[n] for n, _ in ojos.empujes(
                    tablas[nombre].loc[[a]], cal["lados"][nombre])]
        if "pred_max" in m and "pred_min" in m:
            m["rango_final"] = m["pred_max"]["final"][1] / m["pred_min"]["final"][1] - 1
        m["frase"] = frase(m)
        out[a] = m
    return out


def _opinion(m: dict, lado: str) -> str:
    p = m[f"pred_{lado}"]["hecho"]
    nombre = "máximo" if lado == "max" else "mínimo"
    if p >= SEGURO:
        return f"creo que el {nombre} del día ya se hizo ({100 * p:.0f} %)"
    if p <= 1 - SEGURO:
        return f"creo que todavía hará un nuevo {nombre} ({100 * (1 - p):.0f} %)"
    return f"no está claro si el {nombre} ya se hizo ({100 * p:.0f} %)"


def frase(m: dict) -> str:
    """Lo que diría una persona mirando el gráfico."""
    zona = ("pegado al máximo" if m["posicion"] >= 0.85 else "cerca del mínimo" if m["posicion"] <= 0.15 else
            "en la mitad alta del día" if m["posicion"] >= 0.5 else "en la mitad baja del día")
    partes = []
    if m["dia"] is not None:
        partes.append(f"{100 * m['dia']:+.2f} % frente a ayer")
    partes.append(f"{zona} (máximo {m['max']:.2f} a las {m['hora_max']}, mínimo {m['min']:.2f} a las {m['hora_min']})")
    t = m["tendencia"]
    partes.append(f"hoy {t['hoy']}, última hora {t['última hora']}, semana {t['semana']}, mes {t['mes']}")
    if m["volumen"]:
        partes.append(f"volumen {m['volumen']:.1f} veces lo normal")
    out = f"{m['activo']} {m['precio']:.2f}: " + "; ".join(partes) + "."
    if m["cambios"]:
        out += " En la última vela " + ", ".join(m["cambios"]) + "."
    if "pred_max" in m and "pred_min" in m:
        a, b = _opinion(m, "max"), _opinion(m, "min")
        out += f" {a[0].upper()}{a[1:]} y {b}."
        out += (f" Terminaría el día con máximo de hasta {m['pred_max']['final'][2]:.2f} y mínimo de hasta "
                f"{m['pred_min']['final'][2]:.2f} (9 de cada 10 veces no pasa de ahí).")
    return out


# ---------------------------------------------------------------- todos juntos
def _retornos(p: ojos.Panel) -> pd.DataFrame:
    x = np.log(p.c)
    return pd.DataFrame(np.concatenate([x[:, :1] - np.log(p.o[:, :1]), np.diff(x, axis=1)], axis=1), index=p.fechas)


def conjunto(paneles: dict[str, ojos.Panel], miradas: dict[str, dict], k: int) -> dict:
    """Qué hacen juntos y quién se sale. `raro` compara lo que lleva la sesión con lo que explicaría SPY según las
    sesiones anteriores, en desvíos del propio activo."""
    if not miradas:
        return {}
    ms = list(miradas.values())
    n = len(ms)
    out = {"activos": n, "suben": sum(m["sesion"] > 0 for m in ms), "sobre_vwap": sum(m["vwap"] > 0 for m in ms),
           "nuevos_max": [m["activo"] for m in ms if "hizo nuevo máximo del día" in m["cambios"]],
           "nuevos_min": [m["activo"] for m in ms if "hizo nuevo mínimo del día" in m["cambios"]]}
    for lado in ("max", "min"):
        ps = [m[f"pred_{lado}"]["hecho"] for m in ms if f"pred_{lado}" in m]
        out[f"{lado}_hecho"] = sum(x >= SEGURO for x in ps)
        out[f"{lado}_falta"] = sum(x <= 1 - SEGURO for x in ps)
    out["grupos"] = {g: float(np.mean([miradas[a]["sesion"] for a in xs if a in miradas]))
                     for g, xs in GRUPOS.items() if any(a in miradas for a in xs)}
    raros, corr = [], []
    if "SPY" in miradas:
        spy = _retornos(paneles["SPY"])
        for a, m in miradas.items():
            if a == "SPY":
                continue
            r = _retornos(paneles[a])
            antes = pd.concat([r.iloc[:-1].stack(), spy.iloc[:-1].stack()], axis=1, join="inner").dropna()
            if len(antes) < 100 or antes[1].var() == 0:
                continue
            beta = float(antes[0].cov(antes[1]) / antes[1].var())
            sd = float((antes[0] - beta * antes[1]).std())
            z = float((np.log1p(m["sesion"]) - beta * np.log1p(miradas["SPY"]["sesion"])) / (sd * np.sqrt(k + 1)))
            m["raro"] = z
            if abs(z) >= RARO:
                raros.append((a, z))
            if k >= 5:
                x = pd.concat([r.iloc[-1], spy.iloc[-1]], axis=1).dropna()
                corr.append(float(x.corr().iloc[0, 1]))
    out["raros"] = sorted(raros, key=lambda q: -abs(q[1]))
    out["juntos"] = float(np.nanmean(corr)) if corr else None
    out["frase"] = frase_conjunto(out)
    return out


def frase_conjunto(c: dict) -> str:
    n = c["activos"]
    animo = "la mayoría sube" if c["suben"] >= 0.65 * n else "la mayoría baja" if c["suben"] <= 0.35 * n else "está repartido"
    out = f"Miro {n} gráficos y {animo}: {c['suben']} suben desde la apertura y {c['sobre_vwap']} están sobre su VWAP."
    if c["juntos"] is not None:
        como = "muy juntos" if c["juntos"] >= 0.6 else "algo juntos" if c["juntos"] >= 0.3 else "cada uno por su lado"
        out += f" Se mueven {como} (correlación media con SPY hoy {c['juntos']:.2f})."
    g = sorted(c["grupos"].items(), key=lambda kv: kv[1])
    if len(g) >= 2:
        out += f" Más fuerte: {g[-1][0]} ({100 * g[-1][1]:+.2f} %); más débil: {g[0][0]} ({100 * g[0][1]:+.2f} %)."
    if c["raros"]:
        out += " Se salen de lo normal frente a SPY: " + ", ".join(
            f"{a} ({'más fuerte' if z > 0 else 'más débil'}, {abs(z):.1f} desvíos)" for a, z in c["raros"][:5]) + "."
    else:
        out += " Ninguno se sale de lo normal frente a SPY."
    out += (f" Doy por hecho el máximo del día en {c['max_hecho']} y el mínimo en {c['min_hecho']}; "
            f"espero un nuevo máximo en {c['max_falta']} y un nuevo mínimo en {c['min_falta']}.")
    return out


def atencion(miradas: dict[str, dict], n: int = 8) -> list[str]:
    """En qué gráficos se detendría una persona: rarezas frente a SPY, volumen y cosas que acaban de pasar."""
    def puntos(m: dict) -> float:
        return (abs(m.get("raro", 0.0)) + 0.7 * len(m["cambios"]) + max(0.0, (m["volumen"] or 1) - 1)
                + (0.5 if m["rango_tipico"] and m["rango"] > m["rango_tipico"] else 0))
    return sorted(miradas, key=lambda a: -puntos(miradas[a]))[:n]


# ---------------------------------------------------------------- diario y notas
def filas_diario(miradas: dict[str, dict], cierre: datetime, visto: datetime, franja: int, cal: dict) -> list[dict]:
    """Predicciones compactas, escritas antes de saber el resultado. `franja` = hora equivalente (días cortos)."""
    vista, banda = eleccion(cal)
    out = []
    for a, m in miradas.items():
        for lado in ojos.LADOS:
            q = m.get(f"pred_{lado}")
            if q is None:
                continue
            out.append({"t": cierre.isoformat(), "visto": visto.isoformat(timespec="seconds"), "a": a, "l": lado,
                        "f": franja, "c": m["precio"], "e": m[lado], **{v: round(p, 4) for v, p in q["vistas"].items()},
                        "q": [round(x, 4) for x in q["final"]], "principal": vista, "banda": banda,
                        "version": cal["version"]})
    return out


def calificar(filas: list[dict], finales: dict[str, tuple[float, float]], cierre_sesion: datetime) -> dict | None:
    """Nota de una sesión. `finales`: activo → (máximo, mínimo) del día completo. Solo cuentan las miradas escritas
    antes del cierre de la sesión; las tardías se informan aparte."""
    x = [f for f in filas if f["a"] in finales]
    a_tiempo = [f for f in x if datetime.fromisoformat(f["visto"]) < cierre_sesion]
    if not a_tiempo:
        return None
    d = pd.DataFrame(a_tiempo)
    real = np.array([finales[a][0 if lado == "max" else 1] for a, lado in zip(d.a, d.l)])
    signo = np.where(d.l == "max", 1, -1)
    y = (signo * (real - d.e.to_numpy(float)) <= 1e-9 * real).astype(float)
    out = {"miradas": len(d), "tarde": len(x) - len(d), "activos": int(d.a.nunique()), "hecho": float(y.mean())}
    for v in ("hora", "distancia", "ojos"):
        p = d[v].to_numpy(float)
        seguro = (p >= SEGURO) | (p <= 1 - SEGURO)
        bien = (p >= 0.5) == (y == 1)
        out[v] = {"brier": float(np.mean((p - y) ** 2)), "acierto": float(bien.mean()), "seguras": int(seguro.sum()),
                  "acierto_seguras": float(bien[seguro].mean()) if seguro.any() else None}
    out["bajo90"] = float(np.mean(signo * (real - np.array([q[2] for q in d.q])) <= 1e-6 * real))
    return out


def marcador(notas: list[dict]) -> dict:
    """Junta las sesiones ya calificadas, pesadas por sus miradas."""
    ns = [n for n in notas if n.get("miradas")]
    if not ns:
        return {"sesiones": 0}
    w = np.array([n["miradas"] for n in ns], float)
    out = {"sesiones": len(ns), "miradas": int(w.sum()), "bajo90": float(np.average([n["bajo90"] for n in ns], weights=w))}
    for v in ("hora", "distancia", "ojos"):
        s = np.array([n[v]["seguras"] for n in ns], float)
        out[v] = {"brier": float(np.average([n[v]["brier"] for n in ns], weights=w)),
                  "acierto": float(np.average([n[v]["acierto"] for n in ns], weights=w)), "seguras": int(s.sum()),
                  "acierto_seguras": float(np.average([n[v]["acierto_seguras"] or 0 for n in ns], weights=s)) if s.sum() else None}
    return out


def frase_marcador(mk: dict, vista: str) -> str:
    if not mk["sesiones"]:
        return "Todavía no tengo sesiones calificadas: la primera nota sale al cierre."
    a, b = mk[vista], mk["hora"]
    seg = (f" Cuando estoy seguro (80 % o más) acierto {100 * a['acierto_seguras']:.0f} % de {a['seguras']:,} veces."
           if a["seguras"] else "")
    return (f"En vivo llevo {mk['sesiones']} sesión(es) y {mk['miradas']:,} predicciones de máximo y mínimo: acierto "
            f"{100 * a['acierto']:.0f} %, contra {100 * b['acierto']:.0f} % de mirar solo la hora.{seg} El extremo final "
            f"quedó dentro de mi límite de 9 de cada 10 en {100 * mk['bajo90']:.0f} % de los casos.")
