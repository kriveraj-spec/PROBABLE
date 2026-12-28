import io
import json
import urllib.error
from datetime import UTC, datetime

import pytest

from herramientas import redes as cli
from probable import redes
from tests.test_mente import _raiz

RSS = b"""<?xml version="1.0"?><rss><channel>
<item><title>Fair value gap rules, backtested</title><link>https://blog.example/fvg</link>
<pubDate>Mon, 21 Dec 2026 10:00:00 GMT</pubDate><description>&lt;p&gt;Rules and backtest with transaction costs&lt;/p&gt;</description></item>
<item><title>Malo</title><link>javascript:alert(1)</link></item></channel></rss>"""
REGLAS = {"resumen": "Explica el hueco de valor.", "vende": False, "ideas": [
    {"nombre": "Hueco de valor a las 10", "entrada": "Fair value gap entre 10:00 y 11:00 NY", "salida": "Extremo opuesto o 11:00",
     "mercado": "QQQ", "plazo": "minutos", "dice": "gana 60 % en 2024", "minuto": "03:10"},
    {"nombre": "RSI bajo 30", "entrada": "RSI < 30", "salida": "RSI > 50", "mercado": "SPY", "plazo": "días", "dice": "", "minuto": ""},
    {"nombre": "Confiar en el proceso", "entrada": "", "salida": "", "mercado": "", "plazo": "", "dice": "", "minuto": ""}]}


def http(codigo):
    return urllib.error.HTTPError("https://x", codigo, "x", {}, io.BytesIO())


