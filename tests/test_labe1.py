import io
import json
import zipfile

import numpy as np
import pandas as pd

from herramientas import labe1


def _datos(carpeta, efecto):
    carpeta.mkdir()
    ses = pd.bdate_range("1993-01-04", "2016-03-31")
    rng = np.random.default_rng(5)
    fechas = set(pd.to_datetime(json.loads((labe1.RAIZ / "calibraciones" / "empleo_1994_2015.json")
                                           .read_text(encoding="utf-8"))["empleo"]))
    r = rng.normal(0.04, 1.0, len(ses)) + np.array([100 * efecto if d in fechas else 0.0 for d in ses])
    filas = "\n".join(f"{d:%Y%m%d},{x - 0.01:.4f},0.1,0.1,0.01" for d, x in zip(ses, r, strict=True))
    texto = f"Encabezado\n\n,Mkt-RF,SMB,HML,RF\n{filas}\n\n Copyright\n"
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("F-F_Research_Data_Factors_daily.CSV", texto)
    (carpeta / "french_diario.zip").write_bytes(b.getvalue())
    y = 4 + np.cumsum(rng.normal(0, 0.05, len(ses)))
    for anio in range(1993, 2016):
        k = ses.year == anio
        pd.DataFrame({"Date": ses[k].strftime("%m/%d/%Y")[::-1], "10 Yr": y[k][::-1]}).to_csv(
            carpeta / f"tesoro_{anio}.csv", index=False)
    return carpeta


def test_bono_par_rinde_el_cupon_si_la_tasa_no_cambia():
    s = labe1.bono_par(pd.Series([0.05] * 253, index=pd.bdate_range("2000-01-03", periods=253)))
    assert abs(s.iloc[-1] / s.iloc[0] - (1 + 0.05 / 252) ** 252) < 1e-9


def test_pista_plantada_pasa_y_el_ruido_no(tmp_path):
    r = labe1.estudio(labe1.mercado(_datos(tmp_path / "a", 0.012)))
    assert r["h1_pasa"] and r["robusta"] and r["eventos"] == 262
    assert max(r["anios"]) == "2015"
    r = labe1.estudio(labe1.mercado(_datos(tmp_path / "b", 0.0)))
    assert not r["robusta"]
    assert "LAB-E1" in labe1.informe(r)


def test_labe2_usa_las_fechas_del_ipc(tmp_path):
    from herramientas import labe2
    r = labe2.estudio(labe1.mercado(_datos(tmp_path / "c", 0.0)))
    assert r["eventos"] == 263 and not r["robusta"] and "LAB-E2" in labe2.informe(r)
