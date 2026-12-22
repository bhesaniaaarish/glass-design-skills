#!/usr/bin/env node
// glass_seq.mjs: the house sequence diagram in a glass look, from the same JSON flow spec as
// seq_diagram.py and under the same hard rules (the diagram rules below):
//   - every request pairs with a response whose endpoints are the exact reverse, unless async;
//   - step numbers contiguous from 1; every actor known;
//   - step badges sit on the message line near its origin, never in a gutter column;
//   - labels carry only actor and message content (dash, unverified marker and citation lint).
// Layout is two pass (labels wrapped against the real span, row heights from the wrap), so no
// label bleeds into the next row. Activation bars show each request until its response.
//
// Usage: node glass_seq.mjs FLOW.json OUT.png [--look white-glass|blue-glass|aurora]
//                           [--width 1600] [--scale 1.6] [--svg OUT.svg] [--check-only]
// Looks: white-glass (White Glass documents), blue-glass (navy document body pages),
// aurora (Midnight Aurora decks). PNG through sharp (or resvg when sharp is absent); fonts Carlito.
// seq_diagram.py --drawio stays the editable diagrams.net companion.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'fs';
import { execFileSync } from 'child_process';
import { join } from 'path';
import { homedir } from 'os';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);
const CACHE = process.env.GLASS_SEQ_CACHE || join(homedir(), '.cache', 'glass-seq');
// npm by argument list, never through a command string; Windows needs cmd.exe to start npm.
const npmInstall = pkg => { const a = ['install', '--prefix', CACHE, '--no-audit', '--no-fund', '--loglevel=error', pkg]; process.platform === 'win32' ? execFileSync('cmd.exe', ['/d', '/c', 'npm', ...a], { stdio: 'inherit' }) : execFileSync('npm', a, { stdio: 'inherit' }); };

// ---------------------------------------------------------------- args and spec
const argv = process.argv.slice(2);
const opt = { look: 'white-glass', width: 1600, scale: 1.6, svg: null, check: false, files: [] };
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--look') opt.look = argv[++i];
  else if (a === '--width') opt.width = +argv[++i];
  else if (a === '--scale') opt.scale = +argv[++i];
  else if (a === '--svg') opt.svg = argv[++i];
  else if (a === '--check-only') opt.check = true;
  else opt.files.push(a);
}
if (!opt.files[0] || (!opt.check && !opt.files[1])) {
  console.error('usage: glass_seq.mjs FLOW.json OUT.png [--look white-glass|blue-glass|aurora] [--svg OUT.svg] [--check-only]');
  process.exit(2);
}
const spec = JSON.parse(readFileSync(opt.files[0], 'utf8'));

function validate(s) {
  const errs = []; const actors = s.actors || []; const steps = s.steps || [];
  if (actors.length < 2) errs.push('actors: at least two required');
  const byN = new Map(); const numbered = steps.filter((x) => (x.kind || 'request') !== 'note');
  for (const st of steps) {
    for (const side of ['from', 'to']) if (!actors.includes(st[side])) errs.push(`step ${st.n ?? '?'}: unknown actor '${st[side]}'`);
    if ((st.kind || 'request') !== 'note') {
      if (!Number.isInteger(st.n)) errs.push(`step '${st.label}': missing integer n`);
      else if (byN.has(st.n)) errs.push(`step number ${st.n} duplicated`); else byN.set(st.n, st);
    }
  }
  const got = [...byN.keys()].sort((a, b) => a - b);
  if (got.length && got.join(',') !== numbered.map((_, i) => i + 1).join(',')) errs.push(`step numbers not contiguous 1..${numbered.length}: got ${got}`);
  for (const st of steps) {
    if ((st.kind || 'request') === 'request' && !st.async) {
      const r = byN.get(st.pair);
      if (st.pair == null) errs.push(`step ${st.n}: request without pair and not async (gap-free rule)`);
      else if (!r) errs.push(`step ${st.n}: pair ${st.pair} does not exist`);
      else if (r.kind !== 'response') errs.push(`step ${st.n}: pair ${st.pair} is not a response`);
      else if (r.from !== st.to || r.to !== st.from) errs.push(`step ${st.n}: pair ${st.pair} endpoints are not the exact reverse`);
    }
    const t = `${st.label || ''}`;
    if (/[‒-―]/.test(t)) errs.push(`step ${st.n ?? 'note'}: en or em dash in label`);
    if (/\[\s*unverified\s*\]/i.test(t)) errs.push(`step ${st.n ?? 'note'}: unverified marker in label`);
    if (/\[R\d+\]|\b(SOP|TSD|BRD)\s*v?\d|\b(section|clause|para(graph)?|sec\.)\s*\d/i.test(t)) errs.push(`step ${st.n ?? 'note'}: source citation in label`);
  }
  if (/[‒-―]/.test(s.title || '')) errs.push('title: en or em dash');
  return errs;
}
const errs = validate(spec);
if (errs.length) { errs.forEach((e) => console.log('FAIL ' + e)); process.exit(1); }

