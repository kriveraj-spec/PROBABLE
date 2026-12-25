from datetime import UTC, datetime

from probable import situacion as si

AHORA = datetime(2026, 12, 11, 18, 0, tzinfo=UTC)  # 13:00 de Lima
P1 = {"SPY": {"fecha": "2026-12-10", "cierre": 700.0, "p05": -0.02}}
P2 = {"SPY": {"inicio": "2026-12-10 20:45", "cierre": 700.0, "p05": -0.01, "entrar": False, "porque": "no cubre el costo"},
      "QQQ": {"inicio": "2026-12-10 20:45", "cierre": 600.0, "p05": -0.01, "entrar": True, "porque": "ventaja > costo"}}
LIBROS = {"agente": {"acciones": {"SPY": 2.0}}, "otro": {"acciones": {"SPY": 1.0, "XLK": 3.0}}}
DIARIA = datetime(2026, 12, 11, 21, 30, tzinfo=UTC)
CORRIDA = datetime(2026, 12, 11, 18, 30, tzinfo=UTC)


def evaluar(posiciones, ops=(), pendientes=(), p1=P1, vigilados=("SPY", "QQQ", "IWM")):
    return si.evaluar(AHORA, posiciones, LIBROS, list(ops), p1, P2, set(pendientes), DIARIA, CORRIDA, list(vigilados))


def test_posiciones_primero_y_contrato():
    ops = [{"fecha": "2026-12-11", "estrategia": "rebote_15m", "simbolo": "SPY", "cantidad": 7.0, "senal_precio": 701.0,
            "precio_entrada": 701.0, "vence": "2026-12-11T14:05:00-05:00"}]
    lineas, avisos = evaluar({"SPY": {"cantidad": 10.0, "precio": 699.0}, "XLK": {"cantidad": 3.0, "precio": 300.0}}, ops)
    assert [x.origen for x in lineas][:3] == ["horas", "libros", "libros"]  # posiciones antes que vigilancia
    h = lineas[0]
    assert h.estado == "MANTENIMIENTO" and "693.99" in h.invalidacion and h.proxima_revision == "11-12 13:30"
    spy = next(x for x in lineas if x.origen == "libros" and x.activo == "SPY")
    assert spy.estado == "MANTENIMIENTO" and "686.00" in spy.invalidacion  # 10 − 7 de horas = 3 de los libros
    assert spy.proxima_revision.startswith("11-12 16:30")
    assert next(x for x in lineas if x.activo == "QQQ").estado == "ENTRADA"
    assert not avisos


def test_invalidacion_rota_propone_reducir_sin_ordenar():
    lineas, _ = evaluar({"SPY": {"cantidad": 3.0, "precio": 680.0}})
    spy = next(x for x in lineas if x.activo == "SPY")
    assert spy.estado == "REDUCCIÓN" and spy.rota and "no es una orden" in spy.accion


def test_descuadre_bloquea_entradas():
    lineas, avisos = evaluar({"SPY": {"cantidad": 5.0, "precio": 700.0}})
    assert any("no cuadra" in a for a in avisos)
    assert "conciliación" in next(x for x in lineas if x.activo == "SPY").accion
    assert next(x for x in lineas if x.activo == "QQQ").estado == "ESPERA"  # ya no ENTRADA


def test_orden_pendiente_no_es_descuadre():
    lineas, avisos = evaluar({"SPY": {"cantidad": 5.0, "precio": 700.0}}, pendientes={"SPY", "XLK"})
    assert not avisos
    assert next(x for x in lineas if x.activo == "SPY").estado == "REDUCCIÓN"
    assert next(x for x in lineas if x.activo == "XLK").estado == "ENTRADA"


def test_datos_vencidos_bloquean():
    _, avisos = evaluar({"SPY": {"cantidad": 3.0, "precio": 700.0}, "XLK": {"cantidad": 3.0, "precio": 1.0}},
                        p1={"SPY": {"fecha": "2026-12-01", "cierre": 700.0, "p05": -0.02}})
    assert any("vencido" in a for a in avisos)


def test_alertas_solo_si_cambia():
    lineas, _ = evaluar({"SPY": {"cantidad": 3.0, "precio": 700.0}, "XLK": {"cantidad": 3.0, "precio": 300.0}})
    primeras = si.nuevas(lineas, {})
    assert {x.activo for x in primeras} == {"QQQ"}  # vigilancia: solo entradas; libros: solo riesgo o descuadre
    previas = {f"{x.origen}|{x.activo}": x.clave() for x in primeras}
    assert si.nuevas(lineas, previas) == []
    rotas, _ = evaluar({"SPY": {"cantidad": 3.0, "precio": 600.0}, "XLK": {"cantidad": 3.0, "precio": 300.0}})
    assert [x.activo for x in si.nuevas(rotas, previas)] == ["SPY"]
    texto = si.redactar(AHORA, rotas, [], si.nuevas(rotas, previas))
    assert "13:00 de Lima" in texto and "REDUCCIÓN ⚠" in texto


