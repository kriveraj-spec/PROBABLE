"""A1. Auditoría retrospectiva del catálogo congelado, sin elegir ganadores."""

from collections import Counter

import numpy as np
import pandas as pd

from probable import laboratorio as lab

ANIOS = (2018, 2019, 2020, 2021)
BOOT = {"n_rep": 2000, "bloque": 5.0, "semilla": 20261208}
ACTIVO = "SPY"


def neto(entrada, salida, factor=1):
    c = lab.costo_lado(ACTIVO) * factor
    return salida * (1 - c) / (entrada * (1 + c)) - 1


def ventanas(b, d, est):
    """Controles admisibles por duración, con todos los días del año, sin filtrar por señal."""
    if est.familia == "diaria":
        i = d.i_ini.to_numpy()
        ent = b.loc[i[: -est.dias]]
        sal = b.loc[i[est.dias :]]
        inicio = ent.timestamp.reset_index(drop=True)
        fin = sal.timestamp.reset_index(drop=True)
        return pd.DataFrame(
            {
                "inicio": inicio,
                "fin": fin,
                "dia": sal.sesion.to_numpy(),
                "precio": ent.open.to_numpy(),
                "salida": sal.open.to_numpy(),
                "grupo": (fin - inicio).dt.total_seconds(),
            }
        )
    # Una entrada inmediatamente después de una de las franjas autorizadas.
    prev = b.franja.shift()
    ent = b.loc[
        b.sesion.isin(d.index) & prev.isin(lab.FRANJAS_INTRADIA) & b.sesion.eq(b.sesion.shift())
    ]
    fin = ent.cierre_sesion
    return pd.DataFrame(
        {
            "inicio": ent.timestamp,
            "fin": fin,
            "dia": ent.sesion,
            "precio": ent.open,
            "salida": ent.sesion.map(d.cierre),
            "grupo": ent.franja + "/" + (fin - ent.timestamp).dt.total_seconds().astype(str),
        }
    )


def contabilizar(b, d, est, op):
    """Vector diario en nominal fijo y control condicional solo para evaluación."""
    v = ventanas(b, d, est).set_index("inicio")
    if not v.index.is_unique:
        raise ValueError("Ventanas duplicadas")
    pnl = pd.Series(0.0, index=d.index)
    control = pnl.copy()
    if op.empty:
        return pnl, control, 0.0, 0.0, 0, 0.0
    posiciones = v.loc[op.entrada_t]
    fin = posiciones.fin.reset_index(drop=True)
    if (
        not fin.eq(op.salida_t).all()
        or not (op.entrada_t < op.salida_t).all()
        or (op.entrada_t < op.salida_t.shift()).any()
        or not np.array_equal(posiciones.precio, op.entrada)
        or not np.array_equal(posiciones.salida, op.salida)
        or not np.allclose(neto(op.entrada, op.salida), op.r, atol=1e-14, rtol=0)
    ):
        raise ValueError("Ejecución o costo incoherente")
    pnl.loc[posiciones.dia] = op.r.to_numpy()
    cuenta = Counter(posiciones.grupo)
    peso = v.grupo.map(cuenta).fillna(0) / v.groupby("grupo").grupo.transform("size")
    minutos = (v.fin - v.index).dt.total_seconds() / 60
    exposicion = (op.salida_t - op.entrada_t).dt.total_seconds().sum() / 60
    if not np.isclose(peso.sum(), len(op)) or not np.isclose(peso @ minutos, exposicion):
        raise ValueError("Referencia con exposición distinta")
    contra = (peso * neto(v.precio, v.salida)).groupby(v.dia).sum()
    control.loc[contra.index] = contra
    doble = neto(op.entrada, op.salida, 2).sum()
    tardio, omitidas = op.r.sum(), 0
    if est.familia == "intradia":
        siguiente = op.entrada_t + pd.Timedelta(minutes=15)
        posible = siguiente < op.salida_t
        precio = b.set_index("timestamp").loc[siguiente[posible], "open"]
        tardio = neto(precio.to_numpy(), op.salida[posible].to_numpy()).sum()
        omitidas = int((~posible).sum())
    return pnl, control, float(doble), float(tardio), omitidas, float(exposicion)


