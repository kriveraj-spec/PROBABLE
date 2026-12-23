"""Dibuja un footprint para leerlo a ojo: una columna por vela, una fila por precio y, en cada casilla, lo vendido con
apuro a la izquierda y lo comprado con apuro a la derecha. Debajo, el delta de cada vela y el acumulado."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from probable import footprint as fp

AZUL, ROJO, GRIS = "#256abf", "#c93c37", "#e9e9e7"
TINTA, TINTA2, FONDO = "#191919", "#666666", "#ffffff"


def _corto(x: float) -> str:
    if x >= 1e6:
        return f"{x / 1e6:.1f}M"
    if x >= 1e4:
        return f"{x / 1e3:.0f}k"
    if x >= 1e3:
        return f"{x / 1e3:.1f}k"
    return f"{x:.0f}" if x >= 10 else (f"{x:.1f}" if x >= 0.05 else "0")


def recortar(h: fp.Huella, desde: int) -> fp.Huella:
    """Las velas desde `desde`, con solo los niveles donde hubo operaciones."""
    c, v = h.compra[desde:], h.venta[desde:]
    j = np.flatnonzero((c + v).sum(0) > 0)
    s = slice(j[0], j[-1] + 1)
    return fp.Huella(h.inicio[desde:], h.piso[s], h.paso, c[:, s], v[:, s], h.ohlc[desde:], h.n[desde:],
                     h.delta_max[desde:], h.delta_min[desde:], h.grandes[desde:])


def dibujar(h: fp.Huella, titulo: str, subtitulo: str, ruta: Path, zona: str = "America/Lima", fuente: str = "") -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Rectangle

    l = fp.lecturas(h)
    tot = h.compra + h.venta
    nv, nn = tot.shape
    dc, dv = fp.desequilibrios(h)
    mapa = LinearSegmentedColormap.from_list("lado", ["#e8a19d", GRIS, "#8fb8ea"])
    alto = min(16.0, max(7.0, 0.23 * nn + 4.4))
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ejes = plt.subplots(3, 2, figsize=(2.6 + 1.12 * nv, alto), facecolor=FONDO, sharex="col", squeeze=False,
                             gridspec_kw={"height_ratios": [max(nn * 0.23, 4), 1.3, 1.1], "width_ratios": [nv, 1.5],
                                          "hspace": 0.06, "wspace": 0.02})
    ax, der = ejes[0]
    tam = 7.2 if nn <= 45 else 5.6
    tope = tot.max()
    for i in range(nv):
        if not tot[i].sum() > 0:
            continue
        o, hi, lo, c = h.ohlc[i]
        x0 = i - 0.38
        ax.plot([x0 - 0.05] * 2, [lo, hi], color=TINTA2, lw=1, zorder=1)
        ax.add_patch(Rectangle((x0 - 0.085, min(o, c)), 0.07, max(abs(c - o), h.paso * 0.08),
                               color=AZUL if c >= o else ROJO, lw=0, zorder=2))
        poc = int(np.argmax(tot[i]))
        for j in np.flatnonzero(tot[i] > 0):
            y, parte = h.piso[j], (h.compra[i, j] - h.venta[i, j]) / tot[i, j]
            ax.add_patch(Rectangle((x0, y + h.paso * 0.04), 0.84, h.paso * 0.92, lw=0, zorder=1,
                                   facecolor=mapa((parte + 1) / 2), alpha=0.35 + 0.65 * (tot[i, j] / tope) ** 0.5))
            for x, val, ha, fuerte in ((i + 0.02, h.venta[i, j], "right", dv[i, j]), (i + 0.06, h.compra[i, j], "left", dc[i, j])):
                ax.text(x, y + h.paso / 2, _corto(val), ha=ha, va="center", fontsize=tam, color=TINTA,
                        fontweight="bold" if fuerte else "normal", zorder=4)
            if dc[i, j]:
                ax.add_patch(Rectangle((x0 + 0.80, y + h.paso * 0.04), 0.04, h.paso * 0.92, color=AZUL, lw=0, zorder=3))
            if dv[i, j]:
                ax.add_patch(Rectangle((x0, y + h.paso * 0.04), 0.04, h.paso * 0.92, color=ROJO, lw=0, zorder=3))
        ax.add_patch(Rectangle((x0, h.piso[poc] + h.paso * 0.04), 0.84, h.paso * 0.92, fill=False, ec=TINTA, lw=1.2, zorder=5))
        marca = "A" if l.absorbe_ventas.iloc[i] or l.absorbe_compras.iloc[i] else ""
        if marca:
            abajo = bool(l.absorbe_ventas.iloc[i])
            ax.annotate("absorción", (i, lo if abajo else hi), xytext=(0, -9 if abajo else 9), textcoords="offset points",
                        ha="center", va="center", fontsize=7, color=TINTA, fontweight="bold")
    ax.set_ylim(h.piso[0] - 1.2 * h.paso, h.piso[-1] + 2.2 * h.paso)
    ax.set_xlim(-0.6, nv - 0.4)
    p = fp.perfil(h)
    perf_v, perf_c = h.venta.sum(0), h.compra.sum(0)
    der.barh(h.piso + h.paso / 2, perf_v, height=h.paso * 0.86, color=ROJO, lw=0)
    der.barh(h.piso + h.paso / 2, perf_c, left=perf_v, height=h.paso * 0.86, color=AZUL, lw=0)
    der.set_ylim(ax.get_ylim())
    for y, t in ((p["valor_alto"], "valor alto"), (p["valor_bajo"], "valor bajo")):
        for e in (ax, der):
            e.axhline(y, color=TINTA2, lw=0.8, ls=(0, (4, 3)), zorder=0)
        der.text(der.get_xlim()[1], y, t, ha="right", va="bottom", fontsize=7, color=TINTA2)
    der.set_title("Perfil", fontsize=8, color=TINTA2, loc="left")
    b, d2 = ejes[1][0], ejes[2][0]
    b.bar(range(nv), l.delta, width=0.6, color=np.where(l.delta >= 0, AZUL, ROJO), lw=0)
    lim = max(l.delta.abs().max(), 1e-9)
    for i, (v, r) in enumerate(zip(l.delta, l.delta_rel)):
        if np.isfinite(r):
            b.text(i, v + np.sign(v) * lim * 0.08, f"{100 * r:+.0f} %", ha="center", va="bottom" if v >= 0 else "top", fontsize=7, color=TINTA)
    b.set_ylim(-1.7 * lim, 1.7 * lim)
    b.axhline(0, color=TINTA2, lw=0.8)
    b.set_ylabel("Delta", fontsize=8, color=TINTA2, rotation=0, ha="right", va="center")
    d2.plot(range(nv), l.cvd, color=TINTA, lw=2)
    d2.axhline(0, color=TINTA2, lw=0.8)
    d2.margins(y=0.2)
    d2.set_ylabel("Delta\nacumulado", fontsize=8, color=TINTA2, rotation=0, ha="right", va="center")
    horas = pd.DatetimeIndex(h.inicio, tz="UTC").tz_convert(zona)
    d2.set_xticks(range(nv), [t.strftime("%H:%M") for t in horas])
    for e in (ejes[1][1], ejes[2][1]):
        e.axis("off")
    for e in ejes.ravel():
        e.spines[:].set_visible(False)
        e.tick_params(length=0, labelsize=8, colors=TINTA2)
        e.set_facecolor(FONDO)
    der.set_yticks([])
    der.set_xticks([])
    b.set_yticks([])
    d2.set_yticks([])
    dec = max(0, int(np.ceil(-np.log10(h.paso) - 1e-9)))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.{dec}f}")
    fig.subplots_adjust(left=0.085, right=0.99, top=1 - 1.05 / alto, bottom=0.62 / alto)
    fig.text(0.012, 1 - 0.22 / alto, titulo, fontsize=14, fontweight="bold", color=TINTA, va="center")
    fig.text(0.012, 1 - 0.48 / alto, subtitulo, fontsize=9, color=TINTA2, va="center")
    fig.text(0.012, 1 - 0.72 / alto, "Cada casilla: vendido con apuro | comprado con apuro.  Rojo: mandan las ventas.  Azul: mandan "
             "las compras.  Negrita con borde: un lado triplica al otro en diagonal.  Recuadro: precio con más volumen.",
             fontsize=8, color=TINTA2, va="center")
    fig.text(0.012, 0.16 / alto, fuente, fontsize=7.5, color=TINTA2, va="center")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=150, facecolor=FONDO)
    plt.close(fig)
    return ruta
