import json

from probable import investigador as inv
from probable import mente as m
from tests.test_mente import AHORA, _raiz

ATOM = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
 <entry><id>http://arxiv.org/abs/2401.00001v1</id><published>2024-01-02T00:00:00Z</published>
  <title>Fibonacci retracements and RSI in technical analysis</title>
  <summary>We test candlestick technical analysis rules with RSI and Fibonacci levels.</summary></entry>
 <entry><id>http://arxiv.org/abs/2402.00002v1</id><published>2024-02-03T00:00:00Z</published>
  <title>Payday flows: retirement contributions and stock returns</title>
  <summary>Scheduled retirement contributions on payday predict index returns out-of-sample after transaction costs.</summary></entry>
 <entry><id>http://arxiv.org/abs/2403.00003v1</id><published>2024-03-04T00:00:00Z</published>
  <title>A note on portfolio theory</title><summary>General equilibrium remarks.</summary></entry>
</feed>"""


def lector(q, n):
    """Como arXiv: cada consulta trae lo suyo."""
    docs = inv.parsear_atom(ATOM)
    if "retirement" in q:
        return [docs[1]]
    if "FOMC" in q:
        return [docs[0], docs[2]]
    return []


def test_parsea_atom():
    docs = inv.parsear_atom(ATOM)
    assert [d.id for d in docs] == ["2401.00001v1", "2402.00002v1", "2403.00003v1"]
    assert docs[1].publicado == "2024-02-03"


def test_curiosidad_baja_al_leer_y_premia_lo_relevante():
    t = inv.Tema("x", "q", "p", 0.8)
    nuevo = inv.curiosidad(t, {})
    leido = inv.curiosidad(t, {"temas": {"x": {"lecturas": 20, "utiles": 0, "consultas": 3}}})
    assert leido < nuevo
    assert inv.curiosidad(inv.Tema("y", "q", "p", 0.2), {}) < nuevo


def test_ciclo_cruza_con_la_memoria(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    estado: dict = {}
    hs = inv.ciclo(s, estado, lector=lector, cuando="2026-12-21 02:00", presupuesto=20)
    por_id = {}
    for h in hs:
        por_id.setdefault(h.doc.id, h)
    # Mismo documento no se lee dos veces aunque salga en dos temas.
    assert len(hs) == len(por_id) == 3
    fib = por_id["2401.00001v1"]
    assert fib.veredicto == "ya probado" and fib.relacion == "LAB-56"
    assert por_id["2402.00002v1"].util and por_id["2402.00002v1"].veredicto.startswith("nuevo")
    assert not por_id["2403.00003v1"].util  # habla de otra cosa
    assert sum(e["lecturas"] for e in estado["temas"].values()) == 3
    # Una segunda tanda no repite lo ya visto.
    assert inv.ciclo(s, estado, lector=lector, cuando="x", presupuesto=20) == []


def test_ya_probado_en_ingles(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    d = inv.parsear_atom(ATOM)[0]
    t = inv.Tema("flujo:x", "q", "p", 0.8)
    assert inv.evaluar(d, t, s, set(), "x").veredicto == "ya probado"


def test_fallo_de_red_no_rompe_la_tanda(tmp_path):
    s = m.conocer(_raiz(tmp_path))
    estado: dict = {}

    def caido(q, n):
        raise OSError("sin red")
    assert inv.ciclo(s, estado, lector=caido, cuando="x") == []
    assert any("error" in e for e in estado["temas"].values())


def test_la_mente_lee_los_hallazgos(tmp_path):
    raiz = _raiz(tmp_path)
    s = m.conocer(raiz)
    hs = inv.ciclo(s, {}, lector=lector, cuando="2026-12-21 02:00", presupuesto=20)
    with (raiz / "salidas" / "investigador_hallazgos.jsonl").open("w", encoding="utf-8") as f:
        for h in hs:
            f.write(json.dumps(inv.a_dict(h)) + "\n")
    s = m.conocer(raiz)
    assert any(h.tema == "hallazgo" for h in s.hechos)
    assert any("investigador leyó 3" in p.texto for p in m.pensar(s, AHORA))
    texto = inv.informe([inv.a_dict(h) for h in hs], {}, s, "2026-12-21")
    assert "Payday flows" in texto and "Solo fuentes abiertas" in texto


def test_consultas_de_estricta_a_amplia():
    qs = inv.consultas_arxiv("FOMC pre-announcement drift stock returns")
    assert qs[0].startswith("(abs:FOMC AND abs:pre-announcement AND abs:drift)")
    assert all("cat:q-fin.TR" in q and "*" not in q for q in qs)
    assert " OR ti:" in qs[-1]