def pliegue(barras, anio):
    # Reconstruir indicadores solo hasta el final del pliegue. El último cierre
    # anterior inicia el estado. Ninguna posición previa puede bloquear un alta.
    b = barras.loc[barras.timestamp.dt.year <= anio].reset_index(drop=True)
    historia = lab.diario(b)
    mascara = np.array([s.year == anio for s in historia.index])
    d = historia.loc[mascara]
    if d.empty or len(historia) - len(d) < 252:
        raise ValueError("Historia insuficiente")
    desde = len(historia) - len(d) - 1
    tramo = historia.iloc[desde:]
    panel, filas = {}, []
    for est in lab.catalogo():
        op = lab.operaciones(est, b, tramo, ACTIVO)
        # En la primera fila de tramo filtro_prev es False. El primer día
        # evaluable ya conoce el rango y el filtro de la sesión anterior.
        pnl, ref, doble, retraso, omitidas, minutos = contabilizar(b, d, est, op)
        panel[est.nombre] = pnl - ref
        filas.append(
            {
                "estrategia": est.nombre,
                "anio": anio,
                "sesiones": len(d),
                "operaciones": len(op),
                "minutos": minutos,
                "neto": float(pnl.sum()),
                "equivalente": float(ref.sum()),
                "doble": doble,
                "retraso": retraso,
                "omitidas": omitidas,
            }
        )
    resumen = {
        "anio": anio,
        "historia_hasta": str(tramo.index[0]),
        "inicio": str(d.index[0]),
        "fin": str(d.index[-1]),
        "sesiones": len(d),
        "historia": desde + 1,
        "mantener": float(neto(d.apertura.iloc[0], d.cierre.iloc[-1])),
    }
    return resumen, filas, pd.DataFrame(panel)


def inferencia(panel):
    if not np.isfinite(panel.to_numpy()).all() or panel.index.has_duplicates:
        raise ValueError("Panel no finito o repetido")
    validas = panel.loc[:, panel.nunique() > 1]
    if validas.empty:
        return {}
    x = validas.rename_axis(index="sesion", columns="estrategia").stack().rename("x").reset_index()
    prueba = lab.bootstrap_max_t(x, **BOOT)
    if not np.isfinite(prueba.t).all():
        raise ValueError("Error estándar degenerado")
    return {
        r.estrategia: {"p_bruto": r.p_bruto, "p_max_t": r.p_ajustado} for r in prueba.itertuples()
    }


def evaluar(b):
    cortes, anuales, paneles = zip(*(pliegue(b, a) for a in ANIOS))
    panel = pd.concat(paneles)
    p = inferencia(panel)
    filas = [fila for grupo in anuales for fila in grupo]
    total = []
    for nombre, grupo in pd.DataFrame(filas).groupby("estrategia"):
        sumas = grupo.drop(columns=["estrategia", "anio"]).sum()
        total.append(
            dict(
                estrategia=nombre,
                operaciones=int(sumas.operaciones),
                minutos=int(sumas.minutos),
                omitidas=int(sumas.omitidas),
                **{
                    c + "_pb": float(sumas[c] * 1e4 / len(panel))
                    for c in ("neto", "equivalente", "doble", "retraso")
                },
                exceso_pb=float(panel[nombre].mean() * 1e4),
                **p.get(nombre, {"p_bruto": None, "p_max_t": None}),
            )
        )
    periodo = b.loc[b.timestamp.dt.year.isin(ANIOS)]
    mantener = neto(periodo.open.iloc[0], periodo.close.iloc[-1])
    return {
        "cortes": list(cortes),
        "anuales": filas,
        "total": total,
        "sesiones": len(panel),
        "mantener_total": float(mantener),
        "mantener_pb": float(mantener * 1e4 / len(panel)),
        "efectivo_pb": 0.0,
        "contrastes": len(p),
        "rechazos": sum(r["p_max_t"] < 0.05 for r in p.values()),
    }
