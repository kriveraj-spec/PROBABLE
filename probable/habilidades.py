"""Lo que PROBABLE sabe hacer cuando se lo piden con palabras de todos los días (Rivera, 25-dic-2026: «sigue trabajando
en la personalidad y habilidades»).

- Probar una idea: «prueba comprar QQQ un día antes de la Fed» se convierte en un experimento exacto. Si ya lo hizo, cuenta
  cómo salió y no lo repite; si no, queda en `coordinacion/contexto/pedidos_mente.jsonl` y entra en la tanda de la noche con
  el mismo juez que sus propias ideas. Pedirla no la hace más creíble.
- Calcular cuánto se podría perder con un monto, con su rango medido. Es una cuenta, no una invitación.
- Comparar dos activos en lo que sí sabe medir: cuánto se mueven, no cuál subirá.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from probable import experimentador as ex
from probable import mente
from probable.dias import EMPRESAS

PEDIDOS = Path("coordinacion") / "contexto" / "pedidos_mente.jsonl"
POR_NOCHE = 20  # pedidos por tanda: cada prueba gasta un poco de la exigencia de las siguientes

_EVENTOS = (  # lo más específico primero
    ("fin_trimestre", r"(fin|final|cierre) de(l)? trimestre"),
    ("opex_trimestral", r"vencimiento trimestral|triple (hora )?bruja"),
    ("opex", r"\bopex\b|vencimiento (mensual )?de (las )?opciones|tercer viernes"),
    ("reembolso", r"reembolso"),
    ("cupones", r"cupon"),
    ("subasta_larga", r"subasta"),
    ("fomc", r"\bfed\b|fomc|reserva federal"),
    ("ipc", r"\bipc\b|\bcpi\b|inflacion"),
    ("empleo", r"empleo|nominas|\bnfp\b"),
    ("post_feriado", r"despues de(l)? (un )?feriado"),
    ("vispera_feriado", r"feriado"),
    ("quincena", r"quincena"),
    ("dividendo_spy", r"dividendo"),
    ("silencio", r"recompras?|silencio"),
    ("inicio_mes", r"(inicio|principio|comienzo|primer dia) de(l)? mes"),
    ("fin_mes", r"(fin|final|cierre|ultimo dia) de(l)? mes"),
)
_MOMENTOS = (  # lo que se ve en el gráfico al cierre; entra al cierre siguiente
    ("*rsi2_bajo", r"\brsi\b.*(baj|sobrevend)|sobrevendid"),
    ("*rsi2_alto", r"\brsi\b.*(alt|sub|sobrecompr)|sobrecomprad"),
    ("*macd_abajo", r"\bmacd\b.*(abajo|baj)"),
    ("*macd_arriba", r"\bmacd\b"),
    ("*max252", r"maximo (de un|del|anual|de 52)|maximo historico"),
    ("*max20", r"\bmaximo"),
    ("*min20", r"\bminimo"),
    ("*tres_caidas", r"(tres|3) (dias|sesiones)? ?(de )?(caida|cayendo|bajando|seguid\w+ (a la baja|cayendo|bajando))|(cae|baja|caiga|baje) (tres|3)"),
    ("*tres_subidas", r"(tres|3) (dias|sesiones)? ?(de )?(subida|subiendo|seguid\w+ (al alza|subiendo))|(sube|suba) (tres|3)"),
    ("petroleo_salta", r"(sube|salta|suba|salte) (mucho |fuerte )?el petroleo|petroleo (sube|salta|suba|salte)"),
    ("bolsa_cae", r"(cae|caiga|baja fuerte) (mucho |fuerte )?(la bolsa|el mercado)|(la bolsa|el mercado) (cae|caiga)"),
)
_NUM = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5}
_CUANTOS = r"(\d+|un|una|dos|tres|cuatro|cinco)"
_CONTRA = r"contra (el |la |los )?({})"
_SPY = r"spy|mercado|s&p|sp500|indice"
_TLT = r"tlt|bonos?"


def _n(t: str) -> int:
    return _NUM.get(t) or int(t)


def _cercano(n: int, opciones: tuple[int, ...]) -> int:
    return min(opciones, key=lambda o: (abs(o - n), abs(o)))


def leer_idea(texto: str) -> tuple[ex.Espec | None, list[str], list[str]]:
    """(experimento, lo que falta para armarlo, lo que supuse). Solo arma lo que cabe en la gramática del experimentador."""
    from probable import conversacion, dias
    q = mente._norm(texto)
    falta, supuse = [], []

    # Sin acentos pero con sus mayúsculas: DIA es un fondo y «día» es un día.
    modo, limpio = None, "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    for clave, patron in (("vs_SPY", _SPY), ("vs_TLT", _TLT)):
        p = _CONTRA.replace("{}", patron)
        if re.search(p, q):
            modo, limpio = clave, re.sub(p, " ", limpio, flags=re.IGNORECASE)
            break
    activo = conversacion.activo_de(limpio)
    evento = next((k for k, p in (*_EVENTOS, *_MOMENTOS) if re.search(p, q)), None)
    compra, vende = re.search(r"\bcompr|\bsub(e|a|ir)\b|largo", q), re.search(r"\bvend|en corto|\bbaj(a|e|ar)\b", q)
    if modo and vende and not compra:  # la gramática solo compra contra otro activo
        falta.append("una compra: contra otro activo solo sé probar compras")
    elif not modo and re.search(r"contra (lo que|el movimiento)|al reves", q):
        modo = "revierte5"
    elif not modo and re.search(r"\bsigu\w+|\bseguir\b", q):
        modo = "sigue5"
    elif not modo:
        modo = "corto" if vende and not compra else "largo" if compra else None

    if not activo:
        falta.append("qué activo")
    elif activo not in dias.UNIVERSO:
        falta.append(f"otro activo: de {activo} no tengo la historia que hace falta")
    if not evento:
        falta.append("cuándo: una fecha conocida (la Fed, el empleo, el fin de mes, un feriado…) o algo que se vea en el gráfico (un máximo, un mínimo, el RSI bajo, tres caídas…)")
    if not modo:
        falta.append("si es comprar o vender")
    if falta:
        return None, falta, supuse

    desfase = 0
    sin_feriado = re.sub(r"(antes|despues) de(l)? (un )?feriado", "", q)
    if evento in ex.ESTADOS:
        desfase = ex.DESFASES_ESTADO[0]
        supuse.append("que lo veo al cierre y entro al cierre siguiente")
    elif m := re.search(_CUANTOS + r" (dias?|sesion(es)?) antes", sin_feriado):
        desfase = _cercano(-_n(m[1]), ex.DESFASES)
        if desfase != -_n(m[1]):
            supuse.append(f"{abs(desfase)} días antes, que es lo más cercano que sé probar")
    elif re.search(r"\b(vispera|antes)\b", sin_feriado.replace("vispera de feriado", "")):
        desfase = -1
    elif re.search(r"\b(despues|dia siguiente)\b", sin_feriado):
        desfase = 1
    elif evento not in ("vispera_feriado", "post_feriado") and not re.search(r"el (mismo )?dia de", q):
        supuse.append("que entro para el mismo día del evento")
    if m := re.search(r"(manten\w+|durante|quedar\w+|por) " + _CUANTOS + r" (dias?|sesion(es)?)", q):
        n = _n(m[2])
        dias_ = _cercano(n, ex.DIAS)
        if dias_ != n:
            supuse.append(f"que la mantengo {dias_} días, que es lo más cercano que sé probar")
    elif re.search(r"(manten\w+|durante|por) una semana", q):
        dias_ = 5
    else:
        dias_ = 1
        supuse.append("que la mantengo un solo día")
    filtro = "ninguno"
    for clave, patron in (("tend_arriba", r"(solo )?si (viene|esta|va) (subiendo|en alza)|sobre su media|tendencia alcista"),
                          ("tend_abajo", r"(solo )?si (viene|esta|va) (bajando|en baja)|bajo su media|tendencia bajista"),
                          ("vol_alta", r"volatilidad alta|mucha volatilidad|mercado nervioso"),
                          ("vol_baja", r"volatilidad baja|poca volatilidad|mercado tranquilo")):
        if re.search(patron, q):
            filtro = clave
            break
    e = ex.Espec(evento, activo, desfase, dias_, modo, filtro)
    if (modo, activo) in (("vs_SPY", "SPY"), ("vs_TLT", "TLT")):
        return None, ["un activo distinto: no puedo comparar uno contra sí mismo"], supuse
    return e, [], supuse


def _como_salio(x: dict) -> str:
    d, v = x.get("diseno") or {}, x.get("verificacion") or {}
    if not d.get("n"):
        return "Ya la había anotado, pero no encontré casos suficientes para juzgarla."
    out = (f"Ya la probé: en 2016–21 hubo {d['n']} casos, acertó {100 * d['acierto']:.0f} % y en días cualquiera la misma jugada "
           f"acierta {100 * d['acierto_base']:.0f} %.")
    if v.get("n"):
        out += f" Después, en 2022–24, acertó {100 * v['acierto']:.0f} % en {v['n']} casos."
    return out


def pedir(s: mente.Saber, texto: str, anotar: bool = True) -> tuple[list[str], list[str], dict | None]:
    """(líneas, evidencia, pedido por anotar o None). Con `anotar` falso solo ofrece probarla."""
    e, falta, supuse = leer_idea(texto)
    if e is None:
        return ([f"La pruebo encantada, pero me falta saber {falta[0]}." if len(falta) == 1 else
                 "La pruebo encantada, pero me falta saber: " + "; ".join(falta) + ".",
                 "Dímela así: «prueba comprar QQQ un día antes de la Fed y mantener 2 días»."], [], None)
    que = e.describir()
    lineas = [f"Te entendí esto: {que[:1].lower() + que[1:]}." + (f" Supuse {' y '.join(supuse)}." if supuse else "")]
    mio = next((x for x in s.experimentos if x.get("id") == e.id), None)
    larga = s.larga.get(e.id, {}).get("veredicto")
    if mio:
        bien = str(mio.get("veredicto", "")).startswith(("PASA", "prometedora"))
        lineas.append(_como_salio(mio))
        if larga in ("se cae", "eco", "regla vieja"):
            lineas.append("Luego la miré con años más viejos y no aguantó, así que no le creo.")
        else:
            lineas.append("Me gustó, y la sigo de cerca." if bien else "No me convenció.")
        lineas.append("No la repito: probar lo mismo hasta que salga bien sería hacerme trampa. Cámbiale algo (otro activo, otro "
                      "día) y la pruebo.")
        return lineas, [mio["id"]], None
    cerca = [x for x in s.experimentos if (x.get("espec") or {}).get("evento") == e.evento
             and x["espec"].get("activo") == e.activo and x.get("diseno")]
    if cerca:
        pasan = sum(bool(x.get("verificacion")) for x in cerca)
        lineas.append(f"Esa exacta no la he probado. De {e.activo} en esa fecha probé {len(cerca)} parecidas y "
                      + (f"{pasan} pasaron la primera prueba." if pasan else "ninguna pasó, así que no espero mucho."))
    else:
        lineas.append("No he probado nada parecido, me da curiosidad.")
    if not anotar:
        lineas.append("Si quieres que la pruebe, dime «pruébala».")
        return lineas, [x["id"] for x in cerca[:3]], None
    lineas.append("La dejo anotada antes de ver ningún resultado. Entra en la primera tanda de la noche después de que el pedido "
                  "llegue a la rama principal, con el mismo juez que mis ideas: que me la pidas tú no la hace más fácil de pasar.")
    return lineas, [x["id"] for x in cerca[:3]], {"id": e.id, "espec": asdict(e), "texto": texto}


def pendientes(raiz: Path, estado: dict, activos: list[str]) -> list[tuple[ex.Espec, str]]:
    """Pedidos que todavía no se probaron y caben en la gramática, en el orden en que llegaron."""
    hechos, vistos, out = set(estado.get("probados", [])), set(), []
    for p in mente._leer_jsonl(raiz / PEDIDOS):
        try:
            e = ex.Espec(**p["espec"])
        except (KeyError, TypeError):  # línea incompleta: no es una idea
            continue
        if ex.vale(e, activos) and e.id not in hechos and e.id not in vistos:
            vistos.add(e.id)
            out.append((e, f"me la pidió {p.get('de', 'alguien')} el {str(p.get('cuando', ''))[:10]}"))
    return out[:POR_NOCHE]


# ---------------------------------------------------------------- cuánto podría perder
_MONTO = re.compile(r"(\d[\d.,]*) ?(mil\b)?")


def monto_de(pregunta: str) -> float | None:
    q = re.sub(r"s&?p ?500|\d+ (dias?|sesion\w*|semanas?|horas?|veces)", " ", mente._norm(pregunta))
    m = _MONTO.search(q)
    if not m:
        return None
    t = m[1].rstrip(".,")
    t = re.sub(r"[.,](?=\d{3}\b)", "", t).replace(",", ".")  # 1.000 y 1,000 son mil; 50,5 y 50.5 son cincuenta y medio
    try:
        return float(t) * (1000 if m[2] else 1)
    except ValueError:
        return None


def riesgo(s: mente.Saber, pregunta: str, activo: str | None) -> list[str]:
    monto = monto_de(pregunta) or 100.0
    if not activo:
        return ["Dime en qué activo. Por ejemplo: «si pongo 100 en SPY, ¿cuánto puedo perder?»."]
    r = s.rangos.get(activo, {})
    if not r:
        con = ", ".join(sorted(s.rangos)) or "ninguno en esta copia"
        return [f"De {activo} no tengo un rango medido, así que no te invento un número. Lo tengo de: {con}."]
    out = [f"Con {monto:,.0f} en {activo}, según lo que mido (cierre del {r[min(r)]['fecha']}):"]
    for h in sorted(r):
        x = r[h]
        pierde, gana = -monto * min(x["p05"], 0), monto * max(x["p95"], 0)
        out.append(f"- En {h} {'día' if h == 1 else 'días'} de mercado: 9 de cada 10 veces quedas entre perder {pierde:,.2f} y "
                   f"ganar {gana:,.2f}. Una de cada 20 pierdes más que eso.")
    if activo in EMPRESAS:
        out.append("Ojo: si en esos días publica sus resultados del trimestre, suele moverse más de lo que dice esta cuenta.")
    out += ["No hay un tope: una mala noticia puede llevarte más abajo. Tampoco sé si va a subir o bajar.",
            "Es solo la cuenta del riesgo, no una invitación a poner dinero: yo solo practico con dinero ficticio."]
    return out


# ---------------------------------------------------------------- comparar
def comparar(s: mente.Saber, a: str, b: str) -> list[str]:
    from probable import consejo as co
    out = [f"Cuál va a subir más, {a} o {b}, no lo sé: ahí me sale como una moneda."]
    comunes = sorted(set(s.rangos.get(a, {})) & set(s.rangos.get(b, {})))
    if comunes:
        h = comunes[-1]
        plazo = f"{h} {'día' if h == 1 else 'días'}"
        ancho = {x: 100 * (s.rangos[x][h]["p95"] - s.rangos[x][h]["p05"]) / 2 for x in (a, b)}
        mas, menos = sorted((a, b), key=lambda x: -ancho[x])
        if ancho[mas] < 1.1 * ancho[menos]:
            out.append(f"En riesgo van parejos: en {plazo} los dos pueden moverse cerca de {ancho[mas]:.1f} % para cualquier lado.")
        else:
            out.append(f"El más bravo es {mas}: en {plazo} puede moverse cerca de {ancho[mas]:.1f} % para cualquier lado, y {menos}, "
                       f"{ancho[menos]:.1f} %. Si te importa dormir tranquilo, el tranquilo es {menos}.")
    else:
        sin = [x for x in (a, b) if not s.rangos.get(x)]
        out.append(f"Tampoco puedo comparar cuánto se mueven: no tengo rango medido de {' ni de '.join(sin or (a, b))}.")
    w = co.pesos(s.piezas, s.consejo) if s.piezas else {}
    votan = [p for p in s.piezas if w.get(p["id"], {}).get("vota")]
    for x in (a, b):
        suyas = [p["nombre"] for p in votan if f'"{x}"' in json.dumps(p)]
        if suyas:
            out.append(f"{x} tiene a favor que lo toca una señal en la que sí creo: {suyas[0]}.")
    n = Counter((x.get("espec") or {}).get("activo") for x in s.experimentos)
    if n[a] or n[b]:
        out.append(f"Hice {n[a]} experimentos con {a} y {n[b]} con {b}.")
    return out
