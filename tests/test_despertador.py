"""El despertador lanza solo lo atrasado, y ningún trabajo programado puede depender solo del reloj de GitHub."""

import re
from datetime import UTC, datetime
from pathlib import Path

from herramientas import despertador as d

FLUJOS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
# Tienen otro reloj: la cuenta paper, uno externo (cron-job.org); los mercados lanzan su propio turno siguiente.
CON_OTRO_RELOJ = {"paper.yml", "mercados.yml"}


def _h(t: str) -> datetime:
    return datetime.fromisoformat(t).replace(tzinfo=UTC)


def test_lanza_solo_lo_atrasado():
    ahora = _h("2026-12-29T14:10")  # martes
    al_dia = {"investigador.yml": _h("2026-12-29T12:50"), "movimientos.yml": _h("2026-12-29T07:45"), "indicadores.yml": _h("2026-12-29T04:14"),
              "cuentas_cripto.yml": _h("2026-12-29T12:20"), "novedades.yml": _h("2026-12-29T13:30")}
    assert d.atrasados(al_dia, ahora) == []
    tarde = al_dia | {"movimientos.yml": None, "cuentas_cripto.yml": _h("2026-12-29T07:40")}
    assert d.atrasados(tarde, ahora) == ["movimientos.yml", "cuentas_cripto.yml"]
    assert "movimientos.yml" not in d.atrasados({k: v for k, v in tarde.items() if k != "movimientos.yml"}, ahora)  # apagado a mano


def test_espera_a_su_reloj_y_respeta_el_fin_de_semana():
    h = d.HORARIOS["indicadores.yml"]
    assert d.ultimo_turno(h, _h("2026-12-28T22:59")) == _h("2026-12-25T22:20")  # lunes, aún en espera: manda el viernes
    assert d.ultimo_turno(h, _h("2026-12-28T23:00")) == _h("2026-12-28T22:20")


def test_ningun_trabajo_depende_solo_del_reloj_de_github():
    for f in FLUJOS.glob("*.yml"):
        t = f.read_text(encoding="utf-8")
        if "\n  schedule:" in t and f.name not in CON_OTRO_RELOJ:
            assert "\n  workflow_run:" in t or f.name in d.HORARIOS, f"{f.name} necesita un segundo aviso (L-OPS1)"


def test_no_lanza_lo_que_manda_ordenes_ni_se_llama_en_circulo():
    assert not CON_OTRO_RELOJ & set(d.HORARIOS)
    nombre = {f.name: re.search(r"^name: (.+)$", f.read_text(encoding="utf-8"), re.MULTILINE).group(1) for f in FLUJOS.glob("*.yml")}
    avisan = re.search(r"workflows: \[(.+)\]", (FLUJOS / "despertador.yml").read_text(encoding="utf-8")).group(1)
    assert not any(f'"{nombre[f]}"' in avisan for f in ("novedades.yml", "investigador.yml", "experimentador.yml"))
    for f in d.HORARIOS:
        assert (FLUJOS / f).exists() and "workflow_dispatch" in (FLUJOS / f).read_text(encoding="utf-8")
