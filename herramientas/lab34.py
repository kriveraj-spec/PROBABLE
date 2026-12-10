"""LAB-34: búsqueda autónoma de reglas intradía que aprende de sus errores, con control de suerte
(protocolo en investigacion/LAB34.md). Uso: uv run python -m herramientas.lab34"""

from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab25 import ACTIVOS, sesiones
from probable import intradia
from probable.lab7 import fred

RASGOS = ("r1", "r4", "rdia", "salto", "pos")
LADOS = ("alto", "bajo")
VENTANAS = {"apertura": (1, 4), "media": (5, 16), "tarde": (17, 25)}
HORIZONTES = (2, 4, 8)
DIRECCIONES = (1, -1)
FILTROS = ("todos", "vix<20", "vix>=20")
ENTRENA, VALIDA, PRUEBA = ("2016-01-01", "2019-12-31"), ("2020-01-01", "2021-12-31"), ("2022-01-01", "2024-12-31")
PADRES, MAX_RONDAS, PACIENCIA = 50, 10, 2
ELEGIDAS, REP_RC, REP_H1, SEMILLA = 10, 500, 4000, 20261209
MEMORIA = RAIZ / "salidas" / "lab34_memoria.parquet"


@dataclass(frozen=True)
class Regla:
    activo: str
    condiciones: tuple[tuple[str, str], ...]
    ventana: str
    h: int
    direccion: int
    filtro: str

    def nombre(self) -> str:
        c = " y ".join(f"{r} {lado}" for r, lado in self.condiciones)
        return f"{self.activo}: {c}, {self.ventana}, {self.h} barras, {'compra' if self.direccion > 0 else 'venta'}, {self.filtro}"


class Panel:
    """Rasgos y rendimientos futuros de un activo como matrices día × franja (26 franjas)."""

    def __init__(self, activo: str, vix: pd.Series):
        s = sesiones(activo)
        c = s.pivot_table(index="fecha", columns="franja", values="close", aggfunc="last").reindex(columns=range(26))
        c.index = pd.DatetimeIndex(c.index)
        c = c.loc[: PRUEBA[1]]
        lc = np.log(c)
        previo = lc[25].shift(1)
        self.dias = c.index
        self.costo = intradia.costo_ida_vuelta(activo)
        cmax, cmin = c.cummax(axis=1), c.cummin(axis=1)
        rango = (cmax - cmin).to_numpy()
        pos = np.where(rango > 0, (c - cmin).to_numpy() / np.where(rango > 0, rango, 1), 0.5)
        self.f = {
            "r1": lc.diff(axis=1).to_numpy(),
            "r4": (lc - lc.shift(4, axis=1)).to_numpy(),
            "rdia": lc.sub(previo, axis=0).to_numpy(),
            "salto": np.repeat((lc[0] - previo).to_numpy()[:, None], 26, axis=1),
            "pos": np.where(c.notna().to_numpy(), pos, np.nan),
        }
        self.fwd = {h: (lc.shift(-h, axis=1) - lc).to_numpy() for h in HORIZONTES}
        entrena = (self.dias >= ENTRENA[0]) & (self.dias <= ENTRENA[1])
        self.mascara = {}
        for r in RASGOS:
            v = self.f[r][entrena]
            q20, q80 = np.nanquantile(v, [0.2, 0.8])
            self.mascara[(r, "alto")] = np.nan_to_num(self.f[r], nan=-np.inf) > q80
            self.mascara[(r, "bajo")] = np.nan_to_num(self.f[r], nan=np.inf) < q20
        vp = vix.reindex(self.dias.union(vix.index)).ffill().shift(1).reindex(self.dias).to_numpy()
        self.filtro = {"todos": np.ones(len(self.dias), bool), "vix<20": vp < 20, "vix>=20": vp >= 20}
        self.col = np.arange(26)

    def pnl(self, r: Regla) -> np.ndarray:
        a, b = VENTANAS[r.ventana]
        fwd = self.fwd[r.h]
        m = np.ones_like(fwd, dtype=bool)
        for cond in r.condiciones:
            m &= self.mascara[cond]
        m &= (self.col >= a) & (self.col <= b) & ~np.isnan(fwd)
        m &= self.filtro[r.filtro][:, None]
        hay = m.any(axis=1)
        primera = m.argmax(axis=1)
        ret = fwd[np.arange(len(fwd)), primera]
        return np.where(hay, r.direccion * ret - self.costo, 0.0)


