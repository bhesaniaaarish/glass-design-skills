#!/usr/bin/env node
// Glass Family sequence diagrams: frosted actor cards with glossy gems, lit lifelines, glass activation bars,
// glowing message beams, numbered glass badges on the line near the origin, frosted phase bands and note pills.
// node seq.js spec.json out.png [--theme pearl] [--dark]     (dark canvas only for decks; documents use the light field)
// spec: { "title"?: "", "actors": [{ "id", "name", "role", "icon", "tone": "a1|a2|a3|navy|grey" }],
//         "phases"?: [{ "label", "from": 1, "to": 6 }],
//         "steps": [{ "from", "to", "label", "sub"?, "kind": "req|resp|ack|value|fail|self", "note"? }] }
const fs = require('fs');
const { SVG, wrap, tw, shade, mix, req } = require('./svg');
const G = require('./glass');
const T = require('./theme');
const sharp = req('sharp');

const W = 1760, PADX = 40, HEAD = 190, TOP = 40;
// navy and grey are ink tones; on a dark canvas they turn light so arrows and badges stay visible
function tone(th, k) { const P = th.pal, D = th.mode === 'dark'; return { a1: P.a1, a2: P.a2, a3: P.a3, navy: D ? 'AFC0F5' : '263779', grey: D ? 'B4BDCE' : '6B7385', fail: 'C8372D' }[k] ?? P.a1; }