// ---------------------------------------------------------------- fonts and metrics
function loadOpentype() {
  for (const p of [join(CACHE, 'node_modules', 'opentype.js'), '/opt/npm-tools/node_modules/opentype.js']) {
    if (existsSync(p)) return require(p);
  }
  mkdirSync(CACHE, { recursive: true });
  npmInstall('opentype.js@1.3.4');
  return require(join(CACHE, 'node_modules', 'opentype.js'));
}
const FONTDIR = process.env.CARLITO_DIR || '/usr/share/fonts/truetype/crosextra';
let F = null;
try {
  const ot = loadOpentype();
  F = { r: ot.loadSync(join(FONTDIR, 'Carlito-Regular.ttf')), b: ot.loadSync(join(FONTDIR, 'Carlito-Bold.ttf')), i: ot.loadSync(join(FONTDIR, 'Carlito-Italic.ttf')) };
} catch { F = null; }
const tw = (s, sz, w = 'r') => (F ? F[w].getAdvanceWidth(String(s), sz) : String(s).length * sz * (w === 'b' ? 0.53 : 0.5));
function wrap(text, sz, w, maxW) {
  const out = []; let line = '';
  for (const wd of String(text).split(/\s+/).filter(Boolean)) {
    const t = line ? line + ' ' + wd : wd;
    if (!line || tw(t, sz, w) <= maxW) line = t; else { out.push(line); line = wd; }
  }
  if (line) out.push(line);
  return out.length ? out : [''];
}
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// ---------------------------------------------------------------- looks
const LOOKS = {
  'white-glass': { bg: 'FFFFFF', ink: '17213A', body: '3D4656', muted: '6B7385', req: '2F62C9', resp: '2F62C9', badge: 'EC7B25',
    title: '1B2A5E', band: null, glass: 'FFFFFF', glassA: [0.92, 0.72], edge: 'C9D3E6', life: '8C97AB', dots: '2F62C9', dark: false,
    glows: [[0.08, 0.1, 0.5, '5B8DEF', 0.18], [0.92, 0.18, 0.45, 'EC7B25', 0.1], [0.12, 0.92, 0.45, '2FB868', 0.1], [0.8, 0.85, 0.5, '2F62C9', 0.11]] },
  'blue-glass': { bg: 'FBFCFE', ink: '17213A', body: '3D4656', muted: '6B7385', req: '263779', resp: '2F62C9', badge: 'EC7B25',
    title: 'FFFFFF', band: ['2F4594', '1B2A5E'], glass: 'FFFFFF', glassA: [0.94, 0.78], edge: 'B8C4E0', life: '7A869E', dots: '263779', dark: false,
    glows: [[0.1, 0.25, 0.5, '5B8DEF', 0.16], [0.9, 0.3, 0.45, '263779', 0.1], [0.2, 0.95, 0.45, '2FB868', 0.08], [0.85, 0.9, 0.45, 'EC7B25', 0.07]] },
  aurora: { bg: '0B1B40', ink: 'F5F8FD', body: 'D6DFEE', muted: 'A6B6D2', req: '6FA0FF', resp: '6FA0FF', badge: 'EC7B25',
    title: 'FFFFFF', band: null, glass: 'FFFFFF', glassA: [0.14, 0.06], edge: '7C9CD6', life: '7C9CD6', dots: 'FFFFFF', dark: true,
    glows: [[0.1, 0.15, 0.55, '3D7BFF', 0.3], [0.9, 0.2, 0.45, '8F6DFF', 0.18], [0.2, 0.95, 0.5, '2EC5F0', 0.12], [0.8, 0.9, 0.5, '3D7BFF', 0.16]] },
};
const L = LOOKS[opt.look];
if (!L) { console.error('unknown look ' + opt.look); process.exit(2); }

function shade(h, f) {
  const n = parseInt(h, 16); let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  const m = (c) => Math.max(0, Math.min(255, Math.round(f >= 0 ? c + (255 - c) * f : c * (1 + f))));
  return [m(r), m(g), m(b)].map((c) => c.toString(16).padStart(2, '0')).join('').toUpperCase();
}

