"""explorador-v1 (LAB-57): PROBABLE arriesga probando ideas nuevas y aprende de todas.

Cada «idea» es una regla simple que da sube/baja con los rasgos de la vela: seguir o ir contra un rasgo (velas,
volumen, mercado, noticias, gráficos), siempre sube, siempre baja, o una mezcla de dos rasgos que tienen que estar
de acuerdo. Para cada idea guarda una creencia Beta sobre su tasa de acierto, con olvido (las ideas viejas pesan
menos). En cada decisión hace muestreo de Thompson: sortea un acierto posible para cada idea que tiene algo que decir y
vota con la que salió más alta. Así las ideas poco probadas salen a menudo (explora, arriesga) y las que aciertan
salen más (aprende). Cuando vence una ventana aprende de TODAS las ideas a la vez, no solo de la que votó.

Cada sesión nueva descarta las mezclas que fallan con datos de sobra y crea mezclas nuevas al azar (siempre prueba
cosas nuevas). Los sorteos dependen solo de la semilla, el activo y la hora: repetir la corrida da los mismos votos.
"""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from probable import graficos, velas

VERSION = "explorador-v1"
BASE = [*velas.PRECIO, *velas.VELA_VOL, *velas.MERCADO, "noticias", *graficos.RASGOS]
OLVIDO = 0.999  # por ventana vencida: ~1.000 ventanas de memoria efectiva (unas 8 sesiones de 16 activos)
PREVIA = (1.0, 1.0)  # Beta(1, 1): una idea nueva no sabe nada
MEZCLAS = 40  # mezclas de dos rasgos vivas a la vez
MIN_DATOS = 150  # datos efectivos antes de poder descartar una mezcla
SEMILLA = 57


def _hash(*partes) -> int:
    return int.from_bytes(hashlib.blake2b("|".join(map(str, partes)).encode(), digest_size=8).digest(), "little")


CONFIG = {
    # v1 (LAB-57): previa Beta(1, 1), acierto = acertar la dirección, sin contexto.
    "explorador-v1": {"neto": False, "fuerza": 0.0, "contexto": False},
    # v2 (LAB-58, del diagnóstico de LAB-57): acierto = ganar MÁS que el costo; previa centrada en el promedio de
    # todas las ideas con peso de 30 datos (una racha corta ya no la sube al tope); creencias por condición del
    # mercado (SPY sube o baja en el día × mañana o tarde), que parten de la creencia general de la idea.
    "explorador-v2": {"neto": True, "fuerza": 30.0, "contexto": True},
}
CONTEXTOS = ["SPY sube en el día, mañana", "SPY baja en el día, mañana", "SPY sube en el día, tarde",
             "SPY baja en el día, tarde"]


def contexto(spy_ap, franja) -> np.ndarray:
    """0..3: (SPY sube o baja en lo que va del día) × (mañana: franja ≤ 8, hasta las 11:30; o tarde)."""
    return (np.asarray(spy_ap, float) <= 0).astype(int) + 2 * (np.asarray(franja, float) > 8).astype(int)


