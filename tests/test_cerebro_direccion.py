import json
from pathlib import Path

import pandas as pd
import pytest

from herramientas import cerebro_direccion as cli
from probable import direccion, intradia


def hora(h):
    return pd.Timestamp("2026-12-14 " + h, tz=intradia.ZONA)


def entradas(tmp_path):
    barra = {"activo": "SPY", "p05": -0.01, "p95": 0.01}
    velas = [barra | {"inicio": hora(t).isoformat(), "cierre": 100 + i}
             for i, t in enumerate(["09:30", "09:45"])]
    ruta = tmp_path / "diario.jsonl"
    ruta.write_text("".join(json.dumps(x) + "\n" for x in velas), encoding="utf-8")
    return ruta, tmp_path / "votos.jsonl"


def test_abstenciones_persistentes_reinicio_y_otro_autor(tmp_path, monkeypatch):
    entrada, votos = entradas(tmp_path)
    original = entrada.read_bytes()
    monkeypatch.setattr(cli, "_ahora", lambda: hora("10:22"))
    previo = cli.ejecutar(entrada, votos)
    assert previo["propuestas"][0]["dir"] == 0
    assert previo["entrega"]["abstenciones_propuestas"] == 1
    assert not votos.exists()
    ajeno = json.dumps({"autor": "claude", "activo": "SPY", "inicio": str(hora("09:45")),
                        "hecho_en": str(hora("10:21")), "dir": -1})
    votos.write_text(ajeno, encoding="utf-8")
    assert cli.ejecutar(entrada, votos, True)["registradas"] == 1
    guardado = votos.read_bytes()
    assert guardado.startswith(ajeno.encode() + b"\n")
    segunda = cli.ejecutar(entrada, votos, True)
    assert segunda["registradas"] == 0 and segunda["propuestas"] == []
    assert segunda["entrega"]["con_voto_previo"] == ["SPY"]
    assert segunda["historial"]["SPY"]["sin_calificar"] == 1
    assert guardado == votos.read_bytes() and original == entrada.read_bytes()
    assert not list(tmp_path.glob("*.lock"))


def test_distingue_falta_de_vela_de_abstencion_y_plazo_vencido(tmp_path, monkeypatch):
    entrada, votos = entradas(tmp_path)
    barras = cli._leer(entrada)
    monkeypatch.setattr(cli, "_ahora", lambda: hora("10:23"))
    assert cli._examinar(barras[:1], [])["entrega"]["estado"] == "sin vela de decisión"
    assert cli._examinar(barras[1:], [])["entrega"]["sin_contexto_valido"] == ["SPY"]
    monkeypatch.setattr(cli, "_ahora", lambda: hora("10:35"))
    r = cli.ejecutar(entrada, votos, True)
    assert not votos.exists() and not r["propuestas"]
    assert r["entrega"]["estado"] == "pendiente de cierre"
    assert pd.Timestamp(r["entrega"]["cierre"]) == hora("11:00")
    monkeypatch.setattr(cli, "_ahora", lambda: hora("14:35"))
    assert cli.ejecutar(entrada, votos)["entrega"]["estado"] == "plazos de hoy vencidos"


def test_no_retrofecha_si_vence_durante_el_calculo(tmp_path, monkeypatch):
    entrada, votos = entradas(tmp_path)
    reloj = iter([hora("10:29"), hora("10:31")])
    monkeypatch.setattr(cli, "_ahora", lambda: next(reloj))
    with pytest.raises(ValueError, match="plazo"):
        cli.ejecutar(entrada, votos, True)
    assert not votos.exists() and not list(tmp_path.glob("*.lock"))


def test_no_toca_destinos_ajenos_ni_concurrentes(tmp_path):
    entrada, votos = entradas(tmp_path)
    with pytest.raises(ValueError, match="entrada"):
        cli.ejecutar(entrada, entrada, True)
    votos.write_bytes(b'{"otro": 1}')
    with pytest.raises(ValueError, match="archivo"):
        cli.ejecutar(entrada, votos, True)
    lock = Path(str(votos) + ".lock")
    lock.touch()
    with pytest.raises(FileExistsError):
        cli.ejecutar(entrada, votos, True)
    assert lock.exists() and votos.read_bytes() == b'{"otro": 1}'