// actor colour and glyph by role words in the name
const ROLE = [
  [/bank|psp|issuer|acquir|provider/i, '2F62C9', 'bank'], [/switch|gateway|\bhub\b|platform|router/i, '263779', 'hub'],
  [/nic|gov|ministry|department|state/i, '188644', 'gov'], [/merchant|fps|store|shop|training partner/i, 'EC7B25', 'store'],
  [/app|wallet|member|user|customer|payer|payee|learner|mobile|cl\b/i, '0F7C8C', 'phone'],
  [/pas|validation|rule|vs\b/i, '6D4BC9', 'check'], [/dtsp|ledger|dlt|kms|abas|tos/i, '1B2A5E', 'ledger'],
];
const CYCLE = ['2F62C9', '188644', 'EC7B25', '6D4BC9', '0F7C8C', '263779'];
const GLYPH = { // 24 x 24 outlines, filled white
  bank: 'M12 2.6 2.8 7.4v1.8h18.4V7.4L12 2.6Zm-7 8.2h2.4v7H5v-7Zm5.8 0h2.4v7h-2.4v-7Zm5.8 0H19v7h-2.4v-7ZM3 19.4h18v2H3v-2Z',
  hub: 'M12 8.6a3.4 3.4 0 1 1 0 6.8 3.4 3.4 0 0 1 0-6.8ZM4.2 3.4a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4Zm15.6 0a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4ZM4.2 16.2a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4Zm15.6 0a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4ZM6 6.6l3.6 3 -1 1.2L5 7.8 6 6.6Zm12 0 1 1.2-3.6 3-1-1.2 3.6-3ZM8.6 13.2l1 1.2L6 17.4l-1-1.2 3.6-3Zm6.8 0 3.6 3-1 1.2-3.6-3 1-1.2Z',
  gov: 'M12 2 3 6.6v1.6h18V6.6L12 2Zm0 2.3 4.6 2.3H7.4L12 4.3ZM5 9.6h14v1.6H5V9.6Zm1 2.6h2v6H6v-6Zm5 0h2v6h-2v-6Zm5 0h2v6h-2v-6ZM3.6 19.4h16.8V22H3.6v-2.6Z',
  store: 'M3.2 3.2h17.6l1.4 5.2a3 3 0 0 1-5.4 2 3 3 0 0 1-5 0 3 3 0 0 1-5 0 3 3 0 0 1-5.4-2l1.8-5.2ZM4.4 12.4a4.6 4.6 0 0 0 2.6.4V19h4v-4.4h2V19h4v-6.2a4.6 4.6 0 0 0 2.6-.4V21H4.4v-8.6Z',
  phone: 'M7.4 1.6h9.2a2 2 0 0 1 2 2v16.8a2 2 0 0 1-2 2H7.4a2 2 0 0 1-2-2V3.6a2 2 0 0 1 2-2Zm.4 2.6v14.4h8.4V4.2H7.8Zm3 15.6v1.2h2.4v-1.2h-2.4Z',
  check: 'M12 1.8 3.6 5.2v6.2c0 5 3.6 9.4 8.4 10.8 4.8-1.4 8.4-5.8 8.4-10.8V5.2L12 1.8Zm-1.4 14.4-4-4 1.6-1.6 2.4 2.4 5.6-5.6 1.6 1.6-7.2 7.2Z',
  ledger: 'M4 3.4h16v4.4H4V3.4Zm0 6.4h16v4.4H4V9.8Zm0 6.4h16v4.4H4v-4.4Zm2 -11.2v1.2h2V5H6Zm0 6.4v1.2h2v-1.2H6Zm0 6.4v1.2h2v-1.2H6Z',
  node: 'M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18Zm0 3.2a5.8 5.8 0 1 0 0 11.6 5.8 5.8 0 0 0 0-11.6Zm0 3a2.8 2.8 0 1 1 0 5.6 2.8 2.8 0 0 1 0-5.6Z',
};
function roleOf(name, i) {
  for (const [re, c, g] of ROLE) if (re.test(name)) return { color: c, glyph: g };
  return { color: CYCLE[i % CYCLE.length], glyph: 'node' };
}

