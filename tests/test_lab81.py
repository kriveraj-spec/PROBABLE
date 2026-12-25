import io
import zipfile
from datetime import date

import numpy as np
import pandas as pd

from herramientas import lab81


def _zip() -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("SUBMISSION.tsv", "ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERTRADINGSYMBOL\n"
                   "a1\t05-JAN-2016\t4\tabc\na2\t06-JAN-2016\t4\tXYZ\na3\t07-JAN-2016\t3\tQQQ\n")
        z.writestr("REPORTINGOWNER.tsv", "ACCESSION_NUMBER\tRPTOWNER_RELATIONSHIP\n"
                   "a1\tDirector\na2\tTenPercentOwner\na3\tOfficer\n")
        z.writestr("NONDERIV_TRANS.tsv", "ACCESSION_NUMBER\tTRANS_CODE\tTRANS_ACQUIRED_DISP_CD\tTRANS_SHARES\tTRANS_PRICEPERSHARE\n"
                   "a1\tP\tA\t1000\t30\na1\tS\tD\t500\t30\na2\tP\tA\t9000\t10\na3\tP\tA\t10\t10\n")
    return b.getvalue()


def test_solo_compras_en_bolsa_de_directivos_en_formulario_4():
    c = lab81.compras_trimestre(_zip())
    assert list(c.simbolo) == ["ABC"] and c.valor.iloc[0] == 30_000 and c.presentado.iloc[0] == date(2016, 1, 5)


def _mercado(n=300, efecto=0.0):
    fechas = [d.date() for d in pd.bdate_range("2016-01-04", periods=n)]
    rng = np.random.default_rng(1)
    simbolos = ["SPY", *[f"S{i}" for i in range(30)]]
    c = pd.DataFrame(50 * np.exp(np.cumsum(rng.normal(0, 0.01, (n, len(simbolos))), 0)), index=fechas, columns=simbolos)
    o = c.shift(1).fillna(c)
    v = pd.DataFrame(1e6, index=fechas, columns=simbolos)
    e = pd.DataFrame({"simbolo": [f"S{i % 30}" for i in range(60)], "presentado": [fechas[40 + 3 * i] for i in range(60)],
                      "valor": 1e5})
    if efecto:
        for f in e.itertuples():
            i = fechas.index(f.presentado) + 1
            c.loc[c.index[i:], f.simbolo] *= 1 + efecto
    return e, o, c, v


def test_detecta_un_efecto_plantado_y_entra_despues_de_presentar():
    e, o, c, v = _mercado(efecto=0.05)
    t = lab81.medir_eventos(e, o, c, v, 5)
    assert len(t) == 60 and (t.neto_control.mean() > 0.01)
    assert all(d > p for d, p in zip(t.entrada, e.presentado, strict=True))


def test_sin_efecto_no_inventa_ventaja():
    e, o, c, v = _mercado()
    t = lab81.medir_eventos(e, o, c, v, 5)
    assert abs(t.neto_control.mean() + lab81.COSTO) < 0.01
