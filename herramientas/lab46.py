"""LAB-46: datos de empleo e inflación de las 8:30 (protocolo en investigacion/LAB46.md).
Uso: uv run python -m herramientas.lab46 CARPETA_PARQUETS_SIP"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from herramientas.lab45 import FIN, INDICES, INICIO, cierres, holm, probar
from probable.calendario import EMPLEO, FOMC, IPC

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "investigacion" / "LAB46_resultados.md"
VERIFICADAS = RAIZ / "salidas" / "macro_verificadas.json"
HIPOTESIS = {  # nombre: descripción (signo esperado +: el día del dato rinde más que los días sin evento)
    "empleo_o_ipc": "día con dato de empleo o de inflación (cualquiera)",
    "empleo": "día del informe de empleo",
    "ipc": "día del IPC",
}


def fechas(nombre: str, lista: tuple[date, ...]) -> tuple[set[date], str]:
    """Las fechas confirmadas en la BLS si la nube pudo leerla; si no, la lista del código (se avisa)."""
    if VERIFICADAS.exists():
        v = json.loads(VERIFICADAS.read_text(encoding="utf-8")).get(nombre, {})
        if v.get("leida"):
            return {date.fromisoformat(d) for d in v["confirmadas"]}, f"{len(v['confirmadas'])}/{len(lista)} confirmadas en la BLS"
    return set(lista), "sin verificar en la nube (lista del código)"


def marcas(dias: pd.Index, empleo: set[date], ipc: set[date]) -> pd.DataFrame:
    """Evento por sesión; los días FOMC quedan fuera de los dos grupos."""
    m = pd.DataFrame({"empleo": [d in empleo for d in dias], "ipc": [d in ipc for d in dias],
                      "fomc": [d in set(FOMC) for d in dias]}, index=dias)
    m["empleo_o_ipc"] = m.empleo | m.ipc
    return m


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cc = {}
    for f in sorted(Path(sys.argv[1]).glob("*_15m_sip_*.parquet")):
        b = pd.read_parquet(f, columns=["symbol", "timestamp", "close"])
        if b.symbol.iloc[0] in INDICES:
            cc[b.symbol.iloc[0]] = cierres(b)
    r = pd.DataFrame(cc).sort_index().pct_change().mean(axis=1)
    r = r[(r.index >= date.fromisoformat(INICIO)) & (r.index < date.fromisoformat(FIN))].dropna()
    (empleo, ne), (ipc, ni) = fechas("empleo", EMPLEO), fechas("ipc", IPC)
    m = marcas(r.index, empleo, ipc)
    base = ~m.empleo_o_ipc & ~m.fomc  # días sin ningún evento programado
    res = {}
    for h in HIPOTESIS:
        sel = m[h] | base
        res[h] = probar(r[sel], m.loc[sel, h], 1)
    pasa = holm({h: x["p"] for h, x in res.items()})
    bloques = (("2016–19", "2016-01-01", "2020-01-01"), ("2020–21", "2020-01-01", "2022-01-01"),
               ("2022–24", "2022-01-01", "2025-01-01"))
    texto = ["# LAB-46 · resultados", "",
             "Generado por `herramientas/lab46.py` con el protocolo de `investigacion/LAB46.md` (fusionado antes de la corrida).",
             (f"Media diaria (cierre a cierre) de SPY, QQQ, IWM y DIA, {len(r)} sesiones 2016–2024. Empleo: {ne}. IPC: {ni}. "
             "Comparación frente a días sin empleo, IPC ni FOMC. Holm sobre las 3 hipótesis."), "",
             "| hipótesis | días | media evento (pb) | días sin evento (pb) | diferencia (pb) | sube | |r| evento / sin evento | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for h, x in res.items():
        sel = m[h] | base
        rr, mm = r[sel], m.loc[sel, h]
        por = []
        for _, i, f in bloques:
            b = (rr.index >= date.fromisoformat(i)) & (rr.index < date.fromisoformat(f))
            por.append(f"{1e4 * (rr[b & mm].mean() - rr[b & ~mm].mean()):+.1f}")
        vol = rr[mm].abs().mean() / rr[~mm].abs().mean()
        texto.append(f"| {HIPOTESIS[h]} | {x['n']} | {x['evento_pb']:+.1f} | {x['resto_pb']:+.1f} | {x['dif_pb']:+.1f} | "
                     f"{x['sube_%']:.0f} % | {vol:.2f} | {x['p']:.4f} | {'sí' if pasa[h] else 'no'} | {' | '.join(por)} |")
    texto += ["", "Diferencia: día del dato menos días sin evento (positiva = el dato rinde más). |r|: movimiento absoluto medio.", ""]
    RESULTADOS.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