// ---------------------------------------------------------------- svg builder
const W = opt.width; const defs = []; const els = []; let uid = 0;
const id = (p) => `${p}${++uid}`;
const add = (s) => els.push(s);
function lin(stops, x1 = 0, y1 = 0, x2 = 0, y2 = 1) {
  const k = id('lg');
  defs.push(`<linearGradient id="${k}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="#${c}" stop-opacity="${a ?? 1}"/>`).join('')}</linearGradient>`);
  return `url(#${k})`;
}
function rad(stops, cx = 0.5, cy = 0.5, r = 0.5) {
  const k = id('rg');
  defs.push(`<radialGradient id="${k}" cx="${cx}" cy="${cy}" r="${r}">${stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="#${c}" stop-opacity="${a ?? 1}"/>`).join('')}</radialGradient>`);
  return `url(#${k})`;
}
const fill = (f) => (f.startsWith('url') ? f : `#${f}`);
function rect(x, y, w, h, o = {}) {
  add(`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(0, w).toFixed(1)}" height="${Math.max(0, h).toFixed(1)}" rx="${o.rx ?? 0}"`
    + ` fill="${o.fill ? fill(o.fill) : 'none'}"${o.op != null ? ` fill-opacity="${o.op}"` : ''}`
    + `${o.stroke ? ` stroke="${fill(o.stroke)}" stroke-width="${o.sw ?? 1}"${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}` : ''}`
    + `${o.filter ? ` filter="url(#${o.filter})"` : ''}/>`);
}
function circle(cx, cy, r, o = {}) {
  add(`<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}" fill="${o.fill ? fill(o.fill) : 'none'}"${o.op != null ? ` fill-opacity="${o.op}"` : ''}`
    + `${o.stroke ? ` stroke="${fill(o.stroke)}" stroke-width="${o.sw ?? 1}"${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}` : ''}${o.filter ? ` filter="url(#${o.filter})"` : ''}/>`);
}
function path(d, o = {}) {
  add(`<path d="${d}" fill="${o.fill ? fill(o.fill) : 'none'}"${o.op != null ? ` fill-opacity="${o.op}"` : ''}`
    + `${o.stroke ? ` stroke="${fill(o.stroke)}" stroke-width="${o.sw ?? 1}" stroke-linecap="round" stroke-linejoin="round"${o.sop != null ? ` stroke-opacity="${o.sop}"` : ''}${o.dash ? ` stroke-dasharray="${o.dash}"` : ''}` : ''}`
    + `${o.filter ? ` filter="url(#${o.filter})"` : ''}/>`);
}
function text(x, y, s, o = {}) {
  const w = o.w ?? 'r';
  add(`<text xml:space="preserve" x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-family="Carlito, Calibri, sans-serif" font-size="${o.size ?? 26}"`
    + `${w === 'b' ? ' font-weight="700"' : ''}${w === 'i' ? ' font-style="italic"' : ''} fill="#${o.color ?? L.ink}"`
    + `${o.anchor ? ` text-anchor="${o.anchor}"` : ''}>${o.raw ?? esc(s)}</text>`);
}
defs.push(`<filter id="amb" x="-30%" y="-30%" width="160%" height="190%"><feGaussianBlur in="SourceAlpha" stdDeviation="16"/><feOffset dy="12" result="o"/><feFlood flood-color="#${L.dark ? '000000' : '1B2A5E'}" flood-opacity="${L.dark ? 0.4 : 0.13}"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
defs.push(`<filter id="con" x="-20%" y="-30%" width="140%" height="190%"><feGaussianBlur in="SourceAlpha" stdDeviation="3"/><feOffset dy="2.5" result="o"/><feFlood flood-color="#${L.dark ? '000000' : '1B2A5E'}" flood-opacity="${L.dark ? 0.35 : 0.12}"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
defs.push('<filter id="blur6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>');

function glass(x, y, w, h, o = {}) {
  const rx = o.rx ?? 20; const [a1, a2] = o.a ?? L.glassA;
  if (o.shadow !== false) { rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: 'amb' }); rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: 'con' }); }
  rect(x, y, w, h, { rx, fill: lin(L.dark ? [[0, '9DBEFF', a1 + 0.08], [1, '3D7BFF', a2 + 0.04]] : [[0, 'FFFFFF', a1], [0.6, 'FBFCFF', (a1 + a2) / 2], [1, 'F1F5FD', a2]], 0, 0, 0.3, 1) });
  if (o.tint) rect(x, y, w, h, { rx, fill: lin([[0, o.tint, o.tintOp ?? 0.07], [1, o.tint, (o.tintOp ?? 0.07) * 1.7]], 0, 0, 1, 1) });
  rect(x, y, w, h, { rx, fill: rad([[0, 'FFFFFF', L.dark ? 0.14 : 0.5], [1, 'FFFFFF', 0]], 0.12, 0.05, 0.6) });
  rect(x, y, w, Math.min(h * 0.5, 54), { rx, fill: lin([[0, 'FFFFFF', L.dark ? 0.2 : 0.62], [1, 'FFFFFF', 0]]) });
  if (w > 120 && h > 50) {
    const k = id('cl'); defs.push(`<clipPath id="${k}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}"/></clipPath>`);
    const gx = x + w * 0.6, gw = Math.min(w * 0.2, 120);
    add(`<path d="M${gx},${y} L${gx + gw},${y} L${gx + gw - h * 0.55},${y + h} L${gx - h * 0.55},${y + h} Z" fill="#FFFFFF" fill-opacity="${L.dark ? 0.06 : 0.16}" clip-path="url(#${k})"/>`);
  }
  rect(x + 0.9, y + 0.9, w - 1.8, h - 1.8, { rx, stroke: lin([[0, 'FFFFFF', L.dark ? 0.5 : 1], [1, 'FFFFFF', L.dark ? 0.15 : 0.55]]), sw: 2.2 });
  rect(x - 0.7, y - 0.7, w + 1.4, h + 1.4, { rx: rx + 0.7, stroke: o.edge ?? L.edge, sw: 1.3, sop: o.edgeOp ?? 0.8 });
}
function gem(x, y, s, color, glyph) {
  const rx = s * 0.3;
  circle(x + s / 2, y + s / 2 + 3, s * 0.85, { fill: rad([[0, color, 0.22], [1, color, 0]]) });
  rect(x, y + s * 0.07, s, s, { rx, fill: shade(color, -0.4), filter: 'con' });
  rect(x, y, s, s, { rx, fill: lin([[0, shade(color, 0.34)], [0.5, color], [1, shade(color, -0.24)]], 0, 0, 0.75, 1) });
  rect(x, y + s * 0.62, s, s * 0.38, { rx, fill: lin([[0, shade(color, -0.3), 0], [1, shade(color, -0.3), 0.35]]) });
  rect(x + 2, y + 2, s - 4, s * 0.46, { rx: rx - 2, fill: lin([[0, 'FFFFFF', 0.5], [1, 'FFFFFF', 0.04]]) });
  rect(x + 1, y + 1, s - 2, s - 2, { rx: rx - 1, stroke: 'FFFFFF', sw: 1.5, sop: 0.42 });
  const g = s * 0.56; const sc = g / 24;
  add(`<path d="${GLYPH[glyph]}" fill="#FFFFFF" fill-rule="evenodd" transform="translate(${(x + (s - g) / 2).toFixed(1)},${(y + (s - g) / 2).toFixed(1)}) scale(${sc.toFixed(3)})"/>`);
}
function badge(cx, cy, label) {
  const c = L.badge; const r = String(label).length > 1 ? 20 : 18; const sz = String(label).length > 1 ? 22 : 24;
  circle(cx, cy, r + 11, { fill: rad([[0, c, 0.24], [1, c, 0]]) });
  circle(cx, cy + 2, r + 4, { fill: 'FFFFFF', filter: 'con' });
  circle(cx, cy, r, { fill: lin([[0, shade(c, 0.22)], [1, shade(c, -0.14)]]) });
  circle(cx, cy - r * 0.38, r * 0.58, { fill: 'FFFFFF', op: 0.22 });
  text(cx, cy + sz * 0.36, label, { size: sz, w: 'b', color: 'FFFFFF', anchor: 'middle' });
}
function head(x, y, dir, color, open) {
  const s = 17; const bx = x - dir * s;
  if (open) path(`M${bx},${y - s * 0.55} L${x},${y} L${bx},${y + s * 0.55}`, { stroke: color, sw: 3.2 });
  else path(`M${x},${y} L${bx},${y - s * 0.55} Q${bx + dir * 4},${y} ${bx},${y + s * 0.55} Z`, { fill: color });
}
function richLabel(line, x, y, anchor, color) { // API name bold in the message colour, the rest regular
  const m = line.match(/^((?:Req|Resp|Res)[A-Z]\w*)(.*)$/);
  if (!m) return text(x, y, line, { size: 26, color: L.ink, anchor });
  return text(x, y, '', { size: 26, anchor, raw: `<tspan font-weight="700" fill="#${color}">${esc(m[1])}</tspan><tspan fill="#${L.ink}">${esc(m[2])}</tspan>` });
}
function pill(x, y, w, h) {
  rect(x, y, w, h, { rx: Math.min(14, h / 2), fill: 'FFFFFF', op: 0.01, filter: 'con' });
  rect(x, y, w, h, { rx: Math.min(14, h / 2), fill: L.dark ? lin([[0, '1B3A78', 0.92], [1, '0B1B40', 0.92]]) : lin([[0, 'FFFFFF', 0.97], [1, 'F3F6FC', 0.93]]) });
  rect(x, y, w, h, { rx: Math.min(14, h / 2), stroke: L.dark ? '7C9CD6' : 'DCE3F0', sw: 1.1, sop: 0.9 });
}

