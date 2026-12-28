'use strict';
{
const $ = id => document.getElementById(id);
const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const C = Object.fromEntries(['fondo', 'linea', 'tinta', 'suave', 'hielo', 'sube', 'baja', 'soporte', 'resist', 'manten'].map(k => [k, css('--' + k)]));
const num = (x, d) => x == null ? '—' : x.toLocaleString('en-US', {minimumFractionDigits: d ?? (Math.abs(x) < 10 ? 3 : 2), maximumFractionDigits: d ?? (Math.abs(x) < 10 ? 3 : 2)});
const pct = (x, d = 0) => x == null ? '—' : (100 * x).toFixed(d) + ' %';
const signo = (x, d = 2) => x == null ? '' : (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(100 * x).toFixed(d) + ' %';
const clase = x => x > 0 ? 'sube' : x < 0 ? 'baja' : 'nada';
const flecha = x => x > 0 ? '▲' : x < 0 ? '▼' : '◆';
const palabra = x => x > 0 ? 'sube' : x < 0 ? 'baja' : 'lateral';
const frase = t => t ? t[0].toUpperCase() + t.slice(1) : '';
const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
const dia = f => { const [, m, d] = String(f).slice(0, 10).split('-'); return +d + ' ' + MES[m - 1]; };
const lima = (t, op) => new Date(t).toLocaleString('es-PE', {timeZone: 'America/Lima', hour12: false, ...op});
const COLOR = {COMPRAR: '#7fe3ad', VENDER: '#ff9d96', MANTENER: '#d3bcff', ESPERAR: '#b7c3ff'};
const TRAZO = ['#ffd479', '#8fd3ff', '#d3bcff', '#8b8b95', '#8b8b95']; // un color por dibujo, del más al menos probable
const CORTOS = ['15m', '1H', '4H'], PLAZOS = [...CORTOS, 'D', 'S', 'M'];
const CAPAS = {lectura: 'Lectura', medias: 'Medias', bandas: 'Bollinger', rsi: 'RSI', macd: 'MACD', niveles: 'Niveles', plan: 'Plan', rango: 'Rango', futuro: 'Dibujos'};
const quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;

let datos, yo, plazo = 'D', velas = [], ficha = 'lectura', filtro = 'todos', leyendo = 0, ultimo = null, carga = 0, falta = '';
const ver = Object.fromEntries(Object.keys(CAPAS).map(k => [k, true])), analizados = new Set();
let recorriendo = false;
const guardadas = {};
let vista = {n: 90, atras: 0}, raton = null, escena = null;

async function traer(u) {
  const r = await fetch(u);
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || 'no pude leer ' + u);
  return r.json();
}

// ------------------------------------------------------------ velas
function agrupar(v, p) {
  if (p !== 'S' && p !== 'M') return v;
  const out = new Map();
  for (const x of v) {
    const f = new Date(x[0] + 'T12:00:00Z');
    if (p === 'S') f.setUTCDate(f.getUTCDate() - (f.getUTCDay() + 6) % 7);
    const k = p === 'M' ? x[0].slice(0, 7) + '-01' : f.toISOString().slice(0, 10), y = out.get(k);
    if (y) { y[2] = Math.max(y[2], x[2]); y[3] = Math.min(y[3], x[3]); y[4] = x[4]; y[5] += x[5]; } else out.set(k, [k, ...x.slice(1)]);
  }
  return [...out.values()];
}
async function cargarVelas(callado) {
  const pedido = ++carga, a = yo.a, corto = CORTOS.includes(plazo), clave = a + (corto ? plazo : 'D');
  if (!callado) { velas = agrupar(guardadas[clave] || [], plazo); falta = velas.length ? '' : 'Trayendo las velas…'; dibujar(); }
  try {
    if (!guardadas[clave] || datos.vivo) guardadas[clave] = await traer(`velas/${a}.json${datos.vivo ? '?plazo=' + (corto ? plazo : 'D') : ''}`);
    if (pedido !== carga) return;
    velas = agrupar(guardadas[clave], plazo);
    falta = velas.length ? '' : 'No hay velas de este plazo.';
  } catch (e) {
    if (pedido !== carga) return;
    falta = velas.length ? 'No pude actualizar las velas: se ven las últimas que llegaron.' : 'Sin velas por ahora. Los niveles, el plan y el rango sí son los que midió PROBABLE.';
  }
  dibujar();
}

// ------------------------------------------------------------ gráfico
// la lectura paso a paso y el dibujo de ese plazo, si todavía no vencieron
const leida = () => yo.analisis?.conclusion && Date.parse(yo.analisis.vence) > Date.now() ? yo.analisis : null;
const enPrecio = p => { // la lectura viene en % desde el cierre de su sesión; con las velas se vuelve precio
  const c = (guardadas[yo.a + 'D'] || []).find(z => z[0] === yo.analisis.sesion)?.[4] ?? (yo.plan?.fecha === yo.analisis.sesion ? yo.plan.cierre : null); return c && p != null ? c * (1 + p / 100) : null;
};
const haciaDonde = l => l?.conclusion.lado || l?.conclusion.inclina || 0, CASO = {acierta: 'Si acierta', falla: 'Si falla', sube: 'Si sube', baja: 'Si baja'};
const metas = l => l?.objetivo ? [enPrecio(l.objetivo.toca_pct), enPrecio(l.objetivo.desmiente_pct)] : [];
const vigente = k => { const x = yo.futuro?.plazos[k]; return x && Date.parse(x.vence) > Date.now() ? x : null; };
const media = (v, n) => { let s = 0; return v.map((x, i) => (s += x[4], i >= n && (s -= v[i - n][4]), i >= n - 1 ? s / n : null)); };
const ema = (xs, k) => { const a = 2 / (k + 1); let e; return xs.map(x => e = e == null ? x : e + a * (x - e)); };
function calcular(v) { // RSI 14, MACD 12-26-9 y Bollinger 20-2 sobre los cierres que se ven en este plazo
  const c = v.map(z => z[4]), n = c.length; let u = 0, d = 0;
  const rsi = c.map((x, i) => { if (!i) return null; const k = x - c[i - 1], a = Math.max(1 / i, 1 / 14); u += a * (Math.max(k, 0) - u); d += a * (Math.max(-k, 0) - d); return i < 14 ? null : u + d ? 100 * u / (u + d) : 50; });
  const r = ema(c, 12), l = ema(c, 26), linea = r.map((x, i) => x - l[i]), senal = ema(linea, 9), m20 = media(v, 20);
  const s20 = m20.map((m, i) => m == null ? null : Math.sqrt(c.slice(i - 19, i + 1).reduce((q, x) => q + (x - m) ** 2, 0) / 20));
  const vol = v.map(z => z[5]), vm = n > 20 ? vol.slice(-21, -1).reduce((q, x) => q + x, 0) / 20 : null;
  return {rsi, linea, senal, barra: linea.map((x, i) => i < 34 ? null : x - senal[i]), m20, s20, m50: media(v, 50), m200: media(v, 200), vol: vm ? vol.at(-1) / vm : null};
}
function dibujar() {
  const cv = $('grafico'), W = cv.clientWidth, H = cv.clientHeight;
  if (!yo || !W) return;
  const r = devicePixelRatio || 1, g = cv.getContext('2d');
  cv.width = W * r; cv.height = H * r; g.setTransform(r, 0, 0, r, 0, 0);
  const p = yo.plan || {}, chico = W < 560, eje = chico ? 62 : 74, pie = 24, volH = velas.length ? 40 : 0;
  const calc = velas.length ? calcular(velas) : null, hojas = calc ? ['rsi', 'macd'].filter(k => ver[k]) : [], hojaH = chico ? 62 : 84;
  const n = Math.min(vista.n, velas.length || 1), fin = velas.length - Math.min(vista.atras, Math.max(0, velas.length - n));
  const ini = Math.max(0, fin - n), v = velas.slice(ini, fin), actual = fin === velas.length;
  const futuro = actual ? (W - eje) * (velas.length ? (chico ? .27 : .24) : .7) : 0;
  const ancho = W - eje - futuro, paso = ancho / Math.max(n, 1), x = i => i * paso + paso / 2;
  const precio = ultimo?.precio ?? (velas.length ? velas.at(-1)[4] : yo.precio);
  const conRango = ver.rango && actual && yo.rangos.length, conPlan = ver.plan && p.lado;

  // escala: velas a la vista, y si se ve el presente, lo que el plan y el rango alcanzan
  let ys = v.flatMap(z => [z[2], z[3]]);
  if (actual && precio) ys.push(precio);
  if (actual && conPlan) ys.push(p.stop, ...p.objetivos);
  if (ver.lectura && actual) { const l = leida(); ys.push(...metas(l), ...(l?.recorridos || []).flatMap(q => q.camino_pct.map(enPrecio))); }
  if (conRango) ys.push(...yo.rangos.filter(z => z.h <= 2).flatMap(z => [z.lo, z.hi]));
  if (!v.length) ys.push(...(p.soportes || []).slice(0, 2).map(z => z.precio), ...(p.resistencias || []).slice(0, 2).map(z => z.precio));
  ys = ys.filter(Number.isFinite);
  if (!ys.length) { aviso('No tengo lecturas de este activo.'); return; }
  let lo = Math.min(...ys), hi = Math.max(...ys); const aire = (hi - lo || hi * .01) * .07; lo -= aire; hi += aire;
  const base = H - pie - hojas.length * hojaH, alto = base - volH, y = z => 8 + (hi - z) / (hi - lo) * (alto - 16);
  g.font = '13px ' + css('--num'); g.textBaseline = 'middle';

  // rejilla
  const bruto = (hi - lo) / 6, mag = 10 ** Math.floor(Math.log10(bruto)), cada = [1, 2, 2.5, 5, 10].map(k => k * mag).find(k => k >= bruto);
  const etiquetas = [];
  for (let z = Math.ceil(lo / cada) * cada; z < hi; z += cada) {
    g.fillStyle = C.linea; g.fillRect(0, Math.round(y(z)), W - eje, 1); etiquetas.push([y(z), num(z)]);
  }
  if (futuro) { const f = g.createLinearGradient(ancho, 0, W - eje, 0); f.addColorStop(0, '#ffffff10'); f.addColorStop(1, '#ffffff04'); g.fillStyle = f; g.fillRect(ancho, 0, futuro, alto); }

  // rango probable: dónde queda 9 de cada 10 veces, medido desde el último cierre
  const pastillas = [], rotulos = [];
  if (conRango) {
    const hs = yo.rangos, tope = 10, fx = h => ancho + futuro * Math.min(1, Math.sqrt(h / tope)), de = hs[0].de, x0 = ancho - paso / 2;
    const fig = new Path2D(); fig.moveTo(x0, y(de)); hs.forEach(z => fig.lineTo(fx(z.h), y(z.hi))); [...hs].reverse().forEach(z => fig.lineTo(fx(z.h), y(z.lo))); fig.closePath();
    g.save(); g.beginPath(); g.rect(0, 0, W - eje, alto); g.clip();
    g.fillStyle = '#a9b8ff2b'; g.fill(fig); g.strokeStyle = '#a9b8ff99'; g.lineWidth = 1; g.setLineDash([3, 4]); g.stroke(fig); g.setLineDash([]);
    if (!chico) { g.fillStyle = C.hielo; g.textAlign = 'center'; hs.forEach(z => { if (y(z.hi) > 22) g.fillText(z.h + ' d', fx(z.h), y(z.hi) - 10); }); }
    g.restore();
  }
  // dibujos: los tres recorridos más probables de la semana, clavados en el cierre y el día en que se hicieron. Lo que ya
  // pasó queda encima de las velas; lo que falta, en la escala de días del rango
  const sem = vigente('semana'), nace = sem ? velas.findIndex(z => z[0] === sem.sesion) : -1;
  if (ver.futuro && actual && nace >= 0 && plazo === 'D') {
    const van = velas.length - 1 - nace, de = velas[nace][4];
    const fx = h => h <= van ? x(nace - ini + h) : ancho + futuro * Math.min(1, Math.sqrt((h - van) / 10));
    g.save(); g.beginPath(); g.rect(0, 0, W - eje, alto); g.clip();
    sem.dibujos.slice(0, 3).forEach((q, k) => {
      g.strokeStyle = TRAZO[k]; g.lineWidth = k ? 1.6 : 2.6; g.beginPath(); g.moveTo(fx(0), y(de));
      q.camino_pct.forEach((z, i) => g.lineTo(fx((i + 1) / 4), y(de * (1 + z / 100)))); g.stroke();
    });
    g.restore();
  }
  // lectura: la serpiente de altos y bajos, el tramo parecido, y el precio que debería tocar contra el que la desmiente
  const lec = ver.lectura && actual ? leida() : null;
  if (lec) {
    const donde = f => { const i = velas.findIndex(z => z[0] >= f); return i < 0 ? null : x(i - ini); };
    if (plazo === 'D' && velas.length) {
      g.save(); g.beginPath(); g.rect(0, 0, ancho, alto); g.clip();
      (lec.parecido?.tramos || []).slice(0, 3).forEach(q => { const a = donde(q.desde), b = donde(q.hasta); if (b == null || b < 0) return; g.fillStyle = '#ffd47922'; g.fillRect(a, 0, b - a, alto); rotulos.push(['Se parece', Math.max(a + 4, 10), 16, g.measureText('Se parece').width, TRAZO[0]]); });
      const gs = (lec.tendencia?.giros || []).map(([f, z]) => [donde(f), enPrecio(z)]).filter(q => q[0] != null && q[1]);
      if (gs.length) {
        g.strokeStyle = TRAZO[0]; g.lineWidth = 2.6; g.lineJoin = 'round'; g.beginPath(); gs.forEach(([a, z], i) => i ? g.lineTo(a, y(z)) : g.moveTo(a, y(z))); g.lineTo(x(v.length - 1), y(velas.at(-1)[4])); g.stroke();
        g.fillStyle = TRAZO[0]; gs.forEach(([a, z]) => { g.beginPath(); g.arc(a, y(z), 4, 0, 7); g.fill(); });
        gs.forEach(([a, z], i) => { // cada alto contra el alto anterior y cada bajo contra el bajo anterior
          if (i < 2 || i < gs.length - 4) return;
          const alto = z > gs[i - 1][1], t = `${alto ? 'Alto' : 'Bajo'} más ${z > gs[i - 2][1] ? 'alto' : 'bajo'}`, w = g.measureText(t).width;
          rotulos.push([t, Math.max(4, Math.min(a - w / 2, ancho - w - 24)), y(z) + (alto ? -14 : 14), w, TRAZO[0]]);
        });
      }
      g.restore();
    }
    const nace = velas.findIndex(z => z[0] === lec.sesion);
    if (plazo === 'D' && nace >= 0 && lec.recorridos?.length) { // posible gráfico: clavado en el cierre en que se hizo
      const van = velas.length - 1 - nace, n = lec.recorridos[0].camino_pct.length, fx = h => h <= van ? x(nace - ini + h) : ancho + futuro * .82 * (h - van) / Math.max(n - van, 1);
      lec.recorridos.forEach((q, k) => { g.globalAlpha = k ? .6 : 1; g.strokeStyle = TRAZO[k]; g.lineWidth = k ? 1.6 : 2.8; g.setLineDash(k ? [5, 4] : []); g.beginPath(); g.moveTo(fx(0), y(velas[nace][4])); q.camino_pct.forEach((z, i) => g.lineTo(fx(i + 1), y(enPrecio(z)))); g.stroke(); });
      g.setLineDash([]); g.globalAlpha = 1;
    }
    metas(lec).map((z, i) => i ? [z, 'Me equivoqué', C.baja] : [z, 'Debería tocar', C.sube]).forEach(([z, t, c]) => {
      if (z == null) return; g.strokeStyle = c; g.lineWidth = 2; g.setLineDash([6, 5]); g.beginPath(); g.moveTo(Math.max(0, ancho - 60), y(z)); g.lineTo(W - eje, y(z)); g.stroke(); g.setLineDash([]);
      pastillas.push({y: y(z), t: num(z), c, nota: t, abajo: z < (velas.at(-1)?.[4] ?? yo.precio)});
    });
  }
  // plan: zona que se gana y zona que se pierde
  if (conPlan && actual) {
    const x0 = ancho + 2, w = futuro - 2, zona = (a, b, c) => { g.fillStyle = c; g.fillRect(x0, Math.min(y(a), y(b)), w, Math.abs(y(a) - y(b))); };
    zona(p.entrada, p.objetivos[1], '#35d39a24'); zona(p.entrada, p.objetivos[0], '#35d39a24'); zona(p.entrada, p.stop, '#ff707038');
    [[p.objetivos[1], 'Obj. 2', C.sube], [p.objetivos[0], 'Obj. 1', C.sube], [p.entrada, 'Entrada', C.tinta], [p.stop, 'Stop', C.baja]].forEach(([z, t, c]) => {
      g.fillStyle = c; g.fillRect(x0, y(z) - .75, w, 1.5); pastillas.push({y: y(z), t: num(z), c, nota: t});
    });
  }
  // niveles donde el precio ya giró
  if (ver.niveles) for (const [zs, c, t] of [[p.soportes, C.soporte, 'Soporte'], [p.resistencias, C.resist, 'Resistencia']])
    (zs || []).forEach((z, i) => {
      if (z.precio < lo || z.precio > hi) return;
      g.strokeStyle = c; g.globalAlpha = i ? .55 : 1; g.lineWidth = i ? 1 : 2; g.setLineDash(i ? [5, 5] : []);
      g.beginPath(); g.moveTo(0, y(z.precio)); g.lineTo(ancho, y(z.precio)); g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
      const txt = `${i ? t[0] + (i + 1) : t} · ${z.toques} ${z.toques === 1 ? 'giro' : 'giros'}`, w = g.measureText(txt).width;
      const arriba = t === 'Resistencia' ? -11 : 11;
      rotulos.push([txt, 10, y(z.precio) + arriba, w, c]);
      if (!i) pastillas.push({y: y(z.precio), t: num(z.precio), c});
    });

  // velas y volumen
  const vmax = Math.max(...v.map(z => z[5]), 1), cuerpo = Math.max(1, Math.min(14, paso * .66));
  v.forEach((z, i) => {
    const c = z[4] >= z[1] ? C.sube : C.baja, cx = x(i);
    g.fillStyle = c; g.fillRect(cx - .6, y(z[2]), 1.2, Math.max(1, y(z[3]) - y(z[2])));
    g.fillRect(cx - cuerpo / 2, Math.min(y(z[1]), y(z[4])), cuerpo, Math.max(1.2, Math.abs(y(z[1]) - y(z[4]))));
    g.globalAlpha = .32; const h = z[5] / vmax * (volH - 8); g.fillRect(cx - cuerpo / 2, base - h, cuerpo, h); g.globalAlpha = 1;
  });
  const linea = (m, yy, c, ancha = 1.4) => { g.strokeStyle = c; g.lineWidth = ancha; g.beginPath(); let hay = false; m.forEach((z, i) => { if (z != null) { hay ? g.lineTo(x(i), yy(z)) : g.moveTo(x(i), yy(z)); hay = true; } }); g.stroke(); return hay; };
  if (calc) {
    const tr = m => m.slice(ini, fin);
    g.save(); g.clip(new Path2D(`M0 0H${ancho}V${alto}H0Z`));
    if (ver.bandas) { const up = tr(calc.m20.map((m, i) => m == null ? null : m + 2 * calc.s20[i])), dn = tr(calc.m20.map((m, i) => m == null ? null : m - 2 * calc.s20[i])); linea(up, y, '#a9b8ff88', 1); linea(dn, y, '#a9b8ff88', 1); }
    let rx = 10;
    if (ver.medias) [['m20', 'Media 20', C.tinta], ['m50', 'Media 50', C.manten], ['m200', 'Media 200', C.resist]].forEach(([k, s, c]) => { if (linea(tr(calc[k]), y, c)) { const w = g.measureText(s).width; rotulos.push([s, rx, alto + 8, w, c]); rx += w + 14; } });
    if (ver.bandas) rotulos.push(['Bollinger', rx, alto + 8, g.measureText('Bollinger').width, C.hielo]);
    g.restore();
    hojas.forEach((k, j) => {
      const y0 = base + j * hojaH + 8, h = hojaH - 12, u = fin - 1; g.fillStyle = C.linea; g.fillRect(0, y0 - 5, W, 1);
      if (k === 'rsi') {
        const yy = z => y0 + (100 - z) / 100 * h, z = calc.rsi[u];
        g.fillStyle = '#a9b8ff12'; g.fillRect(0, yy(70), ancho, yy(30) - yy(70)); [70, 30].forEach(q => { g.fillStyle = C.linea; g.fillRect(0, yy(q), ancho, 1); g.fillStyle = C.suave; g.textAlign = 'left'; g.fillText(q, ancho + 8, yy(q)); });
        linea(tr(calc.rsi), yy, C.hielo, 1.6); if (z != null) rotulos.push([`RSI 14 · ${z.toFixed(0)}`, 10, y0 + 8, 74, C.hielo]);
      } else {
        const b = tr(calc.barra), l = tr(calc.linea.map((q, i) => i < 34 ? null : q)), s = tr(calc.senal.map((q, i) => i < 34 ? null : q)), m = Math.max(...[...b, ...l, ...s].map(q => Math.abs(q || 0)), 1e-9), yy = z => y0 + h / 2 - z / m * h / 2;
        b.forEach((q, i) => { if (q != null) { g.globalAlpha = .55; g.fillStyle = q >= 0 ? C.sube : C.baja; g.fillRect(x(i) - cuerpo / 2, Math.min(yy(0), yy(q)), cuerpo, Math.max(1, Math.abs(yy(q) - yy(0)))); g.globalAlpha = 1; } });
        linea(l, yy, C.tinta, 1.4); linea(s, yy, C.resist, 1.2); const t = `MACD · ${num(calc.linea[u], 2)}`; rotulos.push([t, 10, y0 + 8, g.measureText(t).width, C.tinta]);
      }
    });
  }
  g.textAlign = 'left'; // los nombres van encima de las velas
  rotulos.forEach(([s, rx, ry, w, c]) => { g.fillStyle = C.fondo + 'e6'; g.fillRect(rx - 4, ry - 9, w + 8, 18); g.fillStyle = c; g.fillText(s, rx, ry); });

  // fechas
  g.fillStyle = C.suave; g.textAlign = 'center';
  const salto = Math.max(1, Math.ceil(84 / paso));
  for (let i = salto >> 1; i < v.length; i += salto) if (x(i) < ancho - 34) g.fillText(cuando(v[i][0], true), x(i), H - 11);
  if (futuro) g.fillText(chico ? 'Futuro' : conRango ? 'Próximos días de bolsa' : 'Lo que viene', ancho + futuro / 2, H - 11);

  // precio actual y pastillas del eje, separadas para que no se pisen
  if (actual && precio) {
    g.strokeStyle = C.tinta; g.globalAlpha = .5; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(0, y(precio)); g.lineTo(ancho, y(precio)); g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
    const e = pastillas.find(q => q.nota === 'Entrada');
    if (!e || Math.abs(e.y - y(precio)) > 9) pastillas.push({y: y(precio), t: num(precio), c: C.tinta});
  }
  pastillas.sort((a, b) => a.y - b.y); let piso = 0;
  pastillas.forEach(q => { q.yy = Math.max(q.y, piso + 10); piso = q.yy + 10; });
  let techo = alto; [...pastillas].reverse().forEach(q => { q.yy = Math.min(q.yy, techo - 10); techo = q.yy - 10; });
  g.textAlign = 'left'; g.fillStyle = C.suave;
  etiquetas.forEach(([yy, t]) => { if (pastillas.every(q => Math.abs(q.yy - yy) > 18)) g.fillText(t, W - eje + 8, yy); });
  pastillas.forEach(q => {
    g.fillStyle = q.c; g.beginPath(); g.roundRect(W - eje + 2, q.yy - 9, eje - 4, 18, 5); g.fill(); g.fillStyle = '#04100f'; g.fillText(q.t, W - eje + 8, q.yy + .5);
    if (q.nota) { g.fillStyle = q.c; g.textAlign = 'right'; g.fillText(q.nota, W - eje - 6, q.abajo || q.yy - 11 < 8 ? q.yy + 11 : q.yy - 10); g.textAlign = 'left'; }
  });

  // cruz del ratón
  $('vela').hidden = true;
  if (raton && raton.x < W - eje && raton.y < alto) {
    const i = Math.floor(raton.x / paso), z = v[i], cx = z ? x(i) : raton.x, pz = hi - (raton.y - 8) / (alto - 16) * (hi - lo);
    g.strokeStyle = C.suave; g.lineWidth = 1; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(cx, 0); g.lineTo(cx, H - pie); g.moveTo(0, raton.y); g.lineTo(W - eje, raton.y); g.stroke(); g.setLineDash([]);
    g.fillStyle = C.suave; g.beginPath(); g.roundRect(W - eje + 2, raton.y - 9, eje - 4, 18, 5); g.fill(); g.fillStyle = '#04100f'; g.fillText(num(pz), W - eje + 8, raton.y + .5);
    if (z) { $('vela').hidden = false; $('vela').textContent = `${cuando(z[0])} · abre ${num(z[1])} · máx ${num(z[2])} · mín ${num(z[3])} · cierra ${num(z[4])}`; }
  }
  escena = {paso, ancho};
  aviso(falta);
}
function aviso(t) { $('aviso').hidden = !t; $('aviso').textContent = t; }
function cuando(t, corto) {
  if (typeof t === 'number') return lima(t * 1000, plazo === '15m' && corto ? {hour: '2-digit', minute: '2-digit'} : corto ? {day: 'numeric', month: 'short'} : {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'});
  return plazo === 'M' ? MES[+t.slice(5, 7) - 1] + ' ' + t.slice(0, 4) : dia(t) + (corto ? '' : ' ' + t.slice(0, 4));
}

// ------------------------------------------------------------ decisión
function veredicto(avance) {
  const v = $('veredicto'), p = yo.plan, ch = p?.lado ? p.chances : null; v.className = avance == null ? '' : 'lee'; v.style.setProperty('--v', avance == null ? COLOR[yo.accion] : '#232327');
  v.innerHTML = avance != null ? `<p>${esc(yo.a)} · ${esc(yo.nombre)}</p><b>Analizando…</b><div class="avance"><i style="width:${100 * avance}%"></i></div>`
    : `<p>Qué hacer ahora con ${esc(yo.a)}, en simulación</p><b>${frase(yo.accion.toLowerCase())}</b><p>${yo.analisis && queFicha() === 'lectura' ? esc(porQue()) : yo.accion === 'MANTENER' ? `Ya está ${yo.lado < 0 ? 'vendido' : 'comprado'}${yo.salida ? ` hasta el ${dia(yo.salida)}` : ''}.` : ch ? `Si se ${p.lado > 0 ? 'comprara' : 'vendiera'}, ${pct(ch.objetivo)} llega antes al objetivo y ${pct(ch.stop)} al stop.` : p ? 'El gráfico no tiene un lado claro.' : 'Sin plan medido.'}</p>`;
}
function indicadores(hasta = 99) {
  $('indicadores').hidden = $('capas').hidden = false;
  const c = velas.length && plazo === 'D' ? calcular(velas) : null, val = {};
  if (c) { const r = c.rsi.at(-1); val.rsi_tendencia = val.rsi_reversion = r == null ? '' : r.toFixed(0); val.macd = num(c.linea.at(-1), 2); val.volumen_ruptura = c.vol ? c.vol.toFixed(1) + '×' : ''; val.precio_media_200 = c.m200.at(-1) ? num(c.m200.at(-1)) : ''; }
  $('indicadores').innerHTML = yo.indicadores.map((g, i) => {
    const n = k => g.lista.filter(x => x.lado === k).length, vieja = g.fecha < datos.cierre;
    return `<section class="${i >= hasta ? 'espera' : ''}"><h2>${esc(g.grupo)}<small class="nada">${vieja ? 'del ' + dia(g.fecha) : ''}</small></h2>
      <div class="cuenta"><i style="flex:${n(1)};background:${C.sube}"></i><i style="flex:${n(0)};background:#4a4a52"></i><i style="flex:${n(-1)};background:${C.baja}"></i></div>
      <ul>${g.lista.map(x => `<li title="${esc(x.que)}"><span>${esc(x.n)}${val[x.id] ? ` <span class="nada">${val[x.id]}</span>` : ''}</span><span class="${clase(x.lado)}">${x.lado ? flecha(x.lado) + ' ' + frase(palabra(x.lado)) : 'Neutral'}</span></li>`).join('')}</ul></section>`;
  }).join('');
}
const cartas = xs => `<div class="cartas">${xs.map(([t, b, s, c]) => `<div class="carta" style="--c:${c}">${t}<b>${b}</b><small>${s}</small></div>`).join('')}</div>`;
const trazos = (lineas, titulo) => { // recorridos en % desde el precio de partida
  const t = lineas.flatMap(l => l.v), m = Math.max(...t.map(Math.abs), .01) * 1.08, n = lineas[0].v.length, yy = z => 60 - z / m * 54;
  return `<svg class="trazos" viewBox="0 0 300 120" role="img" aria-label="${esc(titulo)}"><line x1="0" x2="300" y1="60" y2="60" stroke="${C.linea}"/>${[...lineas].reverse().map(l => `<polyline fill="none" stroke="${l.c}" stroke-width="${l.g || 1.6}" ${l.r ? 'stroke-dasharray="5 4"' : ''} points="0,60 ${l.v.map((z, i) => `${(300 * (i + 1) / n).toFixed(1)},${yy(z).toFixed(1)}`).join(' ')}"/>`).join('')}<text x="2" y="11">+${m.toFixed(1)} %</text><text x="2" y="117">−${m.toFixed(1)} %</text></svg>`;
};
const PASOS = {tendencia: 'La tendencia en días', parecido: 'A qué se parece', objetivo: 'Qué debería tocar', corto: 'Lo cortito, en 15 minutos', conclusion: 'Conclusión'};
function parecidos(xs) { // cada tramo con sus propias velas: lo que se parece y, cortado, lo que vino después
  const v = guardadas[yo.a + 'D'] || [];
  return xs.slice(0, 3).map(q => {
    const a = v.findIndex(z => z[0] >= q.desde), b = v.findIndex(z => z[0] >= q.hasta); if (a < 0 || b <= a) return '';
    const s = v.slice(a, b + 1 + Math.max(5, Math.round((b - a) / 3))).map(z => z[4]), lo = Math.min(...s), hi = Math.max(...s), k = b - a;
    const pt = (z, i) => `${(120 * i / (s.length - 1)).toFixed(1)},${(44 - (z - lo) / (hi - lo || 1) * 38).toFixed(1)}`;
    return `<figure><svg viewBox="0 0 120 48" aria-hidden="true"><polyline fill="none" stroke="${C.tinta}" stroke-width="2" points="${s.slice(0, k + 1).map(pt).join(' ')}"/><polyline fill="none" stroke="${TRAZO[0]}" stroke-width="2" stroke-dasharray="4 3" points="${s.slice(k).map((z, i) => pt(z, i + k)).join(' ')}"/></svg><figcaption>${dia(q.desde)} ${q.desde.slice(0, 4)}${q.luego_pct == null ? '' : `<b class="${clase(q.luego_pct)}">luego ${signo(q.luego_pct / 100, 1)}</b>`}</figcaption></figure>`;
  }).join('');
}
const PANEL = {
  lectura() {
    const l = leida(), m = datos.lectura || {}; let h = '';
    const gana = k => { const d = m[k]?.base == null ? 0 : m[k].acierto - m[k].base; return Math.abs(d) < .02 ? 0 : d; }; // menos de 2 puntos no es ventaja
    if (!l) h = '<p class="suave">La última lectura ya venció y falta la nueva.</p>';
    else {
      const o = l.objetivo || {}, [toca, mal] = metas(l), k = l.credibilidad, po = l.recorridos?.length ? l.recorridos : null, va = haciaDonde(l), extra = {
        parecido: () => { const f = parecidos(l.parecido.tramos || []); return f && `<div class="parecidos">${f}</div>`; },
        objetivo: () => toca ? cartas([['Debería tocar', num(toca), o.p_toca == null ? '' : `${pct(o.p_toca)} de tocarlo primero`, C.sube], ['Me equivoqué si toca', num(mal), o.p_desmiente == null ? '' : `${pct(o.p_desmiente)} de tocarlo primero`, C.baja]]) : '',
        corto: () => datos.vivo && datos.mercado ? '<button type="button" id="ver-15">Ver las velas de 15 minutos</button>' : '',
        conclusion: () => (l.conclusion.porque || []).map(t => `<p class="suave">${esc(frase(t))}</p>`).join('')};
      h = `<h3>Credibilidad de esta lectura</h3>` + (k ? `<div class="credito"><b>${pct(k.p)}</b><div class="regla"><i style="width:${100 * k.p}%"></i><u style="left:${100 * k.base}%"></u></div><p>En ${k.n.toLocaleString('en-US')} lecturas parecidas de antes, ${va < 0 ? 'bajó' : 'subió'} como decía el ${pct(k.acierto)}. Decir siempre «${palabra(va)}» acierta el ${pct(k.base)}${Math.abs(k.p - k.base) < .02 ? ': es casi lo mismo que cualquier día' : k.p < k.base ? ': esta lectura le queda por debajo' : gana('conclusion') === 0 ? '. Esa diferencia no se sostuvo: practicando a ciegas, la conclusión acertó lo mismo que el azar' : ''}.</p></div>` : `<p class="suave">${va ? 'Todavía no hay casos parecidos suficientes para medirla.' : 'No hay nada que medir: la lectura no eligió lado.'}</p>`);
      if (po) h += `<h3>Posible gráfico, ${po[0].camino_pct.length} días de bolsa</h3>${trazos(po.map((q, i) => ({v: q.camino_pct, c: TRAZO[i], g: i ? 1.6 : 2.8})), 'Posible gráfico')}<ul class="posibles">${po.map((q, i) => `<li><i style="background:${TRAZO[i]}"></i>${CASO[q.caso] || esc(q.caso)}<b>${pct(q.p)}</b></li>`).join('')}</ul><p class="suave">Así siguieron, en promedio, los tramos parecidos de este mismo gráfico.</p>`;
      h += `<h3>Cómo lo leyó</h3><ol class="lectura">${Object.entries(PASOS).filter(([k]) => l[k]).map(([k, t]) => `<li class="${k}"><h3>${t}<span class="${clase(l[k].lado)}">${flecha(l[k].lado)}</span></h3><p>${esc(frase(l[k].texto))}</p>${extra[k]?.() || ''}</li>`).join('')}</ol>
`;
    }
    const ks = Object.keys(PASOS).filter(k => m[k]?.n);
    h += '<h3>Qué paso acierta y cuál falla</h3>' + (ks.length ? `<table class="aciertos"><tr><th>Paso</th><th>Acierta</th><th>Al azar</th></tr>${ks.map(k => `<tr><td>${PASOS[k]}<small>${m[k].n} veces</small></td><td class="${gana(k) ? clase(gana(k)) : ''}">${pct(m[k].acierto)}</td><td>${pct(m[k].base)}</td></tr>`).join('')}</table>${ks.some(k => gana(k) > 0) ? '' : '<p class="suave">Ningún paso le gana al azar todavía. Úsalo para entender el gráfico, no para entrar.</p>'}` : '<p class="suave">Todavía no venció ninguna lectura: se anotan antes y se califican después.</p>');
    return h + (yo.analisis?.notas || []).map(n => `<div class="nota"><b>Lectura del ${dia(n.sesion)}</b><p>${Object.keys(PASOS).filter(k => n.pasos[k] != null).map(k => `<span class="${n.pasos[k] ? 'sube' : 'baja'}">${n.pasos[k] ? '✓' : '✗'} ${PASOS[k]}</span>`).join('')}</p><p class="suave">${esc(frase(n.paso))}${n.fallo ? ` Falló: ${esc((PASOS[n.fallo] || n.fallo).toLowerCase())}.` : ''}</p></div>`).join('');
  },
  futuro() {
    const f = yo.futuro, m = datos.dibujante || {};
    if (!f) return '<p class="suave">Todavía no hay dibujos de este activo. PROBABLE los hace cuatro veces por sesión.</p>';
    let h = '';
    for (const [k, t] of [['dia', 'Próxima sesión'], ['semana', 'Próxima semana']]) {
      const x = vigente(k); if (!x) { h += `<p class="suave">${t}: el último dibujo ya venció y falta el nuevo.</p>`; continue; }
      h += `<h3>${t}</h3>${trazos(x.dibujos.map((q, i) => ({v: q.camino_pct, c: TRAZO[i], g: i ? 1.6 : 2.8})), t)}<ul class="posibles">${x.dibujos.map((q, i) => `<li><i style="background:${TRAZO[i]}"></i>${esc(frase(q.nombre))}<b>${pct(q.p)}</b></li>`).join('')}</ul>
        <p>Termina arriba con ${pct(x.sube)}. Visto el ${dia(x.sesion)} a las ${lima(x.desde, {hour: '2-digit', minute: '2-digit'})} de Lima.</p><p class="suave">${esc(frase(x.porque.join('; ')))}.</p>`;
    }
    if (f.notas.length) h += `<h3>Lo que dibujó y lo que pasó</h3>${f.notas.map(n => `<div>${trazos([{v: n.real_pct, c: C.tinta, g: 2.4}, {v: n.dijo_pct, c: TRAZO[0], r: 1}], 'Dibujado y real')}<p><b class="${n.acerto ? 'sube' : 'baja'}">${pct(n.parecido)} parecido</b> a ${n.plazo === 'dia' ? 'una sesión' : 'una semana'}, desde el ${dia(n.sesion)}. Dijo «${esc(n.dijo)}», salió «${esc(n.salio)}».${n.causa ? ` Qué falló: ${esc(n.causa)}.` : ''}</p></div>`).join('')}<p class="suave">Línea clara: lo real. Línea cortada: lo dibujado.</p>`;
    for (const [k, t] of [['dia', 'una sesión'], ['semana', 'una semana']]) if (m[k]) h += `<p class="ojo">A ${t}, ${m[k].dibujos} dibujos calificados: ${pct(m[k].parecido)} de parecido. Una línea quieta logra ${pct(m[k].quieto)}.</p>`;
    return h + '<p class="suave">La probabilidad sale de lo que suele ocurrir según lo agitado que está el mercado; mirar la forma del gráfico no la mejoró. No es una señal ni vota en la decisión.</p>';
  },
  plan() {
    const p = yo.plan, r = yo.rangos[0];
    let h = `<p>${esc(frase(yo.porque))}</p>`;
    if (yo.salida) h += `<p class="suave">Próxima revisión: ${dia(yo.salida)}, su salida.</p>`; else if (yo.proxima) h += `<p class="suave">${esc(yo.proxima)}</p>`;
    if (p?.lado) {
      const lejos = z => signo(z / p.entrada - 1, 1), ch = p.chances;
      h += `<h3>Si ${p.lado > 0 ? 'se comprara' : 'se vendiera'}, el gráfico propone</h3>` + cartas([
        ['Entrada', num(p.entrada), 'cierre del ' + dia(p.fecha), '#7f9cff'], ['Stop', num(p.stop), lejos(p.stop), C.baja],
        ['Objetivo 1', num(p.objetivos[0]), lejos(p.objetivos[0]), C.sube], ['Objetivo 2', num(p.objetivos[1]), lejos(p.objetivos[1]), C.sube],
        ['Riesgo', p.riesgo_pct.toFixed(2) + ' %', 'de lo que se ponga', '#f08bb4'], ['Beneficio/riesgo', p.beneficio_riesgo[0].toFixed(2) + ' : 1', 'hasta el objetivo 1', '#79c9c4']]);
      if (ch) h += `<div><h3>Qué toca primero en ${p.sesiones} sesiones</h3><div class="barra"><i style="width:${100 * ch.objetivo}%;background:${C.sube}"></i><i style="width:${100 * ch.stop}%;background:${C.baja}"></i><i style="flex:1;background:${C.suave}"></i></div>
        <div class="leyenda"><span><b>${pct(ch.objetivo)}</b>▲ objetivo 1</span><span><b>${pct(ch.stop)}</b>▼ stop</span><span><b>${pct(ch.ninguno)}</b>ninguno</span></div></div>
        <p class="ojo">De los que tocan uno de los dos, ganaría el ${pct(p.gana)} y hace falta ${pct(p.base)} para empatar. En 2022–2024 seguir estos planes perdió un poco tras costos: sirven para medir el riesgo, no para entrar.</p>`;
      if (yo.inclina && yo.inclina !== p.lado) h += '<p class="suave">El plan va al revés de la inclinación de las demás fuentes: otra razón para esperar.</p>';
    } else if (p) h += `<p class="suave">Sin plan: ${esc(p.sin_plan)}.</p>`;
    if (r) { const q = yo.lado < 0 ? r.hi / r.de - 1 : 1 - r.lo / r.de; h += `<h3>Cuánto se puede mover</h3><p>9 de cada 10 días termina entre <b>${num(r.lo)}</b> y <b>${num(r.hi)}</b>. Con 100 ${yo.lado < 0 ? 'vendidos' : 'comprados'}, 1 día de cada 20 perderías más de <b>${(100 * Math.max(q, 0)).toFixed(2)}</b>.</p>`; }
    return h;
  },
  razones() {
    let h = `<p>${yo.inclina ? `Las fuentes se inclinan a que <b class="${clase(yo.inclina)}">${palabra(yo.inclina)}</b>: ${yo.a_favor} de ${yo.opinan}. Tómalo como una moneda: juntar indicadores acertó entre 46 y 51 % en las pruebas.` : 'Las fuentes no se ponen de acuerdo: no hay inclinación.'}</p>`;
    h += '<ul>' + yo.voces.map(v => `<li class="voz${v.vieja ? ' vieja' : ''}"><span class="${clase(v.lado)}">${flecha(v.lado)}</span><b>${esc(frase(v.familia))}</b><small>${esc(frase(v.texto))}${v.vieja ? ` (del ${v.fecha ? dia(v.fecha) : '?'}, no cuenta)` : ''}</small></li>`).join('') + '</ul>';
    if (yo.plan?.figura) h += `<h3>Figura</h3><p>${esc(frase(yo.plan.figura))}.</p>`;
    if (yo.frases.length) h += `<h3>Lectura del día</h3>${yo.frases.map(f => `<p>${esc(frase(f))}.</p>`).join('')}`;
    if (yo.extremo) h += `<p class="ojo">Está pegado al ${esc(yo.extremo)} del día: entrar ahí es perseguir el precio.</p>`;
    h += `<h3>Noticias de la semana</h3>${yo.noticias.map(t => `<p><small class="nada">${dia(t.cuando)}</small> ${esc(t.titulo)}</p>`).join('') || '<p class="suave">Ningún titular suyo.</p>'}<p class="suave">Las noticias son contexto: no votan.</p>`;
    if (yo.cot || yo.grandes.length) h += `<h3>Qué hacen los grandes</h3>${[yo.cot, ...yo.grandes].filter(Boolean).map(t => `<p>${esc(frase(t))}</p>`).join('')}<p class="suave">Contexto: copiarlos no pasó mis pruebas, así que no votan.</p>`;
    if (yo.espera) h += `<p>Por lo publicado, ${esc(yo.espera)}.</p>`;
    if (datos.fechas.length) h += `<h3>Fechas que vienen</h3>${datos.fechas.map(f => `<p><small class="nada">${dia(f.fecha)}</small> ${esc(frase(f.nombre))}</p>`).join('')}`;
    return h;
  },
  preguntar: () => `<form id="charla"><input id="pregunta" autocomplete="off" aria-label="Pregunta" placeholder="¿Qué harías con ${esc(yo.a)}?"><button>Preguntar</button></form><div id="respuesta" role="status"></div>`,
};
const FICHAS = {lectura: 'Lectura', plan: 'Plan', futuro: 'Futuro', razones: 'Razones', preguntar: 'Preguntar'};
function porQue() { // por qué la decisión puede ser esperar aunque la lectura elija un lado
  const l = leida(); if (yo.accion === 'MANTENER') return `Ya está ${yo.lado < 0 ? 'vendido' : 'comprado'}${yo.salida ? ` hasta el ${dia(yo.salida)}` : ''}. La lectura del gráfico no lo cambia.`;
  if (yo.accion !== 'ESPERAR') return frase(yo.porque);
  return haciaDonde(l) ? `El gráfico se inclina a que ${palabra(haciaDonde(l))}, pero eso solo no alcanza para poner dinero, ni ficticio.` : 'El gráfico no tiene un lado claro y no hay ninguna señal con evidencia.';
}
const queFicha = () => ficha === 'lectura' && !yo.analisis ? 'plan' : ficha;
function enfocar() { // la lectura se ve sola sobre las velas; las demás fichas muestran el resto
  const l = queFicha() === 'lectura'; Object.keys(ver).forEach(k => ver[k] = l ? ['lectura', 'rsi', 'macd'].includes(k) : k !== 'lectura');
  const g = l && leida()?.tendencia?.giros?.[0], i = g ? velas.findIndex(z => z[0] >= g[0]) : -1;
  if (i >= 0 && plazo === 'D') vista.n = Math.max(vista.n, Math.min(260, velas.length - i + 5));
}
function lado() {
  const fs = Object.keys(FICHAS).filter(k => k === 'preguntar' ? datos.vivo : k !== 'lectura' || yo.analisis);
  const ficha = queFicha();
  $('fichas').innerHTML = fs.map(k => `<button role="tab" type="button" data-f="${k}" aria-selected="${k === ficha}">${FICHAS[k]}</button>`).join('');
  $('panel').innerHTML = PANEL[ficha]();
}

// ------------------------------------------------------------ botón Analizar: pasa por todo lo que PROBABLE tiene, paso a paso
function pasos() { // [qué mira, qué encontró, qué enciende]
  const p = yo.plan || {}, z = yo.plazos, c = velas.length && plazo === 'D' ? calcular(velas) : null, g = yo.indicadores, voz = k => yo.voces.find(v => v.familia === k);
  const giro = q => q ? `${num(q.precio)} (${q.toques} ${q.toques === 1 ? 'giro' : 'giros'})` : 'no veo', m = z['día']?.macd, r = c?.rsi.at(-1);
  const cuenta = xs => { const q = xs.flatMap(k => k.lista); return `${q.filter(k => k.lado > 0).length} suben, ${q.filter(k => k.lado < 0).length} bajan, ${q.filter(k => !k.lado).length} neutrales`; };
  const out = [['Leyendo el gráfico', velas.length ? `${velas.length} velas, precio ${num(yo.precio)}` : `precio ${num(yo.precio)}`]];
  for (const [k, t] of [['4 h', 'Estructura de 4 horas'], ['día', 'Tendencia del día'], ['semana', 'Tendencia de la semana'], ['mes', 'Tendencia del mes']]) if (z[k]) out.push([t, palabra(z[k].lado), {plazo: k}]);
  const l = leida();
  if (l) for (const [k, t] of Object.entries(PASOS)) if (l[k] && k !== 'conclusion') out.push([t, l[k].texto, {capa: ['lectura']}]);
  if (l?.credibilidad) out.push(['Credibilidad', `${pct(l.credibilidad.p)}; decir siempre «${palabra(haciaDonde(l))}», ${pct(l.credibilidad.base)}`]);
  if (z['día']?.media20) out.push(['Medias', `precio ${yo.precio >= z['día'].media20 ? 'sobre' : 'bajo'} la de 20 (${num(z['día'].media20)})`, {capa: ['medias', 'bandas']}]);
  if (r != null) out.push(['RSI 14', `${r.toFixed(0)}, ${r > 70 ? 'sobrecomprado' : r < 30 ? 'sobrevendido' : 'sin extremo'}`, {capa: ['rsi']}]);
  if (m) out.push(['MACD', m.va ? `${m.velas} ${m.velas === 1 ? 'día' : 'días'} ${m.va > 0 ? 'creciendo' : 'bajando'}` : 'plano', {capa: ['macd']}]);
  const propios = g.filter(k => k.grupo !== 'TradingView'), tv = g.filter(k => k.grupo === 'TradingView');
  if (propios.length) out.push([`${propios.flatMap(k => k.lista).length} indicadores clásicos`, cuenta(propios), {grupos: propios.length}]);
  if (tv.length) out.push(['6 de TradingView'.replace('6', tv[0].lista.length), cuenta(tv), {grupos: 9}]);
  if (voz('footprint')) out.push(['Compras y ventas por precio', voz('footprint').texto]);
  if (p.soportes) out.push(['Soporte y resistencia', `${giro(p.soportes[0])} y ${giro(p.resistencias[0])}`, {capa: ['niveles']}], ['Figura', p.figura || 'ninguna clara']);
  if (yo.cot) out.push(['Informe COT', yo.cot.replace(/^Informe COT[^:]*: /, '').split(';')[0]]);
  if (yo.grandes.length) out.push(['Fondos, directivos y congresistas', yo.grandes[0]]);
  if (yo.rangos[0]) out.push(['Cuánto se puede mover en un día', `de ${num(yo.rangos[0].lo)} a ${num(yo.rangos[0].hi)}`, {capa: ['rango']}]);
  if (yo.rangos[0]) { const q = yo.rangos[0], b = yo.lado < 0 ? q.hi / q.de - 1 : 1 - q.lo / q.de; out.push(['Riesgo', `con 100, 1 día de cada 20 perderías más de ${(100 * Math.max(b, 0)).toFixed(2)}`]); }
  const fu = vigente('semana') || vigente('dia');
  if (fu) out.push(['Dibujando cómo podría seguir', fu.dibujos.slice(0, 2).map(q => `${q.nombre} ${pct(q.p)}`).join(', '), {capa: ['futuro']}]);
  out.push(['Noticias de la semana', yo.noticias.length ? `${yo.noticias.length}, la última: ${yo.noticias[0].titulo}` : 'ningún titular suyo']);
  if (yo.espera) out.push(['Qué tan movido puede estar', yo.espera]);
  if (datos.fechas[0]) out.push(['Fechas que vienen', `${dia(datos.fechas[0].fecha)}, ${datos.fechas[0].nombre}`]);
  out.push(['Señales con evidencia', yo.accion === 'ESPERAR' ? 'ninguna hoy sobre él' : yo.salida ? `una activa, hasta el ${dia(yo.salida)}` : 'una activa']);
  if (yo.opinan) out.push(['Juntando las fuentes', yo.inclina ? `${yo.a_favor} de ${yo.opinan} dicen que ${palabra(yo.inclina)}` : 'no se ponen de acuerdo']);
  if (l) out.push(['Su lectura del gráfico', l.conclusion.texto]);
  out.push(['Escribiendo el plan', p.lado ? `stop ${num(p.stop)}, objetivo ${num(p.objetivos[0])}` : p.sin_plan || 'sin datos para un plan', {capa: ['plan']}]);
  if (p.lado && p.chances) out.push(['Probabilidad', `${pct(p.chances.objetivo)} llega al objetivo, ${pct(p.chances.stop)} al stop`]);
  out.push(['Decisión', yo.accion.toLowerCase()]);
  return out;
}
function porAnalizar() { // el activo recién abierto: velas limpias y el botón
  leyendo++; Object.keys(ver).forEach(k => ver[k] = false); $('capas').hidden = $('pasos').hidden = $('fichas').hidden = $('panel').hidden = $('indicadores').hidden = true;
  const v = $('veredicto'); v.className = 'lee'; v.style.setProperty('--v', '#1b1b1f'); $('releer').textContent = 'Analizar ' + yo.a; $('releer').parentNode.classList.add('listo');
  v.innerHTML = `<p>${esc(yo.nombre)}</p><p>Toca el botón y PROBABLE le mete todo: gráfico en varios plazos, ${yo.indicadores.flatMap(g => g.lista).length} indicadores, niveles, noticias, fechas, riesgo y probabilidad.</p>`;
  botones(); tiempos({}); dibujar();
}
async function analizar() {
  if (plazo !== 'D') { plazo = 'D'; vista.atras = 0; }
  $('releer').parentNode.classList.remove('listo');
  const turno = ++leyendo, a = yo.a, ol = $('pasos'), espera = ms => new Promise(r => setTimeout(r, ms));
  Object.keys(ver).forEach(k => ver[k] = false); ol.innerHTML = ''; ol.hidden = false; $('fichas').hidden = $('panel').hidden = true; $('releer').textContent = 'Saltar';
  veredicto(0); botones(); indicadores(0); tiempos({}); dibujar();
  await cargarVelas(true); if (turno !== leyendo) return;
  const xs = pasos(), vistos = {}; let gs = 0;
  for (const [i, [t, res, pone = {}]] of xs.entries()) {
    const li = document.createElement('li'); li.textContent = t; ol.append(li);
    ol.scrollTop = 1e5; await espera(quieto ? 0 : 300); if (turno !== leyendo) return;
    li.className = 'hecho'; li.innerHTML = `${esc(t)}: <b>${esc(res)}</b>`; veredicto((i + 1) / xs.length);
    (pone.capa || []).forEach(k => ver[k] = true); if (pone.grupos) gs = pone.grupos; if (pone.plazo) vistos[pone.plazo] = 1;
    indicadores(gs); tiempos(vistos); botones(); dibujar();
  }
  await espera(quieto ? 0 : 700); if (turno !== leyendo) return;
  terminar(a);
}
function terminar(a) {
  leyendo++; analizados.add(a); $('releer').parentNode.classList.remove('listo'); enfocar(); $('pasos').hidden = true; $('fichas').hidden = $('panel').hidden = false; $('releer').textContent = 'Volver a analizar';
  veredicto(); botones(); indicadores(); tiempos(); lado(); dibujar();
  if (recorriendo) { const t = leyendo; setTimeout(() => { if (t === leyendo && recorriendo) siguiente(); }, 6000); }
}
function siguiente() { const xs = [...$('activos').querySelectorAll('a')].map(x => x.hash.slice(1)); if (xs.length) location.hash = xs[(xs.indexOf(yo.a) + 1) % xs.length]; }
const tiempos = vistos => $('tiempos').innerHTML = Object.entries(yo.plazos).map(([k, z]) => { const si = !vistos || vistos[k]; return `<div>${esc(frase(k))}<b class="${si ? clase(z.lado) : 'nada'}">${si ? flecha(z.lado) + ' ' + frase(palabra(z.lado)) : '…'}</b></div>`; }).join('') || '<div>Sin lectura por plazos</div>';

// ------------------------------------------------------------ pantalla del activo
const FILTROS = {todos: ['Todos', () => true], abiertas: ['Abiertas', x => x.accion !== 'ESPERAR'], alza: ['Al alza', x => x.inclina > 0], baja: ['A la baja', x => x.inclina < 0]};
const llano = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function lista() {
  const q = llano($('buscar').value), xs = datos.activos.filter(x => FILTROS[filtro][1](x) && llano(`${x.a} ${x.nombre} ${x.grupo}`).includes(q));
  $('filtros').innerHTML = Object.entries(FILTROS).map(([k, [t]]) => `<button type="button" data-k="${k}" aria-pressed="${k === filtro}">${t}</button>`).join('');
  $('activos').innerHTML = xs.map(x => `<li><a href="#${esc(x.a)}"${x === yo ? ' aria-current="true"' : ''}><b>${esc(x.a)}</b><span class="num">${num(x.precio)}</span><small>${esc(x.nombre)}</small><span class="num ${clase(x.dia)}">${signo(x.dia)}</span></a></li>`).join('') || '<li class="suave">Ninguno coincide.</li>';
}
function botones() {
  $('plazos').innerHTML = PLAZOS.map(k => { const no = CORTOS.includes(k) && !(datos.vivo && datos.mercado); return `<button type="button" data-p="${k}" aria-pressed="${k === plazo}"${no ? ' disabled title="Se ve en la app de tu laptop, conectada al mercado"' : ''}>${k}</button>`; }).join('');
  $('capas').innerHTML = Object.entries(CAPAS).map(([k, t]) => `<button type="button" data-c="${k}" aria-pressed="${ver[k]}">${t}</button>`).join('');
}
function cabeza() {
  const base = yo.dia != null && yo.precio ? yo.precio / (1 + yo.dia) : null, p = ultimo?.precio ?? yo.precio, d = ultimo && base ? p / base - 1 : yo.dia;
  $('t-a').textContent = yo.a; $('t-nombre').textContent = yo.nombre; $('t-precio').textContent = num(p); $('t-dia').textContent = signo(d); $('t-dia').className = clase(d);
  $('t-hora').textContent = ultimo ? 'última operación ' + lima(ultimo.hora, {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'}) + ' Lima' : datos.ojos ? 'al ' + dia(datos.ojos) : '';
}
function abrir(a) {
  const x = datos.activos.find(z => z.a === a); if (!x) return;
  const otro = yo?.a !== a;
  if (otro) { ultimo = null; vista = {n: innerWidth < 700 ? 55 : 95, atras: 0}; raton = null; }
  yo = x; $('ir-grafico').href = '#' + a; $('lista').classList.remove('abierta');
  cabeza(); lista(); verPrecio();
  if (otro) plazo = 'D';
  if (analizados.has(a) && !recorriendo) { terminar(a); cargarVelas().then(() => { if (yo.a === a && $('pasos').hidden) { enfocar(); indicadores(); lado(); dibujar(); } }); } else if (recorriendo) analizar(); else { porAnalizar(); cargarVelas(); }
  $('activos').querySelector('[aria-current]')?.scrollIntoView({block: 'nearest'});
}
async function verPrecio() {
  if (!datos.vivo || !datos.mercado || !yo || $('vista-grafico').hidden) return;
  const a = yo.a;
  try { const u = await traer('precio?a=' + a); if (yo.a === a) { ultimo = u; cabeza(); dibujar(); } } catch { /* se queda el último precio, con su hora */ }
}

// ------------------------------------------------------------ mercado
function tono(d) { // rojo ← gris → verde, tope en 3 %
  const k = Math.min(1, Math.abs(d || 0) / .03); return `color-mix(in oklab,${d < 0 ? C.baja : C.sube} ${Math.round(12 + 62 * k)}%,#161c1f)`;
}
function mercado() {
  const g = {}; datos.activos.forEach(x => (g[x.grupo] ??= []).push(x));
  const suben = datos.activos.filter(x => x.dia > 0).length, c = datos.cuentas, entrar = datos.activos.filter(x => x.accion === 'COMPRAR' || x.accion === 'VENDER');
  const enlace = a => `<a href="#${esc(a)}">${esc(a)}</a>`;
  $('vista-mercado').innerHTML = `<h1>${entrar.length ? `Hoy hay ${entrar.length === 1 ? 'una entrada' : entrar.length + ' entradas'} en simulación` : datos.abiertas.length ? 'Hoy toca mantener lo abierto y esperar' : 'Hoy toca esperar'}</h1>
  <div><p class="suave" style="margin-bottom:16px">${suben} de ${datos.activos.length} subieron${datos.ojos ? ' el ' + dia(datos.ojos) : ''}. El color es el cambio del día; el borde violeta, una posición simulada abierta.</p>
  <div class="mapa">${Object.entries(g).sort((a, b) => b[1].length - a[1].length).map(([n, xs]) => `<section${xs.length > 6 ? ' class="ancho"' : ''}><h3>${esc(frase(n))}</h3><div class="celdas">${xs.sort((a, b) => (b.dia ?? 0) - (a.dia ?? 0)).map(x => `<a href="#${esc(x.a)}" title="${esc(x.nombre)}" class="${x.accion === 'MANTENER' ? 'abierta' : ''}" style="background:${tono(x.dia)}">${esc(x.a)}<small>${signo(x.dia)}</small></a>`).join('')}</div></section>`).join('')}</div></div>
  <div id="resumen">
    ${entrar.length ? `<section><h2>Entradas de hoy</h2>${entrar.map(x => `<p>${enlace(x.a)}: ${esc(x.accion.toLowerCase())}. ${esc(frase(x.porque))}</p>`).join('')}</section>` : ''}
    <section><h2>Lo que está abierto</h2>${datos.abiertas.map(z => `<p>${esc(frase(z.nombre))}. Sale el ${dia(z.salida)}.</p><div class="trozos">${z.lados.map(([a, n]) => `<a href="#${esc(a)}"><span class="${clase(n)}">${flecha(n)}</span> ${esc(a)} ${n > 0 ? 'comprado' : 'vendido'}</a>`).join('')}</div>`).join('') || '<p class="suave">Nada abierto.</p>'}</section>
    ${datos.proxima ? `<section><h2>Lo próximo: ${dia(datos.proxima.fecha)}</h2><p>${esc(frase(datos.proxima.nombre))}.</p></section>` : ''}
    ${c ? `<section><h2>Cuentas de práctica</h2><p class="suave">${c.n} cuentas ficticias de US$ 1,000 en ${c.sesiones} ${c.sesiones === 1 ? 'sesión' : 'sesiones'}${c.cuando ? ', al ' + dia(c.cuando) : ''}. Pocas sesiones no prueban nada.</p>${c.lista.slice(0, 5).map(x => `<div class="fila"><span>${esc(x.cuenta)}</span><b class="${clase(x.usd)}">${x.usd < 0 ? '−' : '+'}${Math.abs(x.usd).toFixed(2)}</b></div>`).join('')}</section>` : ''}
    <section><h2>¿Acierta?</h2><p>${esc(datos.marcador.inclina)}</p><p style="margin-top:8px">Planes del gráfico: ${esc(datos.marcador.planes)}</p></section>
  </div>`;
}

// ------------------------------------------------------------ rutas y mandos
function ruta() {
  const h = location.hash.slice(1), a = datos.activos.some(x => x.a === h) ? h : null, enMercado = !a && h === 'mercado';
  $('vista-mercado').hidden = !enMercado; $('vista-grafico').hidden = enMercado;
  $('ir-mercado').toggleAttribute('aria-current', enMercado); $('ir-grafico').toggleAttribute('aria-current', !enMercado);
  if (enMercado) { leyendo++; mercado(); } else abrir(a || yo?.a || 'SPY');
}
function fuente() {
  const f = $('fuente'); f.className = datos.vivo && datos.mercado ? 'vivo' : '';
  f.textContent = datos.vivo ? `${datos.mercado ? 'Conectada al mercado' : 'Sin claves de Alpaca: no hay velas'} · analizado ${lima(datos.cuando, {hour: '2-digit', minute: '2-digit'})}, se repite solo` : `Foto fija · cierre del ${datos.cierre ? dia(datos.cierre) : '—'}`;
}
$('buscar').oninput = lista;
$('abrir-lista').onclick = () => { $('lista').classList.toggle('abierta'); $('buscar').focus(); };
$('filtros').onclick = e => { const k = e.target.dataset.k; if (k) { filtro = k; lista(); } };
$('plazos').onclick = e => { const k = e.target.dataset.p; if (k) { plazo = k; vista.atras = 0; botones(); cargarVelas(); } };
$('capas').onclick = e => { const k = e.target.dataset.c; if (k) { ver[k] = !ver[k]; botones(); dibujar(); } };
$('fichas').onclick = e => { const k = e.target.dataset.f; if (k) { ficha = k; enfocar(); veredicto(); botones(); lado(); dibujar(); $('pregunta')?.focus(); } };
$('panel').onclick = e => { if (e.target.id === 'ver-15') { plazo = '15m'; vista.atras = 0; botones(); cargarVelas(); $('lienzo').scrollIntoView({block: 'center'}); } };
$('releer').onclick = () => $('pasos').hidden ? analizar() : terminar(yo.a);
$('recorrer').onclick = () => { recorriendo = !recorriendo; $('recorrer').setAttribute('aria-pressed', recorriendo); $('recorrer').textContent = recorriendo ? 'Detener' : 'Recorrer solo'; if (recorriendo && $('pasos').hidden) analizados.has(yo.a) ? siguiente() : analizar(); };
$('panel').addEventListener('submit', async e => {
  e.preventDefault(); const q = $('pregunta').value.trim() || $('pregunta').placeholder, d = $('respuesta'); d.className = 'suave'; d.textContent = 'Pensando…';
  try { const r = await traer('preguntar?q=' + encodeURIComponent(q)); d.className = 'dicho'; d.textContent = r.respuesta; } catch (x) { d.textContent = 'No pude responder: ' + x.message; }
});
{
  const cv = $('grafico'); let agarre = null;
  const mover = k => { vista.atras = Math.max(0, Math.min(velas.length - 10, k)); dibujar(); };
  const acercar = k => { vista.n = Math.max(20, Math.min(velas.length || 20, Math.round(vista.n * k))); dibujar(); };
  cv.onpointerdown = e => { agarre = {x: e.clientX, atras: vista.atras}; cv.setPointerCapture(e.pointerId); };
  cv.onpointerup = cv.onpointercancel = () => agarre = null;
  cv.onpointermove = e => {
    raton = {x: e.offsetX, y: e.offsetY};
    if (agarre && escena) return mover(Math.round(agarre.atras + (e.clientX - agarre.x) / escena.paso));
    dibujar();
  };
  cv.onpointerleave = () => { raton = null; dibujar(); };
  cv.addEventListener('wheel', e => { if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) mover(vista.atras - Math.sign(e.deltaX || e.deltaY) * 4); else acercar(e.deltaY > 0 ? 1.12 : .89); e.preventDefault(); }, {passive: false});
  cv.onkeydown = e => { const f = {ArrowLeft: () => mover(vista.atras + 5), ArrowRight: () => mover(vista.atras - 5), '+': () => acercar(.8), '-': () => acercar(1.25)}[e.key]; if (f) { f(); e.preventDefault(); } };
}
const tamano = new ResizeObserver(() => dibujar()); tamano.observe($('lienzo'));
document.fonts?.ready.then(() => datos && dibujar());

async function empezar() {
  try { datos = await traer('datos.json'); } catch (e) { $('fuente').textContent = 'No pude leer la mente de PROBABLE. Recarga la página.'; return; }
  fuente(); addEventListener('hashchange', ruta); ruta();
  if (!datos.vivo) return;
  setInterval(verPrecio, 15e3);
  setInterval(() => { if (!document.hidden && !$('vista-grafico').hidden) cargarVelas(true); }, 60e3);
  setInterval(async () => {
    try { datos = await traer('datos.json'); } catch { return; }
    fuente(); if ($('vista-grafico').hidden) return mercado();
    yo = datos.activos.find(z => z.a === yo.a) || yo; cabeza(); lista(); if (!$('pasos').hidden || !analizados.has(yo.a)) return; veredicto(); indicadores(); tiempos(); if (ficha !== 'preguntar') lado(); dibujar();
  }, 120e3);
}
empezar();
}
