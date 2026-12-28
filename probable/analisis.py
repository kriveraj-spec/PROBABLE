"""El análisis de un gráfico paso a paso, en el orden en que lo lee Rivera (LAB-AN1, protocolo en investigacion/LAB_AN1.md):

1. `tendencia`: en días, si la serpiente hace altos y bajos cada vez más arriba o más abajo, y en qué tramo va.
2. `parecido`: a qué tramos anteriores del mismo gráfico se parece lo de ahora, qué figura se ve y qué vino después.
3. `objetivo`: qué nivel debería tocar y cuál demostraría que la lectura está equivocada (`probable.plan`).
4. `corto`: si las velas de 15 minutos van para el mismo lado.
5. `conclusion`: sube, baja o esperar, y cuánto creerle según lo que pasó las otras veces que se leyó lo mismo.

Cada paso dice algo que se puede comprobar `PLAZO` sesiones después, y se califica por separado. Todo usa solo sesiones ya
cerradas. Es lectura en simulación: no vota en el consejo ni abre operaciones; eso lo decide `probable.trader`."""

from __future__ import annotations

import numpy as np
import pandas as pd

from probable import plan as pn
from probable import serpiente as sp

PLAZO = pn.PLAZO
PASOS = ("tendencia", "parecido", "objetivo", "corto", "conclusion")
CLARO = 0.6  # parte de los tramos parecidos que debe ir para el mismo lado
EMPUJE = 0.25  # en la última sesión, cuántos movimientos normales hacen falta para decir que lo corto va a algún lado
FRENO = 25.0  # tramos de `PLAZO` sesiones sin solaparse que hacen falta para creerle la mitad a un acierto
ESCALERA, ALTOS, BAJOS = (sp.SERPIENTE.index(n) for n in ("escalera", "altos", "bajos"))
RECIEN = 3  # sesiones en que una barrida sigue siendo noticia
FORMAS = {(1, 1): "altos más altos y bajos más altos", (-1, -1): "altos más bajos y bajos más bajos",
          (1, -1): "altos más altos y bajos más bajos: se está ensanchando", (-1, 1): "altos más bajos y bajos más altos: se está cerrando"}


def _signo(x: np.ndarray) -> np.ndarray:
    return np.nan_to_num(np.sign(x)).astype(int)


def escala(p: dict[str, np.ndarray]) -> np.ndarray:
    """Movimiento diario normal, suavizado para que un solo día agitado no cambie la serpiente."""
    return pd.Series(p["vol"]).rolling(20, min_periods=5).median().to_numpy()


def forma(altos: float, bajos: float) -> str:
    """Cómo van los dos últimos altos y los dos últimos bajos de la serpiente. Vacío si aún no hay cuatro giros."""
    return FORMAS.get((int(np.sign(altos)), int(np.sign(bajos))), "") if np.isfinite([altos, bajos]).all() else ""


def barridas(p: dict[str, np.ndarray]) -> np.ndarray:
    """Por sesión: -1 si en el día pasó por encima del último alto y cerró otra vez por debajo, 1 si pasó por debajo del
    último bajo y cerró por encima, 0 si nada o las dos. Los altos y bajos son los giros de `plan`, ya confirmados y sin
    romper al cierre. Es descripción: como señal no pasó (LAB-R1)."""
    h, lo, c = p["h"], p["l"], p["c"]
    ih, il = p["giros"]
    out = np.zeros(len(c), int)
    alto = bajo = np.nan
    altos, bajos = {i + pn.Q: h[i] for i in ih}, {i + pn.Q: lo[i] for i in il}
    for t in range(len(c)):
        arriba, abajo = h[t] > alto and c[t] < alto, lo[t] < bajo and c[t] > bajo
        out[t] = int(abajo) - int(arriba)
        if c[t] > alto:
            alto = np.nan
        if c[t] < bajo:
            bajo = np.nan
        if t in altos and not c[t] > altos[t]:
            alto = altos[t]
        if t in bajos and not c[t] < bajos[t]:
            bajo = bajos[t]
    return out


def figuras(c: np.ndarray, s: np.ndarray) -> np.ndarray:
    """La figura al cierre de cada sesión: cuánto subió o bajó desde cada uno de los días de `serpiente.FIGURA`."""
    out = np.full((len(c), len(sp.FIGURA)), np.nan)
    for j, atras in enumerate(sp.FIGURA):
        out[atras:, j] = (c[atras:] - c[:-atras]) / (s[atras:] * np.sqrt(20))
    return out


