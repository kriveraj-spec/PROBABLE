"""Pruebas con cierres inventados para el simulador, sin acceso a los diarios privados."""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from herramientas import sala_riesgo as sala
from herramientas.auditar_lab1 import guardar
from probable.diario_experimentos import huella
from probable.memoria_f1 import calendario, memoria
from probable.revision_rango import revisar


def filas(n=65):
    return [
        {
            "dia": str(date(2019, 1, 1) + timedelta(days=i)),
            "reciente": 0.18,
            "acumulada": 0.13,
            "fallos": i % 9,
            "ventanas": 18,
        }
        for i in range(n)
    ]


def test_una_apertura_no_depende_de_su_cierre_ni_del_futuro():
    datos = filas()
    antes = sala.secuencia(datos)
    for f in datos[45:]:
        f["fallos"] = 18
    despues = sala.secuencia(datos)
    assert antes["aperturas"][:46] == despues["aperturas"][:46]
    assert antes["aperturas"][46] != despues["aperturas"][46]
    assert despues["cierres"][45] == 18
    assert antes["aperturas"][0]["dn"] is None
    assert antes["aperturas"][39]["bloques"] == 0
    assert antes["aperturas"][40]["bloques"] == 21
    assert antes["aperturas"][-1]["da"] == revisar(filas(64))["delta_brier"]["acumulada"]
    assert antes["aperturas"][-1]["da20"] == revisar(filas(64)[-20:])["delta_brier"]["acumulada"]


def test_integracion_diario_informe_html_y_limite(tmp_path, monkeypatch):
    ruta, informe = tmp_path / "prueba.sqlite", tmp_path / "informe.json"
    dias = dict(list(calendario().items())[:45])
    monkeypatch.setattr(sala, "calendario", lambda: dias)
    with memoria(ruta, "DIA", "ejemplo") as m:
        for i, (dia, (_, fin, v)) in enumerate(dias.items()):
            m.abrir(dia)
            m.cerrar(dia, i % 8, v, fin)
        t = revisar(sala.historia(m))
        resultado = {
            "activos": {
                "DIA": {
                    "version": "ejemplo",
                    "sha_diario": m.huella_diario(),
                    "ventanas": t["ventanas"],
                    "total": {
                        "brier": t["brier"],
                        "cautelas": t["por_estado"]["cautela"]["sesiones"],
                    },
                }
            }
        }
    guardar(informe, {"resultado": resultado, "sha_resultado": huella(resultado)})
    panel, resumen = sala.construir(ruta, informe)
    assert resumen["activos"]["DIA"] == t
    assert len(panel["excluidos"]) == 15
    assert sala.construir(ruta, informe, False)[1] == resumen
    texto = sala.renderizar(panel)
    assert "__DATOS_F1__" not in texto and "https://" not in texto
    datos = json.loads(texto.split('id="data">')[1].split("</script>")[0])
    assert datos == panel
    assert "sha_diario" not in texto and "ejemplo" not in texto
    assert panel["sesiones"][0]["hora"] == "09:30"
    assert panel["series"]["DIA"]["aperturas"][0]["p"] == 0.1
    with memoria(ruta, "DIA", "ejemplo") as m:
        m.abrir(list(calendario())[45])
    with pytest.raises(ValueError, match="no corresponde"):
        sala.construir(ruta, informe)


def test_el_diario_debe_cubrir_el_calendario(tmp_path):
    with (
        memoria(tmp_path / "prueba.sqlite", "SPY", "v1") as m,
        pytest.raises(ValueError, match="calendario"),
    ):
        m.abrir("2018-01-02")
        sala.historia(m)


def test_no_exporta_html_de_sesiones_fuera_de_salidas(tmp_path, monkeypatch):
    archivo = tmp_path / "privado.html"
    monkeypatch.setattr("sys.argv", ["sala", "--salida", str(archivo)])
    with pytest.raises(SystemExit):
        sala.main()
    assert not archivo.exists()


def test_datos_no_cierran_el_script_ni_admiten_nan():
    assert "</script><b>" not in sala.renderizar({"x": "</script><b>"})
    with pytest.raises(ValueError):
        sala.renderizar({"x": float("nan")})


def test_relevo_agregado_y_coherente():
    ruta = Path(__file__).resolve().parents[1] / "coordinacion"
    detalle = json.loads((ruta / "Revision_F1.json").read_text(encoding="utf-8"))
    anterior = json.loads((ruta / "F1_16.json").read_text(encoding="utf-8"))
    huecos = json.loads((ruta / "Huecos_SIP.json").read_text(encoding="utf-8"))
    assert detalle.pop("sha_revision") == huella(detalle)
    assert huecos.pop("sha256_informe") == huella(huecos)
    assert detalle["sha_resultado_f1"] == anterior["sha_resultado"]
    assert set(detalle["activos"]) == set(anterior["resultado"]["activos"])
    assert set(huecos["activos"]) == set(sala.UNIVERSO)
    for a, datos in huecos["activos"].items():
        assert datos["estado_a1"] == anterior["protocolo"]["control"][a]["estado"]
        if a in detalle["excluidos"]:
            assert datos["faltantes"] > 0
            continue
        r = detalle["activos"][a]
        assert r["sesiones"] == 1008 and r["ventanas"] == 18036
        assert r["sin_bloque"]["bloques"] == 989
        assert r["brier"] == pytest.approx(anterior["resultado"]["activos"][a]["total"]["brier"])
        assert r["por_estado"]["calentamiento"]["sesiones"] == 20
