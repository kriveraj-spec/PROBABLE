"""El carácter y las habilidades de PROBABLE: sigue el hilo, opina con sus números, discute, y prueba lo que le piden."""

import json
from datetime import UTC, datetime, timedelta

import pytest

from probable import caracter as ca
from probable import dias
from probable import experimentador as ex
from probable import habilidades as ha
from probable import mente as m

AHORA = datetime(2026, 12, 25, 20, tzinfo=UTC)

EXAMEN = {
    "prueba comprar QQQ un día antes de la Fed": "pedido", "quiero que pruebes vender TLT el día del empleo": "pedido",
    "si pongo 100 en SPY cuánto puedo perder": "riesgo", "y si pongo 1,000 soles en apple?": "riesgo",
    "cuánto puedo perder con 50 dólares en QQQ": "riesgo", "por qué perdiste": "libro", "oro o nasdaq, cuál es mejor?": "comparar",
    "compara SPY con XLK": "comparar", "qué opinas de los gráficos": "opinion", "crees en la Fed?": "opinion",
    "qué piensas del RSI": "opinion", "sirve el footprint?": "opinion", "qué opinas de Tesla": "activo",
    "qué opinas de bitcoin": "activo", "qué probaste anoche": "experimentos", "qué harías con 100 dólares": "dinero_real",
    "propongo vender TLT dos días antes de la inflación": "objetar", "probaste las subastas del tesoro": "buscar",
}


@pytest.mark.parametrize(("pregunta", "tipo"), EXAMEN.items())
def test_entiende_lo_que_le_piden(pregunta, tipo):
    assert m.intencion(pregunta) == tipo


@pytest.fixture
def saber(tmp_path):
    (tmp_path / "salidas").mkdir()
    (tmp_path / "salidas" / "pronosticos.jsonl").write_text("\n".join(json.dumps(
        {"fecha": "2026-12-24", "activo": a, "h": h, "cierre": 700.0, "p05": -an * h, "p50": 0.0, "p95": an * h})
        for a, an in (("SPY", 0.01), ("QQQ", 0.02)) for h in (1, 5)), encoding="utf-8")
    s = m.conocer(m.RAIZ, tmp_path)
    s.dialogo = []
    return s


def charlar(s, *preguntas, de="rivera", cada=timedelta(minutes=2)):
    """Una conversación seguida: cada respuesta queda anotada como lo hace herramientas.mente."""
    t, r = AHORA, {}
    for q in preguntas:
        r = m.responder(s, q, t, de=de)
        s.dialogo.append({"cuando": t.astimezone(m.LIMA).strftime("%Y-%m-%d %H:%M"), "de": de, "pregunta": q, "tipo": r["tipo"],
                          "evidencia": r["evidencia"], "confianza": r["confianza"],
                          **({"entendi": r["entendi"]} if "entendi" in r else {})})
        t += cada
    return r


def test_sigue_el_hilo_aunque_haya_un_por_que_en_medio(saber):
    assert charlar(saber, "va a subir SPY?", "¿y por qué?")["respuesta"].startswith("Porque lo intenté")
    r = charlar(saber, "va a subir SPY?", "¿y por qué?", "¿y Tesla?")
    assert r["tipo"] == "activo" and "No sé si TSLA" in r["respuesta"] and r["pregunta"] == "¿y Tesla?"
    r = charlar(saber, "si pongo 250 en SPY cuánto puedo perder", "¿y QQQ?")
    assert r["tipo"] == "riesgo" and "Con 250 en QQQ" in r["respuesta"]


def test_no_amarra_una_pregunta_a_otra_persona_ni_a_una_charla_vieja(saber):
    charlar(saber, "si pongo 250 en SPY cuánto puedo perder", de="claude")
    assert "¿Por qué qué?" in m.responder(saber, "¿y por qué?", AHORA, de="rivera")["respuesta"]
    assert "¿Por qué qué?" in m.responder(saber, "¿y por qué?", AHORA + timedelta(days=1), de="claude")["respuesta"]


def test_opina_segun_sus_pruebas_y_no_por_tema_escrito_a_mano(saber):
    assert ca.postura(saber, "empleo")[0] == "creo"
    assert ca.postura(saber, "graficos")[0] == ca.postura(saber, "indicadores")[0] == "no_creo"
    fed = ca.postura(saber, "fed")
    assert fed[0] == "a_medias" and "80 %" in fed[1]
    for p in saber.piezas:  # sin la señal que vota, deja de creer
        if p["id"] == "empleo":
            p["paso"] = False
    assert ca.postura(saber, "empleo")[0] != "creo"


def test_discute_con_pruebas_y_cede_cuando_tiene_pocas(saber):
    assert "lo mantengo" in charlar(saber, "qué opinas de los gráficos", "no estoy de acuerdo")["respuesta"]
    assert "Puede que tengas razón" in charlar(saber, "sirve el footprint?", "no te creo")["respuesta"]


def test_saluda_sin_repetir_iniciativa_y_solo_aclara_que_no_siente_si_le_preguntan(saber):
    hola, como = charlar(saber, "hola")["respuesta"], charlar(saber, "cómo estás")["respuesta"]
    assert "sentimientos" not in hola and "No tengo sentimientos" in como
    assert hola.splitlines()[-1] != como.splitlines()[-1]


