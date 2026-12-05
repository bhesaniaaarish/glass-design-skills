// Glass light-theme diagram engine: SVG composition, Carlito metrics, sharp raster.
const path = require('path');
const opentype = require('opentype.js');
const React = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('react'));
const { renderToStaticMarkup } = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('react-dom/server'));
const md = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('react-icons/md'));
const sharp = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('sharp'));

const FD = [process.env.CARLITO_DIR, '/usr/share/fonts/truetype/crosextra/', require('path').join(require('os').homedir(), '.local/share/fonts/carlito/'), require('path').resolve(__dirname, '../../../../fonts/carlito/'), require('path').resolve(__dirname, '../../../fonts/carlito/')].filter(Boolean).map((d) => d.endsWith('/') ? d : d + '/').find((d) => require('fs').existsSync(d + 'Carlito-Regular.ttf')) || '/usr/share/fonts/truetype/crosextra/';
const F = {
  r: opentype.loadSync(FD + 'Carlito-Regular.ttf'),
  b: opentype.loadSync(FD + 'Carlito-Bold.ttf'),
  i: opentype.loadSync(FD + 'Carlito-Italic.ttf'),
};
const tw = (s, sz, w = 'r') => F[w].getAdvanceWidth(String(s), sz);
function wrap(text, sz, w, maxW) {
  const out = [];
  for (const para of String(text).split('\n')) {
    const words = para.split(' ');
    let line = '';
    for (const wd of words) {
      const t = line ? line + ' ' + wd : wd;
      if (!line || tw(t, sz, w) <= maxW) line = t; else { out.push(line); line = wd; }
    }
    out.push(line);
  }
  return out;
}
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const C = {
  ink: '17213A', body: '3D4656', muted: '6B7385', navy: '263779', deep: '1B2A5E', tint: 'EEF1F8',
  blue: '2F62C9', blueL: '5B8DEF', orange: 'EC7B25', orangeD: 'B35A13', orangeT: 'FDF1E6',
  green: '188644', greenL: '2FB868', greenT: 'E8F4EC', red: 'C8372D', rule: 'DCE3F0',
  panel: 'FBFCFE', border: 'E3E8F0', violet: '6D4BC9', violetT: 'F1EDFB', teal: '0F7C8C', gold: 'A86A0B',
  slate: '4A5878', grey: '8C97AB', life: 'C3CCDA',
};
// channel kinds
const K = {
  req: { c: C.blue, label: 'Request or instruction' },
  conf: { c: C.blue, dash: '11 8', label: 'Confirmation' },
  token: { c: C.green, label: 'Value movement' },
  asset: { c: C.orange, label: 'Item movement' },
  fiat: { c: C.violet, label: 'External movement' },
  report: { c: '5F6B85', dash: '3 7', label: 'Record visible to the observer' },
};

