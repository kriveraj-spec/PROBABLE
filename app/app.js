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
const COLOR = {COMPRAR: C.sube, VENDER: C.baja, MANTENER: C.manten, ESPERAR: C.hielo};
const CORTOS = ['15m', '1H', '4H'], PLAZOS = [...CORTOS, 'D', 'S', 'M'];
const CAPAS = {niveles: 'Niveles', medias: 'Medias', plan: 'Plan', rango: 'Rango probable'};
const quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;

let datos, yo, plazo = 'D', velas = [], ficha = 'plan', filtro = 'todos', leyendo = 0, ultimo = null, carga = 0, falta = '';
const ver = {niveles: true, medias: true, plan: true, rango: true};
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
const media = (v, n) => { let s = 0; return v.map((x, i) => (s += x[4], i >= n && (s -= v[i - n][4]), i >= n - 1 ? s / n : null)); };
function dibujar() {
  const cv = $('grafico'), W = cv.clientWidth, H = cv.clientHeight;
  if (!yo || !W) return;
  const r = devicePixelRatio || 1, g = cv.getContext('2d');
  cv.width = W * r; cv.height = H * r; g.setTransform(r, 0, 0, r, 0, 0);
  const p = yo.plan || {}, chico = W < 560, eje = chico ? 62 : 74, pie = 24, volH = velas.length ? 44 : 0;
  const n = Math.min(vista.n, velas.length || 1), fin = velas.length - Math.min(vista.atras, Math.max(0, velas.length - n));
  const ini = Math.max(0, fin - n), v = velas.slice(ini, fin), actual = fin === velas.length;
  const futuro = actual ? (W - eje) * (velas.length ? (chico ? .27 : .24) : .7) : 0;
  const ancho = W - eje - futuro, paso = ancho / Math.max(n, 1), x = i => i * paso + paso / 2;
  const precio = ultimo?.precio ?? (velas.length ? velas.at(-1)[4] : yo.precio);
  const diario = plazo === 'D', conRango = ver.rango && actual && yo.rangos.length, conPlan = ver.plan && p.lado;

  // escala: velas a la vista, y si se ve el presente, lo que el plan y el rango alcanzan
  let ys = v.flatMap(z => [z[2], z[3]]);
  if (actual && precio) ys.push(precio);
  if (actual && conPlan) ys.push(p.stop, ...p.objetivos);
  if (conRango) ys.push(...yo.rangos.filter(z => z.h <= 2).flatMap(z => [z.lo, z.hi]));
  if (!v.length) ys.push(...(p.soportes || []).slice(0, 2).map(z => z.precio), ...(p.resistencias || []).slice(0, 2).map(z => z.precio));
  ys = ys.filter(Number.isFinite);
  if (!ys.length) { aviso('No tengo lecturas de este activo.'); return; }
  let lo = Math.min(...ys), hi = Math.max(...ys); const aire = (hi - lo || hi * .01) * .07; lo -= aire; hi += aire;
  const alto = H - pie - volH, y = z => 8 + (hi - z) / (hi - lo) * (alto - 16);
  g.font = '13px ' + css('--num'); g.textBaseline = 'middle';

  // rejilla
  const bruto = (hi - lo) / 6, mag = 10 ** Math.floor(Math.log10(bruto)), cada = [1, 2, 2.5, 5, 10].map(k => k * mag).find(k => k >= bruto);
  const etiquetas = [];
  for (let z = Math.ceil(lo / cada) * cada; z < hi; z += cada) {
    g.fillStyle = C.linea; g.fillRect(0, Math.round(y(z)), W - eje, 1); etiquetas.push([y(z), num(z)]);
  }
  if (futuro) { const f = g.createLinearGradient(ancho, 0, W - eje, 0); f.addColorStop(0, '#9fe8f512'); f.addColorStop(1, '#9fe8f503'); g.fillStyle = f; g.fillRect(ancho, 0, futuro, alto); }

  // rango probable: dónde queda 9 de cada 10 veces, medido desde el último cierre
  const pastillas = [], rotulos = [];
  if (conRango) {
    const hs = yo.rangos, tope = 10, fx = h => ancho + futuro * Math.min(1, Math.sqrt(h / tope)), de = hs[0].de, x0 = ancho - paso / 2;
    const fig = new Path2D(); fig.moveTo(x0, y(de)); hs.forEach(z => fig.lineTo(fx(z.h), y(z.hi))); [...hs].reverse().forEach(z => fig.lineTo(fx(z.h), y(z.lo))); fig.closePath();
    g.save(); g.beginPath(); g.rect(0, 0, W - eje, alto); g.clip();
    g.fillStyle = '#9fe8f526'; g.fill(fig); g.strokeStyle = '#9fe8f599'; g.lineWidth = 1; g.setLineDash([3, 4]); g.stroke(fig); g.setLineDash([]);
    if (!chico) { g.fillStyle = C.hielo; g.textAlign = 'center'; hs.forEach(z => { if (y(z.hi) > 22) g.fillText(z.h + ' d', fx(z.h), y(z.hi) - 10); }); }
    g.restore();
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
    g.globalAlpha = .32; const h = z[5] / vmax * (volH - 8); g.fillRect(cx - cuerpo / 2, H - pie - h, cuerpo, h); g.globalAlpha = 1;
  });
  if (ver.medias && velas.length) [[20, C.tinta], [50, C.manten]].forEach(([k, c], j) => {
    const m = media(velas, k).slice(ini, fin); g.strokeStyle = c; g.lineWidth = 1.4; g.globalAlpha = .75; g.beginPath(); let hay = false;
    m.forEach((z, i) => { if (z != null) { hay ? g.lineTo(x(i), y(z)) : g.moveTo(x(i), y(z)); hay = true; } });
    g.save(); g.clip(new Path2D(`M0 0H${ancho}V${alto}H0Z`)); g.stroke(); g.restore(); g.globalAlpha = 1;
    if (hay) rotulos.push(['Media ' + k, 10 + j * 78, alto + 8, 66, c]);
  });

  g.textAlign = 'left'; // los nombres van encima de las velas
  rotulos.forEach(([s, rx, ry, w, c]) => { g.fillStyle = C.fondo + 'd9'; g.fillRect(rx - 4, ry - 9, w + 8, 18); g.fillStyle = c; g.fillText(s, rx, ry); });

  // fechas
  g.fillStyle = C.suave; g.textAlign = 'center';
  const salto = Math.max(1, Math.ceil(84 / paso));
  for (let i = salto >> 1; i < v.length; i += salto) if (x(i) < ancho - 34) g.fillText(cuando(v[i][0], true), x(i), H - 11);
  if (futuro) g.fillText(chico ? 'Futuro' : 'Lo que podría pasar', ancho + futuro / 2, H - 11);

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
    if (q.nota) { g.fillStyle = q.c; g.textAlign = 'right'; g.fillText(q.nota, W - eje - 6, q.yy - 11 < 8 ? q.yy + 11 : q.yy - 10); g.textAlign = 'left'; }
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
  aviso(falta || (conRango && !diario ? 'El rango probable se mide en sesiones (d = días de bolsa).' : ''));
}
function aviso(t) { $('aviso').hidden = !t; $('aviso').textContent = t; }
function cuando(t, corto) {
  if (typeof t === 'number') return lima(t * 1000, plazo === '15m' && corto ? {hour: '2-digit', minute: '2-digit'} : corto ? {day: 'numeric', month: 'short'} : {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'});
  return plazo === 'M' ? MES[+t.slice(5, 7) - 1] + ' ' + t.slice(0, 4) : dia(t) + (corto ? '' : ' ' + t.slice(0, 4));
}

// ------------------------------------------------------------ decisión
const arco = (r, a, b) => { const q = t => [150 + r * Math.sin(t * 2 * Math.PI), 150 - r * Math.cos(t * 2 * Math.PI)], [x0, y0] = q(a), [x1, y1] = q(b); return `M${x0} ${y0}A${r} ${r} 0 ${b - a > .5 ? 1 : 0} 1 ${x1} ${y1}`; };
function orbe() {
  const p = yo.plan, ch = p?.lado ? p.chances : null, c = COLOR[yo.accion];
  let t = 0; const partes = ch ? [[ch.objetivo, C.sube], [ch.stop, C.baja], [ch.ninguno, C.suave]].map(([q, col]) => { const s = q > .012 ? `<path d="${arco(118, t + .004, t + q - .004)}" stroke="${col}"/>` : ''; t += q; return s; }).join('') : `<circle cx="150" cy="150" r="118" stroke="${C.linea}"/>`;
  const marcas = Array.from({length: 60}, (_, i) => `<path d="${`M150 ${i % 5 ? 14 : 8}V20`}" transform="rotate(${i * 6} 150 150)"/>`).join('');
  $('orbe').innerHTML = `<svg viewBox="0 0 300 300" fill="none" role="img" aria-label="Decisión: ${esc(yo.accion)}${ch ? `. Llega antes al objetivo ${pct(ch.objetivo)}, al stop ${pct(ch.stop)}` : ''}">
    <defs><radialGradient id="brillo"><stop offset="0" stop-color="${c}" stop-opacity=".34"/><stop offset=".75" stop-color="${c}" stop-opacity=".07"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient></defs>
    <circle cx="150" cy="150" r="112" fill="url(#brillo)"/><g class="giro" stroke="#46616a" stroke-width="1.5">${marcas}</g><g stroke-width="13">${partes}</g><circle cx="150" cy="150" r="100" stroke="${C.linea}"/></svg>
    <div class="dice"><b style="color:${c}">${frase(yo.accion.toLowerCase())}</b><span>${ch ? `<b class="sube" style="font-size:20px">${pct(ch.objetivo)}</b> llegaría al objetivo si se ${p.lado > 0 ? 'comprara' : 'vendiera'}` : p ? 'El gráfico no tiene un lado claro' : 'Sin plan medido'}</span></div>`;
}
const cartas = xs => `<div class="cartas">${xs.map(([t, b, s, c]) => `<div class="carta" style="--c:${c}">${t}<b>${b}</b><small>${s}</small></div>`).join('')}</div>`;
const PANEL = {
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
    if (yo.titulares.length) h += `<h3>Titulares (contexto, no señal)</h3>${yo.titulares.map(t => `<p class="suave">${esc(t)}</p>`).join('')}`;
    return h;
  },
  preguntar: () => `<form id="charla"><input id="pregunta" autocomplete="off" aria-label="Pregunta" placeholder="¿Qué harías con ${esc(yo.a)}?"><button>Preguntar</button></form><div id="respuesta" role="status"></div>`,
};
const FICHAS = {plan: 'Plan', razones: 'Razones', preguntar: 'Preguntar'};
function lado() {
  const fs = Object.keys(FICHAS).filter(k => k !== 'preguntar' || datos.vivo);
  $('fichas').innerHTML = fs.map(k => `<button role="tab" type="button" data-f="${k}" aria-selected="${k === ficha}">${FICHAS[k]}</button>`).join('');
  $('panel').innerHTML = PANEL[ficha]();
}

// ------------------------------------------------------------ leer el gráfico paso a paso
async function releer() {
  const turno = ++leyendo, p = yo.plan || {}, antes = {...ver}, pz = yo.plazos, giro = z => z ? `${num(z.precio)} (${z.toques} ${z.toques === 1 ? 'giro' : 'giros'})` : 'no veo';
  const pasos = [
    [`Leyendo el gráfico diario · ${num(yo.precio)}`, () => {}], [`Tendencias: ${Object.entries(pz).map(([k, z]) => k + ' ' + palabra(z.lado)).join(', ') || 'sin datos'}`, () => ver.medias = true],
    [`Soporte ${giro(p.soportes?.[0])}, resistencia ${giro(p.resistencias?.[0])}`, () => ver.niveles = true], [`Figura: ${p.figura || 'ninguna clara'}`, () => {}],
    ['Midiendo cuánto se puede mover', () => ver.rango = true], [p.lado ? 'Probando el plan en 2,000 futuros simulados' : 'Sin un lado claro para un plan', () => ver.plan = true], [`Decisión: ${yo.accion.toLowerCase()}`, () => {}]];
  Object.keys(ver).forEach(k => ver[k] = false); $('pasos').hidden = false; $('pasos').innerHTML = ''; $('releer').disabled = true; botones(); dibujar();
  if (datos.vivo) cargarVelas(true);
  for (const [t, hacer] of pasos) {
    const li = document.createElement('li'); li.textContent = t; $('pasos').append(li);
    await new Promise(r => setTimeout(r, quieto ? 0 : 520));
    if (turno !== leyendo) return void Object.assign(ver, antes);
    hacer(); li.className = 'hecho'; botones(); dibujar();
  }
  $('releer').disabled = false;
}
function cortarLectura() { leyendo++; Object.keys(ver).forEach(k => ver[k] = true); $('pasos').hidden = true; $('releer').disabled = false; }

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
  if (yo?.a !== a) { cortarLectura(); ultimo = null; vista = {n: innerWidth < 700 ? 55 : 95, atras: 0}; raton = null; }
  yo = x; $('ir-grafico').href = '#' + a; $('lista').classList.remove('abierta');
  cabeza(); botones(); orbe(); lado(); lista();
  $('tiempos').innerHTML = Object.entries(yo.plazos).map(([k, z]) => `<div>${esc(frase(k))}<b class="${clase(z.lado)}">${flecha(z.lado)} ${frase(palabra(z.lado))}</b></div>`).join('') || '<div>Sin lectura por plazos</div>';
  cargarVelas(); verPrecio();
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
  if (enMercado) { cortarLectura(); mercado(); } else abrir(a || yo?.a || 'SPY');
}
function fuente() {
  const f = $('fuente'); f.className = datos.vivo && datos.mercado ? 'vivo' : '';
  f.textContent = datos.vivo ? `${datos.mercado ? 'Conectada al mercado' : 'Sin claves de Alpaca: no hay velas'} · mente leída ${lima(datos.cuando, {hour: '2-digit', minute: '2-digit'})}` : `Foto fija · cierre del ${datos.cierre ? dia(datos.cierre) : '—'}`;
}
$('buscar').oninput = lista;
$('abrir-lista').onclick = () => { $('lista').classList.toggle('abierta'); $('buscar').focus(); };
$('filtros').onclick = e => { const k = e.target.dataset.k; if (k) { filtro = k; lista(); } };
$('plazos').onclick = e => { const k = e.target.dataset.p; if (k) { plazo = k; vista.atras = 0; botones(); cargarVelas(); } };
$('capas').onclick = e => { const k = e.target.dataset.c; if (k) { ver[k] = !ver[k]; botones(); dibujar(); } };
$('fichas').onclick = e => { const k = e.target.dataset.f; if (k) { ficha = k; lado(); $('pregunta')?.focus(); } };
$('releer').onclick = releer;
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
    yo = datos.activos.find(z => z.a === yo.a) || yo; cabeza(); orbe(); lista(); if (ficha !== 'preguntar') lado(); dibujar();
  }, 120e3);
}
empezar();
}
