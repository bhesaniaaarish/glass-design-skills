// Glass Family: SVG composition core (gradients, filters, icons, text metrics). CommonJS, no build step.
const path = require('path');
const NM = '/opt/npm-tools/node_modules/';
const req = (m) => { try { return require(m); } catch (e) { return require(NM + m); } };
const React = req('react');
const { renderToStaticMarkup } = req('react-dom/server');
const ICONS = {};
for (const p of ['md', 'fa6', 'tb', 'lu', 'hi2', 'pi']) { try { ICONS[p] = req('react-icons/' + p); } catch (e) { /* optional set */ } }

// text metrics: real Carlito metrics when opentype.js is reachable, otherwise a calibrated estimate
let OT = null;
try {
  const opentype = (() => { for (const c of ['opentype.js', path.join(__dirname, 'node_modules/opentype.js'), path.join(__dirname, '../../eng/node_modules/opentype.js')]) { try { return require(c); } catch (e) { /* next */ } } return null; })();
  if (opentype) { const FD = [process.env.CARLITO_DIR, '/usr/share/fonts/truetype/crosextra/', require('path').join(require('os').homedir(), '.local/share/fonts/carlito/'), require('path').resolve(__dirname, '../../../../fonts/carlito/'), require('path').resolve(__dirname, '../../../fonts/carlito/')].filter(Boolean).map((d) => d.endsWith('/') ? d : d + '/').find((d) => require('fs').existsSync(d + 'Carlito-Regular.ttf')) || '/usr/share/fonts/truetype/crosextra/'; OT = { r: opentype.loadSync(FD + 'Carlito-Regular.ttf'), b: opentype.loadSync(FD + 'Carlito-Bold.ttf'), i: opentype.loadSync(FD + 'Carlito-Italic.ttf') }; }
} catch (e) { OT = null; }
const tw = (s, sz, w = 'r') => (OT ? OT[w].getAdvanceWidth(String(s), sz) : String(s).length * sz * (w === 'b' ? 0.535 : 0.5));
function wrap(text, sz, w, maxW) {
  const out = [];
  for (const para of String(text).split('\n')) {
    let line = '';
    for (const wd of para.split(' ')) { const t = line ? line + ' ' + wd : wd; if (!line || tw(t, sz, w) <= maxW) line = t; else { out.push(line); line = wd; } }
    out.push(line);
  }
  return out;
}
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function hex2rgb(h) { const n = parseInt(h, 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function shade(h, f) { // f < 0 darker, f > 0 lighter
  const [r, g, b] = hex2rgb(h); const m = (v) => Math.max(0, Math.min(255, Math.round(f < 0 ? v * (1 + f) : v + (255 - v) * f)));
  return [m(r), m(g), m(b)].map((v) => v.toString(16).padStart(2, '0')).join('').toUpperCase();
}
function mix(a, b, t) { const A = hex2rgb(a), B = hex2rgb(b); return A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('').toUpperCase(); }
function lum(h) { const c = hex2rgb(h).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
function contrast(a, b) { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); }
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function hash(s) { let h = 2166136261; for (const ch of String(s)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }

class SVG {
  constructor(W, H) { this.W = W; this.H = H; this.defs = new Map(); this.els = []; this.n = 0; }
  uid(p) { return p + ++this.n; }
  def(id, s) { if (!this.defs.has(id)) this.defs.set(id, s); return id; }
  add(s) { this.els.push(s); return this; }
  stops(st) { return st.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="#${c}" stop-opacity="${a}"/>`).join(''); }
  lin(st, x1 = 0, y1 = 0, x2 = 0, y2 = 1, user = false) { const id = this.uid('lg'); this.def(id, `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"${user ? ' gradientUnits="userSpaceOnUse"' : ''}>${this.stops(st)}</linearGradient>`); return `url(#${id})`; }
  rad(st, cx = 0.5, cy = 0.5, r = 0.5, o = {}) { const id = this.uid('rg'); this.def(id, `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="${r}"${o.fx != null ? ` fx="${o.fx}" fy="${o.fy}"` : ''}${o.user ? ' gradientUnits="userSpaceOnUse"' : ''}>${this.stops(st)}</radialGradient>`); return `url(#${id})`; }
  blur(sd) { const id = 'b' + String(sd).replace('.', '_'); this.def(id, `<filter id="${id}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${sd}"/></filter>`); return id; }
  drop(sd, dy, color, op) { const id = `d${sd}_${dy}_${color}_${String(op).replace('.', '')}`; this.def(id, `<filter id="${id}" x="-40%" y="-40%" width="180%" height="200%"><feGaussianBlur in="SourceAlpha" stdDeviation="${sd}"/><feOffset dy="${dy}" result="o"/><feFlood flood-color="#${color}" flood-opacity="${op}"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`); return id; }
  clip(shape) { const id = this.uid('cp'); this.def(id, `<clipPath id="${id}">${shape}</clipPath>`); return id; }
  // luminance mask that fades from transparent at (x1,y1) to opaque at (x2,y2), user space
  fade(x1, y1, x2, y2) { const g = this.lin([[0, 'FFFFFF', 0], [1, 'FFFFFF', 1]], x1, y1, x2, y2, true), id = this.uid('mk'); this.def(id, `<mask id="${id}" maskUnits="userSpaceOnUse" x="0" y="0" width="${this.W}" height="${this.H}"><rect x="0" y="0" width="${this.W}" height="${this.H}" fill="${g}"/></mask>`); return id; }
  paint(f) { return f ? (f.startsWith('url') ? f : '#' + f) : 'none'; }
  attrs(o) {
    return `${o.op != null ? ` fill-opacity="${o.op}"` : ''}${o.stroke ? ` stroke="${this.paint(o.stroke)}" stroke-width="${o.sw ?? 2}"` : ''}${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}${o.filter ? ` filter="url(#${o.filter})"` : ''}${o.clip ? ` clip-path="url(#${o.clip})"` : ''}${o.cap ? ` stroke-linecap="${o.cap}" stroke-linejoin="round"` : ''}${o.blend ? ` style="mix-blend-mode:${o.blend}"` : ''}`;
  }
  rect(x, y, w, h, o = {}) { return this.add(`<rect x="${x}" y="${y}" width="${Math.max(0, w)}" height="${Math.max(0, h)}" rx="${o.rx ?? 0}" fill="${this.paint(o.fill)}"${this.attrs(o)}/>`); }
  circle(cx, cy, r, o = {}) { return this.add(`<circle cx="${cx}" cy="${cy}" r="${Math.max(0, r)}" fill="${this.paint(o.fill)}"${this.attrs(o)}/>`); }
  ellipse(cx, cy, rx, ry, o = {}) { return this.add(`<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${this.paint(o.fill)}"${this.attrs(o)}${o.rot ? ` transform="rotate(${o.rot} ${cx} ${cy})"` : ''}/>`); }
  path(d, o = {}) { return this.add(`<path d="${d}" fill="${this.paint(o.fill)}"${this.attrs({ cap: o.stroke ? 'round' : undefined, ...o })}/>`); }
  poly(pts, o = {}) { return this.add(`<polygon points="${pts.map((p) => p.map((v) => +v.toFixed(2)).join(',')).join(' ')}" fill="${this.paint(o.fill)}"${this.attrs({ cap: o.stroke ? 'round' : undefined, ...o })}/>`); }
  group(fn, o = {}) { this.add(`<g${o.transform ? ` transform="${o.transform}"` : ''}${o.mask ? ` mask="url(#${o.mask})"` : ''}${o.clip ? ` clip-path="url(#${o.clip})"` : ''}${o.filter ? ` filter="url(#${o.filter})"` : ''}${o.op != null ? ` opacity="${o.op}"` : ''}>`); fn(); this.add('</g>'); }
  image(href, x, y, w, h, o = {}) { return this.add(`<image href="${href}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="${o.par ?? 'none'}"${o.clip ? ` clip-path="url(#${o.clip})"` : ''}${o.op != null ? ` opacity="${o.op}"` : ''}/>`); }
  text(x, y, s, o = {}) {
    const sz = o.size ?? 26; const w = o.w ?? 'r'; const fam = o.font ?? 'Carlito';
    return this.add(`<text x="${x}" y="${y}" font-family="${fam}" font-size="${sz}" font-weight="${w === 'b' ? 'bold' : o.weight ?? 'normal'}" font-style="${w === 'i' ? 'italic' : 'normal'}" fill="#${o.color ?? '17213A'}" text-anchor="${o.anchor ?? 'start'}"${o.ls ? ` letter-spacing="${o.ls}"` : ''}${o.op != null ? ` fill-opacity="${o.op}"` : ''}>${esc(s)}</text>`);
  }
  icon(name, x, y, s, color) {
    const set = ICONS[/^Fa/.test(name) ? 'fa6' : /^Tb/.test(name) ? 'tb' : /^Lu/.test(name) ? 'lu' : /^Hi/.test(name) ? 'hi2' : /^Pi/.test(name) ? 'pi' : 'md'] || ICONS.md;
    const comp = set && set[name]; if (!comp) throw new Error('icon ' + name);
    let m = renderToStaticMarkup(React.createElement(comp, { size: s, color: '#' + color }));
    m = m.replace(/currentColor/g, '#' + color).replace('<svg ', `<svg x="${x}" y="${y}" `).replace(/ style="[^"]*"/, '');
    return this.add(m);
  }
  toString() { return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${this.W}" height="${this.H}" viewBox="0 0 ${this.W} ${this.H}"><defs>${[...this.defs.values()].join('')}</defs>${this.els.join('')}</svg>`; }
}

module.exports = { SVG, tw, wrap, esc, shade, mix, lum, contrast, rng, hash, hex2rgb, req, NM };
