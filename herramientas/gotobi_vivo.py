"""Seguimiento sin órdenes de LAB-R9 G2: comprar dólares contra yenes a las 03:00 de Tokio y cerrar a las 09:55 en días de pago.

Anota cada mes completo desde enero de 2027 (adenda 2 de investigacion/LAB_R9.md). No vota ni opera.
Uso: uv run python -m herramientas.gotobi_vivo [comprobar]   (comprobar: solo mira que la fuente siga ofreciendo el mes, sin bajar precios)"""

from __future__ import annotations

import json
import sys
import tempfile
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd

from herramientas.labfd1 import resumir
from herramientas.labr9 import (
    COSTOS,
    FIJACION,
    MADRUGADA,
    PAGINA,
    RAIZ,
    bajar,
    formulario,
    gotobi,
    precio,
)

DESDE, MESES = "2027-01", 24
ESTADO, INFORME = RAIZ / "salidas" / "gotobi_vivo.json", RAIZ / "coordinacion" / "Gotobi.md"


def pendientes(hechos: dict, hoy: date) -> list[pd.Period]:
    """Meses ya terminados que faltan, del más viejo al más nuevo."""
    return [p for p in pd.period_range(DESDE, pd.Period(hoy, "M") - 1, freq="M")[:MESES] if str(p) not in hechos]


def dias_del_mes(p: pd.Period) -> pd.DatetimeIndex:
    import pandas_market_calendars as mcal
    return mcal.get_calendar("JPX").schedule(str(p.start_time.date()), str(p.end_time.date())).index


def medir(p: pd.Period, velas: pd.DataFrame) -> list[dict]:
    """Un registro por día hábil de martes a viernes con precio a las dos horas."""
    h, filas = dias_del_mes(p), []
    pagos = set(gotobi(h, str(p.end_time.date())))
    for d in h[h.day_of_week > 0]:
        v = velas[velas.index.normalize() == d]
        v = v.set_axis(v.index.hour * 60 + v.index.minute)
        entra, sale = precio(v, MADRUGADA), precio(v, FIJACION)
        if pd.notna(entra) and pd.notna(sale):
            filas.append({"fecha": str(d.date()), "pago": d in pagos, "bruto": round((sale - entra) / sale, 7), "costo": round(COSTOS[2] / sale, 7)})
    if len(filas) < 0.8 * (h.day_of_week > 0).sum() or velas.index[-1] < h[-1] + pd.Timedelta(minutes=FIJACION):
        raise ValueError("el mes no está completo en la fuente")
    return filas


def operaciones(meses: dict) -> pd.DataFrame:
    t = pd.DataFrame([f for m in sorted(meses) for f in meses[m]])
    t["fecha"] = [date.fromisoformat(f) for f in t.fecha]
    dia = pd.Series([f.weekday() for f in t.fecha])
    g = t[t.pago]
    normal = dia[g.index].map(t.bruto[~t.pago].groupby(dia[~t.pago]).mean())
    return pd.DataFrame({"fecha": g.fecha, "neto": g.bruto - g.costo, "x": g.bruto - g.costo - normal, "costo": g.costo}).dropna().reset_index(drop=True)


def veredicto(r: dict, meses: int) -> str:
    if meses < MESES:
        return f"Todavía no se juzga: van {meses} de {MESES} meses."
    if r["x"] <= 0:
        return "**Se descarta:** en 24 meses no le ganó a un día normal."
    return "**Se propone a Rivera:** le gana a un día normal, p < 0,05." if r["p"] < 0.05 else "**No demostrado** en 24 meses."


def informe(meses: dict) -> str:
    t = ["# Dólar y yen en los días de pago de Japón · seguimiento sin órdenes", "",
         ("Compra ficticia a las 03:00 de Tokio y venta a las 09:55 los días 5, 10, 15, 20, 25 y 30 (o el hábil anterior), de martes a viernes. "
          "La regla salió de [LAB-R9](../investigacion/LAB_R9.md) y no cambia. No opera ni vota."), ""]
    if not meses:
        return "\n".join([*t, "Empieza con enero de 2027. El primer dato llega cuando la fuente publique ese mes completo.", ""])
    ops = operaciones(meses)
    r = resumir(ops)
    t += [veredicto(r, len(meses)), "", "| mes | operaciones | neto (pb) | exceso contra un día normal (pb) |", "|---|---:|---:|---:|"]
    for m, e in ops.groupby([f"{f:%Y-%m}" for f in ops.fecha]):
        t.append(f"| {m} | {len(e)} | {1e4 * e.neto.mean():+.1f} | {1e4 * e.x.mean():+.1f} |")
    return "\n".join([*t, f"| **todo** | {r['n']} | {r['neto']:+.1f} | {r['x']:+.1f} |", ""])


def seguir(estado: dict, hoy: date, traer=bajar) -> dict:
    """Mira como mucho una vez al día y un mes por vez. Lo ya anotado no se rehace."""
    faltan = pendientes(estado.setdefault("meses", {}), hoy)
    if not faltan or estado.get("mirado") == str(hoy):
        return estado
    estado["mirado"], p = str(hoy), faltan[0]
    try:
        with tempfile.TemporaryDirectory() as c:
            # La madrugada del día 1 en Tokio está en el archivo del mes anterior (hora de Nueva York). En enero no hace falta: es feriado.
            partes = [p] if p.month == 1 else [p - 1, p]
            velas = pd.concat([traer(p.year, Path(c), q.month) for q in partes] if p.year == hoy.year else [traer(p.year, Path(c), None)])
        estado["meses"][str(p)] = medir(p, velas)
        estado.pop("aviso", None)
    except (OSError, ValueError, zipfile.BadZipFile) as e:  # el mes aún no está publicado o la página cambió
        estado["aviso"] = f"{p}: {type(e).__name__}: {e}"
    return estado


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["comprobar"]:
        p = pd.Period(datetime.now(UTC).date(), "M") - 1
        if p.year < datetime.now(UTC).year:
            p = pd.Period(p.year, "Y")
        c = formulario(PAGINA.format(p.year if p.freqstr.startswith("Y") else f"{p.year}/{p.month}"))
        print(f"HistData ofrece {p}: {c['fxpair']} {c['timeframe']} {c['datemonth']}")
        return
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    estado = seguir(estado, datetime.now(UTC).date())
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = informe(estado["meses"]) + (f"\nPendiente: {estado['aviso']}\n" if estado.get("aviso") else "")
    INFORME.write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
