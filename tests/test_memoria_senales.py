import pandas as pd
import pytest

from herramientas.aprender_senales import reproducir
from probable.memoria_senales import abrir, proponer, resolver

T = pd.Timestamp("2020-01-02 15:00", tz="UTC")
H = pd.Timedelta(hours=1)


def emitir(db, t, activo="SPY", lado=1):
    return proponer(db, activo, t, t + H, lado, "continuacion", 0)


def test_resultado_retrasado_y_reinicio(tmp_path):
    ruta = tmp_path / "recuerdos.sqlite"
    with abrir(ruta) as db:
        r = emitir(db, T)
        assert r["accion"] == "observar" and r["n"] == 0
        with pytest.raises(ValueError, match="vencida"):
            resolver(db, "SPY", T, T, 0.01, 0.008)
        assert emitir(db, T + 2 * H)["n"] == 0
        assert resolver(db, "SPY", T, T + 3 * H, 0.01, 0.008) == "ganancia"
    with abrir(ruta) as db:
        assert r == emitir(db, T)
        assert resolver(db, "SPY", T, T + 3 * H, 0.01, 0.008) == "ganancia"
        assert emitir(db, T + 4 * H)["n"] == 1
        assert emitir(db, T + 5 * H, lado=-1)["n"] == 0
        assert emitir(db, T + 4 * H, activo="QQQ")["n"] == 0
        with pytest.raises(ValueError, match="cambió"):
            resolver(db, "SPY", T, T + 3 * H, -0.01, -0.012)
        with pytest.raises(ValueError, match="fechar"):
            resolver(db, "SPY", T + 2 * H, T + 4 * H, 0.01, 0.009)


def test_recupera_en_sombra_y_limita_ventana():
    with abrir(":memory:") as db:
        for i in range(38):
            t = T + i * 2 * H
            r = emitir(db, t)
            if i == 5:
                assert r["accion"] == "esperar" and r["n"] == 5
            if i == 37:
                assert r["accion"] == "simular" and r["n"] == 30
                assert r["prob_ganar"] == pytest.approx(31 / 32)
            bruto, neto = (0.0001, -0.001) if i < 7 else (0.02, 0.018)
            etiqueta = resolver(db, "SPY", t, t + H, bruto, neto)
            assert etiqueta == ("movimiento_insuficiente" if i < 7 else "ganancia")


def test_repeticion_e_historia_revisada():
    t = pd.date_range(T, periods=7, freq="3h", name="decision")
    d = pd.DataFrame(
        {"activo": "SPY", "lado": 1, "salida": t + H, "regla": 0, "bruto": 0.02, "neto": 0.018},
        index=t,
    )
    with abrir(":memory:") as db:
        a = reproducir(d.iloc[:5], db)
        b = reproducir(d, db)
        pd.testing.assert_frame_equal(a, b.iloc[:5])
        assert b.accion_memoria.iloc[-1] == "simular"
        pd.testing.assert_frame_equal(b, reproducir(d, db))
        d.loc[t[2], "lado"] = 0
        with pytest.raises(ValueError, match="omitió"):
            reproducir(d, db)