def test_convierte_una_idea_en_un_experimento_exacto():
    for texto, espec in {
        "prueba comprar QQQ un día antes de la Fed": ex.Espec("fomc", "QQQ", -1, 1, "largo"),
        "prueba comprar IWM contra el mercado 3 días antes de fin de mes y mantener una semana": ex.Espec("fin_mes", "IWM", -3, 5, "vs_SPY"),
        "prueba comprar DIA contra bonos el día del empleo si viene subiendo": ex.Espec("empleo", "DIA", 0, 1, "vs_TLT", "tend_arriba"),
        "prueba vender oro el día después de la inflación y mantener 2 días": ex.Espec("ipc", "GLD", 1, 2, "corto"),
        "prueba comprar SPY antes de un feriado": ex.Espec("vispera_feriado", "SPY", 0, 1, "largo"),
    }.items():
        assert ha.leer_idea(texto)[0] == espec, texto
    for texto, falta in {"prueba comprar oro": "fecha", "prueba comprar un día antes de la Fed": "activo",
                         "prueba QQQ el día de la Fed": "comprar o vender", "prueba comprar bitcoin el día de la Fed": "historia"}.items():
        e, f, _ = ha.leer_idea(texto)
        assert e is None and falta in " ".join(f), texto


def test_no_repite_lo_probado_y_no_anota_sin_que_se_lo_pidan(saber):
    q = "vender TLT dos días antes de la inflación"
    assert "pedido" not in charlar(saber, "propongo " + q)
    r = charlar(saber, "propongo " + q, "pruébala")
    assert r["pedido"]["espec"]["activo"] == "TLT" and r["pedido"]["espec"]["desfase"] == -2
    saber.experimentos.append({"id": r["pedido"]["id"], "espec": r["pedido"]["espec"], "veredicto": "descartada en el diseño",
                               "diseno": {"n": 60, "acierto": 0.5, "acierto_base": 0.48}})
    r = charlar(saber, "prueba " + q)
    assert "pedido" not in r and "Ya la probé" in r["respuesta"] and "hacerme trampa" in r["respuesta"]


def test_los_pedidos_van_primero_en_la_tanda_con_el_mismo_juez(tmp_path):
    e = ex.Espec("fomc", "QQQ", -1, 1, "largo")
    ruta = tmp_path / ha.PEDIDOS
    ruta.parent.mkdir(parents=True)
    filas = [{"de": "rivera", "cuando": "2026-12-25 14:00", "espec": ex.asdict(e)}] * 2 + [
        {"espec": {"evento": "fomc"}}, {"espec": ex.asdict(ex.Espec("fomc", "NO_EXISTE", 0, 1, "largo"))},
        {"espec": ex.asdict(ex.Espec("fomc", "SPY", 0, 99, "largo"))}]
    ruta.write_text("\n".join(json.dumps(x) for x in filas), encoding="utf-8")
    estado = ex.estado_vacio()
    pend = ha.pendientes(tmp_path, estado, dias.UNIVERSO)
    assert [x for x, _ in pend] == [e]
    tanda = ex.preregistrar(["SPY", "QQQ"], estado, 10, AHORA, 1, None, pend)
    assert tanda[0]["id"] == e.id and "rivera" in tanda[0]["porque"]
    assert len(tanda) == len({x["id"] for x in tanda}) == 10
    dos = [*pend, (ex.Espec("ipc", "SPY", 0, 1, "largo"), "otra")]
    assert [x["id"] for x in ex.preregistrar(["SPY"], estado, 1, AHORA, 1, None, dos)] == [e.id]  # no agranda la tanda
    assert ex.preregistrar(["SPY"], estado, 0, AHORA, 1, None, dos) == []
    estado["probados"] = [e.id]
    assert ha.pendientes(tmp_path, estado, dias.UNIVERSO) == []


def test_calcula_la_perdida_con_su_rango_y_no_inventa(saber):
    r = charlar(saber, "si pongo 1.000 en SPY cuánto puedo perder")["respuesta"]
    assert "perder 10.00 y ganar 10.00" in r and "perder 50.00 y ganar 50.00" in r and "No hay un tope" in r
    r = charlar(saber, "si pongo 100 en Tesla cuánto puedo perder")
    assert "no te invento" in r["respuesta"] and r["confianza"].startswith("ninguna")
    assert [ha.monto_de(x) for x in ("con 1,000 soles", "con 50.5", "mete 2 mil", "en 5 días", "el s&p 500")] == [1000, 50.5, 2000, None, None]


def test_compara_riesgo_pero_no_elige_cual_sube(saber):
    r = charlar(saber, "SPY o QQQ, cuál es mejor")["respuesta"]
    assert "no lo sé" in r and "El más bravo es QQQ" in r and "10.0 %" in r


def test_habla_en_llano():
    assert ca.llano("gana +21,3 pb en 1 sesión(es) y −9 pb en 3 sesión(es)") == "gana +0,21 % en 1 sesión y −0,09 % en 3 sesiones"


def test_el_estado_de_la_nube_trae_los_rangos():
    from herramientas import mente as hm
    assert "salidas/pronosticos.jsonl" in hm.DESDE_ESTADO  # sin él, con --estado-git no sabría cuánto se puede perder
