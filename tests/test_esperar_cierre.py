from herramientas import esperar_cierre as ec


def test_espera_hasta_que_publiquen():
    respuestas = iter([["SPY", "QQQ"], ValueError("descarga vacía"), []])
    pausas = []

    def faltan():
        r = next(respuestas)
        if isinstance(r, Exception):
            raise r
        return r

    assert ec.esperar(faltan, pausas.append, intentos=5, pausa=1) == []
    assert pausas == [1, 1]


def test_se_rinde_sin_bloquear():
    pausas = []
    assert ec.esperar(lambda: ["SPY"], pausas.append, intentos=3, pausa=1) == ["SPY"]
    assert len(pausas) == 2  # no duerme después del último intento