// ---------------------------------------------------------------- layout, pass 1 and 2
const actors = spec.actors; const n = actors.length; const M = 44;
const slot = (W - 2 * M) / n; const X = (i) => M + slot * (i + 0.5); const xi = (a) => X(actors.indexOf(a));
const roles = actors.map((a, i) => roleOf(a, i));
const cardW = Math.min(slot - 22, 300); const gemS = 50;
const nameLines = actors.map((a) => wrap(a, 26, 'b', cardW - 28));
const cardH = 26 + gemS + 14 + Math.max(...nameLines.map((l) => l.length)) * 29 + 16;
const titleH = spec.title ? 108 : 0;
const cardY = titleH + 34; const firstRow = cardY + cardH + 46;
const LH = 30;
const rows = spec.steps.map((st) => {
  const kind = st.kind || 'request'; const label = `${st.label}${st.async ? ' (async, fire and forget)' : ''}`;
  if (kind === 'note') {
    const lo = Math.min(actors.indexOf(st.from), actors.indexOf(st.to)), hi = Math.max(actors.indexOf(st.from), actors.indexOf(st.to));
    const w = Math.max(X(hi) - X(lo) + slot * 0.7, 300); const lines = wrap(label, 25, 'i', w - 60);
    return { st, kind, lines, w, h: lines.length * LH + 34 + 26 };
  }
  if (kind === 'self') { const lines = wrap(label, 26, 'r', Math.max(slot * 0.95 - 70, 180)); return { st, kind, lines, h: Math.max(78, lines.length * LH + 50) }; }
  const span = Math.abs(xi(st.to) - xi(st.from)); const lines = wrap(label, 26, 'r', Math.max(span - 40, Math.min(slot * 1.35, 430)));
  return { st, kind, lines, h: lines.length * LH + 18 + 44 };
});
let y = firstRow;
for (const r of rows) {
  r.top = y;
  if (r.kind === 'note') r.y = y + 8;
  else if (r.kind === 'self') r.y = y + 22;
  else r.y = y + r.lines.length * LH + 18 + 16;
  y += r.h;
}
const bodyEnd = y + 12; const footY = bodyEnd + 18; const keyY = footY + 70; const H = Math.round(keyY + 64);