class Explorador:
    """Ideas: ("sube",), ("baja",), ("rasgo", i, s) y ("mezcla", i, s, j, t) con s, t en {+1, -1}.
    Guarda aciertos W y fallos L con olvido; columna 0 = en general, 1..4 = por condición (solo v2)."""

    def __init__(self, nombres: list[str] | None = None, semilla: int = SEMILLA, version: str = VERSION,
                 cicatriz: dict[tuple[str, int], float] | None = None):
        self.version = version
        self.cicatriz = dict(cicatriz or {})  # memoria de errores (probable/errores.py): fallos de más por idea
        self.cfg = CONFIG[version]
        self.nombres = list(nombres or BASE)
        self.semilla = semilla
        self.ideas: list[tuple] = [("sube",), ("baja",)]
        self.ideas += [("rasgo", i, s) for i in range(len(self.nombres)) for s in (1, -1)]
        cols = 1 + len(CONTEXTOS) if self.cfg["contexto"] else 1
        self.W = np.zeros((len(self.ideas), cols))
        self.L = np.zeros((len(self.ideas), cols))
        self.creadas = 0
        self.dia = ""
        self.n = 0
        self.renovar("inicio")

    def pena(self) -> np.ndarray:
        """Fallos de más de cada idea según la memoria de errores (una mezcla hereda la mayor de sus partes)."""
        if not self.cicatriz:
            return np.zeros(len(self.ideas))

        def de(i: int, s: int) -> float:
            return self.cicatriz.get((self.nombres[i], s), 0.0)

        return np.array([de(i[1], i[2]) if i[0] == "rasgo" else max(de(i[1], i[2]), de(i[3], i[4]))
                         if i[0] == "mezcla" else 0.0 for i in self.ideas])

    # --- creencias -------------------------------------------------------------------------------------------
    def promedio(self) -> float:
        """Tasa de acierto de todas las ideas juntas (la referencia de una idea nueva en v2)."""
        w, t = self.W[:, 0].sum(), (self.W[:, 0] + self.L[:, 0]).sum()
        return float((w + 1) / (t + 2))

    def creencia(self, ctx: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Parámetros Beta (a, b) de cada idea, en general o en la condición `ctx`."""
        pena = self.pena()
        if self.cfg["fuerza"] <= 0:
            return PREVIA[0] + self.W[:, 0], PREVIA[1] + self.L[:, 0] + pena
        k, mu = self.cfg["fuerza"], self.promedio()
        a, b = mu * k + self.W[:, 0], (1 - mu) * k + self.L[:, 0] + pena
        if ctx is None or not self.cfg["contexto"]:
            return a, b
        m = a / (a + b)
        return m * k + self.W[:, 1 + ctx], (1 - m) * k + self.L[:, 1 + ctx]

    @property
    def a(self) -> np.ndarray:
        return self.creencia()[0]

    @property
    def b(self) -> np.ndarray:
        return self.creencia()[1]

    # --- ideas -----------------------------------------------------------------------------------------------
    def votos(self, m: np.ndarray) -> np.ndarray:
        """Dirección de cada idea (filas = ideas) para la matriz de rasgos `m` (filas = decisiones). 0 = no opina."""
        sg = np.sign(np.nan_to_num(np.atleast_2d(m))).T  # rasgos x decisiones
        tipo = np.array([i[0] for i in self.ideas])
        out = np.zeros((len(self.ideas), sg.shape[1]))
        out[tipo == "sube"] = 1
        out[tipo == "baja"] = -1
        k = np.flatnonzero(tipo == "rasgo")
        if len(k):
            i = np.array([self.ideas[q][1] for q in k])
            s = np.array([self.ideas[q][2] for q in k])[:, None]
            out[k] = s * sg[i]
        k = np.flatnonzero(tipo == "mezcla")
        if len(k):
            i, s, j, t = (np.array([self.ideas[q][c] for q in k]) for c in (1, 2, 3, 4))
            u, v = s[:, None] * sg[i], t[:, None] * sg[j]
            out[k] = np.where(u == v, u, 0)
        return out

    def nombre(self, k: int) -> str:
        idea = self.ideas[k]
        if idea[0] in ("sube", "baja"):
            return f"siempre {idea[0]}"

        def f(i, s):
            return f"{'sigue' if s > 0 else 'contra'} {self.nombres[i]}"

        if idea[0] == "rasgo":
            return f(idea[1], idea[2])
        return f"{f(idea[1], idea[2])} + {f(idea[3], idea[4])}"

    def renovar(self, dia: str) -> None:
        """Descarta las mezclas que fallan con datos de sobra (v1: < 50 %; v2: por debajo del promedio de todas) y
        completa hasta MEZCLAS con mezclas nuevas al azar."""
        mezcla = np.array([i[0] == "mezcla" for i in self.ideas])
        datos = self.W[:, 0] + self.L[:, 0]
        a, b = self.creencia()
        piso = 0.5 if self.cfg["fuerza"] <= 0 else self.promedio()
        quitar = mezcla & (datos >= MIN_DATOS) & (a / (a + b) < piso)
        if quitar.any():
            keep = ~quitar
            self.ideas = [i for i, k in zip(self.ideas, keep, strict=True) if k]
            self.W, self.L = self.W[keep], self.L[keep]
        rng = np.random.default_rng(_hash(self.semilla, "renovar", dia, self.creadas))
        existentes = set(self.ideas)
        n = len(self.nombres)
        nuevas = []
        while sum(i[0] == "mezcla" for i in self.ideas) + len(nuevas) < MEZCLAS:
            i, j = sorted(rng.choice(n, 2, replace=False).tolist())
            idea = ("mezcla", i, int(rng.choice([1, -1])), j, int(rng.choice([1, -1])))
            if idea in existentes:
                continue
            existentes.add(idea)
            nuevas.append(idea)
        if nuevas:
            self.ideas += nuevas
            z = np.zeros((len(nuevas), self.W.shape[1]))
            self.W, self.L = np.vstack([self.W, z]), np.vstack([self.L, z])
            self.creadas += len(nuevas)

    # --- decidir y aprender ----------------------------------------------------------------------------------
    def decidir(self, fila: np.ndarray, clave, ctx: int | None = None) -> tuple[int, int, float]:
        """(dirección, idea elegida, acierto esperado de la idea) con muestreo de Thompson reproducible."""
        d = self.votos(fila)[:, 0]
        a, b = self.creencia(ctx)
        rng = np.random.default_rng(_hash(self.semilla, *clave))
        theta = rng.beta(a, b)
        theta[d == 0] = -1
        k = int(np.argmax(theta))
        return int(d[k]), k, float(a[k] / (a[k] + b[k]))

    def aprender(self, m: np.ndarray, sube: np.ndarray, r: np.ndarray | None = None, costo: np.ndarray | None = None,
                 ctx: np.ndarray | None = None) -> None:
        """Ventanas vencidas: cada idea que opinó suma acierto o fallo (v2: acierto = ganar más que el costo, en
        general y en su condición); todo lo anterior olvida un poco."""
        d = self.votos(m)
        y = np.where(np.asarray(sube, bool), 1, -1)
        for c in range(d.shape[1]):
            self.W *= OLVIDO
            self.L *= OLVIDO
            op = d[:, c] != 0
            if self.cfg["neto"] and r is not None and costo is not None:
                bien = d[:, c] * r[c] > costo[c]
            else:
                bien = d[:, c] == y[c]
            cols = [0] if ctx is None or not self.cfg["contexto"] else [0, 1 + int(ctx[c])]
            for col in cols:
                self.W[op & bien, col] += 1
                self.L[op & ~bien, col] += 1
            self.n += 1

    def ranking(self, k: int = 10, ctx: int | None = None) -> pd.DataFrame:
        a, b = self.creencia(ctx)
        col = 0 if ctx is None else 1 + ctx
        datos = self.W[:, col] + self.L[:, col]
        r = pd.DataFrame({"idea": [self.nombre(i) for i in range(len(self.ideas))], "acierto": a / (a + b), "datos": datos})
        return r.loc[r.datos >= 20].sort_values("acierto", ascending=False).head(k)

    def a_dict(self) -> dict:
        return {"version": self.version, "nombres": self.nombres, "semilla": self.semilla,
                "cicatriz": [[k[0], k[1], v] for k, v in self.cicatriz.items()],
                "ideas": [list(i) for i in self.ideas], "W": self.W.round(4).tolist(), "L": self.L.round(4).tolist(),
                "a": self.a.round(4).tolist(), "b": self.b.round(4).tolist(), "creadas": self.creadas, "n": self.n,
                "dia": self.dia}

    @classmethod
    def de_dict(cls, d: dict) -> Explorador:
        e = cls(d["nombres"], d.get("semilla", SEMILLA), d.get("version", VERSION),
                {(k, int(s)): float(v) for k, s, v in d.get("cicatriz", [])})
        e.ideas = [tuple(i) for i in d["ideas"]]
        if "W" in d:
            e.W, e.L = np.array(d["W"], float), np.array(d["L"], float)
        else:  # formato de LAB-57 (solo a y b con previa 1, 1)
            e.W = (np.array(d["a"], float) - PREVIA[0])[:, None]
            e.L = (np.array(d["b"], float) - PREVIA[1])[:, None]
        e.creadas, e.n, e.dia = d.get("creadas", 0), d.get("n", 0), d.get("dia", "")
        return e


def recorrer(x: pd.DataFrame, e: Explorador) -> pd.DataFrame:
    """Dirección, idea y P(acierto) de cada fila en orden de reloj (aprende antes de decidir en empates; renueva
    las mezclas al empezar cada sesión). Modifica `e`. Columnas: activo, fecha, decision, fin, r y los rasgos."""
    n = len(x)
    out = pd.DataFrame({"dir": np.zeros(n, int), "idea": [""] * n, "p": np.full(n, np.nan)}, index=x.index)
    if x.empty:
        return out
    m = x[e.nombres].to_numpy(float)
    dec = pd.to_datetime(x["decision"], utc=True).to_numpy()
    fin = pd.to_datetime(x["fin"], utc=True).to_numpy()
    r = x["r"].to_numpy(float)
    fechas = x["fecha"].astype(str).to_numpy()
    activos = x["activo"].astype(str).to_numpy()
    ok = np.isfinite(r) & (r != 0)
    ctx = contexto(x["spy_ap"], x["franja"]) if e.cfg["contexto"] else np.zeros(n, int)
    if e.cfg["neto"]:
        from probable import intradia
        costo = x["activo"].map(lambda a: 2 * (intradia.MEDIO_SPREAD.get(a, 2e-4) + intradia.DESLIZAMIENTO)).to_numpy(float)
    else:
        costo = np.zeros(n)
    horas = np.concatenate([fin[ok], dec])
    tipos = np.concatenate([np.zeros(ok.sum(), int), np.ones(n, int)])
    filas = np.concatenate([np.flatnonzero(ok), np.arange(n)])
    orden = np.lexsort((filas, tipos, horas))
    lote: list[int] = []
    dirs, ideas, ps = np.zeros(n, int), [""] * n, np.full(n, np.nan)
    for k, j in enumerate(orden):
        i = filas[j]
        if tipos[j] == 1:
            if lote:
                e.aprender(m[lote], r[lote] > 0, r[lote], costo[lote], ctx[lote])
                lote.clear()
            if fechas[i] != e.dia:
                e.renovar(fechas[i])
                e.dia = fechas[i]
            d, idea, p = e.decidir(m[i], (activos[i], pd.Timestamp(dec[i]).value), int(ctx[i]))
            dirs[i], ideas[i], ps[i] = d, e.nombre(idea), p
        else:
            lote.append(i)
            sig = orden[k + 1] if k + 1 < len(orden) else None
            if sig is None or tipos[sig] == 1 or horas[sig] != horas[j]:
                e.aprender(m[lote], r[lote] > 0, r[lote], costo[lote], ctx[lote])
                lote.clear()
    out["dir"], out["idea"], out["p"] = dirs, ideas, ps
    return out
