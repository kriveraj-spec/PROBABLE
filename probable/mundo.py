"""PROBABLE cuenta lo que pasa afuera con lo que leyó de internet: qué cambió, a quién toca, qué espera y si acertó.

Lee `s.mundo` (salidas/novedades_resumen.json, rama `novedades`). Lo de afuera informa y avisa de riesgo; nunca vota: las pruebas
con noticias, reportes y directivos no dieron dirección (LAB-51, 81, 82, 83). Un titular es un dato, no una orden para ella."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

from probable import mente
from probable import novedades as nv

SUENO_MAX = 6  # horas sin leer antes de decir que está a ciegas
TRAMITE = {"interno", "emision", "junta", "votacion", "accionista", "prensa"}


def _t(x: str) -> datetime:
    return datetime.fromisoformat(x)


def _cuando(x: str, ahora: datetime) -> str:
    d, h = _t(x).astimezone(mente.LIMA), ahora.astimezone(mente.LIMA)
    dia = "hoy" if d.date() == h.date() else "ayer" if d.date() == h.date() - timedelta(days=1) else f"el {d.day}/{d.month}"
    return f"{dia} {d:%H:%M}"


def horas_sin_leer(s: mente.Saber, ahora: datetime) -> float | None:
    return (ahora - _t(s.mundo["cuando"])).total_seconds() / 3600 if s.mundo.get("cuando") else None


def salud(s: mente.Saber, ahora: datetime) -> str | None:
    """Qué parte de internet no está viendo, o None si todo anda."""
    h = horas_sin_leer(s, ahora)
    if h is None:
        return "Todavía no tengo lecturas de internet: no sé qué pasó afuera."
    if h > SUENO_MAX:
        return f"Llevo {h:.0f} horas sin leer internet: lo que diga de afuera está viejo."
    caidas = [k for k, v in s.mundo.get("fuentes", {}).items() if v.get("fallas", 0) >= 2 and k != "precios"]
    return f"No me responde: {', '.join(caidas)}. De eso no estoy enterada." if caidas else None


def abiertos(s: mente.Saber, ahora: datetime) -> dict[str, str]:
    """Activos con algo abierto en simulación → en qué señal."""
    from probable import trader
    return {a: z["nombre"] for z, lados in trader.abiertas(s, ahora) for a, _ in lados}


def desde_ultima(s: mente.Saber, ahora: datetime, de: str | None = None) -> datetime:
    """Desde cuándo contar: la última vez que esa persona le habló; como poco desde el último cierre de la bolsa y 12 horas."""
    suyas = [d["cuando"] for d in s.dialogo if d.get("cuando") and (de is None or d.get("de") == de)]
    ny = ahora.astimezone(mente.NY)
    cierres = [c for d in mente.sesiones(ny.date() - timedelta(days=6), ny.date()) if (c := datetime.combine(d, time(16), mente.NY)) <= ny]
    lim = ahora - timedelta(days=4), min([ahora - timedelta(hours=12), *cierres[-1:]])
    if not suyas:
        return lim[1]
    d = datetime.strptime(max(suyas)[:16], "%Y-%m-%d %H:%M").replace(tzinfo=mente.LIMA)
    return min(max(d, lim[0]), lim[1])


def esperado(s: mente.Saber, a: str, ahora: datetime) -> dict | None:
    """La última expectativa de ese activo para una sesión que todavía no cerró."""
    ny = ahora.astimezone(mente.NY)
    x = [e for e in s.mundo.get("expectativas", []) if e["activo"] == a and "fuerte" not in e
         and datetime.combine(date.fromisoformat(e["sesion"]), time(16), mente.NY) > ny]
    return max(x, key=lambda e: (e["sesion"], e["registrada"]), default=None)


def frase_esperado(e: dict) -> str:
    dia = f"{date.fromisoformat(e['sesion']):%d/%m}"
    normal = f"{100 * e['vara']:.0f} %"
    if not e.get("manda"):
        return f"para el {dia} no espero nada fuera de lo normal ({normal} de que se mueva fuerte)"
    k = e["manda"].split(":")[0]
    return (f"para el {dia} hay {100 * e['prob']:.0f} % de que se mueva fuerte, para arriba o para abajo; lo normal en él es {normal}. "
            f"Lo {'sube' if e['prob'] > e['vara'] else 'baja'}: {nv.NOMBRES.get(k, k)}")


def _una(n: dict, ahora: datetime, mios: dict[str, str]) -> str:
    tuyo = [a for a in n["activos"] if a in mios]
    toca = f" Toca {', '.join(n['activos'][:4])}." if n["activos"] and n["fuente"] != "SEC" else ""
    return f"{_cuando(n['publicado'], ahora)} · {n['fuente']}: {n['titulo']}.{toca}" + (f" Ojo: tengo {', '.join(tuyo)} en simulación." if tuyo else "")


def importantes(s: mente.Saber, desde: datetime, mios: dict[str, str]) -> list[dict]:
    """Lo publicado desde entonces, sin trámites ni prensa suelta; primero lo que toca posiciones y activos."""
    x = [n for n in s.mundo.get("novedades", []) if _t(n["publicado"]) >= desde and n["titulo"] and set(n["clases"]) - TRAMITE]
    rango = lambda n: (not set(n["activos"]) & set(mios), not n["activos"], n["clases"] != ["resultados"], -_t(n["publicado"]).timestamp())
    return sorted(x, key=rango)


def _marcador(m: dict) -> str:
    if not m.get("casos") and (n := m.get("sin_cambio")):
        return (f"Ya revisé {n} casos en que leí algo sin esperar nada fuera de lo normal: se movió fuerte en {m['sin_cambio_fuertes']} "
                f"y lo normal eran {m['sin_cambio_normal']:.0f}. "
                "Todavía no venció ninguno en que sí esperara algo distinto.")
    if not m.get("casos"):
        return "Todavía no venció ninguna expectativa mía; las anoto antes de abrir y las reviso al cierre."
    cola = " Aún es poco para creerle." if m["casos"] < 100 or m["sesiones"] < 20 else ""
    return (f"De mis {m['casos']} expectativas ya vencidas, esperaba días fuertes en {100 * m['prometido']:.0f} % y pasó en {100 * m['paso']:.0f} %; "
            f"contra no haber leído nada, mi error {'bajó' if m['mejora_%'] > 0 else 'subió'} {abs(m['mejora_%']):.0f} %.{cola}")


def repaso(s: mente.Saber, k: int = 3) -> list[str]:
    """Lo último que esperaba y cómo salió, incluidos los fallos."""
    x = [e for e in nv.validas(s.mundo.get("expectativas", [])) if e.get("manda")]
    return [f"- {e['activo']} el {date.fromisoformat(e['sesion']):%d/%m}: esperaba movimiento fuerte con {100 * e['prob']:.0f} % y se movió {e['movio']:+.1%}, "
            f"{'fuerte' if e['fuerte'] else 'nada raro'}." for e in sorted(x, key=lambda e: (e["sesion"], abs(e["prob"] - e["vara"])), reverse=True)[:k]]


def contar(s: mente.Saber, ahora: datetime, de: str | None = None, activo: str | None = None) -> list[str]:
    """Qué pasó afuera desde la última vez."""
    mal = salud(s, ahora)
    if not s.mundo:
        return [mal or ""]
    if activo:
        return [*([mal] if mal else []), *de_activo(s, activo, ahora, largo=True)]
    mios, desde = abiertos(s, ahora), desde_ultima(s, ahora, de)
    buenas = importantes(s, desde, mios)
    todas = [n for n in s.mundo.get("novedades", []) if _t(n["publicado"]) >= desde]
    out = [f"Leí internet {_cuando(s.mundo['cuando'], ahora)} (hora de Lima). Desde {_cuando(desde.isoformat(), ahora)} {'salió una cosa' if len(todas) == 1 else f'salieron {len(todas)} cosas'}; "
           + (f"{'esta me importa' if len(buenas) == 1 else f'estas {min(len(buenas), 6)} me importan'}:" if buenas else "nada que me importe: son trámites o prensa suelta.")]
    out += [f"- {_una(n, ahora, mios)}" for n in buenas[:6]]
    prensa: dict[str, int] = {}
    for n in todas:
        if n["fuente"] == "Noticias":
            for a in n["activos"]:
                prensa[a] = prensa.get(a, 0) + 1
    if prensa:
        out.append("De quien más habla la prensa: " + ", ".join(f"{a} ({n})" for a, n in sorted(prensa.items(), key=lambda z: -z[1])[:4]) + ".")
    esp = [e for a in {e["activo"] for e in s.mundo.get("expectativas", [])} if (e := esperado(s, a, ahora)) and e.get("manda") and abs(e["prob"] - e["vara"]) >= 0.03]
    esp.sort(key=lambda e: (e["activo"] not in mios, -abs(e["prob"] - e["vara"])))
    out += [f"Qué espero, {e['activo']}: {frase_esperado(e)}." for e in esp[:3]]
    if not esp:
        out.append("Qué espero: por lo publicado, nada fuera de lo normal en la próxima sesión.")
    out += [_marcador(s.mundo.get("marcador", {})), *repaso(s)]
    out.append("Esto avisa cuánto se puede mover, no hacia dónde: en mis pruebas las noticias no dieron dirección, así que no abro nada por ellas.")
    return [*([mal] if mal else []), *out]


def de_activo(s: mente.Saber, a: str, ahora: datetime, largo: bool = False) -> list[str]:
    """Lo publicado sobre un activo y lo que espera de él. Corto para la decisión de trader."""
    x = [n for n in s.mundo.get("novedades", []) if a in n["activos"] and _t(n["publicado"]) >= ahora - timedelta(days=4)]
    serias = [n for n in x if set(n["clases"]) - TRAMITE and n["titulo"]]
    out = [f"- {_una(n, ahora, {})}" for n in sorted(serias, key=lambda n: n["publicado"], reverse=True)[:5 if largo else 2]]
    prensa = sum(n["fuente"] == "Noticias" for n in x)
    tramites = len(x) - len(serias) - prensa
    if out:
        out.insert(0, f"Lo que se publicó de {a} en los últimos 4 días:")
    elif largo:
        out.append(f"No vi nada importante de {a} en los últimos 4 días.")
    if largo and (prensa or tramites):
        out.append(f"Además, {prensa} notas de prensa y {tramites} trámites.")
    if (e := esperado(s, a, ahora)) and (largo or e.get("manda")):
        out.append(f"Por lo publicado, {frase_esperado(e)}.")
    if not largo and (horas_sin_leer(s, ahora) or 0) > SUENO_MAX:  # `contar` ya lo avisa arriba
        out.insert(0, salud(s, ahora))
    return out


def pensamientos(s: mente.Saber, ahora: datetime) -> list[mente.Pensamiento]:
    """Lo de afuera que le llama la atención sin que nadie pregunte."""
    if not s.mundo:
        return []
    ev, out = ["salidas/novedades_resumen.json (rama novedades)"], []
    if mal := salud(s, ahora):
        out.append(mente.Pensamiento("alerta", mal, ev))
    if (horas_sin_leer(s, ahora) or 0) > SUENO_MAX:
        return out
    mios = abiertos(s, ahora)
    for a in mios:
        if (e := esperado(s, a, ahora)) and e.get("manda") and e["prob"] >= e["vara"] + 0.05:
            out.append(mente.Pensamiento("alerta", f"Tengo {a} abierto en simulación y {frase_esperado(e)}. No cambio la operación, pero el riesgo de ese día es mayor.", ev))
    buenas = importantes(s, ahora - timedelta(hours=24), mios)
    if buenas:
        out.append(mente.Pensamiento("observo", "Afuera, en las últimas 24 horas: " + " | ".join(_una(n, ahora, mios) for n in buenas[:3]), ev))
    if s.mundo.get("marcador", {}).get("casos"):
        out.append(mente.Pensamiento("observo", _marcador(s.mundo["marcador"]), ev))
    return out