class Red:
    """Internet de mentira: guarda lo que se pidió."""

    def __init__(self, gemini=REGLAS, caidos=(), robots=b"User-agent: *\nAllow: /"):
        self.pedidos, self.gemini, self.caidos, self.robots = [], gemini, caidos, robots

    def __call__(self, url, cabeceras=None, cuerpo=None, espera=60):
        self.pedidos.append((url, cabeceras or {}, cuerpo))
        if url.endswith("/robots.txt"):
            return self.robots
        if url.startswith(redes.GEMINI):
            if cuerpo["model"] in self.caidos:
                raise http(429)
            texto = self.gemini if isinstance(self.gemini, str) else json.dumps(self.gemini)
            return json.dumps({"steps": [{"type": "user_input", "content": []},
                                         {"type": "model_output", "content": [{"type": "text", "text": texto}]}]}).encode()
        if "/channels?" in url:
            return json.dumps({"items": [] if "NoExiste" in url else [{"contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}]}).encode()
        if "/playlistItems?" in url:
            return json.dumps({"items": [{"contentDetails": {"videoId": "aaaaaaaaaaa"}}]}).encode()
        if "/search?" in url:
            return json.dumps({"items": [{"id": {"videoId": "aaaaaaaaaaa"}}, {"id": {"videoId": "bbbbbbbbbbb"}}]}).encode()
        if "/videos?" in url:
            def v(i, dur, titulo):
                return {"id": i, "snippet": {"channelTitle": "Canal A", "title": titulo, "description": "", "publishedAt": "2026-12-01T00:00:00Z"},
                        "contentDetails": {"duration": dur}}
            return json.dumps({"items": [v("aaaaaaaaaaa", "PT10M5S", "Estrategia con reglas"), v("bbbbbbbbbbb", "PT30S", "short")]}).encode()
        return RSS


def test_limpio_quita_lo_que_podria_hacer_dano():
    sucio = "<script>x</script> [clic](https://malo.com) @rivera `rm`\n# Título\u202e " + "a" * 500
    t = redes.limpio(sucio, 100)
    assert len(t) <= 100 and not set("<>[]`@#\n\u202e") & set(t) and "malo.com" not in t


@pytest.mark.parametrize(("url", "v"), [
    ("https://www.youtube.com/watch?v=kc4jxkrYG4Q&t=3", "kc4jxkrYG4Q"), ("https://youtu.be/kc4jxkrYG4Q?si=x", "kc4jxkrYG4Q"),
    ("https://m.youtube.com/shorts/kc4jxkrYG4Q", "kc4jxkrYG4Q"), ("https://youtube.com.malo.com/watch?v=kc4jxkrYG4Q", None),
    ("https://www.instagram.com/reel/abc/", None), ("https://www.youtube.com/watch?v=corto", None)])
def test_enlace_video(url, v):
    assert redes.enlace_video(url) == v


def test_concepto_reconoce_nombres_nuevos_de_ideas_viejas():
    assert redes.concepto("ICT Turtle Soup con CRT")[1] == "LAB-R1"
    assert redes.concepto("Opening Range Breakout")[1] == "LAB-68"
    assert redes.concepto("Silver Bullet: fair value gap 10am") == ("bala de plata (ICT)", "LAB-R2")
    assert redes.concepto("mercado de cobre") == ("", "")


def test_robots_manda():
    assert redes.permitido("https://a.com/feed", Red())
    assert not redes.permitido("https://a.com/feed", Red(robots=b"User-agent: *\nDisallow: /feed"))

    def falla(codigo):
        def traer(*a, **k):
            raise http(codigo)
        return traer
    assert redes.permitido("https://a.com/feed", falla(404)) and not redes.permitido("https://a.com/feed", falla(403))


def test_rss_solo_https_y_sin_html():
    ps = redes.parsear_rss(RSS, "B")
    assert len(ps) == 1 and ps[0].publicado == "2026-12-21" and "<p>" not in ps[0].texto


def test_extraer_usa_el_enlace_oficial_y_cambia_de_modelo():
    red = Red(caidos=(redes.MODELOS[0],))
    p = redes.Publicacion("yt:aaaaaaaaaaa", "YouTube", "A", "t", "x", "")
    r = redes.extraer(p, "CLAVE", red)
    assert [q[2]["model"] for q in red.pedidos] == list(redes.MODELOS[:2])
    assert red.pedidos[0][2]["input"][1] == {"type": "video", "uri": "https://www.youtube.com/watch?v=aaaaaaaaaaa"}
    assert all("CLAVE" not in q[0] for q in red.pedidos) and len(r["ideas"]) == 3
    with pytest.raises(OSError):
        redes.extraer(p, "CLAVE", Red(gemini="esto no es json"))


def test_tanda_completa():
    red, estado = Red(), {}
    pegados = [{"enlace": "https://www.instagram.com/reel/abc/", "fuente": "Instagram", "texto": "Compra con FVG a las 10"}]
    nuevas, notas = redes.tanda(estado, [], pegados, "2026-12-23 01:41 Lima", {"youtube": "K1", "gemini": "K2"}, traer=red, pausa=0)
    pedidos = [q[2]["input"][1] for q in red.pedidos if q[0].startswith(redes.GEMINI)]
    assert "FVG a las 10" in pedidos[0]["text"]  # lo que pegó Rivera va primero
    assert not any("bbbbbbbbbbb" in str(q) for q in pedidos)  # un short de 30 s no gasta cupo
    por = {}
    for i in nuevas:
        por.setdefault(i["nombre"], []).append(i["veredicto"])
    assert por["Hueco de valor a las 10"][0] == "nueva y comprobable" and set(por["Hueco de valor a las 10"][1:]) == {"repetida"}
    assert set(por["RSI bajo 30"]) == {"ya probada"} and set(por["Confiar en el proceso"]) == {"sin regla completa"}
    assert not any("K1" in n or "K2" in n for n in notas) and all("K1" not in q[0] for q in red.pedidos)
    otra, _ = redes.tanda(estado, nuevas, pegados, "x", {"youtube": "K1", "gemini": "K2"}, traer=Red(), pausa=0)
    assert otra == []  # no se lee dos veces lo mismo
    texto = redes.informe(nuevas, estado, notas, "hoy")
    assert "Hueco de valor a las 10" in texto and "sin comprobar" in texto


def test_canales_seguidos_sin_gastar_busquedas():
    red = Red()
    videos, sin_leer = redes.ultimos_de_canales(("Uno", "NoExiste"), "K1", red)
    assert sin_leer == ["NoExiste"] and all(v.seguido for v in videos) and videos[0].id == "yt:aaaaaaaaaaa"
    assert not any("/search?" in q[0] or "K1" in q[0] for q in red.pedidos)
    suelto = redes.Publicacion("yt:x", "YouTube", videos[0].autor, videos[0].titulo, videos[0].texto, "")
    assert redes.interes(videos[0], []) == pytest.approx(redes.interes(suelto, []) + 0.5)


def test_lo_pegado_no_pierde_su_lugar_si_sale_en_un_canal():
    red = Red()
    pegado = [{"enlace": "https://youtu.be/bbbbbbbbbbb"}]  # dura 30 s: solo se lee porque lo pegó Rivera
    redes.tanda({}, [], pegado, "x", {"youtube": "K1", "gemini": "K2"}, traer=red, pausa=0)
    assert "bbbbbbbbbbb" in next(str(q) for q in red.pedidos if q[0].startswith(redes.GEMINI))


def test_si_fallan_los_canales_queda_la_busqueda():
    class SinCanales(Red):
        def __call__(self, url, *a, **k):
            if "/channels?" in url:
                raise TimeoutError
            return super().__call__(url, *a, **k)
    red = SinCanales()
    _, notas = redes.tanda({}, [], [], "x", {"youtube": "K1", "gemini": "K2"}, traer=red, pausa=0)
    assert any("aaaaaaaaaaa" in str(q) for q in red.pedidos if q[0].startswith(redes.GEMINI))
    assert any("los canales fallaron" in n for n in notas)


def test_conexion_dice_que_falta_y_que_arreglar():
    bien, notas = redes.conexion({"youtube": "K1", "gemini": "K2"}, Red(), ("Uno",))
    assert bien and any("YouTube: funciona" in n for n in notas) and any(n.startswith("Video: Gemini vio") for n in notas)
    bien, notas = redes.conexion({}, Red())
    assert not bien and "YOUTUBE_API_KEY" in notas[0] and "GEMINI_API_KEY" in notas[1]

    def con(codigo, cuerpo):
        def traer(*a, **k):
            raise urllib.error.HTTPError("https://x", codigo, "x", {}, io.BytesIO(cuerpo))
        return " ".join(redes.conexion({"youtube": "K1", "gemini": "K2"}, traer, ("Uno",))[1])
    assert "no es válida" in con(400, b'{"reason": "API_KEY_INVALID", "key": "K1"}')
    assert "no está activado" in con(403, b'{"reason": "SERVICE_DISABLED"}')
    assert "cupo gratis" in con(429, b"")
    assert "K1" not in con(400, b"API key not valid: K1")


def test_claves_sin_espacios(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", " abc\n")
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    assert cli.claves() == {"gemini": "abc", "youtube": ""}


def test_un_modelo_lento_pasa_al_siguiente_y_la_tanda_tiene_reloj(monkeypatch):
    class Lento(Red):
        def __call__(self, url, cabeceras=None, cuerpo=None, espera=60):
            if cuerpo and cuerpo["model"] == redes.MODELOS[0]:
                raise TimeoutError
            return super().__call__(url, cabeceras, cuerpo, espera)
    assert redes.extraer(redes.Publicacion("yt:aaaaaaaaaaa", "YouTube", "A", "t", "x", ""), "K", Lento())["ideas"]
    monkeypatch.setattr(redes, "MINUTOS_POR_TANDA", -1)
    red, estado = Red(), {}
    _, notas = redes.tanda(estado, [], [{"texto": "idea"}], "x", {"gemini": "K"}, traer=red, pausa=0)
    assert not any(q[0].startswith(redes.GEMINI) for q in red.pedidos) and not estado["vistos"] and "minutos" in notas[-1]


def test_sin_claves_lee_blogs_y_no_inventa():
    estado = {}
    nuevas, notas = redes.tanda(estado, [], [], "x", {}, traer=Red(), pausa=0)
    assert nuevas == [] and estado["por_leer"] and any("GEMINI_API_KEY" in n for n in notas)


def test_tres_fallos_seguidos_paran_la_tanda():
    red = Red(caidos=redes.MODELOS)
    estado = {}
    nuevas, _ = redes.tanda(estado, [], [{"texto": f"idea {k}"} for k in range(6)], "x", {"gemini": "K"}, traer=red, pausa=0)
    assert nuevas == [] and sum(q[0].startswith(redes.GEMINI) for q in red.pedidos) == 3 * len(redes.MODELOS) and not estado["vistos"]


def test_confianza_solo_cambia_con_ideas_probadas_y_sobrevive_al_borrado():
    ideas = [{"autor": "A", "resultado": r} for r in ("", "", "no_pasa")]
    assert redes.confianza(ideas, "B")["confianza"] == 0.333 > redes.confianza(ideas, "A")["confianza"] == 0.25
    assert redes.confianza([{"autor": "A", "resultado": "pasa"}], "A")["confianza"] == 0.5
    filas = [{"fuente": "YouTube", "autor": "A", "visto": "2026-11-01", "resultado": "no_pasa"}, {"fuente": "blog", "autor": "B", "visto": "2026-11-01"}]
    redes.caducar(filas, datetime(2026, 12, 23, tzinfo=UTC))
    assert filas[0]["autor"].startswith("canal ") and filas[1]["autor"] == "B" and redes.confianza(filas, "A")["fallaron"] == 1


@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    raiz = _raiz(tmp_path)
    for n in ("CURADAS", "BANDEJA", "ESTADO", "IDEAS", "FUENTES", "HALLAZGOS", "INFORME"):
        monkeypatch.setattr(cli, n, raiz / getattr(cli, n).relative_to(cli.RAIZ))
    monkeypatch.setattr(cli, "RAIZ", raiz)
    monkeypatch.setattr(cli, "SALIDAS", raiz / "salidas")
    for f in (cli.CURADAS, cli.BANDEJA):
        f.unlink(missing_ok=True)
    return raiz


def test_comandos_y_la_mente_las_encuentra(carpeta, monkeypatch):
    red = Red()
    monkeypatch.setattr(redes.leer_blogs, "__defaults__", (redes.BLOGS, red))
    real = redes.tanda
    monkeypatch.setattr(redes, "tanda", lambda *a, **k: real(*a, **k, traer=red, pausa=0))
    monkeypatch.setenv("GEMINI_API_KEY", "K")
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    with pytest.raises(SystemExit):
        cli.main(["agregar", "https://www.instagram.com/reel/abc/"])
    cli.main(["agregar", "https://youtu.be/aaaaaaaaaaa"])
    cli.main(["tanda"])
    ideas = cli.mente._leer_jsonl(cli.IDEAS)
    nueva = next(i for i in ideas if i["veredicto"] == "nueva y comprobable")
    s = cli.mente.conocer(carpeta, carpeta)
    assert any(h.id.endswith(nueva["id"]) for h in s.hechos)
    cli.main(["resultado", nueva["id"], "no_pasa", "LAB-X"])
    cli.main(["informe"])
    fuentes = json.loads(cli.FUENTES.read_text())
    assert nueva["id"] not in fuentes["cola"] and fuentes["fuentes"][nueva["autor"]]["fallaron"] == 1
    assert "**no pasa** · LAB-X" in cli.INFORME.read_text()


def test_el_resultado_de_la_prueba_llega_a_la_mente(carpeta):
    idea = {"id": "I-1", "nombre": "Bala", "entrada": "a", "salida": "b", "mercado": "c", "plazo": "d", "dice": "", "minuto": "",
            "fuente": "blog", "autor": "X", "enlace": "https://x.com/a", "visto": "2026-12-23 14:30 Lima", "concepto": "",
            "veredicto": "nueva y comprobable", "relacion": "", "prioridad": 1.0, "resultado": "", "prueba": "", "avisos": []}
    ahora = datetime(2026, 12, 24, tzinfo=UTC)
    cli.escribir(cli.CURADAS, [idea])
    arxiv = {"doc": {"id": "2401.1"}, "tema": "fed", "veredicto": "nuevo", "util": True}
    cli.escribir(cli.HALLAZGOS, [])
    cli.tanda(ahora, 0, sin_red=True)
    with cli.HALLAZGOS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(arxiv) + "\n")
    assert cli.mente._leer_jsonl(cli.HALLAZGOS)[0]["util"] is True
    cli.resultado("I-1", "no_pasa", "LAB-R2: pierde")
    cli.tanda(ahora, 0, sin_red=True)
    h = cli.mente._leer_jsonl(cli.HALLAZGOS)
    assert [x["doc"]["id"] for x in h] == ["I-1", "2401.1"] and h[1] == arxiv
    assert h[0]["util"] is False and h[0]["veredicto"] == "idea de redes: no pasa (LAB-R2: pierde)"


def test_el_hueco_invertido_ya_se_probo_y_el_simple_no():
    assert redes.concepto("IFVG con stop hunt") == redes.concepto("Hueco invertido a 1 minuto") == ("hueco invertido (IFVG)", "LAB-R10")
    assert redes.concepto("Fair value gap a las 10") == ("hueco de valor (FVG)", "")