// ---------------------------------------------------------------- draw
rect(0, 0, W, H, { fill: L.bg });
for (const [gx, gy, gr, c, a] of L.glows) circle(gx * W, gy * H, gr * Math.max(W, H), { fill: rad([[0, c, a], [0.55, c, a * 0.45], [1, c, 0]]) });
{ const k = id('dots'); defs.push(`<pattern id="${k}" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#${L.dots}" fill-opacity="${L.dark ? 0.06 : 0.11}"/></pattern>`); add(`<rect x="0" y="0" width="${W}" height="${H}" fill="url(#${k})"/>`); }

if (spec.title) {
  if (L.band) {
    rect(0, 0, W, titleH - 18, { fill: lin([[0, L.band[0]], [1, L.band[1]]], 0, 0, 1, 1) });
    rect(0, 0, W, titleH - 18, { fill: rad([[0, '5B8DEF', 0.35], [1, '5B8DEF', 0]], 0.9, 0.1, 0.7) });
    wrap(spec.title, 32, 'b', W - 2 * M - 40).slice(0, 1).forEach((l) => text(M + 6, 58, l, { size: 32, w: 'b', color: L.title }));
  } else {
    glass(M - 10, 18, W - 2 * M + 20, titleH - 34, { rx: 22 });
    wrap(spec.title, 32, 'b', W - 2 * M - 40).slice(0, 1).forEach((l) => text(M + 18, 64, l, { size: 32, w: 'b', color: L.title }));
  }
  const ty = titleH - 14;
  [['263779', 0.62], ['EC7B25', 0.2], ['188644', 0.18]].reduce((x0, [c, f]) => { rect(x0, ty, 190 * f, 4, { fill: c }); return x0 + 190 * f; }, M);
}

