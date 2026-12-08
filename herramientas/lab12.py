"""LAB-12 (investigacion/LAB12.md): réplica de GBM a 5 días en 2010-2024. Uso:
    uv run python -m herramientas.lab12"""

import sys
import time

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab7 import md
from herramientas.lab11 import evaluar
from probable import french, lab11

BLOQUES = lab11.bloques(2010, 2024)
HORIZONTES = (5, 20)


def gbm_walk_forward(m, h):
    salida = []
    for ini, fin in BLOQUES:
        t = time.time()
        tr = lab11.indices_entrenamiento(m, h, ini)
        te = np.where((m.fecha >= np.datetime64(ini)) & (m.fecha <= np.datetime64(fin)))[0]
        p = lab11.entrenar_gbm(m.rasgos[tr], m.etiqueta[h][tr]).predict_proba(m.rasgos[te])[:, 1]
        salida.append(pd.DataFrame({"fecha": m.fecha[te], "activo": m.activo[te], "sigma": m.sigma[te],
                                    "futuro": m.futuro[h][te], "bloque": str(ini.year), "GBM": p}))
        print(f"  h={h} bloque {ini.year}: {len(tr)} de entrenamiento, {time.time() - t:.0f} s", flush=True)
    pr = pd.concat(salida, ignore_index=True)
    pr["AZAR"] = np.random.default_rng(lab11.SEMILLA + h).uniform(0, 1, len(pr))
    return pr


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    assert max(b[1] for b in BLOQUES) <= pd.Timestamp("2024-12-31"), "prueba final sellada"
    r, clase, costo = lab11.panel_diario()
    f = french.leer("F-F_Research_Data_Factors_daily_CSV.zip", None)
    m = lab11.muestras(r, clase, horizontes=HORIZONTES)
    prs = {h: gbm_walk_forward(m, h) for h in HORIZONTES}
    t = evaluar(r, costo, f["RF"], f["Mkt-RF"], prs, ["GBM", "AZAR"])
    pasa = bool(t.at["GBM_h5", "p bruto"] < 0.05 and t.at["GBM_h5", "neto anual %"] > 0)
    # Por bloque (descriptivo): neto anual de GBM_h5 frente al mercado.
    c = lab11.rendimiento(lab11.posiciones(prs[5], "GBM", 5), r, costo, 5, f["RF"])
    mk = f["Mkt-RF"]
    por_bloque = pd.DataFrame({
        str(ini.year): {"GBM_h5 neto anual %": 25200 * c.loc[ini:fin, "neto"].mean(),
                        "GBM_h5 Sharpe": np.sqrt(252) * c.loc[ini:fin, "neto"].mean() / c.loc[ini:fin, "neto"].std(),
                        "mercado anual %": 25200 * mk.loc[ini:fin].mean(),
                        "mercado Sharpe": np.sqrt(252) * mk.loc[ini:fin].mean() / mk.loc[ini:fin].std()}
        for ini, fin in BLOQUES}).T
    texto = ["# LAB-12 · resultados", "", "Generado por `herramientas/lab12.py` con el protocolo de la etiqueta `LAB-12`.",
             "", "## Réplica 2010–2024 (contraste único: GBM_h5; el resto es descriptivo)", "", md(t), "",
             f"GBM_h5 {'PASA' if pasa else 'NO pasa'} (p bruto unilateral < 0,05 y neto > 0).", "",
             "### Por bloque (descriptivo)", "", md(por_bloque), ""]
    (RAIZ / "investigacion" / "LAB12_resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
