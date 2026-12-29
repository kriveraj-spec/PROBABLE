import json
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from herramientas import dibujar
from probable import dibujante as db
from probable import ojos
from tests.test_ojos import barras


def calibracion() -> dict:
    voc = db.vocabulario(np.cumsum(np.random.default_rng(0).normal(0, 26**-0.5, (2000, 26)), axis=1).astype(np.float32), 1)
    rng = np.random.default_rng(1)

    def red(n):
        return {"mu": [0.0] * n, "sd": [1.0] * n, "w": [rng.normal(0, 0.05, (n, db.DIBUJOS)).tolist()], "b": [[0.0] * db.DIBUJOS]}
    plazo = {"redes": {"riesgo": red(len(db.AGITACION)), "lineal": red(len(db.RASGOS)), "red": red(len(db.RASGOS))}, "lazo": {"A1": 0.5},
             "frenos": {"riesgo": 0.5, "lineal": 0.5, "red": 0.5}, "frecuencia": {f"|{k}": [1 / db.DIBUJOS] * db.DIBUJOS for k in db.HORAS},
             "aprendiz": {"expertos": ["frecuencia", "riesgo", "lineal", "red", "parecidos"], "w": [0.2] * 5, "b": [0.0] * db.DIBUJOS, "tam": {},
                          "rum": {}, "paso": 0.03, "olvido": 0.01}}
    paneles = [ojos.panel(barras(120, 3), "SPY")]
    return {"version": "prueba", "perfil": ojos.perfil(paneles, "2030-01-01").tolist(),
            "plazos": {"dia": {**plazo, "vocabulario": voc.tolist()}, "semana": {**plazo, "vocabulario": voc[:, :20].tolist()}}}


@pytest.fixture
def vivo(tmp_path, monkeypatch):
    (tmp_path / "c.json").write_text(json.dumps(calibracion()), encoding="utf-8")
    monkeypatch.setattr(dibujar, "CALIBRACION", tmp_path / "c.json")
    monkeypatch.setattr(dibujar, "SALIDA", tmp_path / "d")
    monkeypatch.setattr(dibujar, "INFORME", tmp_path / "i.md")
    b = pd.concat([barras(230, i, "2026-01-02").assign(symbol=a) for i, a in enumerate(["SPY", "A1"])])

    def bajar(marco, inicio, fin):
        return b[(b.timestamp >= pd.Timestamp(inicio)) & (b.timestamp <= pd.Timestamp(fin))]
    return tmp_path, b, lambda cuando: dibujar.correr(datetime.fromisoformat(cuando + ":00+00:00"), bajar)


def test_dibuja_antes_y_califica_despues(vivo):
    carpeta, b, correr = vivo
    r = correr("2026-10-05T14:47")  # 10:47 de Nueva York: toca el momento de las 10:30
    assert {x["id"] for x in r["previsiones"]} == {"SPY-dia-2026-10-05-3", "A1-dia-2026-10-05-3"}
    x = r["previsiones"][0]
    assert x["creado"] < x["horas"][1] and x["vence"].startswith("2026-10-06T14:30") and len(x["horas"]) == 26 and x["porque"]
    assert all(len(d["camino_pct"]) == 26 for d in x["dibujos"])
    assert correr("2026-10-05T14:55") is None  # no se repite
    assert correr("2026-10-05T16:20") is None  # tarde para el de las 10:30 y pronto para el de las 12:30
    correr("2026-10-05T20:20")
    antes = json.loads((carpeta / "d" / "aprendiz.json").read_text())["dia"]["b"]
    r = correr("2026-10-06T20:20")
    notas = {x["id"]: x for x in r["ultimas_notas"]}
    assert set(notas) == {f"{a}-dia-2026-10-05-{k}" for a in ("SPY", "A1") for k in (3, 25)}
    n = notas["A1-dia-2026-10-05-25"]
    c = b.loc[b.symbol == "A1"].assign(f=lambda s: s.timestamp.dt.date.astype(str)).groupby("f").close
    assert n["real_pct"][-1] == pytest.approx(100 * (c.last()["2026-10-06"] / c.last()["2026-10-05"] - 1), abs=0.06 * x["normal_pct"] * 3)
    assert n["acerto"] == (n["parecido"] >= db.PARECIDO) and (n["causa"] is None) == n["acerto"]
    estado = json.loads((carpeta / "d" / "aprendiz.json").read_text())["dia"]
    assert estado["b"] != antes and estado["hasta"] == "2026-10-06"
    assert "Cómo le va" in (carpeta / "i.md").read_text(encoding="utf-8")
    assert correr("2026-10-06T20:40") is None  # nada se califica ni corrige dos veces


def test_no_dibuja_si_la_sesion_siguiente_es_corta(vivo):
    r = vivo[2]("2026-11-25T21:20")  # miércoles antes de Acción de Gracias: el viernes cierra a la una
    assert r is None or not r["previsiones"]


def test_el_olvido_del_laboratorio_se_conserva():
    c = calibracion()["plazos"]["dia"]
    ap = dibujar.cargar_aprendiz(c, None)
    assert ap.w[1] == pytest.approx(0.4)  # el peso de los gráficos parecidos pasa a la base de riesgo
    otra = dibujar.cargar_aprendiz(c, dibujar.foto(ap, "2026-10-06"))
    np.testing.assert_allclose(otra.w, ap.w)


def test_el_dibujo_del_cierre_vale_hasta_la_sesion_siguiente(vivo):
    _, _, correr = vivo
    assert len(correr("2026-10-05T23:15")["previsiones"]) and correr("2026-10-05T23:40") is None
    assert {x["k"] for x in correr("2026-10-06T14:47")["previsiones"] if x["plazo"] == "dia"} == {3}
