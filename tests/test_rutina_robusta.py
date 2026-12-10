import pytest

from herramientas import red, rutina


def test_reintenta_fallos_de_red_pero_no_datos_invalidos():
    llamadas = []

    def falla_dos_veces():
        llamadas.append(1)
        if len(llamadas) < 3:
            raise ConnectionError("sin red")
        return "ok"

    assert red.reintentar(falla_dos_veces, dormir=lambda s: None) == "ok" and len(llamadas) == 3

    def vacio():
        llamadas.append(1)
        raise ValueError("descarga vacía")

    n = len(llamadas)
    with pytest.raises(ValueError):
        red.reintentar(vacio, dormir=lambda s: None)
    assert len(llamadas) == n + 1
    with pytest.raises(ConnectionError):
        red.reintentar(lambda: (_ for _ in ()).throw(ConnectionError("x")), intentos=2, dormir=lambda s: None)


def test_un_paso_que_falla_no_detiene_la_rutina(monkeypatch, tmp_path):
    hechos = []

    def falso(nombre):
        def main():
            hechos.append(nombre)
            if nombre == "vigilar_tom":
                raise ValueError("descarga vacía")
        return main

    monkeypatch.setattr(rutina, "_modulo", falso)
    monkeypatch.setattr(rutina, "traer_nube", lambda: hechos.append("traer_nube"))
    monkeypatch.setattr(rutina, "auditar", lambda base: None)
    monkeypatch.setattr(rutina.panel, "generar", lambda r: "<html></html>")
    monkeypatch.setattr(rutina.panel, "SALIDA", tmp_path / "panel.html")
    monkeypatch.setattr(rutina, "FALLOS", tmp_path / "fallos.log")
    monkeypatch.setattr(rutina.importlib, "import_module", lambda n: type("M", (), {"main": staticmethod(lambda *a: hechos.append("cuenta_paper") if a else None),
                                                                                          "todas": staticmethod(lambda: hechos.append("fichas"))}))
    fallos = rutina.ejecutar(tom=True)
    assert hechos == ["traer_nube", "vigilar_tom", "vigilar_lab14", "pronostico_diario", "cuenta_simulada", "intradia_vivo",
                      "vigilar_reportes", "fichas", "cuenta_paper", "revision_mensual"]
    assert len(fallos) == 1 and "vigilar_tom" in fallos[0]
    assert "descarga vacía" in (tmp_path / "fallos.log").read_text(encoding="utf-8")
    assert (tmp_path / "panel.html").exists()


def test_traer_nube_copia_el_estado(monkeypatch, tmp_path):
    import subprocess

    def git(cwd, *a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True)

    remoto, nube, local = tmp_path / "remoto.git", tmp_path / "nube", tmp_path / "local"
    git(tmp_path, "init", "-q", "--bare", str(remoto))
    (nube / "salidas").mkdir(parents=True)
    (nube / "salidas" / "pronosticos.jsonl").write_text('{"a": 1}\n', encoding="utf-8")
    (nube / "otra.txt").write_text("no se copia", encoding="utf-8")
    git(tmp_path, "init", "-q", "-b", "estado-paper", str(nube))
    git(nube, "add", "-A")
    git(nube, "commit", "-qm", "estado")
    git(nube, "push", "-q", str(remoto), "estado-paper")
    git(tmp_path, "init", "-q", str(local))
    git(local, "remote", "add", "origin", str(remoto))
    from herramientas import cuenta_paper
    monkeypatch.setattr(cuenta_paper, "nube_activa", lambda: True)
    assert rutina.traer_nube(local) == 1
    assert (local / "salidas" / "pronosticos.jsonl").read_text(encoding="utf-8") == '{"a": 1}\n'
    assert not (local / "otra.txt").exists()
    monkeypatch.setattr(cuenta_paper, "nube_activa", lambda: False)
    assert rutina.traer_nube(local) == 0
