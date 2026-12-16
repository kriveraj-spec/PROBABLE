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


class Explorador:
    """Ideas: ("sube",), ("baja",), ("rasgo", i, s) y ("mezcla", i, s, j, t) con s, t en {+1, -1}."""

    def __init__(self, nombres: list[str] | None = None, semilla: int = SEMILLA):
        self.nombres = list(nombres or BASE)
        self.semilla = semilla
        self.ideas: list[tuple] = [("sube",), ("baja",)]
        self.ideas += [("rasgo", i, s) for i in range(len(self.nombres)) for s in (1, -1)]
        self.a = np.full(len(self.ideas), PREVIA[0])
        self.b = np.full(len(self.ideas), PREVIA[1])
        self.creadas = 0
        self.dia = ""
        self.n = 0
        self.renovar("inicio")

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
        f = lambda i, s: f"{'sigue' if s > 0 else 'contra'} {self.nombres[i]}"
        if idea[0] == "rasgo":
            return f(idea[1], idea[2])
        return f"{f(idea[1], idea[2])} + {f(idea[3], idea[4])}"

    def renovar(self, dia: str) -> None:
        """Descarta las mezclas que fallan con datos de sobra y completa hasta MEZCLAS con mezclas nuevas al azar."""
        mezcla = np.array([i[0] == "mezcla" for i in self.ideas])
        datos = self.a + self.b - sum(PREVIA)
        media = self.a / (self.a + self.b)
        quitar = mezcla & (datos >= MIN_DATOS) & (media < 0.5)
        if quitar.any():
            keep = ~quitar
            self.ideas = [i for i, k in zip(self.ideas, keep, strict=True) if k]
            self.a, self.b = self.a[keep], self.b[keep]
        rng = np.random.default_rng(_hash(self.semilla, "renovar", dia, self.creadas))
        existentes = set(self.ideas)
        n = len(self.nombres)
        while sum(i[0] == "mezcla" for i in self.ideas) < MEZCLAS:
            i, j = sorted(rng.choice(n, 2, replace=False).tolist())
            idea = ("mezcla", i, int(rng.choice([1, -1])), j, int(rng.choice([1, -1])))
            if idea in existentes:
                continue
            existentes.add(idea)
            self.ideas.append(idea)
            self.a = np.append(self.a, PREVIA[0])
            self.b = np.append(self.b, PREVIA[1])
            self.creadas += 1

    # --- decidir y aprender ----------------------------------------------------------------------------------
    def decidir(self, fila: np.ndarray, clave) -> tuple[int, int, float]:
        """(dirección, idea elegida, P(acierto) media de la idea) con muestreo de Thompson reproducible."""
        d = self.votos(fila)[:, 0]
        rng = np.random.default_rng(_hash(self.semilla, *clave))
        theta = rng.beta(self.a, self.b)
        theta[d == 0] = -1
        k = int(np.argmax(theta))
        return int(d[k]), k, float(self.a[k] / (self.a[k] + self.b[k]))

    def aprender(self, m: np.ndarray, sube: np.ndarray) -> None:
        """Ventanas vencidas: cada idea que opinó suma acierto o fallo; todas olvidan un poco."""
        d = self.votos(m)
        y = np.where(np.asarray(sube, bool), 1, -1)
        for c in range(d.shape[1]):
            self.a = PREVIA[0] + OLVIDO * (self.a - PREVIA[0])
            self.b = PREVIA[1] + OLVIDO * (self.b - PREVIA[1])
            op = d[:, c] != 0
            bien = d[:, c] == y[c]
            self.a[op & bien] += 1
            self.b[op & ~bien] += 1
            self.n += 1

    def ranking(self, k: int = 10) -> pd.DataFrame:
        datos = self.a + self.b - sum(PREVIA)
        r = pd.DataFrame({"idea": [self.nombre(i) for i in range(len(self.ideas))],
                          "acierto": self.a / (self.a + self.b), "datos": datos})
        return r.loc[r.datos >= 20].sort_values("acierto", ascending=False).head(k)

    def a_dict(self) -> dict:
        return {"version": VERSION, "nombres": self.nombres, "semilla": self.semilla, "ideas": [list(i) for i in self.ideas],
                "a": self.a.round(4).tolist(), "b": self.b.round(4).tolist(), "creadas": self.creadas, "n": self.n,
                "dia": self.dia}

    @classmethod
    def de_dict(cls, d: dict) -> Explorador:
        e = cls(d["nombres"], d.get("semilla", SEMILLA))
        e.ideas = [tuple(i) for i in d["ideas"]]
        e.a, e.b = np.array(d["a"], float), np.array(d["b"], float)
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
                e.aprender(m[lote], r[lote] > 0)
                lote.clear()
            if fechas[i] != e.dia:
                e.renovar(fechas[i])
                e.dia = fechas[i]
            d, idea, p = e.decidir(m[i], (activos[i], pd.Timestamp(dec[i]).value))
            dirs[i], ideas[i], ps[i] = d, e.nombre(idea), p
        else:
            lote.append(i)
            sig = orden[k + 1] if k + 1 < len(orden) else None
            if sig is None or tipos[sig] == 1 or horas[sig] != horas[j]:
                e.aprender(m[lote], r[lote] > 0)
                lote.clear()
    out["dir"], out["idea"], out["p"] = dirs, ideas, ps
    return out
