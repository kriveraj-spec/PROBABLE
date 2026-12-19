"""LAB-66: seguidor de tendencia con salida móvil en 78 activos (protocolo en investigacion/LAB66.md). Elige la
variante en 2016–2021 por Sharpe y la juzga una sola vez en 2022–2024, contra cero y contra un placebo con entradas
al azar y las mismas salidas. Usa las barras diarias SIP de LAB-65 (no se versionan).
Uso: uv run python -m herramientas.lab66 CARPETA"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from herramientas import lab65
from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import tendencia_movil as tm

RESULTADOS = RAIZ / "investigacion" / "LAB66_resultados.md"
INICIO, CORTE, FIN = "2016-01-01", "2022-01-01", "2025-01-01"
PLACEBOS = 10
SEMILLA = 66


def tramo(x: pd.Series, desde: str, hasta: str) -> pd.Series:
    return x.loc[(x.index >= desde) & (x.index < hasta)].dropna()


def pb(x: float) -> str:
    return f"{x * 1e4:+.2f}"


def placebo(p: dict, r: tm.Regla, real: tm.Resultado, n: int = PLACEBOS) -> pd.Series:
    rng = np.random.default_rng(SEMILLA)
    return pd.concat([tm.cartera(p, r, placebo=rng, guia=real.ops).diario for _ in range(n)], axis=1).mean(axis=1)


def resumen_ops(ops: pd.DataFrame, desde: str, hasta: str) -> dict:
    o = ops.loc[(ops.entrada >= desde) & (ops.entrada < hasta)]
    if o.empty:
        return {"ops": 0}
    dur = o.i1 - o.i0
    return {"ops": len(o), "largos_%": 100 * float((o.dir > 0).mean()), "aciertos_%": 100 * float((o.neto > 0).mean()),
            "neto_medio_pb": 1e4 * float(o.neto.mean()), "ganancia_media_pb": 1e4 * float(o.neto[o.neto > 0].mean()),
            "perdida_media_pb": 1e4 * float(o.neto[o.neto <= 0].mean()), "sesiones_medias": float(dur.mean())}


def main(carpeta: Path, variantes: list | None = None, resultados: Path | None = None,
         titulo: str = "LAB-66 · seguidor de tendencia con salida móvil") -> None:
    variantes = variantes or tm.VARIANTES
    resultados = resultados or RESULTADOS
    b = lab65.barras(carpeta)
    b = b.loc[pd.to_datetime(b.timestamp, utc=True) < pd.Timestamp(FIN, tz="UTC")]
    p = tm.paneles(b)
    print(f"{p['close'].shape[1]} activos, {len(p['close'])} sesiones", flush=True)
    filas, corridas = [], {}
    for r in variantes:
        res = tm.cartera(p, r)
        corridas[r] = res
        d, v = tramo(res.diario, INICIO, CORTE), tramo(res.diario, CORTE, FIN)
        filas.append((r, tm.sharpe(d), d.mean(), tm.sharpe(v), v.mean()))
        print(f"{r.nombre}: Sharpe 2016–21 {filas[-1][1]:.2f}", flush=True)
    elegida = max(filas, key=lambda f: (np.nan_to_num(f[1], nan=-9)))[0]
    real = corridas[elegida]
    azar = placebo(p, elegida, real)
    ver = tramo(real.diario, CORTE, FIN)
    ref = tramo(azar, CORTE, FIN).reindex(ver.index).fillna(0)
    h1 = bootstrap(ver.to_numpy(), semilla=SEMILLA)
    h2 = bootstrap((ver - ref).to_numpy(), semilla=SEMILLA)
    pasa1, pasa2 = h1["p"] < 0.05 and h1["media"] > 0, h2["p"] < 0.05 and h2["media"] > 0
    cym = tm.comprar_y_mantener(p)
    # Solo largos con la misma regla (descriptivo: ¿la parte corta resta?)
    solo_largos = tm.cartera(p, tm.Regla(elegida.canal, elegida.k, elegida.escalas, "largos")).diario

    L = [f"# {titulo} (resultados)", "",
         (f"Datos: {p['close'].shape[1]} activos, barras diarias SIP; elige en 2016–2021, juzga en 2022–2024 (2025+ sellado). "
         f"Retornos diarios de la cartera con igual riesgo por posición, netos de costos. Placebo: {PLACEBOS} sorteos de "
         "entradas al azar con la misma tasa y la misma parte de largos por activo, y las mismas salidas."), "",
         f"## Veredicto: {'PASA' if pasa1 and pasa2 else 'NO PASA'}", "",
         f"- Variante elegida en 2016–2021: **{elegida.nombre}**.",
         f"- **H1** (2022–24, media diaria neta > 0): {pb(h1['media'])} pb/día, p {h1['p']:.3f} → {'pasa' if pasa1 else 'no pasa'}.",
         f"- **H2** (gana al placebo): {pb(h2['media'])} pb/día, p {h2['p']:.3f} → {'pasa' if pasa2 else 'no pasa'}.",
         (f"- Sharpe 2022–24: seguidor {tm.sharpe(ver):.2f}, placebo {tm.sharpe(ref):.2f}, "
         f"comprar y mantener {tm.sharpe(tramo(cym, CORTE, FIN)):.2f}."), "",
         f"## Las {len(variantes)} variantes", "", "| variante | Sharpe 16–21 | pb/día 16–21 | Sharpe 22–24 | pb/día 22–24 |", "|---|---|---|---|---|"]
    L += [f"| {r.nombre} | {s1:.2f} | {pb(m1)} | {s2:.2f} | {pb(m2)} |" for r, s1, m1, s2, m2 in filas]
    L += ["", "## Por año (elegida)", "", "| año | seguidor pb/día | placebo pb/día | comprar y mantener pb/día | solo largos pb/día |",
          "|---|---|---|---|---|"]
    for a in range(2016, 2025):
        d, h = f"{a}-01-01", f"{a + 1}-01-01"
        L.append(f"| {a} | {pb(tramo(real.diario, d, h).mean())} | {pb(tramo(azar, d, h).mean())} | "
                 f"{pb(tramo(cym, d, h).mean())} | {pb(tramo(solo_largos, d, h).mean())} |")
    L += ["", "## Operaciones (elegida)", "", ("| tramo | ops | % largos | % aciertos | neto medio pb | ganancia media pb | "
          "pérdida media pb | sesiones medias |"), "|---|---|---|---|---|---|---|---|"]
    for nombre, d, h in (("2016–21", INICIO, CORTE), ("2022–24", CORTE, FIN)):
        s = resumen_ops(real.ops, d, h)
        if s["ops"]:
            L.append(f"| {nombre} | {s['ops']} | {s['largos_%']:.0f} | {s['aciertos_%']:.0f} | {s['neto_medio_pb']:+.1f} | "
                     f"{s['ganancia_media_pb']:+.1f} | {s['perdida_media_pb']:+.1f} | {s['sesiones_medias']:.0f} |")
    corr = float(pd.concat([ver, tramo(cym, CORTE, FIN)], axis=1).corr().iloc[0, 1])
    L += ["", f"Correlación diaria con comprar y mantener (2022–24): {corr:+.2f}.", "",
          ("Lectura: si H1 pasa y H2 no, lo que gana es la forma de salir o la deriva, no la lectura de la tendencia. "
          "Si ninguna pasa, la tendencia de gráficos diaria tampoco deja ventaja tras costos en estos activos.")]
    resultados.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos")