async function render(spec, out, o = {}) {
  let th = T.get(o.theme ?? spec.theme ?? 'pearl');
  if (th.mode === 'dark' && !o.dark) th = { ...th, mode: 'light', pal: { ...th.pal, base: 'FFFFFF' }, glass: { edge: 'D6DCE8', shadow: '1B2A5E', frost: ['FFFFFF', 'F3F6FC'] }, field: { ...th.field, dots: ['2F62C9', 0.1], rings: 'FFFFFF' }, doc: th.doc };
  const D = th.mode === 'dark'; const ink = D ? 'FFFFFF' : '17213A', body = D ? th.text.body : '3D4656', muted = D ? th.text.label : '6B7385';
  const A = spec.actors; const n = A.length; const colW = (W - PADX * 2) / n; const X = Object.fromEntries(A.map((a, i) => [a.id, PADX + colW * (i + 0.5)]));
  const ids = new Set(A.map((a) => a.id));
  spec.steps.forEach((s, i) => { if (!ids.has(s.from) || !ids.has(s.to)) throw new Error(`step ${i + 1}: unknown actor ${s.from} or ${s.to}`); });
  // row heights from label lines
  const rows = spec.steps.map((s) => { const span = s.kind === 'self' ? colW * 1.1 : Math.max(colW * 0.8, Math.abs(X[s.to] - X[s.from]) - 80); const L = wrap(s.label, 26, 'b', span).length + (s.sub ? wrap(s.sub, 24, 'r', span).length : 0); return { L, h: 34 + L * 31 + (s.kind === 'self' ? 70 : 38) + (s.note ? 64 : 0) }; });
  const H = TOP + HEAD + rows.reduce((a, r) => a + r.h, 0) + 70 + (spec.legend === false ? 0 : 70);
  const s = new SVG(W, H);
  // field: quiet aurora on white (or dark canvas), no rings behind text
  if (D) G.fieldDark(s, th, { ribbons: false, beams: false }); else { s.rect(0, 0, W, H, { fill: 'FFFFFF' }); const g = th.field.glows; G.blob(s, W * 0.1, H * 0.15, W * 0.35, g[0][3], 0.16); G.blob(s, W * 0.92, H * 0.3, W * 0.3, g[1][3], 0.1); G.blob(s, W * 0.5, H * 0.95, W * 0.4, g[2][3], 0.12); G.dots(s, th.field.dots[0], 0.06, 32); }
  // phase bands
  let y = TOP + HEAD; const rowY = []; rows.forEach((r) => { rowY.push(y); y += r.h; });
  for (const ph of spec.phases ?? []) {
    const y0 = rowY[ph.from - 1] - 6, y1 = (rowY[ph.to] ?? y) - 6; const c = tone(th, ph.tone ?? 'a1');
    s.rect(14, y0, W - 28, y1 - y0, { rx: 20, fill: s.lin([[0, c, D ? 0.12 : 0.06], [1, c, D ? 0.05 : 0.02]], 0, 0, 1, 0) });
    s.rect(14, y0, W - 28, y1 - y0, { rx: 20, stroke: c, sw: 1.4, sop: 0.25, dash: '8 8' });
    const lw = tw(ph.label.toUpperCase(), 22, 'b') + ph.label.length * 2.2 + 30; s.rect(26, y0 + 10, lw, 34, { rx: 17, fill: c, op: 0.92 }); s.text(41, y0 + 34, ph.label.toUpperCase(), { size: 22, w: 'b', color: 'FFFFFF', ls: 2 });
  }
  const bd = await G.backdrop(s, 18);
  // lifelines with soft glow
  A.forEach((a) => { const c = tone(th, a.tone); s.path(`M${X[a.id]},${TOP + HEAD - 10} V${y + 10}`, { stroke: c, sw: 7, sop: 0.07 }); s.path(`M${X[a.id]},${TOP + HEAD - 10} V${y + 10}`, { stroke: D ? 'FFFFFF' : 'B9C4D8', sw: 2, dash: '7 8', sop: D ? 0.35 : 1 }); });
  // actor cards
  A.forEach((a) => {
    const c = tone(th, a.tone); const cw = Math.min(colW - 18, 300), ch = 132, x = X[a.id] - cw / 2;
    G.glass(s, th, x, TOP, cw, ch, { rx: 22, bd, tint: c, tintOp: 0.07, depth: 0.7 });
    s.rect(x + 22, TOP + 1.5, cw - 44, 6, { rx: 3, fill: c });
    G.gem(s, X[a.id] - 27, TOP + 16, 54, c, a.icon ?? 'MdHub');
    const nl = wrap(a.name, 26, 'b', cw - 24); s.text(X[a.id], TOP + 98, nl[0], { size: 26, w: 'b', color: ink, anchor: 'middle' });
    if (a.role) s.text(X[a.id], TOP + 124, wrap(a.role, 22, 'r', cw - 24)[0], { size: 22, color: muted, anchor: 'middle' });
  });
  // activation bars: from first touch to last touch per actor
  const act = {}; spec.steps.forEach((st, i) => { for (const id of [st.from, st.to]) { act[id] = act[id] ?? [i, i]; act[id][1] = i; } });
  for (const [id, [i0, i1]] of Object.entries(act)) { const c = tone(th, A.find((a) => a.id === id).tone); const y0 = rowY[i0] + 18, y1 = rowY[i1] + rows[i1].h - 18; s.rect(X[id] - 9, y0, 18, y1 - y0, { rx: 9, fill: s.lin([[0, mix('FFFFFF', c, 0.35), D ? 0.5 : 0.95], [1, mix('FFFFFF', c, 0.15), D ? 0.3 : 0.9]], 0, 0, 1, 0), stroke: c, sw: 1.4, sop: 0.5 }); }
  // messages
  spec.steps.forEach((st, i) => {
    const kind = st.kind ?? 'req'; const fromA = A.find((a) => a.id === st.from);
    const c = kind === 'ack' ? '8C97AB' : kind === 'fail' ? 'C8372D' : kind === 'value' ? th.pal.a2 : tone(th, st.tone ?? fromA.tone ?? 'a1');
    const dash = kind === 'resp' ? '14 9' : kind === 'ack' ? '6 8' : null;
    const x1 = X[st.from] + (kind === 'self' ? 9 : (X[st.to] > X[st.from] ? 9 : -9)), x2 = X[st.to] + (kind === 'self' ? 9 : (X[st.to] > X[st.from] ? -12 : 12));
    const L = rows[i].L; const ly = kind === 'self' ? rowY[i] + 30 : rowY[i] + 34 + L * 31; const left = Math.min(x1, x2), span = kind === 'self' ? colW * 1.1 : Math.abs(x2 - x1);
    // label on a frosted pill above the line
    const lines = wrap(st.label, 26, 'b', span - 60).concat(st.sub ? wrap(st.sub, 24, 'r', span - 60) : []);
    const lw = Math.max(...lines.map((l, j) => tw(l, j < wrap(st.label, 26, 'b', span - 60).length ? 26 : 24, j < wrap(st.label, 26, 'b', span - 60).length ? 'b' : 'r'))) + 28;
    const lx = kind === 'self' ? x1 + 104 : left + span / 2 - lw / 2, lyTop = kind === 'self' ? ly - 8 : rowY[i] + 14;
    G.glass(s, th, lx, lyTop, lw, lines.length * 31 + 14, { rx: 14, bd, depth: 0.25, gloss: false, a1: 0.9, a2: 0.8 });
    const nb = wrap(st.label, 26, 'b', span - 60).length;
    lines.forEach((l, j) => s.text(kind === 'self' ? lx + 14 : left + span / 2, lyTop + 30 + j * 31, l, { size: j < nb ? 26 : 24, w: j < nb ? 'b' : 'r', color: j < nb ? (D ? 'FFFFFF' : shade(c, -0.35)) : body, anchor: kind === 'self' ? 'start' : 'middle', font: j < nb && /^[A-Z][a-z]+[A-Z]/.test(l) ? 'DejaVu Sans Mono' : 'Carlito' }));
    // beam
    const d = kind === 'self' ? `M${x1},${ly} H${x1 + 70} V${ly + 52} H${x1 + 4}` : `M${x1},${ly} H${x2}`;
    if (!dash) s.path(d, { stroke: c, sw: 13, sop: 0.16, filter: s.blur(4) });
    s.path(d, { stroke: c, sw: kind === 'ack' ? 2.4 : 3.6, dash });
    const ex = kind === 'self' ? x1 + 4 : x2, ey = kind === 'self' ? ly + 52 : ly, dir = kind === 'self' ? -1 : (x2 > x1 ? 1 : -1);
    s.poly([[ex, ey], [ex - dir * 18, ey - 9], [ex - dir * 18, ey + 9]], { fill: c });
    // numbered glass badge on the line near the origin
    const bx = kind === 'self' ? x1 + 70 : x1 + dir * 34, by = kind === 'self' ? ly + 26 : ly; const [b1, b2] = th.doc.badge;
    s.circle(bx, by, 26, { fill: s.rad([[0, b1, 0.35], [1, b1, 0]]) }); s.circle(bx, by + 2, 21, { fill: 'FFFFFF', filter: s.drop(3, 2, '1B2A5E', 0.2) });
    s.circle(bx, by, 17, { fill: s.lin([[0, b1], [1, b2]]) }); s.ellipse(bx, by - 7, 10, 5, { fill: 'FFFFFF', op: 0.35 });
    s.text(bx, by + 7.5, String(i + 1), { size: i + 1 > 9 ? 18 : 21, w: 'b', color: 'FFFFFF', anchor: 'middle' });
    if (st.note) { const nw = Math.min(W - 80, tw(st.note, 23, 'i') + 40), nx = Math.max(30, Math.min(W - nw - 30, left + span / 2 - nw / 2)), ny = ly + (kind === 'self' ? 70 : 16); s.rect(nx, ny, nw, 40, { rx: 20, fill: mix('FFFFFF', c, 0.1), op: D ? 0.25 : 0.95, stroke: c, sw: 1.2, sop: 0.45 }); s.text(nx + nw / 2, ny + 27, st.note, { size: 23, w: 'i', color: D ? 'FFFFFF' : shade(c, -0.4), anchor: 'middle' }); }
  });
  // legend
  if (spec.legend !== false) {
    const items = [['Request', 'req'], ['Response', 'resp'], ['Ack', 'ack']].concat(spec.steps.some((x) => x.kind === 'value') ? [['Value movement', 'value']] : []).concat(spec.steps.some((x) => x.kind === 'fail') ? [['Failure', 'fail']] : []);
    let lx = PADX; const ly = H - 44;
    for (const [lab, k] of items) { const c = k === 'ack' ? '8C97AB' : k === 'fail' ? 'C8372D' : k === 'value' ? th.pal.a2 : (D ? 'DCE4F4' : '4A5878'); s.path(`M${lx},${ly} H${lx + 54}`, { stroke: c, sw: 3.4, dash: k === 'resp' ? '12 8' : k === 'ack' ? '6 8' : null }); s.poly([[lx + 60, ly], [lx + 46, ly - 7], [lx + 46, ly + 7]], { fill: c }); s.text(lx + 72, ly + 8, lab, { size: 23, color: muted }); lx += 110 + tw(lab, 23); }
  }
  await sharp(Buffer.from(s.toString()), { density: 72, limitInputPixels: false }).flatten({ background: '#' + (D ? th.canvas[2] : 'FFFFFF') }).png({ compressionLevel: 9, palette: true, quality: 96, colours: 256, dither: 0.6 }).toFile(out);
  return out;
}

module.exports = { render };
if (require.main === module) {
  const a = process.argv.slice(2); const opt = (k, d) => (a.includes('--' + k) ? a[a.indexOf('--' + k) + 1] : d);
  render(JSON.parse(fs.readFileSync(a[0], 'utf8')), a[1], { theme: opt('theme'), dark: a.includes('--dark') }).then((f) => console.log('seq', f)).catch((e) => { console.error(e.message); process.exit(1); });
}