// lifelines under everything else
actors.forEach((a, i) => {
  const x = X(i);
  path(`M${x},${cardY + cardH + 6} V${footY - 6}`, { stroke: L.life, sw: 2.2, dash: '2 9', sop: 0.9 });
});
// activation bars: from a request until its response, on the receiving lifeline
const yOf = new Map(rows.filter((r) => Number.isInteger(r.st.n)).map((r) => [r.st.n, r]));
const depth = new Map(); const bars = [];
for (const r of rows) {
  if (r.kind !== 'request' || r.st.async || !yOf.get(r.st.pair)) continue;
  const resp = yOf.get(r.st.pair); const who = r.st.to; const y0 = r.y, y1 = resp.y;
  const d = bars.filter((b) => b.who === who && b.y0 < y1 && y0 < b.y1).length;
  bars.push({ who, y0, y1, d });
}
for (const b of bars) {
  const i = actors.indexOf(b.who); const x = X(i) - 8 + b.d * 9; const c = roles[i].color;
  rect(x, b.y0 - 6, 16, b.y1 - b.y0 + 12, { rx: 8, fill: lin([[0, 'FFFFFF', L.dark ? 0.25 : 0.95], [1, c, 0.22]], 0, 0, 1, 0) });
  rect(x, b.y0 - 6, 16, b.y1 - b.y0 + 12, { rx: 8, stroke: c, sw: 1.3, sop: 0.55 });
}
const barOff = (who, yy, dir) => { // keep arrow tips on the bar edge
  const hit = bars.filter((b) => b.who === who && yy >= b.y0 - 7 && yy <= b.y1 + 7);
  return hit.length ? 8 + Math.max(...hit.map((b) => b.d)) * 9 * (dir > 0 ? 0 : 1) : 0;
};

// actor cards
actors.forEach((a, i) => {
  const x = X(i) - cardW / 2; const { color, glyph } = roles[i];
  glass(x, cardY, cardW, cardH, { rx: 20, tint: color, tintOp: 0.05 });
  rect(x + 22, cardY + 1.4, cardW - 44, 4, { rx: 2, fill: color, op: 0.85 });
  gem(X(i) - gemS / 2, cardY + 22, gemS, color, glyph);
  nameLines[i].forEach((l, k) => text(X(i), cardY + 22 + gemS + 38 + k * 29, l, { size: 26, w: 'b', color: L.ink, anchor: 'middle' }));
});

// rows
for (const r of rows) {
  const st = r.st;
  if (r.kind === 'note') {
    const lo = Math.min(xi(st.from), xi(st.to)), hi = Math.max(xi(st.from), xi(st.to)); const cx = (lo + hi) / 2;
    const w = r.w; const h = r.lines.length * LH + 34; const x = cx - w / 2;
    glass(x, r.y, w, h, { rx: 16, tint: 'EC7B25', tintOp: 0.06, a: L.dark ? undefined : [0.96, 0.86] });
    rect(x + 1.5, r.y + 12, 5, h - 24, { rx: 2.5, fill: 'EC7B25', op: 0.9 });
    r.lines.forEach((l, k) => text(cx, r.y + 34 + k * LH - 4, l, { size: 25, w: 'i', color: L.body, anchor: 'middle' }));
    continue;
  }
  const x1 = xi(st.from); const i1 = actors.indexOf(st.from);
  if (r.kind === 'self') {
    const ox = x1 + 10; const lw = 64; const yy = r.y;
    path(`M${ox},${yy} H${ox + lw} Q${ox + lw + 16},${yy} ${ox + lw + 16},${yy + 16} V${yy + 24} Q${ox + lw + 16},${yy + 40} ${ox + lw},${yy + 40} H${ox + 14}`, { stroke: L.req, sw: 3.4 });
    head(ox + 4, yy + 40, -1, L.req, false);
    const lx = ox + lw + 30; const wmax = Math.max(...r.lines.map((l) => tw(l, 26)));
    pill(lx - 10, yy - 14, wmax + 22, r.lines.length * LH + 14);
    r.lines.forEach((l, k) => richLabel(l, lx, yy + 12 + k * LH, 'start', L.req));
    badge(x1 - 30, yy + 4, st.n);
    continue;
  }
  const x2 = xi(st.to); const dir = x2 > x1 ? 1 : -1; const resp = r.kind === 'response';
  const color = resp ? L.resp : L.req;
  const sx = x1 + dir * barOff(st.from, r.y, dir), ex = x2 - dir * (barOff(st.to, r.y, -dir) + 2);
  if (!resp) path(`M${sx},${r.y} H${ex}`, { stroke: color, sw: 9, sop: L.dark ? 0.2 : 0.1, filter: 'blur6' });
  path(`M${sx},${r.y} H${ex - dir * (resp ? 0 : 6)}`, { stroke: color, sw: resp ? 3 : 3.6, dash: resp ? '11 8' : null, sop: resp ? 0.95 : 1 });
  head(ex, r.y, dir, color, resp);
  // badge on the line near the origin, label clear above it
  const off = Math.min(Math.abs(x2 - x1) * 0.3, 48); const bx = x1 + dir * (off + barOff(st.from, r.y, dir));
  const wmax = Math.max(...r.lines.map((l) => tw(l, 26, /^(Req|Resp|Res)[A-Z]/.test(l) ? 'b' : 'r')));
  const ph = r.lines.length * LH + 14; const pBottom = r.y - 28; const mid = (x1 + x2) / 2;
  const lo = Math.min(x1, x2) + 40, hi = Math.max(x1, x2) - 40;
  let cx = wmax + 24 <= hi - lo ? Math.max(lo + wmax / 2 + 12, Math.min(hi - wmax / 2 - 12, mid)) : mid;
  cx = Math.max(M + wmax / 2 + 16, Math.min(W - M - wmax / 2 - 16, cx));
  pill(cx - wmax / 2 - 14, pBottom - ph, wmax + 28, ph);
  r.lines.forEach((l, k) => richLabel(l, cx, pBottom - ph + 32 + k * LH - 4, 'middle', color));
  badge(bx, r.y, st.n);
}