function hex2rgb(h) { const n = parseInt(h, 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function shade(h, f) { // f<0 darker, >0 lighter
  const [r, g, b] = hex2rgb(h);
  const m = (v) => Math.max(0, Math.min(255, Math.round(f < 0 ? v * (1 + f) : v + (255 - v) * f)));
  return [m(r), m(g), m(b)].map((v) => v.toString(16).padStart(2, '0')).join('').toUpperCase();
}

class S {
  constructor(W, H) { this.W = W; this.H = H; this.defs = new Map(); this.els = []; this.n = 0; this.base(); }
  uid(p) { return p + ++this.n; }
  def(id, s) { if (!this.defs.has(id)) this.defs.set(id, s); return id; }
  add(s) { this.els.push(s); return this; }
  base() {
    this.def('sh', `<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dy="5" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.16"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
    this.def('sh2', `<filter id="sh2" x="-20%" y="-30%" width="140%" height="190%"><feGaussianBlur in="SourceAlpha" stdDeviation="4"/><feOffset dy="3" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.18"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
  }
  lin(stops, x1 = 0, y1 = 0, x2 = 0, y2 = 1) {
    const id = 'lg' + Buffer.from(JSON.stringify([stops, x1, y1, x2, y2])).toString('base64').replace(/[^a-zA-Z0-9]/g, '').slice(0, 40) + this.defs.size;
    this.def(id, `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${stops.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="#${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`);
    return `url(#${id})`;
  }
  rad(stops, cx = 0.5, cy = 0.5, r = 0.5) {
    const id = this.uid('rg');
    this.def(id, `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="${r}">${stops.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="#${c}" stop-opacity="${a}"/>`).join('')}</radialGradient>`);
    return `url(#${id})`;
  }
  rect(x, y, w, h, o = {}) {
    return this.add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${o.rx ?? 0}" fill="${o.fill ? (o.fill.startsWith('url') ? o.fill : '#' + o.fill) : 'none'}"${o.op != null ? ` fill-opacity="${o.op}"` : ''}${o.stroke ? ` stroke="#${o.stroke}" stroke-width="${o.sw ?? 2}"` : ''}${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.filter ? ` filter="url(#${o.filter})"` : ''}/>`);
  }
  path(d, o = {}) {
    return this.add(`<path d="${d}" fill="${o.fill ? '#' + o.fill : 'none'}"${o.fop != null ? ` fill-opacity="${o.fop}"` : ''}${o.stroke ? ` stroke="#${o.stroke}" stroke-width="${o.sw ?? 2}" stroke-linecap="round" stroke-linejoin="round"` : ''}${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}/>`);
  }
  circle(cx, cy, r, o = {}) {
    return this.add(`<circle cx="${cx}" cy="${cy}" r="${r}" fill="${o.fill ? (o.fill.startsWith('url') ? o.fill : '#' + o.fill) : 'none'}"${o.op != null ? ` fill-opacity="${o.op}"` : ''}${o.stroke ? ` stroke="#${o.stroke}" stroke-width="${o.sw ?? 2}"` : ''}${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}${o.filter ? ` filter="url(#${o.filter})"` : ''}/>`);
  }
  text(x, y, s, o = {}) {
    const sz = o.size ?? 26; const w = o.w ?? 'r';
    const fw = w === 'b' ? 'bold' : 'normal'; const fs = w === 'i' ? 'italic' : 'normal';
    return this.add(`<text x="${x}" y="${y}" font-family="Carlito" font-size="${sz}" font-weight="${fw}" font-style="${fs}" fill="#${o.color ?? C.ink}" text-anchor="${o.anchor ?? 'start'}"${o.ls ? ` letter-spacing="${o.ls}"` : ''}${o.op != null ? ` fill-opacity="${o.op}"` : ''}>${esc(s)}</text>`);
  }
  lines(x, y, lines, o = {}) { const lh = o.lh ?? Math.round((o.size ?? 26) * 1.2); lines.forEach((l, i) => this.text(x, y + i * lh, l, o)); return lines.length * lh; }
  icon(name, x, y, s, color) {
    const comp = md[name]; if (!comp) throw new Error('icon ' + name);
    let m = renderToStaticMarkup(React.createElement(comp, { size: s, color: '#' + color }));
    m = m.replace(/currentColor/g, '#' + color).replace('<svg ', `<svg x="${x}" y="${y}" `).replace(/ style="[^"]*"/, '');
    return this.add(m);
  }
  gem(x, y, s, color, icon) { // glossy rounded tile with white glyph
    const rx = s * 0.28;
    this.rect(x, y + s * 0.06, s, s, { rx, fill: shade(color, -0.35), filter: 'sh2' });
    this.rect(x, y, s, s, { rx, fill: this.lin([[0, shade(color, 0.28)], [0.55, color], [1, shade(color, -0.2)]], 0, 0, 0.7, 1) });
    this.rect(x + 2, y + 2, s - 4, s * 0.46, { rx: rx - 2, fill: this.lin([[0, 'FFFFFF', 0.42], [1, 'FFFFFF', 0.03]]) });
    this.rect(x + 1, y + 1, s - 2, s - 2, { rx: rx - 1, stroke: 'FFFFFF', sw: 1.5, sop: 0.35 });
    const g = s * 0.56; this.icon(icon, x + (s - g) / 2, y + (s - g) / 2, g, 'FFFFFF');
  }
  card(x, y, w, h, o) { // actor card
    this.rect(x, y, w, h, { rx: 16, fill: 'FFFFFF', stroke: C.border, sw: 1.6, filter: 'sh' });
    this.path(`M${x},${y + 16} a16,16 0 0 1 16,-16 h${w - 32} a16,16 0 0 1 16,16 v-9 h-${w} z`, {});
    this.path(`M${x},${y + 8} a8,8 0 0 1 8,-8 h${w - 16} a8,8 0 0 1 8,8 z`, { fill: o.color });
    this.rect(x, y + 4, w, 4, { fill: o.color });
    const g = o.gem ?? 52; const gx = x + 14, gy = y + (h - g) / 2 + 3;
    this.gem(gx, gy, g, o.color, o.icon);
    const tx = gx + g + 12, maxW = x + w - tx - 10;
    const nl = wrap(o.name, o.nsz ?? 28, 'b', maxW); const rl = o.role ? wrap(o.role, o.rsz ?? 26, 'r', maxW) : [];
    const total = nl.length * 30 + rl.length * 28; let ty = y + (h - total) / 2 + 26;
    nl.forEach((l) => { this.text(tx, ty, l, { size: o.nsz ?? 28, w: 'b', color: C.ink }); ty += 30; });
    rl.forEach((l) => { this.text(tx, ty - 2, l, { size: o.rsz ?? 26, color: C.muted }); ty += 28; });
  }
  zone(x, y, w, h, o) {
    this.rect(x, y, w, h, { rx: 22, fill: o.color, op: o.op ?? 0.07, stroke: o.color, sw: 2, sop: 0.45, dash: o.dash ?? '9 7' });
    if (o.label) {
      const sz = 26, padX = 16; const lw = tw(o.label, sz, 'b') + o.label.length * 1.5 + padX * 2;
      const lx = o.lx ?? x + 18, ly = o.ly ?? y - 18;
      this.rect(lx, ly, lw, 38, { rx: 19, fill: o.color });
      this.text(lx + padX, ly + 27, o.label, { size: sz, w: 'b', color: 'FFFFFF', ls: 1.5 });
    }
  }
  pillText(cx, topY, lines, o = {}) { // text block with white backing, centred at cx
    const sz = o.size ?? 26, lh = o.lh ?? 31; const wmax = Math.max(...lines.map((l) => tw(l, sz, o.w ?? 'r')));
    const pad = 10; const h = lines.length * lh + 8; const anchor = o.anchor ?? 'middle';
    const bx = anchor === 'middle' ? cx - wmax / 2 - pad : cx - pad;
    this.rect(bx, topY - 2, wmax + pad * 2, h, { rx: 10, fill: 'FFFFFF', op: 0.93 });
    lines.forEach((l, i) => this.text(cx, topY + 24 + i * lh, l, { size: sz, color: o.color ?? C.ink, anchor, w: o.w }));
    return h;
  }
  badge(cx, cy, label, color) {
    const sz = label.length > 1 ? 22 : 24; const r = label.length > 1 ? 21 : 19;
    this.circle(cx, cy, r + 3, { fill: 'FFFFFF' });
    this.circle(cx, cy, r, { fill: color });
    this.circle(cx, cy - r * 0.35, r * 0.62, { fill: 'FFFFFF', op: 0.16 });
    this.text(cx, cy + sz * 0.36, label, { size: sz, w: 'b', color: 'FFFFFF', anchor: 'middle' });
  }
  arrowHead(x, y, dx, dy, color, size = 18) {
    const L = Math.hypot(dx, dy); const ux = dx / L, uy = dy / L; const bx = x - ux * size, by = y - uy * size;
    const px = -uy * size * 0.5, py = ux * size * 0.5;
    this.add(`<polygon points="${x},${y} ${bx + px},${by + py} ${bx - px},${by - py}" fill="#${color}"/>`);
  }
  arrow(pts, o = {}) { // polyline with rounded corners and arrow head(s)
    const color = o.color ?? C.blue; const sw = o.sw ?? 3.6; const r = o.r ?? 14; let d = `M${pts[0][0]},${pts[0][1]}`;
    for (let i = 1; i < pts.length; i++) {
      const [x, y] = pts[i];
      if (i < pts.length - 1) {
        const [px, py] = pts[i - 1], [nx, ny] = pts[i + 1];
        const l1 = Math.hypot(x - px, y - py), l2 = Math.hypot(nx - x, ny - y); const rr = Math.min(r, l1 / 2, l2 / 2);
        const ax = x - ((x - px) / l1) * rr, ay = y - ((y - py) / l1) * rr, bx = x + ((nx - x) / l2) * rr, by = y + ((ny - y) / l2) * rr;
        d += ` L${ax},${ay} Q${x},${y} ${bx},${by}`;
      } else d += ` L${x},${y}`;
    }
    const n = pts.length; const [ex, ey] = pts[n - 1], [qx, qy] = pts[n - 2];
    if (o.glow) this.path(d, { stroke: color, sw: sw * 3.2, sop: 0.12 });
    this.path(d, { stroke: color, sw, dash: o.dash });
    if (o.head !== false) this.arrowHead(ex, ey, ex - qx, ey - qy, color, o.hs ?? 18);
    if (o.start) { const [sx, sy] = pts[0], [tx2, ty2] = pts[1]; this.arrowHead(sx, sy, sx - tx2, sy - ty2, color, o.hs ?? 18); }
  }
  toString() {
    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${this.W}" height="${this.H}" viewBox="0 0 ${this.W} ${this.H}"><defs>${[...this.defs.values()].join('')}</defs>${this.els.join('\n')}</svg>`;
  }
  async png(file, scale = 1.6) {
    const buf = Buffer.from(this.toString());
    await sharp(buf, { density: 72 * scale }).flatten({ background: '#FFFFFF' }).png({ compressionLevel: 9, palette: true, quality: 96, colours: 256, dither: 0.6 }).toFile(file);
    return { file, w: this.W, h: this.H };
  }
}

function panel(s) {
  const W = s.W, H = s.H; s.rect(0, 0, W, H, { fill: 'FFFFFF' });
  for (const [x, y, r, c, a] of [[0.1, 0.12, 0.45, '5B8DEF', 0.14], [0.92, 0.3, 0.4, 'EC7B25', 0.08], [0.15, 0.92, 0.4, '2FB868', 0.08], [0.85, 0.85, 0.45, '2F62C9', 0.09]]) s.circle(x * W, y * H, r * Math.max(W, H), { fill: s.rad([[0, c, a], [0.55, c, a * 0.45], [1, c, 0]]) });
  const id = s.uid('dots'); s.def(id, `<pattern id="${id}" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#2F62C9" fill-opacity="0.12"/></pattern>`);
  s.add(`<rect x="0" y="0" width="${W}" height="${H}" fill="url(#${id})"/>`);
  s.rect(2, 2, W - 4, H - 4, { rx: 22, fill: 'FFFFFF', op: 0.35, stroke: 'C9D3E6', sw: 2 });
}

function legend(s, kinds, y, x0 = 40) {
  let x = x0; const items = kinds.map((k) => K[k]);
  s.text(x, y + 9, 'KEY', { size: 26, w: 'b', color: C.muted, ls: 2 }); x += 70;
  for (const it of items) {
    const lw = tw(it.label, 26) + 92;
    if (x + lw > s.W - 30) { x = x0 + 70; y += 40; }
    s.arrow([[x, y], [x + 56, y]], { color: it.c, dash: it.dash, sw: 3.4, hs: 14 });
    s.text(x + 68, y + 9, it.label, { size: 26, color: C.body });
    x += lw + 18;
  }
  return y;
}

// ---------- sequence with zones ----------
// spec: {W, actors:{id:{name,role,icon,color}}, order:[ids], zones:[{label,color,from,to}], steps:[...], outcome, kinds}
function seqMeasure(spec) {
  const W = spec.W ?? 1600, mx = 30, n = spec.order.length; const laneW = (W - 2 * mx) / n;
  const X = {}; spec.order.forEach((id, i) => (X[id] = mx + laneW * i + laneW / 2));
  return { W, mx, laneW, X };
}
async function seq(spec, file) {
  const { W, mx, laneW, X } = seqMeasure(spec);
  const cardW = Math.min(laneW - 22, 300), cardH = spec.cardH ?? 104; const zoneTop = 34, cardY = zoneTop + 34;
  const sz = 26, lh = 31;
  // layout rows
  let y = cardY + cardH + 34; const rows = [];
  const flat = [];
  for (const st of spec.steps) {
    if (st.phase) { flat.push({ phaseStart: st.phase, color: st.color }); for (const s2 of st.steps) flat.push(s2); flat.push({ phaseEnd: true }); }
    else flat.push(st);
  }
  for (const st of flat) {
    if (st.phaseStart) { rows.push({ type: 'ps', y, label: st.phaseStart, color: st.color ?? C.blue }); y += 60; continue; }
    if (st.phaseEnd) { rows.push({ type: 'pe', y }); y += 18; continue; }
    if (st.note) {
      const span = st.span.map((id) => X[id]); const x1 = Math.min(...span) - laneW * 0.42, x2 = Math.max(...span) + laneW * 0.42;
      const lines = wrap(st.note, sz, 'i', x2 - x1 - 40); const h = lines.length * lh + 22;
      rows.push({ type: 'note', y: y + 6, x1, x2, h, lines, color: st.color ?? C.blue }); y += h + 26; continue;
    }
    const self = st.from === st.to; const x1 = X[st.from], x2 = X[st.to];
    const maxW = self ? Math.min(st.maxW ?? 470, W - x1 - 120) : Math.max(Math.abs(x2 - x1) - 70, 330);
    const lines = wrap(st.label, sz, 'r', Math.max(maxW, 170));
    if (self) { const h = Math.max(lines.length * lh + 20, 70); rows.push({ type: 'self', y, st, lines, h }); y += h + 30; }
    else { const top = y + 6; const ay = top + lines.length * lh + 18; rows.push({ type: 'msg', y: top, ay, st, lines }); y = ay + 34; }
  }
  y += 8;
  let H = y;
  if (spec.outcome) H += 22 + wrap(spec.outcome, 26, 'r', W - 2 * mx - 270).length * 31 + 34;
  const order = ['req','conf','fiat','token','asset','report'];
  const used = new Set(flat.filter((s) => s.from).map((s) => s.kind ?? 'req'));
  const kinds = spec.kinds ?? order.filter((k) => used.has(k));
  const legendRows = 1 + Math.floor(kinds.reduce((a, k) => a + tw(K[k].label, 26) + 110, 70) / (W - 80));
  H += 30 + legendRows * 40 + 14;
  const s = new S(W, Math.ceil(H)); panel(s);
  // zones
  const zoneBottom = y;
  for (const z of spec.zones) {
    const i1 = spec.order.indexOf(z.from), i2 = spec.order.indexOf(z.to);
    const zx = mx + laneW * i1 + 6, zw = laneW * (i2 - i1 + 1) - 12;
    let zl = z.label; if (tw(zl, 26, 'b') + zl.length * 1.5 + 32 > zw - 30) zl = z.short ?? zl;
    s.zone(zx, zoneTop, zw, zoneBottom - zoneTop, { label: zl, color: z.color, op: 0.055, ly: zoneTop - 17 });
  }
  // phase bands behind
  let open = null;
  for (const r of rows) {
    if (r.type === 'ps') open = r; else if (r.type === 'pe' && open) {
      s.rect(mx - 8 + 14, open.y - 4, W - 2 * mx + 16 - 28, r.y - open.y + 4, { rx: 16, fill: open.color, op: 0.06, stroke: open.color, sw: 1.6, sop: 0.35 });
      open = null;
    }
  }
  // lifelines
  for (const id of spec.order) s.path(`M${X[id]},${cardY + cardH + 4} V${zoneBottom - 12}`, { stroke: C.life, sw: 2.2, dash: '7 8' });
  // cards
  for (const id of spec.order) { const a = spec.actors[id]; s.card(X[id] - cardW / 2, cardY, cardW, cardH, { gem: laneW < 270 ? 44 : 52, ...a }); }
  // rows
  for (const r of rows) {
    if (r.type === 'ps') {
      const lab = r.label; const lw = tw(lab, 26, 'b') + lab.length * 1.2 + 36;
      s.rect(mx + 24, r.y + 8, lw, 40, { rx: 20, fill: r.color });
      s.text(mx + 42, r.y + 36, lab, { size: 26, w: 'b', color: 'FFFFFF', ls: 1.2 });
    } else if (r.type === 'note') {
      s.rect(r.x1, r.y, r.x2 - r.x1, r.h, { rx: 14, fill: r.color, op: 0.1, stroke: r.color, sw: 1.6, sop: 0.4 });
      r.lines.forEach((l, i) => s.text((r.x1 + r.x2) / 2, r.y + 30 + i * lh, l, { size: 26, w: 'i', color: C.body, anchor: 'middle' }));
    } else if (r.type === 'msg') {
      const st = r.st; const k = K[st.kind ?? 'req']; const x1 = X[st.from], x2 = X[st.to], dir = Math.sign(x2 - x1);
      const cx = (x1 + x2) / 2 + dir * 14;
      s.pillText(cx, r.y, r.lines, { size: 26, lh, color: C.ink });
      s.arrow([[x1 + dir * 6, r.ay], [x2 - dir * 8, r.ay]], { color: k.c, dash: k.dash, glow: !k.dash });
      s.badge(x1 + dir * 40, r.ay, st.n, k.c);
    } else if (r.type === 'self') {
      const st = r.st; const k = K[st.kind ?? 'req']; const x = X[st.from]; const y0 = r.y + 22, y1 = y0 + 40;
      s.arrow([[x + 6, y0], [x + 74, y0], [x + 74, y1], [x + 10, y1]], { color: k.c, dash: k.dash });
      s.badge(x + 74, y0 + 20, st.n, k.c);
      const tx = x + 110; const lines = r.lines;
      const wmax = Math.max(...lines.map((l) => tw(l, 26)));
      s.rect(tx - 10, r.y + 4, wmax + 20, lines.length * lh + 10, { rx: 10, fill: 'FFFFFF', op: 0.93 });
      lines.forEach((l, i) => s.text(tx, r.y + 30 + i * lh, l, { size: 26, color: C.ink }));
    }
  }
  // outcome
  let yy = zoneBottom + 16;
  if (spec.outcome) {
    const ol = wrap(spec.outcome, 26, 'r', W - 2 * mx - 270); const oh = ol.length * 31 + 26;
    s.rect(mx, yy, W - 2 * mx, oh, { rx: 16, fill: C.greenT, stroke: C.green, sw: 1.6, sop: 0.5 });
    s.rect(mx, yy, 8, oh, { rx: 4, fill: C.green });
    s.gem(mx + 22, yy + (oh - 42) / 2, 42, C.green, 'MdCheckCircle');
    s.text(mx + 78, yy + 33, 'OUTCOME', { size: 26, w: 'b', color: C.green, ls: 1.5 });
    ol.forEach((l, i) => s.text(mx + 236, yy + 33 + i * 31, l, { size: 26, color: C.ink }));
    yy += oh + 22;
  }
  legend(s, kinds, yy + 14);
  return s.png(file);
}

module.exports = { S, C, K, tw, wrap, esc, shade, panel, legend, seq, md };