def test_autocritica_puntua_todo_y_advierte_si_acertar_no_alcanza():
    p = direccion.Modelo().predecir(1, 0.5, 0.001)
    filas = [{"prediccion": p | {"dir": 1}, "retorno": r, "aprende": False}
             for r in [0.002, 0.002, 0.002, -0.02]]
    filas.append({"prediccion": p, "retorno": 0.02, "aprende": True})
    filas.append({"prediccion": p, "retorno": None, "aprende": False})
    e = cli.evaluar(filas, dos_horas=True)
    assert e["acierto_votos"] == 0.75 and e["cobertura"] == 0.8
    assert e["evaluadas"] == 5 and e["aprendidas"] == 1
    assert e["brier"]["p_sube"] == 0.25 and len(e["controles_no_superados"]) == 3
    c = e["contraste_descriptivo"]
    assert c["neto_pb"] == pytest.approx(-45)
    assert c["peor_voto_neto_pb"] == pytest.approx(-210)
    assert c["sobre_deriva_pb"] == 0 and "mayoría" in c["avisos"][0]
    assert "contraste_descriptivo" not in cli.evaluar(filas)


def test_diaria_panel_verificado_desde_jsonl(tmp_path, monkeypatch, capsys):
    datos = [{"fecha": f"2026-12-{dia}", "activo": "SPY", "h": h, "cierre": 100 + dia,
              "tamano": 0.5, "p_sube": 0.51, "resultado": {"r": -1}}
             for dia in range(14, 19) for h in [1, 2, 5]]
    ruta = tmp_path / "pronosticos.jsonl"
    ruta.write_text("".join(json.dumps(x) + "\n" for x in datos), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["cerebro_direccion", "diaria", "--diario", str(ruta)])
    cli.main()
    r = json.loads(capsys.readouterr().out)
    assert [s["evaluadas"] for s in r["series"]] == [3, 1, 0]
    assert set(r["cuentas_spy"]) == {"2", "5"}
    assert r["cuentas_spy"]["2"]["base"] == r["cuentas_spy"]["2"]["sombra"]
    datos[0]["cierre"] = 200
    with pytest.raises(ValueError, match="contradictorios"):
        cli.diaria(datos)


def test_sin_anexo_accionable_si_el_vix_va_atrasado_o_cambian_los_cierres():
    cierres = pd.DataFrame({"SPY": [100, 101, 102]}, index=pd.bdate_range("2026-12-14", periods=3))
    diario = [{"fecha": "2026-12-15", "activo": "SPY", "cierre": 101,
               "h": 1, "tamano": 0.6, "p_sube": 0.5, "resultado": {"r": 0.25}}]
    assert "sincronizado" in cli.nota_diaria(diario, cierres)
    assert "P(sube)" in cli.nota_diaria(diario, cierres.iloc[:2])
    diario[0]["cierre"] = 103
    assert "suspendida" in cli.nota_diaria(diario, cierres.iloc[:2])


def test_inicios_distintos_por_volatilidad_propia_sin_imputar_huecos():
    datos = [{"fecha": f"2026-12-{dia}", "activo": activo, "h": 1, "cierre": dia,
              "tamano": 0.2, "p_sube": 0.5}
             for activo, desde in (("SPY", 14), ("GLD", 16)) for dia in range(desde, 19)]
    r = cli.diaria(datos)
    assert {s["activo"]: s["evaluadas"] for s in r["series"]} == {"SPY": 3, "GLD": 1}
    assert not cli.diaria(datos[:-1])["series"][0]["al_dia"]
    with pytest.raises(ValueError, match="sesiones NYSE"):
        cli.diaria(datos[:-2] + datos[-1:])
