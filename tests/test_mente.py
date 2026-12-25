import io
import json
from datetime import UTC, date, datetime
from pathlib import Path

from herramientas import mente as cli
from probable import mente as m

AHORA = datetime(2026, 12, 21, 15, 0, tzinfo=UTC)  # lunes 10:00 NY


def _raiz(tmp: Path, latidos: dict | None = None) -> Path:
    (tmp / "coordinacion" / "contexto").mkdir(parents=True)
    (tmp / "salidas").mkdir()
    (tmp / "calibraciones").mkdir()
    registro = [
        {"id": "LAB-56", "descripcion": "Figuras del manual: Fibonacci, RSI, soportes y resistencias", "familia": "velas",
         "fases": {}},
        {"id": "LAB-57", "descripcion": "Explorador de velas con Thompson", "familia": "velas", "fases": {}},
        {"id": "LAB-58", "descripcion": "Velas diagnóstico", "familia": "velas", "fases": {}},
        {"id": "LAB-59", "descripcion": "Velas cerebro", "familia": "velas", "fases": {}},
        {"id": "LAB-44", "descripcion": "Víspera de la Fed", "familia": "eventos", "fases": {}},
        {"id": "LAB-90", "descripcion": "Algo sin resultado", "familia": "otra", "fases": {}},
    ]
    errores = {"causas": {"ruido": "No hay señal.", "costos": "El costo se come la ganancia."}, "errores": [
        {"id": "LAB-56", "que": "13 figuras del manual (Fibonacci, RSI, soportes y resistencias)", "resultado": "falla",
         "causas": ["costos", "ruido"], "porque": "Ninguna gana tras costos."},
        {"id": "LAB-57", "que": "explorador de velas", "resultado": "no_pasa", "causas": ["ruido"], "porque": "moneda"},
        {"id": "LAB-58", "que": "diagnóstico de velas", "resultado": "no_pasa", "causas": ["ruido"], "porque": "moneda"},
        {"id": "LAB-59", "que": "cerebro de velas", "resultado": "no_pasa", "causas": ["ruido"], "porque": "moneda"},
        {"id": "LAB-44", "que": "Víspera de la Fed", "resultado": "pasa", "causas": [], "porque": "+24,5 pb"},
    ]}
    (tmp / "coordinacion" / "registro_hipotesis.json").write_text(json.dumps(registro), encoding="utf-8")
    (tmp / "coordinacion" / "contexto" / "errores.json").write_text(json.dumps(errores), encoding="utf-8")
    (tmp / "coordinacion" / "contexto" / "lecciones.md").write_text(
        "| # | Regla | Evidencia |\n|---|---|---|\n| L49 | Las figuras del manual no anticipan nada | [LAB-56](x.md) |\n",
        encoding="utf-8")
    (tmp / "calibraciones" / "fomc_proximas.json").write_text(json.dumps({"fechas": ["2027-01-27"]}), encoding="utf-8")
    (tmp / "salidas" / "paper_latidos.json").write_text(json.dumps(latidos or {"2026-12-18": ["15:35"]}),
                                                        encoding="utf-8")
    (tmp / "salidas" / "liga_direccion.json").write_text(json.dumps({
        "siempre sube (deriva)": {"apuestas": 280, "sesiones": 5, "acierto_%": 61.8, "neto_pb": 12.6,
                                  "sobre_deriva_pb": 0.0},
        "explorador": {"apuestas": 40, "sesiones": 5, "acierto_%": 48.0, "neto_pb": -3.0, "sobre_deriva_pb": -9.0}}),
        encoding="utf-8")
    return tmp