def t_stat(x: np.ndarray) -> float:
    sd = x.std(ddof=1)
    return float(np.sqrt(len(x)) * x.mean() / sd) if sd > 0 else 0.0


def rejilla() -> list[Regla]:
    return [Regla(a, ((r, lado),), v, h, d, f) for a, r, lado, v, h, d, f in
            itertools.product(ACTIVOS, RASGOS, LADOS, VENTANAS, HORIZONTES, DIRECCIONES, FILTROS)]


def mutar(r: Regla) -> list[Regla]:
    hijos = []
    usados = {x for x, _ in r.condiciones}
    if len(r.condiciones) == 1:
        hijos += [Regla(r.activo, (*r.condiciones, (x, lado)), r.ventana, r.h, r.direccion, r.filtro)
                  for x in RASGOS if x not in usados for lado in LADOS]
    hijos += [Regla(r.activo, r.condiciones, r.ventana, h, r.direccion, r.filtro) for h in HORIZONTES if h != r.h]
    hijos += [Regla(r.activo, r.condiciones, v, r.h, r.direccion, r.filtro) for v in VENTANAS if v != r.ventana]
    hijos += [Regla(r.activo, r.condiciones, r.ventana, r.h, r.direccion, f) for f in FILTROS if f != r.filtro]
    return hijos


def bootstrap_estacionario(n: int, rng: np.random.Generator, bloque: float = 10.0) -> np.ndarray:
    idx = np.empty(n, dtype=np.int64)
    idx[0] = rng.integers(n)
    nuevo = rng.random(n) < 1 / bloque
    saltos = rng.integers(0, n, n)
    for i in range(1, n):
        idx[i] = saltos[i] if nuevo[i] else (idx[i - 1] + 1) % n
    return idx


def reality_check(m: np.ndarray, rng: np.random.Generator, reps: int = REP_RC) -> tuple[float, float]:
    """m: días × reglas (validación). Devuelve (máximo t observado, p_RC)."""
    n = len(m)
    media, sd = m.mean(0), m.std(0, ddof=1)
    sd = np.where(sd > 0, sd, np.inf)
    obs = float(np.max(np.sqrt(n) * media / sd))
    centrada = (m - media).astype(np.float32)
    maximos = np.empty(reps)
    for k in range(reps):
        maximos[k] = np.max(np.sqrt(n) * centrada[bootstrap_estacionario(n, rng)].mean(0) / sd)
    return obs, float(np.mean(maximos >= obs))


