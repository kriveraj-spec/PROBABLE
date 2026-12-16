"""Liga de dirección en vivo: cada competidor dice «sube», «baja» o «paso» ANTES de cada ventana de 2 horas,
y se califica contra «siempre sube» (la deriva) y una moneda (protocolo en investigacion/LAB42.md).

Solo lee el diario intradía (`salidas/intradia.jsonl`, una fila por vela con su cierre y, al madurar, el
rendimiento a 2 horas) y las apuestas externas (`salidas/apuestas_direccion.jsonl`, p. ej. de Claude). No manda
órdenes. Las reglas de promoción están fijas en el protocolo: ningún competidor se promueve solo.
Uso: uv run python -m herramientas.liga_direccion"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable

import numpy as np
import pandas as pd

from herramientas.lab4 import RAIZ
from herramientas.lab39 import bootstrap
from probable import intradia

DIARIO = RAIZ / "salidas" / "intradia.jsonl"
APUESTAS = RAIZ / "salidas" / "apuestas_direccion.jsonl"
# Votos de codex-v1 (LAB-42-CODEX-v1) emitidos por la propia corrida de la nube a la hora de la decisión.
APUESTAS_NUBE = RAIZ / "salidas" / "apuestas_codex.jsonl"
# Rasgos de noticias leídos por Claude (LAB-47), rama apuestas-direccion; los usa la regla congelada noticias-v1.
RASGOS = RAIZ / "salidas" / "rasgos_noticias.jsonl"
# Subastas largas del Tesoro anunciadas, con la hora en que la nube las vio (LAB-50, competidor subastas-v1).
SUBASTAS = RAIZ / "salidas" / "subastas_proximas.jsonl"
# Votos del autoaprendiz (LAB-54): siempre sube o baja, en velas que cierran a :15 y :45 (las que la nube ya tiene).
APUESTAS_AUTO = RAIZ / "salidas" / "apuestas_autoaprendiz.jsonl"
SALIDA = RAIZ / "salidas" / "liga_direccion.json"
RESUMEN = RAIZ / "coordinacion" / "Liga_direccion.md"
FRANJAS = (1, 5, 9, 13, 17)  # decisiones al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 (NY)
TOLERANCIA = pd.Timedelta(minutes=30)  # una apuesta externa vale si se hizo a más tardar 30 min tras el cierre de la vela
MIN_SESIONES, MIN_APUESTAS, ALFA = 40, 200, 0.05
ENTRADA = "2026-12-14"  # primera sesión tras el pre-registro: lo anterior ya se había visto y no cuenta


def _r(p: dict) -> float | None:
    res = p.get("resultado") or p.get("resultado_original")
    return None if res is None else float(res["r"])


def tabla(diario: list[dict]) -> pd.DataFrame:
    """Una fila por (activo, vela) de acciones y ETF con franja, cierre, banda vigente y rendimiento a 2 h."""
    filas = []
    for p in diario:
        if "/" in p["activo"]:  # cripto: fuera de la liga v1 (otro horario y otros costos)
            continue
        t = pd.Timestamp(p["inicio"]).tz_convert(intradia.ZONA)
        franja = (t.hour * 60 + t.minute - (9 * 60 + 30)) // 15
        filas.append({"inicio": t, "fecha": str(t.date()), "activo": p["activo"], "franja": franja, "cierre": p.get("cierre"),
                      "p05": p.get("p05"), "p95": p.get("p95"), "valido": "excluido" not in p, "r": _r(p),
                      "costo": float(p.get("costo") or intradia.costo_ida_vuelta(p["activo"]))})
    if not filas:
        return pd.DataFrame(columns=["inicio", "fecha", "activo", "franja", "cierre", "p05", "p95", "valido", "r", "costo"])
    return pd.DataFrame(filas).sort_values(["activo", "inicio"]).reset_index(drop=True)


def deriva(t: pd.DataFrame) -> pd.Series:
    return pd.Series(1.0, index=t.index)


def moneda(t: pd.DataFrame) -> pd.Series:
    """Control al azar reproducible: el signo sale de un hash de (activo, vela), no de los precios."""
    def signo(a: str, i: pd.Timestamp) -> float:
        return 1.0 if hashlib.sha256(f"{a}|{i.isoformat()}".encode()).digest()[0] % 2 == 0 else -1.0
    return pd.Series([signo(a, i) for a, i in zip(t.activo, t.inicio)], index=t.index)


def ruptura_sigue(t: pd.DataFrame) -> pd.Series:
    """Pista post-hoc de LAB-40 (ETF revirtieron solo 45 %): si la ventana de 2 h que termina en esta vela se salió
    de su banda, apostar a que sigue. Ese resultado se conoce al cierre de esta vela. Si no hubo ruptura: paso (0)."""
    previo = t.set_index(["activo", "inicio"])
    out = pd.Series(0.0, index=t.index)
    for k, (a, i) in enumerate(zip(t.activo, t.inicio)):
        clave = (a, i - intradia.HORIZONTE)
        if clave not in previo.index:
            continue
        q = previo.loc[clave]
        if not q.valido or q.r is None or not np.isfinite(q.r) or q.p05 is None or q.p95 is None:
            continue
        if q.r > q.p95:
            out.iloc[k] = 1.0
        elif q.r < q.p05:
            out.iloc[k] = -1.0
    return out


def externas(t: pd.DataFrame, apuestas: list[dict], autor: str) -> tuple[pd.Series, int]:
    """Apuestas de un autor externo. Solo cuentan las hechas antes de TOLERANCIA tras el cierre de la vela."""
    out, tardias = pd.Series(0.0, index=t.index), 0
    idx = {(a, i): k for k, (a, i) in enumerate(zip(t.activo, t.inicio))}
    for x in apuestas:
        if x.get("autor") != autor:
            continue
        i = pd.Timestamp(x["inicio"]).tz_convert(intradia.ZONA)
        if pd.Timestamp(x["hecho_en"]) > i + intradia.VELA + TOLERANCIA:
            tardias += 1
            continue
        k = idx.get((x["activo"], i))
        if k is not None and x.get("dir") in (1, -1, 0):
            out.iloc[k] = float(x["dir"])
    return out, tardias


def calificar(t: pd.DataFrame, d: pd.Series) -> dict:
    """Acierto, rendimiento firmado bruto y neto, y ventaja sobre «siempre sube» en las mismas ventanas."""
    m = (d != 0) & t.r.notna()
    x = t.loc[m].assign(dir=d[m])
    if x.empty:
        return {"apuestas": 0, "sesiones": 0}
    x = x.assign(firmado=x.dir * x.r, neto=x.dir * x.r - x.costo, extra=x.dir * x.r - x.r)
    por_dia = x.groupby("fecha")[["neto", "extra"]].mean()
    res = {"apuestas": len(x), "sesiones": int(por_dia.shape[0]), "sube_%": 100 * float((x.dir > 0).mean()),
           "acierto_%": 100 * float((x.firmado > 0).mean()), "bruto_pb": 1e4 * float(x.firmado.mean()),
           "neto_pb": 1e4 * float(x.neto.mean()), "sobre_deriva_pb": 1e4 * float(x.extra.mean())}
    if len(por_dia) >= 20:  # con menos sesiones que un bloque del bootstrap, p no significa nada
        res["p_neto"] = bootstrap(por_dia.neto.to_numpy(), semilla=42)["p"]
        res["p_sobre_deriva"] = bootstrap(por_dia.extra.to_numpy(), semilla=42)["p"]
    res["candidato"] = bool(res["sesiones"] >= MIN_SESIONES and res["apuestas"] >= MIN_APUESTAS
                            and res.get("p_neto", 1) < ALFA and res.get("p_sobre_deriva", 1) < ALFA)
    return res


RINCONES = RAIZ / "calibraciones" / "lab43_rincones.json"


def rincones_v1(t: pd.DataFrame) -> pd.Series:
    """LAB-43, tabla congelada: si (activo, franja, tercil del movimiento desde el cierre de la vela de 9:30) es un
    rincón elegido, apuesta su dirección; si no, pasa. Solo usa velas cerradas a la hora de decidir."""
    out = pd.Series(0.0, index=t.index)
    if not RINCONES.exists() or "c0" not in t:
        return out
    tab = json.loads(RINCONES.read_text(encoding="utf-8"))
    elegidos = {(r["activo"], int(r["franja"]), int(r["tercil"])): float(r["dir"]) for r in tab.get("rincones", [])}
    if not elegidos:
        return out
    for k, (a, f, c, c0) in enumerate(zip(t.activo, t.franja, t.cierre, t.c0)):
        corte = tab["cortes"].get(a, {}).get(str(int(f)))
        if corte is None or c is None or c0 is None or not np.isfinite(c0) or not c0:
            continue
        m = c / c0 - 1
        terc = 0 if m <= corte[0] else (1 if m <= corte[1] else 2)
        out.iloc[k] = elegidos.get((a, int(f), terc), 0.0)
    return out


COMPETIDORES: dict[str, Callable[[pd.DataFrame], pd.Series]] = {
    "siempre sube (deriva)": deriva, "moneda (control)": moneda, "ruptura sigue (LAB-40)": ruptura_sigue,
    "rincones-v1 (LAB-43)": rincones_v1}


def autoaprendiz(diario: list[dict], apuestas: list[dict]) -> dict:
    """LAB-54/55: cada versión se califica en sus propias ventanas (franjas de :15 y :45), con «siempre sube» en esas
    mismas ventanas como referencia, y el Brier de sus probabilidades. «Contrario de v1» (post-hoc, tras ver LAB-54:
    AUC 0,48) solo se mide en vivo como evidencia prospectiva; no tiene votos propios."""
    from herramientas.autoaprendiz_vivo import ENTRADA as ENTRADA_AUTO
    from herramientas.autoaprendiz_vivo import PESOS_VERSION
    from probable import velas
    t = tabla(diario)
    if t.empty:
        return {}
    t = t.loc[t.franja.isin(velas.FRANJAS) & (t.fecha >= ENTRADA_AUTO)].reset_index(drop=True)
    if t.empty:
        return {}
    idx = {(a, i.value): k for k, (a, i) in enumerate(zip(t.activo, t.inicio))}
    out, alguno = {}, pd.Series(0.0, index=t.index)
    for autor in PESOS_VERSION:
        d, tardias = externas(t, apuestas, autor)
        res = calificar(t, d) | {"tardias": tardias}
        p = pd.Series(np.nan, index=t.index)
        for x in apuestas:
            if x.get("autor") == autor and "p" in x:
                k = idx.get((x["activo"], pd.Timestamp(x["inicio"]).value))
                if k is not None:
                    p.iloc[k] = float(x["p"])
        m = p.notna() & t.r.notna() & (d != 0)
        if m.any():
            res["brier"] = float(((p[m] - (t.r[m] > 0)) ** 2).mean())
        out[f"{autor} (LAB-54/55, velas :15/:45)"] = res
        if autor == "autoaprendiz-v1":
            out["contrario de autoaprendiz-v1 (post-hoc, solo vivo)"] = calificar(t, -d)
        alguno = alguno.where(alguno != 0, d)
    out["siempre sube en esas ventanas (referencia)"] = calificar(t, deriva(t).where(alguno != 0, 0.0))
    return out


def liga(diario: list[dict], apuestas: list[dict], rasgos: list[dict] | None = None,
         subastas: list[dict] | None = None, auto: list[dict] | None = None) -> dict:
    res_auto = autoaprendiz(diario, auto or [])
    t = tabla(diario)
    if not t.empty:
        # Cierre de la vela de 9:30 del mismo día (para rincones-v1); se calcula antes de quedarse con las franjas.
        c0 = t.loc[t.franja == 0].set_index(["activo", "fecha"])["cierre"]
        t["c0"] = [c0.get((a, f), np.nan) for a, f in zip(t.activo, t.fecha)]
        t = t.loc[t.franja.isin(FRANJAS) & (t.fecha >= ENTRADA)].reset_index(drop=True)
    if t.empty:
        return res_auto
    votos = {n: f(t) for n, f in COMPETIDORES.items()}
    from herramientas.noticias import noticias_v1
    votos["noticias-v1 (LAB-47)"] = noticias_v1(t, rasgos or [])
    from herramientas.subastas import subastas_v1
    votos["subastas-v1 (LAB-50)"] = subastas_v1(t, subastas or [])
    # LAB-T8: decisor integral (todas las señales validadas + costo + noticias como veto + Kelly + freno).
    from herramientas import integral
    votos["integral-v1 (LAB-T8)"], extra_integral = integral.votos(t, rasgos or [], votos["subastas-v1 (LAB-50)"])
    from herramientas import forzado
    pf = forzado.probabilidad(t, rasgos or [])
    votos["forzado-v1 (LAB-48)"] = forzado.votos(pf)
    extra: dict[str, dict] = {"forzado-v1 (LAB-48)": forzado.brier(t, pf), "integral-v1 (LAB-T8)": extra_integral}
    for autor in sorted({x.get("autor") for x in apuestas if x.get("autor")}):
        d, tardias = externas(t, apuestas, autor)
        votos[f"{autor} (en vivo)"] = d
        extra[f"{autor} (en vivo)"] = {"tardias": tardias}
    # LAB-T1: copia al competidor con mejor neto de las 20 sesiones previas (solo si es claramente positivo).
    from herramientas import mano_caliente
    mc, copiado = mano_caliente.votos(t, votos)
    votos["mano-caliente-v1 (LAB-T1)"] = mc
    extra["mano-caliente-v1 (LAB-T1)"] = {"copio": copiado}
    res = {n: calificar(t, d) | extra.get(n, {}) for n, d in votos.items()}
    return res | res_auto


def _leer(ruta) -> list[dict]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    res = liga(_leer(DIARIO), _leer(APUESTAS) + _leer(APUESTAS_NUBE), _leer(RASGOS), _leer(SUBASTAS), _leer(APUESTAS_AUTO))
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    def v(r: dict, k: str, f: str = "{:+.1f}") -> str:
        return f.format(r[k]) if k in r else "—"

    filas = ["| Competidor | Apuestas | Sesiones | Dice sube | Acierto | Bruto (pb) | Neto (pb) | Sobre la deriva (pb) | p | ¿Candidato? |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        filas.append(f"| {n} | {r.get('apuestas', 0)} | {r.get('sesiones', 0)} | {v(r, 'sube_%', '{:.0f} %')} | "
                     f"{v(r, 'acierto_%', '{:.1f} %')} | {v(r, 'bruto_pb')} | {v(r, 'neto_pb')} | {v(r, 'sobre_deriva_pb')} | "
                     f"{v(r, 'p_sobre_deriva', '{:.3f}')} | {'sí' if r.get('candidato') else 'no'} |")
    RESUMEN.write_text("\n".join([
        "# Liga de dirección en vivo", "",
        ("Generado por `herramientas/liga_direccion.py` (protocolo en `investigacion/LAB42.md`). Cada competidor apuesta "
        "sube o baja para las 2 horas siguientes al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 (NY), "
        "antes de que pase. «Sobre la deriva» compara con comprar siempre en las mismas ventanas; p es unilateral "
        "(bootstrap por bloques de sesiones)."), "",
        (f"Candidato = al menos {MIN_SESIONES} sesiones y {MIN_APUESTAS} apuestas, neto > 0 y sobre la deriva > 0, ambos "
        f"con p < {ALFA}. Un candidato no opera solo: pasa a revisión y, si se aprueba, a un libro paper con control."), "",
        *(filas if res else ["Sin apuestas calificadas todavía (la liga cuenta desde " + ENTRADA + ")."]), "",
        *[f"- {n}: Brier {r['brier']:.4f} (moneda 0,25). " + "; ".join(f"confianza {k.split('_', 2)[2]}: {x}"
          for k, x in r.items() if k.startswith("acierto_confianza")) for n, r in res.items() if "brier" in r], ""]),
        encoding="utf-8")
    print("\n".join(filas))


if __name__ == "__main__":
    main()