def test_invalidacion_sobre_el_ultimo_cierre():
    # pronóstico viejo (cierre 700) pero el último cierre fue 650: el nivel sale de 650, no de 700
    lineas, _ = evaluar({"SPY": {"cantidad": 3.0, "precio": 645.0, "cierre_previo": 650.0}})
    spy = next(x for x in lineas if x.activo == "SPY")
    assert "637.00" in spy.invalidacion and spy.estado == "MANTENIMIENTO" and not spy.rota


def test_del_agente_explica_el_cambio_y_no_mezcla_controles():
    libro = {"efectivo": 0.0, "acciones": {"SPY": 6.0, "QQQ": 4.0}, "previas": {"SPY": 6.0, "XLK": 10.0}}
    p5 = {"SPY": {"p_sube": 0.55, "p05": -0.031, "decision": {"confianza": "baja", "razones": ["solo 1 pronósticos calificados"]}},
          "QQQ": {"p_sube": 0.52}, "IWM": {"p_sube": 0.5}}
    precios = {"SPY": 500.0, "QQQ": 500.0, "XLK": 200.0}
    lineas = si.del_agente(libro, p5, {"SPY": {"p05": -0.02}}, precios, [], DIARIA, {"SPY": 480.0})
    por = {x.activo: x for x in lineas}
    assert por["QQQ"].estado == "ENTRADA" and "40 %" in por["QQQ"].accion
    assert por["XLK"].estado == "SALIDA" and por["IWM"].estado == "ESPERA"
    assert por["SPY"].estado == "MANTENIMIENTO" and "confianza baja" in por["SPY"].motivo and "-3.1 %" in por["SPY"].motivo
    assert por["SPY"].rota and "490.00" in por["SPY"].invalidacion  # 480 < 500 × 0,98
    bloq = si.del_agente(libro, p5, {}, precios, ["Pronóstico a 1 día vencido: entradas bloqueadas."], DIARIA)
    assert next(x for x in bloq if x.activo == "QQQ").estado == "ESPERA"
    # las órdenes agregadas de los libros (con controles al azar) no generan alertas; las del agente sí
    assert all(x.origen == "agente" for x in si.nuevas(lineas + evaluar({"SPY": {"cantidad": 3.0, "precio": 700.0}}, pendientes={"XLK"})[0], {})
               if x.origen != "vigilancia")
    texto = si.redactar(AHORA, lineas, [], [])
    assert texto.index("Qué haría el agente") < texto.index("Posiciones abiertas") and "no** recomendaciones" in texto


def test_pronostico_bloqueado_por_huecos_dice_esperar():
    lineas, _ = si.evaluar(AHORA, {}, {}, [], P1, {}, set(), DIARIA, CORRIDA, ["IWM"], {"IWM"})
    iwm = lineas[0]
    assert iwm.estado == "ESPERA" and "bloqueado" in iwm.motivo


def test_marcador_de_decisiones():
    d = [{"entrar": False, "costo": 0.0002, "resultado": {"r": -0.003}},
         {"entrar": False, "costo": 0.0002, "resultado": {"r": 0.004}},
         {"entrar": True, "costo": 0.0002, "resultado": {"r": 0.001}},
         {"entrar": False, "costo": 0.0002, "resultado": {"r": 0.01}, "excluido": "inválido"},
         {"entrar": False, "costo": 0.0002}]
    tabla = si.marcador(d)
    assert "| ESPERAR | 2 | +5.0 | 50 % |" in tabla and "| ENTRAR | 1 | +10.0 | 100 % |" in tabla
    assert "¿Acierta?" in si.redactar(AHORA, [], [], [], tabla)


def test_vencido_cuenta_sesiones_y_no_feriados():
    lunes = datetime(2026, 12, 28, 15, tzinfo=UTC)
    assert not si.vencido("2026-12-24", lunes)  # la sesión anterior: el 25 fue feriado y luego fin de semana
    assert not si.vencido("2026-12-22", lunes)
    assert si.vencido("2026-12-21", lunes) and si.vencido(None, lunes)


def test_proxima_diaria_es_a_las_1815_de_nueva_york():
    from herramientas.situacion import proxima_diaria
    assert proxima_diaria(datetime(2026, 12, 24, 22, tzinfo=UTC)) == datetime(2026, 12, 24, 23, 15, tzinfo=UTC)
    assert proxima_diaria(datetime(2026, 12, 26, 1, tzinfo=UTC)) == datetime(2026, 12, 28, 23, 15, tzinfo=UTC)