def p_bloques(x: np.ndarray, rng: np.random.Generator, bloque: int = 20, reps: int = REP_H1) -> float:
    n = len(x)
    k = -(-n // bloque)
    inicios = rng.integers(0, n, (reps, k))
    idx = (inicios[:, :, None] + np.arange(bloque)) % n
    medias = x[idx.reshape(reps, -1)[:, :n]].mean(1)
    return float(np.mean(medias - x.mean() >= x.mean()))  # H0: media 0 (distribución centrada)


def holm(p: list[float]) -> list[float]:
    orden = np.argsort(p)
    m, ajust, previo = len(p), np.empty(len(p)), 0.0
    for i, j in enumerate(orden):
        previo = max(previo, min(1.0, (m - i) * p[j]))
        ajust[j] = previo
    return ajust.tolist()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(SEMILLA)
    vix = fred("VIXCLS")
    paneles = {a: Panel(a, vix) for a in ACTIVOS}
    tramos = {k: {a: (p.dias >= ini) & (p.dias <= fin) for a, p in paneles.items()}
              for k, (ini, fin) in (("ent", ENTRENA), ("val", VALIDA), ("pru", PRUEBA))}
    dias_val = paneles["SPY"].dias[tramos["val"]["SPY"]]
    memoria: dict[Regla, dict] = {}
    series_val: dict[Regla, np.ndarray] = {}

    def evaluar(reglas):
        for r in reglas:
            if r in memoria:
                continue
            p = paneles[r.activo]
            x = p.pnl(r)
            v = pd.Series(x[tramos["val"][r.activo]], index=p.dias[tramos["val"][r.activo]]).reindex(dias_val, fill_value=0.0)
            series_val[r] = v.to_numpy(np.float32)
            memoria[r] = {"t_ent": t_stat(x[tramos["ent"][r.activo]]), "t_val": t_stat(v.to_numpy()),
                          "ops_ent": int((x[tramos["ent"][r.activo]] != 0).sum())}

    ronda, mejor, sin_mejora, historia = 0, -np.inf, 0, []
    evaluar(rejilla())
    while True:
        top_val = max(m["t_val"] for m in memoria.values())
        historia.append((ronda, len(memoria), top_val))
        print(f"ronda {ronda}: {len(memoria)} reglas evaluadas, mejor t en validación {top_val:.2f}", flush=True)
        sin_mejora = 0 if top_val > mejor + 1e-9 else sin_mejora + 1
        mejor = max(mejor, top_val)
        if sin_mejora >= PACIENCIA or ronda >= MAX_RONDAS:
            break
        padres = sorted(memoria, key=lambda r: memoria[r]["t_ent"], reverse=True)[:PADRES]
        evaluar([h for p in padres for h in mutar(p)])
        ronda += 1

    reglas = list(memoria)
    candidatas = [r for r in reglas if memoria[r]["t_ent"] > 0 and memoria[r]["ops_ent"] >= 50]
    elegidas = sorted(candidatas, key=lambda r: memoria[r]["t_val"], reverse=True)[:ELEGIDAS]
    obs, p_rc = reality_check(np.column_stack([series_val[r] for r in reglas]), rng)

    for r in reglas:  # prueba para todas (solo descriptivo: la selección ya está fijada)
        p = paneles[r.activo]
        memoria[r]["t_pru"] = t_stat(p.pnl(r)[tramos["pru"][r.activo]])
    filas_h1, ps = [], []
    for r in elegidas:
        p = paneles[r.activo]
        x = p.pnl(r)[tramos["pru"][r.activo]]
        pv = p_bloques(x, rng)
        ps.append(pv)
        filas_h1.append((r, 1e4 * x.mean(), int((x != 0).sum()), pv))
    ph = holm(ps)

    tabla = pd.DataFrame([{"activo": r.activo, "rasgos": "+".join(f"{a}:{b}" for a, b in r.condiciones), "n_cond": len(r.condiciones),
                           "ventana": r.ventana, "h": r.h, "direccion": r.direccion, "filtro": r.filtro, **m} for r, m in memoria.items()])
    MEMORIA.parent.mkdir(exist_ok=True)
    tabla.to_parquet(MEMORIA)
    sp = tabla[["t_ent", "t_val", "t_pru"]].corr(method="spearman")
    top = tabla.nlargest(100, "t_val")
    def reparto(col):
        return ", ".join(f"{k} {v}" for k, v in top[col].value_counts().head(6).items())
    pasan = [f for f, q in zip(filas_h1, ph) if q < 0.05 and f[1] > 0]
    texto = ["# LAB-34 · resultados", "", "Generado por `herramientas/lab34.py` con el protocolo de la etiqueta `LAB-34`.", "",
             "## Búsqueda", "",
             *[f"- Ronda {k}: {n} reglas evaluadas; mejor t en validación {t:.2f}." for k, n, t in historia], "",
             f"- **Reality Check sobre las {len(reglas)} reglas:** máximo t en validación {obs:.2f}, p_RC = {p_rc:.3f}.", "",
             "## Las 10 elegidas, en la prueba 2022–2024 (una sola vez)", "",
             "| regla | t entren. | t valid. | neto pb/día (prueba) | operaciones | p | p Holm |", "|---|---:|---:|---:|---:|---:|---:|",
             *[f"| {r.nombre()} | {memoria[r]['t_ent']:.2f} | {memoria[r]['t_val']:.2f} | {m:+.2f} | {n} | {p:.3f} | {q:.3f} |"
               for (r, m, n, p), q in zip(filas_h1, ph)], "",
             f"- **H1:** {len(pasan)} regla(s) pasan Holm → **{'pasa' if pasan else 'no pasa'}**.",
             f"- **Adopción:** {'sí: ' + '; '.join(f[0].nombre() for f in pasan) if pasan else 'no'}.", "",
             "## Análisis del patrón", "",
             (f"- **¿Lo que gana sigue ganando?** Correlación de rangos entre tramos, sobre todas las reglas: "
              f"entrenamiento–validación {sp.at['t_ent', 't_val']:+.3f}, validación–prueba {sp.at['t_val', 't_pru']:+.3f}, "
              f"entrenamiento–prueba {sp.at['t_ent', 't_pru']:+.3f}."),
             f"- Entre las 100 mejores de validación, rasgos: {reparto('rasgos')}.",
             f"- Ventanas: {reparto('ventana')}. Horizontes: {reparto('h')}. Direcciones: {reparto('direccion')}. Filtros: {reparto('filtro')}.",
             f"- Activos: {reparto('activo')}.", ""]
    (RAIZ / "investigacion" / "LAB34_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
