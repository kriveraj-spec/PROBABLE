from datetime import UTC, datetime

from probable import experimentador as ex
from probable import libro_mente as lm

AHORA = datetime(2027, 1, 4, 9, 3, tzinfo=UTC)
E = ex.Espec("empleo", "DIA", 0, 1, "vs_TLT", "tend_arriba")
OTRA = ex.Espec("opex", "QQQ", 1, 2, "corto")


def _anotada(e=E, entrada="2027-01-07", salida="2027-01-08"):
    return {"tipo": "anotada", "clave": f"{e.id}@{salida}", "id": e.id, "nivel": "prometedora",
            "descripcion": e.describir(), "entrada": entrada, "salida": salida,
            "registrada": AHORA.isoformat()}


def test_promueve_con_sus_reglas_y_solo_opera_lo_promovido():
    est = lm.estado_vacio(AHORA)
    rob = {E.id: {"a_favor": 9, "anios": {str(y): {} for y in range(2016, 2025)}},
           OTRA.id: {"a_favor": 4, "anios": {str(y): {} for y in range(2016, 2025)}}}
    ev = lm.revisar_ideas(est, [(E, "prometedora"), (OTRA, "prometedora")], {}, rob, AHORA)
    assert [e["id"] for e in ev] == [E.id]  # la otra gana solo 4 de 9 años: no la promueve
    assert "9 de 9 años" in ev[0]["motivo"]
    ordenes = lm.decidir(est, [_anotada(), _anotada(OTRA)], AHORA)
    assert len(ordenes) == 1 and ordenes[0]["tamano_usd"] == 1000.0
    assert "Me comprometo" in ordenes[0]["compromiso"] and "2027-01-07" in ordenes[0]["compromiso"]
    # una vez pasada la hora de entrada ya no se compromete (nada de decidir después de ver)
    tarde = datetime(2027, 1, 7, 21, 0, tzinfo=UTC)
    assert lm.decidir(lm.estado_vacio(AHORA) | {"ideas": est["ideas"]}, [_anotada()], tarde) == []


def test_cierra_ajusta_y_se_alimenta():
    est = lm.estado_vacio(AHORA)
    lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
    o = lm.decidir(est, [_anotada()], AHORA)[0]
    c = lm.cerrar(est, {o["clave"]: {"resultado": "acierto", "neto_pb": 50.0}}, AHORA)
    assert c[0]["pnl_usd"] == 5.0 and est["valor"] == 10005.0 and not est["abiertas"]
    d = lm.alimentar(est, [{"resultado": "acierto"}, {"resultado": "fallo"}, {"resultado": "acierto"}], c)
    assert d == 7 and est["energia"] == 57 and lm.presupuesto(est) == 214
    previos = [{"resultado": "acierto", "pnl_usd": 10.0}] * 6
    aj = lm.ajustar(est, previos, AHORA)
    assert aj and est["tamano_pct"] == 0.125 and "subo" in aj[0]["motivo"]
    malos = [{"resultado": "fallo", "pnl_usd": -10.0}] * 6
    assert "bajo" in lm.ajustar(est, malos, AHORA)[0]["motivo"]


def test_su_riesgo_no_tiene_tope_externo_y_puede_perderlo_todo():
    est = lm.estado_vacio(AHORA)
    est["tamano_pct"] = 1.0  # todo su libro en una orden: es su decisión
    lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
    o = lm.decidir(est, [_anotada()], AHORA)[0]
    assert o["tamano_usd"] == 10000.0
    assert lm.decidir(est, [_anotada(entrada="2027-01-07", salida="2027-01-09")], AHORA)[0]["tipo"] == "espera"
    c = lm.cerrar(est, {o["clave"]: {"resultado": "fallo", "neto_pb": -9950.0}}, AHORA)
    assert est["congelado"] and c[-1]["tipo"] == "congelado" and "lección" in c[-1]["motivo"]
    assert lm.decidir(est, [_anotada(salida="2027-01-10")], AHORA) == []


def test_retira_lo_que_no_aguanta_en_vivo():
    est = lm.estado_vacio(AHORA)
    lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
    mala = {E.id: {"n": 8, "aciertos": 3, "neto": [-5.0] * 8}}
    ev = lm.revisar_ideas(est, [(E, "prometedora")], mala, {}, AHORA)
    assert ev[0]["tipo"] == "retiro" and est["ideas"][E.id]["estado"] == "retirada"
    assert lm.decidir(est, [_anotada()], AHORA) == []
    texto = lm.diario(est, ev, AHORA)["texto"]
    assert "Cambio de opinión" in texto


def test_se_vigila_y_escribe_su_diario():
    est = lm.estado_vacio(AHORA)
    assert lm.vigilarse(est, AHORA, "x") == []
    tres_dias = datetime(2027, 1, 8, 9, 3, tzinfo=UTC)
    f = lm.vigilarse(est, tres_dias, "x")
    assert f and "3 noche(s)" in f[0]["motivo"]
    d = lm.diario(est, f, tres_dias)
    assert "Me falta algo" in d["texto"] and "energía 50" in d["texto"]
    assert "El libro de PROBABLE" in lm.seccion(est, [d])
    assert "Esperar también es decidir" in lm.diario(est, [], tres_dias)["texto"] or "todavía no" in \
        lm.diario(est, [], tres_dias)["texto"]


