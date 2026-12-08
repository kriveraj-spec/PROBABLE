"""Auditoría de trazas ficticias. No calcula señales ni envía órdenes."""

import unittest
from datetime import UTC, datetime, timedelta
from decimal import Decimal


def instante(texto):
    valor = datetime.fromisoformat(texto)
    if valor.tzinfo is None:
        raise ValueError("falta zona horaria")
    return valor.astimezone(UTC)


def verificar(eventos):
    """Una ejecución de prueba por activo, sin ventas en corto. Devuelve saldo en unidades."""
    vistos = set()
    acciones = set()
    datos = {}
    posiciones = {}
    pendientes = {}
    conectado = True
    anterior = None
    for e in eventos:
        ahora = instante(e["hora"])
        if anterior is not None and ahora < anterior:
            raise ValueError("orden temporal")
        anterior = ahora
        if e["id"] in vistos:
            raise ValueError("evento duplicado")
        vistos.add(e["id"])
        tipo = e["tipo"]
        if tipo in ("reinicio", "desconexion"):
            conectado = False
            datos.clear()
            pendientes.clear()
            continue
        if tipo == "conciliacion":
            real = {k: Decimal(str(v)) for k, v in e["saldos"].items()}
            if real != posiciones:
                raise ValueError("saldo sin conciliar")
            conectado = True
            continue
        activo = e["activo"]
        if tipo in ("vela", "cotizacion"):
            origen = instante(e["origen"])
            disponible = instante(e["disponible"])
            if not origen <= disponible <= ahora:
                raise ValueError("dato futuro")
            if tipo == "vela" and e["cerrada"] is not True:
                raise ValueError("vela incompleta")
            datos[e["id"]] = (tipo, activo, origen, disponible)
            continue
        if tipo not in ("decision", "ejecucion"):
            raise ValueError("evento desconocido")
        if not conectado:
            raise ValueError("sin conciliacion")
        if tipo == "decision":
            vela = datos.get(e["vela"])
            if not vela or vela[:2] != ("vela", activo):
                raise ValueError("vela no disponible")
            clave = (activo, e["estrategia"], vela[2], e["lado"])
            if clave in acciones:
                raise ValueError("decision repetida")
            acciones.add(clave)
            vence = instante(e["vence"])
            if vence <= ahora or e["lado"] not in ("entrada", "salida"):
                raise ValueError("decision invalida")
            pendientes[e["id"]] = (activo, ahora, vence, e["lado"])
            continue
        plan = pendientes.get(e["decision"])
        if not plan or plan[0] != activo:
            raise ValueError("decision no vigente")
        _, inicio, vence, lado = plan
        cot = datos.get(e["cotizacion"])
        if not cot or cot[:2] != ("cotizacion", activo) or cot[2] <= inicio:
            raise ValueError("cotizacion no posterior")
        if ahora >= vence:
            raise ValueError("senal vencida")
        if ahora - cot[2] > timedelta(seconds=5):
            raise ValueError("cotizacion caduca")
        cantidad = Decimal(str(e["cantidad"]))
        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError("cantidad invalida")
        saldo = posiciones.get(activo, Decimal(0))
        saldo += cantidad if lado == "entrada" else -cantidad
        if saldo < 0:
            raise ValueError("salida excesiva")
        if saldo:
            posiciones[activo] = saldo
        else:
            posiciones.pop(activo, None)
        del pendientes[e["decision"]]
    return posiciones


def evento(tipo, identificador, segundo, **otros):
    return dict(tipo=tipo, id=identificador, hora=hora(segundo), activo="DEMO", **otros)


def hora(segundo):
    return f"2026-01-05T15:00:{segundo:02d}+00:00"


def muestra():
    return [
        evento("vela", "v", 1, origen=hora(0), disponible=hora(1), cerrada=True),
        evento(
            "decision",
            "d",
            2,
            vela="v",
            estrategia="G01",
            lado="entrada",
            vence=hora(10),
        ),
        evento("cotizacion", "c", 3, origen=hora(3), disponible=hora(3)),
        evento("ejecucion", "e", 4, decision="d", cotizacion="c", cantidad="0.2"),
    ]


class Bitacora(unittest.TestCase):
    def test_senal_sin_ejecucion(self):
        self.assertEqual(verificar(muestra()[:-1]), {})

    def test_desconexion_preserva_posicion(self):
        self.assertEqual(
            verificar(muestra() + [evento("desconexion", "x", 5)]),
            {"DEMO": Decimal("0.2")},
        )

    def test_cierre_confirmado(self):
        serie = muestra() + [
            evento(
                "decision",
                "s",
                5,
                vela="v",
                estrategia="G01",
                lado="salida",
                vence=hora(12),
            ),
            evento("cotizacion", "q", 6, origen=hora(6), disponible=hora(6)),
            evento("ejecucion", "f", 7, decision="s", cotizacion="q", cantidad="0.2"),
        ]
        self.assertEqual(verificar(serie), {})
        serie[-1]["cantidad"] = "0.3"
        with self.assertRaisesRegex(ValueError, "salida excesiva"):
            verificar(serie)

    def test_reinicio_exige_conciliar_y_evitar_reenvio(self):
        serie = muestra() + [evento("reinicio", "r", 5)]
        repetida = dict(serie[1], id="otra", hora=hora(8))
        with self.assertRaisesRegex(ValueError, "sin conciliacion"):
            verificar(serie + [repetida])
        with self.assertRaisesRegex(ValueError, "saldo sin conciliar"):
            verificar(serie + [evento("conciliacion", "k", 6, saldos={})])
        serie += [
            evento("conciliacion", "k", 6, saldos={"DEMO": "0.2"}),
            dict(serie[0], id="v2", hora=hora(7)),
        ]
        with self.assertRaisesRegex(ValueError, "decision repetida"):
            verificar(serie + [dict(repetida, vela="v2")])

    def test_repeticion(self):
        serie = muestra()
        for cambio, error in [
            ({}, "evento duplicado"),
            ({"id": "e2"}, "decision no vigente"),
        ]:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                verificar(serie + [dict(serie[-1], **cambio)])

    def test_trazas_invalidas(self):
        for i, cambio, error in [
            (0, {"disponible": hora(5)}, "dato futuro"),
            (0, {"cerrada": False}, "vela incompleta"),
            (1, {"hora": hora(0)}, "orden temporal"),
            (1, {"hora": hora(2)[:-6]}, "falta zona horaria"),
            (1, {"activo": "OTRO"}, "vela no disponible"),
            (2, {"origen": hora(2)}, "cotizacion no posterior"),
            (2, {"activo": "OTRO"}, "cotizacion no posterior"),
            (3, {"hora": hora(9)}, "cotizacion caduca"),
            (3, {"hora": hora(10)}, "senal vencida"),
            (3, {"cantidad": "NaN"}, "cantidad invalida"),
        ]:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                serie = muestra()
                serie[i].update(cambio)
                verificar(serie)

    def test_mismo_instante_en_lima(self):
        serie = muestra()
        serie[1]["hora"] = "2026-01-05T10:00:02-05:00"
        self.assertEqual(verificar(serie), verificar(muestra()))


if __name__ == "__main__":
    unittest.main()