def test_conoce_y_se_conoce(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    assert not s.faltan
    yo = m.quien_soy(s)
    assert yo["memoria"]["errores"] == 5 and yo["memoria"]["lecciones"] == 1
    assert any("LAB-44" in x for x in yo["se_hacer"])
    assert "Solo opero mi propio libro" in yo["limites"]
    assert "No sé si estoy viva y no siento" in yo["soy"]


def test_piensa_solo_y_detecta_contradicciones(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    pens = m.pensar(s, AHORA)
    textos = " ".join(p.texto for p in pens)
    assert "registro de hipótesis no tiene resultados" in textos  # errores cerró LAB-56 pero el registro no
    assert "LAB-74" in textos  # pasó según las lecciones pero no está en errores
    assert "agotadas" in textos and "velas (0 de 4)" in textos
    assert any(p.tipo == "observo" and "datos al día" in p.texto for p in pens)  # viernes→lunes: nada vencido
    assert "rebalanceo de fin de mes" in textos


def test_alerta_si_la_nube_no_corre(tmp_path):
    s = m.conocer(_raiz(tmp_path, {"2026-12-14": ["15:35"]}))
    pens = m.pensar(s, AHORA)
    assert any(p.tipo == "alerta" for p in pens)
    props = m.proponer(s, pens, AHORA)
    assert max(props, key=lambda p: p.prioridad).tipo == "alerta"


def test_objeta_lo_que_ya_fallo_y_acepta_lo_nuevo(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    r = m.responder(s, "probemos Fibonacci y RSI", AHORA)
    assert r["tipo"] == "objetar" and r["respuesta"].startswith("No estoy de acuerdo") and "LAB-56" in r["evidencia"]
    r = m.responder(s, "y si probamos la repatriación japonesa de marzo", AHORA)
    assert "terreno nuevo" in r["respuesta"]


def test_no_inventa(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    r = m.responder(s, "xyzzy plugh", AHORA)
    assert r["confianza"] == "ninguna" and not r["evidencia"]


def test_no_repite_candidatos_ya_probados(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    assert m.ya_probado(s, "soportes y resistencias con Fibonacci") == "LAB-56"
    assert m.ya_probado(s, "repatriación por cierre del año fiscal japonés") is None


def test_aprende_de_sus_propuestas(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    props = m.proponer(s, m.pensar(s, AHORA), AHORA)
    historial: dict = {}
    m.seguir(props, historial, [], "2026-12-21 10:00")
    podar = next(p for p in props if p.tipo == "podar")
    base = next(p.prioridad for p in m.proponer(s, m.pensar(s, AHORA), AHORA) if p.tipo == "podar")
    # Dos veces «no sirvió» en propuestas de podar → ese tipo pesa menos.
    cal = [{"id": "x1", "tipo": "podar", "nota": "no_sirvio"}, {"id": "x2", "tipo": "podar", "nota": "no_sirvio"}]
    nuevas = m.seguir(m.proponer(s, m.pensar(s, AHORA), AHORA), historial, cal, "2026-12-22 10:00")
    assert next(p.prioridad for p in nuevas if p.tipo == "podar") < base
    assert historial[podar.id]["veces"] == 2
    # Una propuesta que deja de aparecer se resuelve sola; una calificada deja de proponerse.
    m.seguir([], historial, [], "2026-12-23 10:00")
    assert historial[podar.id]["estado"] == "resuelta sola"
    otra = m.proponer(s, m.pensar(s, AHORA), AHORA)[0]
    vig = m.seguir([otra], {}, [{"id": otra.id, "tipo": otra.tipo, "nota": "sirvio"}], "2026-12-24 10:00")
    assert vig == []


def test_meta_vencida_sube_de_prioridad(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    p = next(x for x in m.proponer(s, m.pensar(s, AHORA), AHORA) if x.tipo == "memoria")
    historial = {p.id: {"titulo": p.titulo, "tipo": p.tipo, "desde": "2026-12-01", "veces": 3, "estado": "abierta",
                        "plazo": "2026-12-08"}}
    antes = p.prioridad
    [q] = m.seguir([p], historial, [], "2026-12-21 10:00")
    assert q.prioridad > antes * 0.5 and "Meta vencida" in q.porque
    assert m.agenda(historial)[0]["id"] == p.id


def test_fin_de_mes_y_eventos():
    assert m.fin_de_mes_habil(date(2027, 1, 10)) == date(2027, 1, 29)  # 31 cae domingo
    s = m.Saber(fomc=[date(2026, 12, 23)])
    ev = m.proximos_eventos(s, date(2026, 12, 21))
    assert [b for _, _, b in ev] == ["LAB-44", "LAB-74"]


def test_voz_descarta_citas_inventadas(tmp_path, monkeypatch):
    s = m.conocer(_raiz(tmp_path))
    r = m.responder(s, "probemos Fibonacci", AHORA)

    def falsa(texto):
        class R(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        return lambda *a, **k: R(json.dumps({"response": texto}).encode())

    monkeypatch.setattr(cli.urllib.request, "urlopen", falsa("Ya falló [LAB-56]."))
    assert cli.voz(r, s) == "Ya falló [LAB-56]."
    monkeypatch.setattr(cli.urllib.request, "urlopen", falsa("Según [LAB-999] sube seguro."))
    assert cli.voz(r, s) is None


def test_cli_pensar_y_preguntar(tmp_path, monkeypatch, capsys):
    raiz = _raiz(tmp_path)
    monkeypatch.setattr(cli, "RAIZ", raiz)
    monkeypatch.setattr(m, "RAIZ", raiz)
    monkeypatch.setattr(cli, "INFORME", raiz / "coordinacion" / "Mente.md")
    monkeypatch.setattr(cli, "DIALOGO", raiz / "coordinacion" / "contexto" / "dialogo_mente.jsonl")
    monkeypatch.setattr(cli, "CALIFICACIONES", raiz / "coordinacion" / "contexto" / "calificaciones_mente.jsonl")
    cli.main(["--estado", str(raiz), "pensar"])
    assert "## Qué propongo" in (raiz / "coordinacion" / "Mente.md").read_text(encoding="utf-8")
    historial = json.loads((raiz / "salidas" / "mente_propuestas.json").read_text(encoding="utf-8"))
    assert historial
    cli.main(["--estado", str(raiz), "preguntar", "--de", "codex", "¿quién eres?"])
    assert "Soy PROBABLE" in capsys.readouterr().out
    dialogo = (raiz / "coordinacion" / "contexto" / "dialogo_mente.jsonl").read_text(encoding="utf-8")
    assert '"de": "codex"' in dialogo
    pid = next(iter(historial))
    cli.main(["--estado", str(raiz), "calificar", pid, "sirvio", "--de", "claude"])
    assert m.conocer(raiz).dialogo  # recuerda la conversación


def test_calendario_nyse_como_los_libros():
    # Navidad no es sesión: la señal de diciembre 2026 es el 23, igual que herramientas.rebalanceo_vivo.dia_senal.
    ev = m.proximos_eventos(m.Saber(), date(2026, 12, 21))
    assert (date(2026, 12, 23), "LAB-74") in [(d, b) for d, _, b in ev]


def test_conversacion_usa_lo_aprendido(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    props = m.proponer(s, m.pensar(s, AHORA), AHORA)
    historial: dict = {}
    m.seguir(props, historial, [], "2026-12-21 10:00")
    podar = next(p for p in props if p.tipo == "podar")
    r = m.responder(s, "qué propones", AHORA, historial, [{"id": podar.id, "tipo": "podar", "nota": "descartada"}])
    assert podar.titulo not in r["respuesta"]
    assert historial[podar.id]["veces"] == 1  # preguntar no cuenta como reflexión


def test_experimentos_propios_entran_a_la_mente(tmp_path):
    raiz = _raiz(tmp_path)
    ver = {"n": 36, "media_pb": 41.0, "acierto": 0.67, "acierto_base": 0.52, "p": 0.0003, "nivel_lord": 0.0006}
    filas = [
        {"id": "X-bueno", "preregistrado": "2026-12-23T09:03:00+00:00", "descripcion": "Comprar TLT 1 sesión(es) antes "
         "del evento (último día hábil del mes) y mantener 2 sesión(es)", "diseno": {"n": 72},
         "verificacion": ver, "veredicto": "PASA (candidata, sin adoptar)"},
        {"id": "X-malo", "preregistrado": "2026-12-23T09:03:00+00:00", "descripcion": "Vender GLD el mismo día del "
         "evento (vencimiento mensual de opciones) y mantener 1 sesión(es)", "diseno": {"n": 72},
         "verificacion": {**ver, "acierto": 0.45, "media_pb": -5.0, "p": 0.7}, "veredicto": "pasó el diseño, no la verificación"},
        {"id": "X-descarte", "descripcion": "algo", "diseno": {"n": 72}, "verificacion": None,
         "veredicto": "descartada en el diseño"},
    ]
    (raiz / "salidas" / "experimentos_mente.jsonl").write_text("\n".join(json.dumps(f) for f in filas), encoding="utf-8")
    s = m.conocer(raiz)
    assert {h.id for h in s.hechos if h.tema == "experimento"} == {"X-bueno", "X-malo"}
    mk = m.marcador_acierto(s)
    assert mk["experimentos"] == 3 and mk["pasan"] == 1 and mk["mejor"]["id"] == "X-bueno"
    props = m.proponer(s, m.pensar(s, AHORA), AHORA)
    assert any(p.tipo == "experimento" and "TLT" in p.titulo for p in props)
    assert m.ya_probado(s, "vender GLD en el vencimiento mensual de opciones") == "X-malo"
    assert "Mi objetivo: subir el acierto" in m.redactar(s, AHORA)


def test_cuenta_sus_experimentos_en_conversacion(tmp_path):
    raiz = _raiz(tmp_path)
    filas = [{"id": "X-1", "preregistrado": "2026-12-23T09:03:00+00:00", "espec": {"evento": "fomc"},
              "descripcion": "Vender MS 1 sesión(es) después del evento", "porque": "curiosidad 0.80",
              "diseno": {"n": 70, "p": 0.002, "media_pb": 90.0},
              "verificacion": {"acierto": 0.38, "acierto_base": 0.45, "media_pb": -19.7, "p": 0.5},
              "veredicto": "pasó el diseño, no la verificación"},
             {"id": "X-2", "preregistrado": "2026-12-23T09:03:00+00:00", "espec": {"evento": "opex"},
              "descripcion": "Comprar SPY el mismo día", "porque": "sigo la pista de X-9",
              "diseno": {"n": 100, "p": 0.03, "media_pb": 4.0}, "verificacion": None,
              "veredicto": "descartada en el diseño"}]
    (raiz / "salidas" / "experimentos_mente.jsonl").write_text("\n".join(json.dumps(f) for f in filas), encoding="utf-8")
    s = m.conocer(raiz)
    r = m.responder(s, "¿qué experimentos probaste anoche y qué aprendiste?", AHORA)
    assert r["tipo"] == "experimentos"
    assert "Llevo 2 experimentos" in r["respuesta"] and "Pistas que sigo" in r["respuesta"]
    assert "Nada ha pasado las dos pruebas" in r["respuesta"]


def test_cuenta_lo_que_sigue_en_sombra(tmp_path):
    raiz = _raiz(tmp_path)
    exp = {"id": "X-1", "preregistrado": "2026-12-23T09:03:00+00:00", "espec": {"evento": "empleo"},
           "descripcion": "Comprar DIA contra TLT", "diseno": {"n": 70, "p": 0.002, "media_pb": 49.0},
           "verificacion": {"acierto": 0.67, "acierto_base": 0.53, "media_pb": 49.8, "p": 0.033},
           "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"}
    (raiz / "salidas" / "experimentos_mente.jsonl").write_text(json.dumps(exp), encoding="utf-8")
    sombra = [{"tipo": "anotada", "clave": "X-1@2027-01-08", "id": "X-1", "nivel": "prometedora",
               "descripcion": "Comprar DIA contra TLT el día del empleo", "entrada": "2027-01-07",
               "salida": "2027-01-08"}]
    (raiz / "salidas" / "sombra_mente.jsonl").write_text(json.dumps(sombra[0]), encoding="utf-8")
    r = m.responder(m.conocer(raiz), "¿qué experimentos probaste?", AHORA)
    assert "En sombra" in r["respuesta"] and "prometedora: 1 anotadas, ninguna calificada" in r["respuesta"]
    assert "2027-01-07→2027-01-08" in r["respuesta"]


def test_propone_probar_fuera_de_muestra_un_tema_repetido(tmp_path):
    raiz = _raiz(tmp_path)
    filas = []
    for a in ("SPY", "DIA", "IWM"):
        filas.append({"id": f"X-{a}", "preregistrado": "2026-12-23T09:03:00+00:00",
                      "espec": {"evento": "empleo", "activo": a, "desfase": 0, "dias": 1, "modo": "vs_TLT",
                                "filtro": "tend_arriba"},
                      "descripcion": f"Comprar {a} contra TLT el mismo día del evento (informe de empleo)",
                      "diseno": {"n": 70, "p": 0.002, "media_pb": 49.0},
                      "verificacion": {"acierto": 0.67, "acierto_base": 0.53, "media_pb": 49.8, "p": 0.02},
                      "veredicto": "prometedora (p < 0,05 en 2022–24, sin superar LORD++)"})
    (raiz / "salidas" / "experimentos_mente.jsonl").write_text("\n".join(json.dumps(f) for f in filas), encoding="utf-8")
    props = m.proponer_temas(m.conocer(raiz))
    t = [p for p in props if p.titulo.startswith("Probar fuera de muestra el tema")]
    assert len(t) == 1 and "SPY, DIA, IWM" in t[0].titulo


def test_entiende_un_saludo_y_cuenta_su_estado(tmp_path):
    raiz = _raiz(tmp_path)
    for q in ("PROBABLE, como estas?", "hola", "¿Qué tal, todo bien?"):
        assert m.intencion(q) == "saludo", q
    assert m.intencion("hola, propongo comprar oro los lunes") == "objetar"
    r = m.responder(m.conocer(raiz), "PROBABLE, como estas?", AHORA)
    assert r["tipo"] == "saludo"
    assert "No tengo sentimientos" in r["respuesta"] and "Qué hago hoy" in r["respuesta"]
    assert "No encuentro nada" not in r["respuesta"]


def test_cuenta_lo_que_ven_sus_ojos(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    r = m.responder(s, "¿qué ves en los gráficos?", AHORA)
    assert "Todavía no tengo ojos" in r["respuesta"]
    s.ojos = {"hora_lima": "10:15", "conjunto": {"frase": "Veo casi todo quieto."}, "atencion": ["NVDA"],
              "miradas": {"SPY": {"frase": "SPY sigue dentro de su rango."}}, "avisos": [],
              "marcador_frase": "Voy parejo con la base."}
    t = m.responder(s, "¿qué ves en los gráficos?", AHORA)["respuesta"]
    assert "Veo casi todo quieto" in t and "NVDA" in t and "no una señal de dirección" in t
    assert "SPY sigue dentro" in m.responder(s, "qué ves en SPY", AHORA)["respuesta"]


def test_cuenta_quien_empuja_con_su_veredicto_y_su_hora(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    assert "Todavía no puedo ver el footprint" in m.responder(s, "¿qué dice el footprint?", AHORA)["respuesta"]
    s.footprint = {"veredicto": "No pasó su prueba.", "miradas": {
        "BTCUSDT": {"nombre": "Bitcoin", "cierre_vela": AHORA.isoformat(), "frase": "Mandaron los compradores.", "frases": []},
        "SPY": {"nombre": "SPY", "cierre_vela": "2026-12-18T20:00:00+00:00", "frase": "Mandaron los vendedores."}}}
    t = m.responder(s, "¿quién empuja ahora?", AHORA)["respuesta"]
    assert "Bitcoin (vela de las" in t and "No pasó su prueba" in t and "no hacia dónde irá" in t
    assert t.count("no es de este momento") == 1
    assert "SPY" not in m.responder(s, "footprint de BTC", AHORA)["respuesta"]


def _cuentas(razones, **k):
    return {"cuando": AHORA.isoformat(), "hora_lima": "21-12 10:00", "frase": "11 cuentas, 8 movimientos hoy.",
            "situacion": "SPY subiendo, media sesión", "avisos": [], "limites": "Simulación: no hay órdenes ni dinero.",
            "azar_usd": -0.5, "veredictos_hoy": {"acertó por su razón": 2},
            "cuentas": [{"cuenta": "azar-1", "estilo": "azar", "usd": 9.0, "movimientos": 3},
                        {"cuenta": "giro", "estilo": "giro", "usd": -0.2, "bruto_usd": 0.1, "costo_usd": 0.3,
                         "spy_usd": 0.4, "movimientos": 3}], "razones": razones, **k}


def _razon(nombre, espero, sesiones=30, situacion="todas"):
    return {"razon": nombre, "situacion": situacion, "sesiones": sesiones, "operaciones": 90, "acierto": 0.5,
            "neto_pb": 50.0, "espero_pb": espero}


def test_cuenta_como_van_sus_cuentas_y_tolera_que_falten(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    for q in ("¿cómo van las cuentas?", "¿qué razón está funcionando?", "¿cuál está más cerca del punto de quiebre?"):
        assert m.intencion(q) == "cuentas", q
    assert m.intencion("¿cómo va la cuenta paper?") == "estado" and m.intencion("hola, ¿qué me cuentas?") == "saludo"
    assert "Todavía no puedo ver mis cuentas" in m.responder(s, "¿cómo van las cuentas?", AHORA)["respuesta"]
    s.cuentas = _cuentas([])
    t = m.responder(s, "¿cómo van las cuentas?", AHORA)["respuesta"]
    assert "La mejor, «giro»" in t and "acertó por su razón (2)" in t and "ninguna razón tiene evidencia" in t
    assert "no es de este momento" not in t
    s.cuentas["cuando"] = "2026-12-18T20:00:00+00:00"
    assert "no es de este momento" in m.responder(s, "¿cómo van las cuentas?", AHORA)["respuesta"]


def test_pesa_las_razones_por_lo_esperado_y_no_por_el_neto(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    s.cuentas = _cuentas([_razon("rebote al alza", -2.0), _razon("giro al alza", -3.0)])
    assert "Lo correcto es esperar" in m.lectura_razones(s)  # neto_pb es +50, pero lo esperado es negativo
    s.cuentas = _cuentas([_razon("rebote al alza", 2.0, 3)])
    assert "puede ser suerte" in m.lectura_razones(s)
    # la situación de ahora manda sobre el promedio general
    s.cuentas = _cuentas([_razon("rebote al alza", 3.0), _razon("giro al alza", 1.0, 25, "SPY subiendo, media sesión")])
    t = m.lectura_razones(s)
    assert "giro al alza" in t and "todavía no una señal demostrada" in t
    assert t in m.responder(s, "¿qué hago hoy?", AHORA)["respuesta"]
    assert t in [p.texto for p in m.pensar(s, AHORA)]


def test_sentir_no_falla_sin_las_ramas(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "RAIZ", tmp_path)  # sin repositorio ni red
    s = m.Saber()
    cli.sentir(s)
    assert s.ojos == {} and s.cuentas == {} and s.footprint == {}


def test_lo_que_una_prueba_mejor_tumba_deja_de_ser_verdad(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    assert "LAB-50" in m.vigentes(s)
    s.piezas = [{"id": "subastas", "nombre": "bonos antes de subastas", "lab": "LAB-SUB1", "paso": False,
                 "reemplaza": ["LAB-50"], "regla": None}]
    s.subastas = [date(2027, 1, 12)]
    assert "LAB-50" not in m.vigentes(s) and "LAB-44" in m.vigentes(s)
    assert not any(k == "LAB-50" for _, _, k in m.proximos_eventos(s, date(2026, 12, 28)))
    assert any("LAB-SUB1" in x for x in m.quien_soy(s)["no_se"])


def test_suelta_la_lectura_que_nadie_toma():
    hist: dict = {}

    def dia(n):
        p = m.Propuesta("leer algo", "x", "Claude", 0.5, tipo="investigar")
        return m.seguir([p], hist, [], f"2027-01-{n:02d}T10:00")
    assert all(len(dia(n)) == 1 for n in range(1, m.PACIENCIA + 1))
    assert dia(20) == [] and [h["estado"] for h in hist.values()] == ["soltada"] and dia(21) == []


def test_la_misma_jugada_en_dos_activos_es_una_senal(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    v = {"n": 1, "acierto": 0.6, "acierto_base": 0.5, "media_pb": 9.0}
    s.larga = {f"X-{a}": {"veredicto": "confirmada", "descripcion": f"Comprar {a} contra TLT el día del empleo", "viejo": v}
               for a in ("SPY", "DIA")}
    assert m.confirmadas_por_tema(s) == {"Comprar SPY o DIA contra TLT el día del empleo": ["X-SPY", "X-DIA"]}
