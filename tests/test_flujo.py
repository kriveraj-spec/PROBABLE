"""El hilo: cada resultado deja la pregunta que toca, sin mirar el examen, sin pruebas de más y sin engañarse con el azar."""

import json
from dataclasses import asdict
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from probable import experimentador as ex
from probable import flujo

E = ex.Espec("fin_mes", "SPY", 0, 1, "largo")
BASE = {"n": 60, "media_pb": 10.0, "p": 0.03, "mitades": [9.0, 11.0], "costo_pb": 4.0, "pasa": False, "acierto": 0.6, "acierto_base": 0.5}


def test_pregunta_por_lo_que_fallo():
    q = lambda **c: flujo.preguntar(E, BASE | c)
    assert all(x.desfase != E.desfase for x in q()[2]) and "antes o después" in q()[0]
    assert all(x.dias > E.dias for x in q(media_pb=-2.0)[2]) and "costo" in q(media_pb=-2.0)[0]
    assert all(x.filtro != "ninguno" for x in q(mitades=[-3.0, 20.0])[2]) and "segunda mitad" in q(mitades=[-3.0, 20.0])[0]
    assert {x.activo for x in q(pasa=True)[2]} == {"DIA", "QQQ", "IWM"}
    assert "12 veces" in q(n=12)[0]
    reves = q(p=0.995, media_pb=-20.0)[2]
    assert reves and all(x.modo == "corto" and x.activo != "SPY" for x in reves)  # el revés no se prueba con los mismos datos
    assert q(p=0.4) is None and q(n=3) is None


def _reg(e, d, **mas):
    return {"id": e.id, "espec": asdict(e), "descripcion": e.describir(), "preregistrado": "2026-12-29T00:00:00+00:00", "diseno": d, **mas}


def test_el_examen_no_decide_la_pregunta():
    colas = []
    for v in ("PASA (candidata, sin adoptar)", "pasó el diseño, no la verificación"):
        est = ex.estado_vacio()
        flujo.seguir(est, [_reg(E, BASE | {"pasa": True}, veredicto=v, verificacion={"p": 0.5})], ["SPY", "DIA", "QQQ", "IWM"])
        colas.append(est["flujo"]["cola"])
    assert colas[0] == colas[1] and len(colas[0]) == 1


def test_un_hilo_contesta_sigue_y_termina():
    est, activos, reg = ex.estado_vacio(), ["SPY", "DIA", "QQQ", "IWM"], _reg(E, BASE)
    for paso in range(1, flujo.HONDO + 2):
        est["probados"].append(reg["id"])
        flujo.seguir(est, [reg], activos)
        t = flujo.tomar(est, 5, "2026-12-29T01:00:00+00:00", 1)
        if paso > flujo.HONDO:
            assert t == []  # se acaba aunque siga pareciendo bueno
            break
        assert len(t) == 1 and t[0]["flujo"]["nivel"] == paso and t[0]["flujo"]["raiz"] == E.id and t[0]["id"] not in est["probados"]
        otro = {"media_pb": -2.0} if paso % 2 else {"mitades": [-3.0, 20.0]}
        reg = t[0] | {"diseno": BASE | otro}
    f = est["flujo"]
    assert len(f["hilos"]) == flujo.HONDO and not f["hilos"][-1]["sigue"] and "Fin de este hilo" in flujo.informe(f, "hoy")
    assert "Respuesta:" in flujo.contar(f)[0] and json.loads(json.dumps(est)) == est


def _azar(semilla: int) -> ex.Mercado:
    rng = np.random.default_rng(semilla)
    ses = [d.date() for d in pd.bdate_range("2015-01-02", "2024-12-31")]
    a = ["SPY", "DIA", "QQQ", "IWM", "TLT", "IEF", "XLK", "SMH"]
    r = 0.01 * (0.6 * rng.normal(size=(len(ses), 1)) + 0.8 * rng.normal(size=(len(ses), len(a))))
    return ex.Mercado(pd.DataFrame(100 * np.exp(np.cumsum(r, 0)), index=ses, columns=a), dict.fromkeys(a, 2e-4))


def test_corre_solo_sin_gastar_de_mas_ni_enganarse():
    m, est, hechas = _azar(3), ex.estado_vacio(), 0
    activos = list(m.cierres.columns)
    for k in range(4):
        tanda = ex.preregistrar(activos, est, 30, datetime(2026, 12, 29, k, tzinfo=UTC), 10 * k)
        for v in range(flujo.VUELTAS + 1):
            out, est = ex.probar(m, est, tanda, 10 * k + v)
            flujo.seguir(est, out, activos)
            hechas += len(out)
            tanda = flujo.tomar(est, 4, "2026-12-29T01:00:00+00:00", 10 * k + v + 1)
    assert len(set(est["probados"])) == hechas <= 4 * (30 + flujo.VUELTAS * 4) and est["flujo"]["hechas"] > 0
    assert est["lord"]["rechazos"] == []


def test_la_herramienta_respeta_el_tamano_de_la_tanda(tmp_path, monkeypatch):
    from herramientas import experimentador as h
    monkeypatch.setattr(h, "RAIZ", tmp_path)
    for n in ("ESTADO", "PREREG", "LIBRO"):
        monkeypatch.setattr(h, n, tmp_path / "salidas" / getattr(h, n).name)
    monkeypatch.setattr(h, "_objetar", lambda: None)
    ahora = datetime(2026, 12, 29, tzinfo=UTC)
    assert len(h.preregistrar(100, ahora)) == 70
    est = ex.estado_vacio()
    est["flujo"] = {"cola": [{"id": f"X-{i}", "espec": asdict(E), "pregunta": "¿?", "de": "a", "de_que": "b", "raiz": f"r{i}", "nivel": 1, "fuerza": 1.0}
                             for i in range(40)]}
    h.ESTADO.write_text(json.dumps(est), encoding="utf-8")
    assert [len(h.seguir(ahora)) for _ in range(5)] == [6, 6, 6, 6, 6]
    assert json.loads(h.PREREG.read_text(encoding="utf-8"))["presupuesto"] == 70


def test_las_vueltas_del_flujo_son_las_del_codigo():
    from pathlib import Path
    yml = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "experimentador.yml").read_text(encoding="utf-8")
    assert f"for v in {' '.join(str(i + 1) for i in range(flujo.VUELTAS))}; do" in yml


def test_la_mente_cuenta_su_hilo():
    from probable import mente
    for q in ("¿en qué estás pensando?", "sigue el hilo", "¿qué quieres averiguar?"):
        assert mente.intencion(q) == "hilo", q
    f = {"cola": [], "hechas": 1, "hilos": [{"de": "A", "pregunta": "¿por qué?", "probe": "B", "respuesta": "no", "sigue": False}]}
    assert "Probé «B»" in str(mente.responder(mente.Saber(hilo=f), "¿en qué estás pensando?", datetime(2026, 12, 29, tzinfo=UTC)))