def despues(c: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Lo que hizo el precio en los `PLAZO` cierres siguientes a cada sesión, en movimientos normales."""
    out = np.full((len(c), PLAZO), np.nan)
    for j in range(1, PLAZO + 1):
        out[:-j, j - 1] = (c[j:] - c[:-j]) / s[:-j]
    return out


def vecinos(ahora: np.ndarray, x: np.ndarray, z: np.ndarray) -> list[int]:
    """Los tramos de `x` más parecidos a `ahora`, con la tendencia de 60 sesiones para el mismo lado y separados entre sí.
    `x` y `z` son solo tramos ya terminados. Vacío si falta historia."""
    sirve = np.flatnonzero(np.isfinite(x).all(axis=1) & np.isfinite(z).all(axis=1))
    if len(sirve) < sp.MINIMO or not np.isfinite(ahora).all():
        return []
    igual = sirve[np.sign(x[sirve, -1]) == np.sign(ahora[-1])]
    out: list[int] = []
    for j in igual[np.argsort(((x[igual] - ahora) ** 2).sum(axis=1), kind="stable")]:
        if all(abs(int(j) - e) >= sp.HUECO for e in out):
            out.append(int(j))
            if len(out) == sp.VECINOS:
                break
    return out if len(out) == sp.VECINOS else []


def lado_parecido(finales: np.ndarray) -> int:
    sube = float((finales > 0).mean()) if len(finales) else 0.5
    return 1 if sube >= CLARO else -1 if sube <= 1 - CLARO else 0


def lado_corto(sesion: np.ndarray, dos_horas: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Hacia dónde van los 15 minutos: la última sesión y sus dos últimas horas tienen que coincidir."""
    a, b = _signo(sesion), _signo(dos_horas)
    return np.where((a == b) & (np.abs(np.nan_to_num(sesion)) >= EMPUJE * s), a, 0)


def concluir(tendencia: int, parecido: int, corto: int) -> tuple[int, str]:
    """(lado de la lectura, acción). Primero lo grande; si lo corto va en contra, se espera."""
    lado = int(np.sign(tendencia + parecido))
    if not lado or corto == -lado:
        return lado, "esperar"
    return lado, "sube" if lado > 0 else "baja"


def clave(lado: int, tendencia: int, parecido: int, corto: int) -> str:
    """La combinación de pasos: a favor (+), en contra (-) o sin opinión (0), y el lado de la lectura."""
    return ("sube" if lado > 0 else "baja") + "".join("0+-"[lado * x] for x in (tendencia, parecido, corto))


def toco(pl: dict, dias: np.ndarray) -> int:
    """1 si el precio tocó primero el objetivo, -1 si primero el nivel que desmiente (o los dos el mismo día), 0 si ninguno."""
    d = pl["lado"]
    for _, h, lo, _ in dias:
        peor, mejor = (lo, h) if d > 0 else (h, lo)
        if d * (pl["stop"] - peor) >= 0:
            return -1
        if d * (mejor - pl["objetivo1"]) >= 0:
            return 1
    return 0


def creer(aciertos: float, n: int, sesiones: int, base: float) -> dict:
    """Cuánto creerle a una lectura: su acierto en los casos pasados, acercado a la base si hubo pocas sesiones distintas.
    Los activos se mueven juntos y los plazos se solapan: por eso cuentan las sesiones y no los casos."""
    peso = sesiones / PLAZO
    real = aciertos / n if n else base
    return {"p": round((real * peso + base * FRENO) / (peso + FRENO), 3), "n": int(n), "sesiones": int(sesiones),
            "acierto": round(real, 3), "base": round(base, 3)}


def al_azar(lados: np.ndarray, sube: float) -> float:
    """Lo que acertaría repartir al azar los mismos «sube» y «baja»: la base justa de un paso, porque decir más veces
    «sube» en años que subieron no es leer mejor."""
    arriba = float((np.asarray(lados) > 0).mean())
    return arriba * sube + (1 - arriba) * (1 - sube)


def credibilidad(memoria: dict, lado: int, k: str) -> dict | None:
    """`memoria`: {"sube": parte de los casos que terminó arriba, "casos": {clave: [aciertos, casos, sesiones]}}."""
    if not lado:
        return None
    base = memoria["sube"] if lado > 0 else 1 - memoria["sube"]
    return creer(*memoria["casos"].get(k, (0, 0, 0)), base)


def recorridos(z: np.ndarray, lado: int, p: float, s: float) -> list[dict]:
    """El posible gráfico: cómo siguieron los tramos parecidos que terminaron hacia cada lado, en % desde el cierre. Si casi
    ninguno terminó de un lado, se usa el reflejo del otro."""
    arriba, abajo = z[z[:, -1] > 0], z[z[:, -1] <= 0]
    m = {n: np.median(x, axis=0) if len(x) >= 3 else None for n, x in ((1, arriba), (-1, abajo))}
    m = {n: x if x is not None else -m[-n] for n, x in m.items()}
    primero = lado or 1
    nombres = ("acierta", "falla") if lado else ("sube", "baja")
    return [{"caso": n, "lado": d, "p": round(q, 3), "camino_pct": np.round(100 * np.expm1(m[d] * s), 2).tolist()}
            for n, d, q in ((nombres[0], primero, p), (nombres[1], -primero, 1 - p))]


def historia(d: pd.DataFrame, corto: pd.DataFrame, caminos: int = 500) -> pd.DataFrame:
    """La lectura al cierre de cada sesión de `d` y lo que pasó después, para practicar a ciegas con un activo.
    `corto`: por fecha, `sesion` y `dos_horas`, los rendimientos de las velas de 15 minutos."""
    p = pn.preparar(d)
    c, s = np.log(p["c"]), escala(p)
    x, z = figuras(c, s), despues(c, s)
    serp, bar = sp.serpiente(c, s), barridas(p)
    esc = serp[:, ESCALERA]
    ten = np.where(np.abs(np.nan_to_num(esc)) == 2, _signo(esc), 0)
    k = corto.reindex(pd.DatetimeIndex(d.index))
    cor = lado_corto(k["sesion"].to_numpy(float), k["dos_horas"].to_numpy(float), s)
    v4, filas = np.stack([p[n] for n in "ohlc"], axis=1), []
    for t in range(pn.MINIMO - 1, len(d) - PLAZO):
        v = pn.leer(p, t)
        cerca = vecinos(x[t], x[:t - PLAZO + 1], z[:t - PLAZO + 1])
        if v is None or not cerca or not np.isfinite(k.iloc[t].to_numpy(float)).all():
            continue
        par = lado_parecido(z[cerca, -1])
        lado, accion = concluir(int(ten[t]), par, int(cor[t]))
        f = {"fecha": d.index[t], "vence": d.index[t + PLAZO], "tendencia": int(ten[t]), "parecido": par, "corto": int(cor[t]), "lado": lado,
             "accion": accion, "real": float(c[t + PLAZO] - c[t]), "sube": float((z[cerca, -1] > 0).mean()), "toco": np.nan, "p_toca": np.nan,
             "forma": forma(serp[t, ALTOS], serp[t, BAJOS]), "barrida": int(bar[t])}
        pl = pn.planear(v, lado) if lado else None
        ch = pn.chances(p, t, pl, semilla=t, caminos=caminos, al_cierre=True) if pl else None
        if ch:
            f |= {"toco": toco(pl, v4[t + 1:t + 1 + PLAZO]), "p_toca": ch["objetivo"]}
        filas.append(f)
    return pd.DataFrame(filas)


def recordar(t: pd.DataFrame) -> dict:
    """Lo que pasó con cada combinación de pasos, para saber cuánto creerle a la siguiente igual."""
    y = t.loc[t.lado != 0]
    k = [clave(*f) for f in y[["lado", "tendencia", "parecido", "corto"]].itertuples(index=False)]
    g = y.assign(k=k, bien=y.lado * y.real > 0).groupby("k")
    return {"sube": round(float((t.real > 0).mean()), 4),
            "casos": {n: [int(x.bien.sum()), len(x), int(x.fecha.nunique())] for n, x in g}}


# ---------------------------------------------------------------- una lectura, contada
def _pct(x: float) -> str:
    return f"{x:+.1f} %".replace(".", ",")


def _grande(lado: int, tramo: int, edad: int, mov: float, como_va: str, barrida: tuple[int, int] | None) -> str:
    como = {1: "Sube", -1: "Baja", 0: "Sin rumbo claro"}[lado] + (f": {como_va}" if como_va else "")
    ahora = f"Ahora va en un tramo de {'subida' if tramo > 0 else 'bajada'} de {edad} {'sesión' if edad == 1 else 'sesiones'} ({_pct(mov)})"
    if lado and tramo != lado:
        ahora += ", o sea un descanso contra la tendencia"
    if barrida:
        cuando = "En la última sesión" if barrida[1] == 0 else f"Hace {barrida[1]} {'sesión' if barrida[1] == 1 else 'sesiones'}"
        ahora += f". {cuando} rompió apenas su último {'alto' if barrida[0] < 0 else 'bajo'} y se devolvió"
    if como_va == FORMAS[1, -1]:
        ahora += ". Ensancharse así no avisó de caídas en 1926–2015"  # LAB-AN2
    return f"{como}. {ahora}."


def leer(d: pd.DataFrame, sesion: float, dos_horas: float, memoria: dict, antes: pd.DataFrame | None = None) -> dict | None:
    """La lectura completa al último cierre de `d` (velas diarias cerradas). `antes`: velas diarias más viejas del mismo activo,
    sin que tengan que llegar hasta `d`; ahí también se buscan tramos parecidos. Sin precios: todo en % desde ese cierre."""
    if len(d) < pn.MINIMO:
        return None
    p = pn.preparar(d)
    t = len(d) - 1
    v = pn.leer(p, t)
    c, s = np.log(p["c"]), escala(p)
    giros: list[tuple[int, float]] = []
    f = sp.serpiente(c, s, giros)[t]
    if v is None or not np.isfinite(f).all() or not np.isfinite([sesion, dos_horas]).all():
        return None
    fecha = lambda x: str(pd.Timestamp(x).date())
    dist = lambda y: round(100 * float(np.expm1(y - c[t])), 2)

    # 1. Lo grande.
    ten = int(np.sign(f[ESCALERA])) if abs(f[ESCALERA]) == 2 else 0
    tramo, edad, como_va, bar = int(f[0]), t - giros[-1][0], forma(f[ALTOS], f[BAJOS]), barridas(p)
    barrida = next(((int(bar[t - j]), j) for j in range(RECIEN) if bar[t - j]), None)
    r = {"sesion": fecha(d.index[-1]),
         "tendencia": {"lado": ten, "texto": _grande(ten, tramo, edad, 100 * float(np.expm1(c[t] - giros[-1][1])), como_va, barrida),
                       "forma": como_va or None,
                       "barrida": barrida and {"de": "alto" if barrida[0] < 0 else "bajo", "sesion": fecha(d.index[t - barrida[1]])},
                       "giros": [[fecha(d.index[i]), dist(y)] for i, y in giros[-6:]], "tramo": "subida" if tramo > 0 else "bajada", "edad": edad}}

    # 2. El mismo gráfico, antes.
    trozos = [(d.index, figuras(c, s), despues(c, s))]
    if antes is not None and len(antes) > pn.MINIMO:
        q = pn.preparar(antes)
        cq, sq = np.log(q["c"]), escala(q)
        trozos.insert(0, (antes.index, figuras(cq, sq), despues(cq, sq)))
    hueco = np.full((sp.HUECO, 1), np.nan)
    x = np.concatenate([y for _, a, _ in trozos for y in (a, np.repeat(hueco, len(sp.FIGURA), axis=1))])
    z = np.concatenate([y for _, _, b in trozos for y in (b, np.repeat(hueco, PLAZO, axis=1))])
    dias = [y for i, _, _ in trozos for y in (*i, *[None] * sp.HUECO)]
    inicio = [y for i, _, _ in trozos for y in (*[i[max(j - sp.FIGURA[-1], 0)] for j in range(len(i))], *[None] * sp.HUECO)]
    cerca = vecinos(figuras(c, s)[t], x, z)
    if not cerca:
        return None
    fin = z[cerca, -1]
    par, n = lado_parecido(fin), int((fin > 0).sum())
    veces = {1: f"después subió en {n} de {len(cerca)} veces", -1: f"después bajó en {len(cerca) - n} de {len(cerca)} veces",
             0: f"después subió {n} veces y bajó {len(cerca) - n}: no se inclina"}[par]
    r["parecido"] = {"lado": par, "figura": v["figura"] or None, "n": len(cerca), "sube": round(n / len(cerca), 2),
                     "texto": (f"Figura: {v['figura']}. " if v["figura"] else "No veo una figura clara. ")
                     + f"El tramo que más se le parece terminó el {pd.Timestamp(dias[cerca[0]]):%d/%m/%Y}; en los {len(cerca)} más parecidos de este mismo gráfico, {veces}.",
                     "tramos": [{"desde": fecha(inicio[j]), "hasta": fecha(dias[j]), "luego_pct": round(100 * float(np.expm1(z[j, -1] * s[t])), 1)} for j in cerca[:5]]}

    # 4. Lo corto (antes que el objetivo, porque decide si hay conclusión).
    cor = int(lado_corto(np.array([sesion]), np.array([dos_horas]), s[t:t + 1])[0])
    lado, accion = concluir(ten, par, cor)
    confirma = None if not lado or not cor else cor == lado
    va = {1: "van subiendo", -1: "van bajando", 0: "no van claro para ningún lado"}[cor]
    r["corto"] = {"lado": cor, "confirma": confirma, "texto": f"Las velas de 15 minutos de la última sesión {va} ({_pct(100 * float(np.expm1(sesion)))})"
                  + {True: ": confirman la lectura.", False: ": van en contra de la lectura.", None: "."}[confirma]}

    # 3. Qué debería tocar y qué lo desmiente.
    pl = pn.planear(v, lado) if lado else None
    ch = pn.chances(p, t, pl, al_cierre=True) if pl else None
    r["objetivo"] = None
    if ch:
        toca, no = (dist(np.log(pl[k])) for k in ("objetivo1", "stop"))
        r["objetivo"] = {"lado": lado, "toca_pct": toca, "desmiente_pct": no, "p_toca": round(ch["objetivo"], 2), "p_desmiente": round(ch["stop"], 2),
                         "sesiones": PLAZO, "texto": f"Debería tocar {_pct(toca)} desde este cierre. Si toca antes {_pct(no)}, la lectura estaba equivocada. "
                         f"En {pn.CAMINOS} futuros simulados toca primero lo esperado el {100 * ch['objetivo']:.0f} % y lo contrario el {100 * ch['stop']:.0f} %."}

    # 5. La conclusión y cuánto creerle.
    cre = credibilidad(memoria, lado, clave(lado, ten, par, cor) if lado else "")
    porque = [f"{n}: {({1: 'sube', -1: 'baja', 0: 'no dice'})[q]}" for n, q in (("la tendencia en días", ten), ("los tramos parecidos", par), ("los 15 minutos", cor))]
    if accion != "esperar":
        texto = f"La lectura dice que {'sube' if lado > 0 else 'baja'} en las próximas {PLAZO} sesiones."
    elif lado:
        texto = f"Esperar: lo grande apunta a que {'sube' if lado > 0 else 'baja'}, pero los 15 minutos van en contra."
    else:
        texto = "Esperar: la tendencia y los tramos parecidos " + ("se contradicen." if ten else "no dicen nada claro.")
    if cre and cre["n"]:
        n_casos = f"{cre['n']:,}".replace(",", ".")
        texto += (f" Ojo: las otras {n_casos} veces que salió esta lectura acertó {100 * cre['acierto']:.0f} de cada 100, y apostar a ese lado cualquier "
                  f"día acierta {100 * cre['base']:.0f}. En la práctica a ciegas, leer el gráfico no le ganó a eso.")
    r["conclusion"] = {"lado": lado if accion != "esperar" else 0, "accion": accion, "inclina": lado, "texto": texto, "porque": porque}
    r["credibilidad"] = cre
    r["recorridos"] = recorridos(z[cerca], lado, cre["p"] if cre else memoria["sube"], float(s[t]))
    return r


def calificar(r: dict, dias: np.ndarray, cierre: float) -> dict:
    """Pone nota a cada paso con las `PLAZO` sesiones siguientes (`dias`: open, high, low, close) y dice cuál falló. `cierre`:
    el de la sesión de la lectura, con el mismo ajuste que `dias`. Un paso que no opinó no lleva nota."""
    fin = float(dias[-1, 3] / cierre - 1)
    bien = lambda lado: None if not lado else bool(lado * fin > 0)
    pasos = {"tendencia": bien(r["tendencia"]["lado"]), "parecido": bien(r["parecido"]["lado"]), "objetivo": None, "corto": bien(r["corto"]["lado"]),
             "conclusion": bien(r["conclusion"]["lado"])}
    que = f"a las {PLAZO} sesiones terminó {_pct(100 * fin)}"
    if o := r["objetivo"]:
        q = toco({"lado": o["lado"], "objetivo1": cierre * (1 + o["toca_pct"] / 100), "stop": cierre * (1 + o["desmiente_pct"] / 100)}, dias)
        pasos["objetivo"] = q == 1
        que += {1: " y tocó primero lo que debía", -1: " y tocó primero lo que desmentía la lectura", 0: " y no tocó ninguno de los dos niveles"}[q]
    # Falla el primer paso, en el orden de la lectura, que apuntó mal: los de después se apoyan en él.
    return {"pasos": pasos, "fallo": next((p for p in PASOS[:-1] if pasos[p] is False), None), "paso": que[0].upper() + que[1:] + ".", "fin_pct": round(100 * fin, 1),
            "signo": int(np.sign(fin))}
