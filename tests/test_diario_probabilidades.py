import pandas as pd
import pytest

from herramientas.memoria_probabilistica import puntajes, reproducir
from probable import diario_probabilidades as diario
from probable.memoria_senales import abrir


def ventanas():
    t = pd.date_range("2020-03-01", periods=7, freq="1h", tz="UTC")
    return pd.DataFrame(
        {
            "activo": "SPY",
            "tarde": 0.0,
            "impulso": -0.02,
            "riesgo": 0.01,
            "salida": t + pd.Timedelta("2h"),
            "bruto": [0.01, -0.03, 0.0, 0.0001, 0.02, -0.02, 0.0],
        },
        index=t,
    )


def test_interrumpir_con_pendientes_reanudar_y_reintentar(tmp_path):
    p = ventanas()
    esperado, referencia = reproducir(p)
    ruta = tmp_path / "memoria.sqlite"
    with abrir(ruta) as db:
        parte, estado = reproducir(p, db, hasta=p.index[3])
        assert estado["vencidos"] == 2 and parte.resultado.isna().sum() == 2
        assert puntajes(parte).turnos.eq(2).all()
    with abrir(ruta) as db:
        with pytest.raises(ValueError, match="pendiente anterior"):
            reproducir(p.iloc[4:], db)
        for _ in range(2):
            completo, estado = reproducir(p, db)
            pd.testing.assert_frame_equal(completo, esperado)
            assert estado == referencia
        assert db.execute("select count(*) from prob_evento_v1").fetchone()[0] == len(p)
        revisado = p.copy()
        revisado.iloc[1, revisado.columns.get_loc("bruto")] *= -1
        with pytest.raises(ValueError, match="Cambió un resultado"):
            reproducir(revisado, db)
        assert diario.leer_estado(db, "SPY") == referencia


def test_recepcion_tardia_no_reescribe_la_prediccion(tmp_path):
    t = ventanas().index
    with abrir(tmp_path / "memoria.sqlite") as db:
        diario.preparar_diario(db)
        rasgos = {"tarde": 0, "impulso": 0.1, "riesgo": 0.01}
        diario.emitir(db, "A", t[0], t[1], **rasgos)
        assert diario.emitir(db, "A", t[2], t[4], **rasgos)["vencidos"] == 0
        with pytest.raises(ValueError, match="fuera de orden"):
            diario.resolver(db, "A", t[0], t[1], 0.01, "largo")
        diario.resolver(db, "A", t[0], t[3], 0.01, "largo")
        assert diario.emitir(db, "A", t[3], t[6], **rasgos)["vencidos"] == 1
        assert diario.emitir(db, "A", t[2], t[4], **rasgos)["vencidos"] == 0
        with pytest.raises(ValueError, match="ventana ya emitida"):
            diario.emitir(db, "A", t[2], t[5], **rasgos)
        assert diario.emitir(db, "B", t[3], t[4], **rasgos)["vencidos"] == 0