// footer actor pills mirror the header
actors.forEach((a, i) => {
  const nm = nameLines[i].join(' '); const w = Math.min(cardW, tw(nm, 22, 'b') + 40);
  glass(X(i) - w / 2, footY, w, 44, { rx: 22, tint: roles[i].color, tintOp: 0.06 });
  const t = tw(nm, 22, 'b') > cardW - 30 ? nameLines[i][0] : nm;
  text(X(i), footY + 30, t, { size: 22, w: 'b', color: L.ink, anchor: 'middle' });
});

// key
{
  let x = M + 6; const ky = keyY + 26;
  text(x, ky + 8, 'KEY', { size: 22, w: 'b', color: L.muted }); x += 70;
  path(`M${x},${ky} H${x + 66}`, { stroke: L.req, sw: 3.6 }); head(x + 66, ky, 1, L.req, false); text(x + 80, ky + 8, 'Request', { size: 22, color: L.body }); x += 190;
  path(`M${x},${ky} H${x + 66}`, { stroke: L.resp, sw: 3, dash: '11 8' }); head(x + 66, ky, 1, L.resp, true); text(x + 80, ky + 8, 'Response', { size: 22, color: L.body }); x += 200;
  badge(x + 18, ky, 1); text(x + 46, ky + 8, 'Step, on its message line', { size: 22, color: L.body }); x += 300;
  rect(x, ky - 16, 16, 32, { rx: 8, fill: lin([[0, 'FFFFFF', 0.95], [1, '2F62C9', 0.22]], 0, 0, 1, 0), stroke: '2F62C9', sw: 1.3, sop: 0.55 });
  text(x + 28, ky + 8, 'Awaiting the response', { size: 22, color: L.body });
}

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${defs.join('')}</defs>${els.join('')}</svg>`;
if (opt.check) { console.log(`PASS lint and layout (${rows.length} rows, ${W} x ${H} px, look ${opt.look})`); process.exit(0); }
if (opt.svg) writeFileSync(opt.svg, svg);

async function raster() {
  for (const p of ['/opt/npm-tools/node_modules/sharp', join(CACHE, 'node_modules', 'sharp')]) {
    if (existsSync(p)) {
      const sharp = require(p);
      await sharp(Buffer.from(svg), { density: 72 * opt.scale }).flatten({ background: '#' + L.bg }).png({ compressionLevel: 9 }).toFile(opt.files[1]);
      return 'sharp';
    }
  }
  if (!existsSync(join(CACHE, 'node_modules', '@resvg', 'resvg-js'))) {
    mkdirSync(CACHE, { recursive: true });
    npmInstall('@resvg/resvg-js@2.6.2');
  }
  const { Resvg } = require(join(CACHE, 'node_modules', '@resvg', 'resvg-js'));
  const png = new Resvg(svg, { fitTo: { mode: 'zoom', value: opt.scale }, font: { loadSystemFonts: true, defaultFontFamily: 'Carlito' } }).render().asPng();
  writeFileSync(opt.files[1], png);
  return 'resvg';
}
const eng = await raster();
console.log(`PASS ${opt.files[1]} (${W} x ${H} px at scale ${opt.scale}, look ${opt.look}, ${rows.length} rows, ${eng})`);