def test_flujo_completo_por_la_herramienta(tmp_path, monkeypatch):
    import json

    from herramientas import experimentador as he
    for nombre, ruta in (("SOMBRA", "sombra.jsonl"), ("LIBRO_P", "libro.jsonl"), ("ESTADO_P", "estado.json"),
                         ("DIARIO", "Diario.md"), ("CUADERNO", "Lo_que_se.md"), ("PREREG", "prereg.json"), ("LIBRO", "exp.jsonl"),
                         ("ESTADO", "exp_estado.json")):
        monkeypatch.setattr(he, nombre, tmp_path / ruta)
    (tmp_path / "exp.jsonl").write_text(json.dumps(
        {"id": E.id, "espec": {**E.__dict__}, "descripcion": E.describir(), "verificacion": {"p": 0.02},
         "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"}), encoding="utf-8")
    (tmp_path / "sombra.jsonl").write_text(json.dumps(_anotada()), encoding="utf-8")
    ev = he.libro_decidir(AHORA)
    assert [e["tipo"] for e in ev] == ["promocion", "orden", "diario"]
    diario = (tmp_path / "Diario.md").read_text(encoding="utf-8")
    assert "Me comprometo" in diario and "Estudié todo" in diario
    assert "## La Fed" in (tmp_path / "Lo_que_se.md").read_text(encoding="utf-8")
    assert he.libro_decidir(AHORA)[-1]["tipo"] == "diario"  # no repite la orden
    with (tmp_path / "sombra.jsonl").open("a", encoding="utf-8") as f:
        f.write("\n" + json.dumps({"tipo": "calificada", "clave": _anotada()["clave"], "id": E.id,
                                   "nivel": "prometedora", "resultado": "acierto", "neto_pb": 40.0,
                                   "calificada_en": "2027-01-09"}))
    cierre = he.libro_cerrar(datetime(2027, 1, 9, 9, 3, tzinfo=UTC))
    assert cierre[0]["pnl_usd"] == 4.0 and any(e["tipo"] == "energia" for e in cierre)
    est = json.loads((tmp_path / "estado.json").read_text(encoding="utf-8"))
    assert est["valor"] == 10004.0 and est["energia"] == 57
    # repetir la corrida el mismo día, sin nada nuevo, no le da más energía ni le cambia el tamaño
    with (tmp_path / "libro.jsonl").open("a", encoding="utf-8") as f:
        for _ in range(6):
            f.write(json.dumps({"tipo": "cierre", "resultado": "acierto", "pnl_usd": 10.0}) + "\n")
    assert he.libro_cerrar(datetime(2027, 1, 9, 15, 0, tzinfo=UTC)) == []
    otra = json.loads((tmp_path / "estado.json").read_text(encoding="utf-8"))
    assert otra["energia"] == 57 and otra["tamano_pct"] == est["tamano_pct"]


def test_retira_lo_que_su_memoria_larga_o_el_retador_tumban():
    for x, palabra in (({"veredicto": "se cae"}, "1994–2015"), ({"veredicto": "eco"}, "eco"),
                       ({"veredicto": "confirmada", "resistencia": 3}, "3 de 7")):
        est = lm.estado_vacio(AHORA)
        lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
        ev = lm.revisar_ideas(est, [], {}, {}, AHORA, {E.id: x})
        assert est["ideas"][E.id]["estado"] == "retirada" and palabra in ev[0]["motivo"]
        assert lm.decidir(est, [_anotada()], AHORA) == []
    est = lm.estado_vacio(AHORA)
    lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
    assert lm.revisar_ideas(est, [], {}, {}, AHORA, {E.id: {"veredicto": "confirmada", "resistencia": 4}}) == []
    nueva = lm.estado_vacio(AHORA)  # una idea nueva que ya se rompió no entra ni por una noche
    assert lm.revisar_ideas(nueva, [(E, "candidata")], {}, {}, AHORA, {E.id: {"veredicto": "confirmada", "resistencia": 3}}) == []
    assert nueva["ideas"] == {}


def test_cuenta_que_aprendio_aunque_nada_pase():
    fila = {"id": "X-1", "preregistrado": "2027-01-04T09:03", "descripcion": "Comprar QQQ", "motivo": "p alto",
            "diseno": {"p": 0.2, "media_pb": 3.0}, "verificacion": None}
    vieja = {**fila, "id": "X-0", "preregistrado": "2027-01-03T09:03"}
    t = lm.aprendizaje([vieja, fila], {}, [_anotada()], "2027-01-04")
    assert "probé 1 ideas y ninguna pasó" in t and "Comprar QQQ; la dejé porque p alto" in t and "2027-01-07" in t
    assert lm.aprendizaje([], {}, [], "2027-01-04") == ""


def test_retira_lo_que_solo_aguantaba_con_la_regla_vieja():
    for cands, larga in (([(E, "pasó el diseño")], {}), ([], {E.id: {"veredicto": "regla vieja"}})):
        est = lm.estado_vacio(AHORA)
        lm.revisar_ideas(est, [(E, "prometedora")], {}, {}, AHORA)
        ev = lm.revisar_ideas(est, cands, {}, {}, AHORA, larga)
        assert [x["tipo"] for x in ev] == ["retiro"] and "regla corregida" in ev[0]["motivo"]
