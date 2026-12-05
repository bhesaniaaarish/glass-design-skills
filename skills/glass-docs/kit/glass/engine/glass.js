// Glass Family: theme-aware fields, glass panels, gems, orbs and chips (light and dark).
const { SVG, shade, mix, req } = require('./svg');
const sharp = req('sharp');

const A = (th) => th.pal; // accents a1, a2, a3

// Raster backdrop: flatten what is drawn so far, keep it as one image, return a blurred copy for glass to clip.
async function backdrop(s, sigma = 26, sat = 1.3) {
  const png = await sharp(Buffer.from(s.toString()), { density: 72, limitInputPixels: false }).png({ compressionLevel: 1 }).toBuffer();
  s.els = [`<image href="data:image/png;base64,${png.toString('base64')}" x="0" y="0" width="${s.W}" height="${s.H}"/>`];
  s.defs = new Map();
  const b = await sharp(png).blur(sigma).modulate({ saturation: sat }).jpeg({ quality: 86 }).toBuffer();
  return 'data:image/jpeg;base64,' + b.toString('base64');
}

function blob(s, cx, cy, r, c, a) { s.circle(cx, cy, r, { fill: s.rad([[0, c, a], [0.55, c, a * 0.45], [1, c, 0]]) }); }

function ribbons(s, th, y0, o = {}) {
  const W = s.W; const amp = o.amp ?? s.H * 0.11; const thick = o.thick ?? Math.max(8, s.W * 0.006);
  th.field.ribbons.forEach(([c, a], i) => {
    const y = y0 + i * thick * 1.5;
    const d = `M${-W * 0.05},${y} C${W * 0.3},${y - amp} ${W * 0.62},${y + amp * 0.8} ${W * 1.05},${y - amp * 0.45}`;
    s.path(d, { stroke: c, sw: thick * 3.2, sop: a * 0.35, filter: s.blur(thick * 1.2) });
    s.path(d, { stroke: c, sw: thick, sop: a });
  });
}

function dots(s, color, op, pitch, region) {
  const id = s.uid('dots'); const r = Math.max(1.2, pitch * 0.05);
  s.def(id, `<pattern id="${id}" width="${pitch}" height="${pitch}" patternUnits="userSpaceOnUse"><circle cx="${pitch / 2}" cy="${pitch / 2}" r="${r}" fill="#${color}" fill-opacity="${op}"/></pattern>`);
  const [x, y, w, h] = region ?? [0, 0, s.W, s.H];
  s.add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#${id})"/>`);
}

function rings(s, cx, cy, n, r0, step, color, op, sw) {
  for (let i = 0; i < n; i++) s.circle(cx, cy, r0 + i * step, { stroke: color, sw, sop: Math.max(0.02, op - i * (op / (n + 1))) });
}

// Light field: base, aurora glows, ribbons, rings, dot grid, optional top fade for a text zone
function fieldLight(s, th, o = {}) {
  const W = s.W, H = s.H, M = Math.max(W, H);
  s.rect(0, 0, W, H, { fill: th.pal.base });
  const gl = o.glows ?? th.field.glows;
  for (const [x, y, r, c, a] of gl) blob(s, (o.gx ?? ((v) => v))(x) * W, (o.gy ?? ((v) => v))(y) * H, r * M * (o.glowScale ?? 1), c, a);
  if (o.rings !== false) { const [rx, ry] = o.ringAt ?? [0.96, 0.42]; rings(s, rx * W, ry * H, 7, M * 0.08, M * 0.055, th.field.rings, 0.55, Math.max(1.6, M * 0.0011)); }
  if (o.ribbons !== false) ribbons(s, th, (o.ribbonY ?? 0.6) * H, { amp: o.ribbonAmp });
  if (o.dots !== false) dots(s, th.field.dots[0], th.field.dots[1], o.pitch ?? Math.max(24, Math.round(M * 0.017)), o.dotRegion);
  if (o.fadeTop) s.rect(0, 0, W, o.fadeTop + H * 0.11, { fill: s.lin([[0, th.pal.base, 1], [0.72, th.pal.base, 1], [1, th.pal.base, 0]]) });
}

// Dark field: canvas gradient, glows, beams, rings, masked dot grid, bokeh, ribbons, vignette
function fieldDark(s, th, o = {}) {
  const W = s.W, H = s.H, M = Math.max(W, H); const c = th.canvas;
  s.rect(0, 0, W, H, { fill: s.lin([[0, c[0]], [0.35, c[1]], [0.7, c[2]], [1, c[3]]], 0.15, 0, 0.85, 1) });
  for (const [x, y, r, col, a] of (o.glows ?? th.field.glows)) blob(s, x * W, y * H, r * M * (o.glowScale ?? 1), col, a);
  if (o.beams !== false) for (let i = 0; i < 4; i++) { const x0 = W * (0.62 + i * 0.1); s.poly([[x0, -10], [x0 + W * 0.05, -10], [x0 - W * 0.42, H * 1.05], [x0 - W * 0.52, H * 1.05]], { fill: 'FFFFFF', op: 0.035 + (i % 2) * 0.02, filter: s.blur(M * 0.009) }); }
  const [rx, ry] = o.ringAt ?? [0.92, 0.12]; rings(s, rx * W, ry * H, 8, M * 0.07, M * 0.06, th.field.rings, 0.1, Math.max(1.4, M * 0.0009));
  const mid = s.uid('m'); s.def(mid, `<mask id="${mid}"><rect width="${W}" height="${H}" fill="${s.rad([[0, '000000'], [0.55, '000000'], [1, 'FFFFFF']], 0.5, 0.5, 0.75)}"/></mask>`);
  const pid = s.uid('dp'); const pitch = Math.max(24, Math.round(M * 0.02));
  s.def(pid, `<pattern id="${pid}" width="${pitch}" height="${pitch}" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="${Math.max(1.2, pitch * 0.05)}" fill="#${th.field.dots[0]}" fill-opacity="${th.field.dots[1]}"/></pattern>`);
  s.add(`<rect width="${W}" height="${H}" fill="url(#${pid})" mask="url(#${mid})"/>`);
  const P = A(th); [[0.12, 0.3, P.a1], [0.82, 0.78, P.a2], [0.3, 0.86, P.a3], [0.7, 0.2, P.a1], [0.55, 0.55, P.a2]].forEach(([x, y, col], i) => s.circle(x * W, y * H, M * (0.012 + (i % 3) * 0.007), { fill: col, op: 0.1 + (i % 3) * 0.04, filter: s.blur(M * 0.004) }));
  if (o.ribbons !== false) ribbons(s, th, (o.ribbonY ?? 0.78) * H, { amp: o.ribbonAmp });
  s.rect(0, 0, W, H, { fill: s.rad([[0, th.field.vignette, 0], [0.62, th.field.vignette, 0], [1, th.field.vignette, 0.45]], 0.5, 0.45, 0.8) });
}
const field = (s, th, o) => (th.mode === 'dark' ? fieldDark(s, th, o) : fieldLight(s, th, o));

// Light frosted glass. bd: blurred backdrop data URI (optional) for true frost.
function glassLight(s, th, x, y, w, h, o = {}) {
  const rx = o.rx ?? Math.min(w, h) * 0.12; const shc = th.glass.shadow; const M = Math.max(s.W, s.H);
  const k = M / 2338; // scale shadows to canvas size
  if (o.shadow !== false) {
    s.rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: s.drop(Math.round(22 * k * (o.depth ?? 1)), Math.round(16 * k * (o.depth ?? 1)), shc, 0.13) });
    s.rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: s.drop(Math.max(1, Math.round(3 * k)), Math.max(1, Math.round(2.5 * k)), shc, 0.1) });
  }
  const cp = s.clip(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}"/>`);
  if (o.bd) s.image(o.bd, 0, 0, s.W, s.H, { clip: cp });
  const a1 = o.a1 ?? (o.bd ? 0.62 : 0.9), a2 = o.a2 ?? (o.bd ? 0.42 : 0.7);
  const [f1, f2] = th.glass.frost;
  s.rect(x, y, w, h, { rx, fill: s.lin([[0, f1, a1], [0.6, mix(f1, f2, 0.5), (a1 + a2) / 2], [1, f2, a2]], 0, 0, 0.3, 1) });
  if (o.tint) s.rect(x, y, w, h, { rx, fill: s.lin([[0, o.tint, o.tintOp ?? 0.08], [1, o.tint, (o.tintOp ?? 0.08) * 1.7]], 0, 0, 1, 1) });
  s.rect(x, y, w, h, { rx, fill: s.rad([[0, 'FFFFFF', 0.5], [1, 'FFFFFF', 0]], 0.12, 0.05, 0.6) });
  s.rect(x, y, w, Math.min(h * 0.5, 60 * k * 2), { rx, fill: s.lin([[0, 'FFFFFF', 0.55], [1, 'FFFFFF', 0]]), clip: cp });
  if (w > 120 * k && h > 60 * k && w < s.W * 0.6 && o.gloss !== false) { const gx = x + w * 0.58, gw = Math.min(w * 0.22, 160 * k * 2); s.path(`M${gx},${y} L${gx + gw},${y} L${gx + gw - h * 0.55},${y + h} L${gx - h * 0.55},${y + h} Z`, { fill: 'FFFFFF', fop: 0.14, clip: cp }); }
  const sw = Math.max(1.4, 2.4 * k * 2);
  s.rect(x + sw / 2, y + sw / 2, w - sw, h - sw, { rx, stroke: s.lin([[0, 'FFFFFF', 1], [1, 'FFFFFF', 0.5]]), sw });
  s.rect(x - 0.75, y - 0.75, w + 1.5, h + 1.5, { rx: rx + 0.75, stroke: o.edge ?? th.glass.edge, sw: Math.max(1, 1.3 * k * 2), sop: o.edgeOp ?? 0.8 });
  if (o.accent) s.path(`M${x + rx},${y + sw} H${x + w - rx}`, { stroke: o.accent, sw: Math.max(3, 5 * k * 2), sop: 0.92 });
}

// Dark glass on a dark canvas
function glassDark(s, th, x, y, w, h, o = {}) {
  const rx = o.rx ?? Math.min(w, h) * 0.1; const M = Math.max(s.W, s.H); const k = M / 2338;
  if (o.shadow !== false) s.rect(x + 4 * k, y + 30 * k, w - 8 * k, h, { rx, fill: th.glass.shadow, op: 0.55, filter: s.blur(Math.round(30 * k)) });
  const cp = s.clip(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}"/>`);
  if (o.bd) s.image(o.bd, 0, 0, s.W, s.H, { clip: cp });
  s.rect(x, y, w, h, { rx, fill: th.glass.tint, op: o.tintOp ?? (o.bd ? 0.4 : 0.9) });
  s.rect(x, y, w, h, { rx, fill: s.lin([[0, 'FFFFFF', o.frost ?? 0.2], [0.55, 'FFFFFF', 0.04], [1, 'FFFFFF', 0]]) });
  if (o.glow) s.rect(x, y, w, h, { rx, fill: s.rad([[0, o.glow, o.glowOp ?? 0.35], [1, o.glow, 0]], o.gx ?? 0.88, o.gy ?? 0.1, 0.9) });
  const sw = Math.max(1.5, 3 * k);
  s.rect(x + sw / 2, y + sw / 2, w - sw, h - sw, { rx, stroke: s.lin([[0, th.glass.edge, 0.85], [0.35, th.glass.edge, 0.22], [0.7, th.glass.edge, 0.1], [1, th.glass.edge, 0.45]], 0, 0, 1, 1), sw });
  s.path(`M${x + rx},${y + sw * 0.9} H${x + w - rx}`, { stroke: s.lin([[0, 'FFFFFF', 0], [0.5, 'FFFFFF', 0.95], [1, 'FFFFFF', 0]], 0, 0, 1, 0), sw: Math.max(1.2, 2.4 * k) });
  if (o.accent) s.path(`M${x + sw * 2},${y + rx} V${y + h - rx}`, { stroke: o.accent, sw: Math.max(3, 7 * k), sop: 0.95 });
}
const glass = (s, th, x, y, w, h, o) => (th.mode === 'dark' ? glassDark(s, th, x, y, w, h, o) : glassLight(s, th, x, y, w, h, o));

// Glossy gem tile with a white glyph
function gem(s, x, y, sz, color, icon) {
  const rx = sz * 0.3;
  s.circle(x + sz / 2, y + sz / 2 + sz * 0.05, sz * 0.82, { fill: s.rad([[0, color, 0.22], [1, color, 0]]) });
  s.rect(x, y + sz * 0.07, sz, sz, { rx, fill: shade(color, -0.4), filter: s.drop(Math.max(1, sz * 0.05), Math.max(1, sz * 0.04), '000000', 0.25) });
  s.rect(x, y, sz, sz, { rx, fill: s.lin([[0, shade(color, 0.34)], [0.5, color], [1, shade(color, -0.24)]], 0, 0, 0.75, 1) });
  s.rect(x, y + sz * 0.62, sz, sz * 0.38, { rx, fill: s.lin([[0, shade(color, -0.3), 0], [1, shade(color, -0.3), 0.35]]) });
  s.rect(x + sz * 0.03, y + sz * 0.03, sz * 0.94, sz * 0.46, { rx: rx * 0.9, fill: s.lin([[0, 'FFFFFF', 0.5], [1, 'FFFFFF', 0.04]]) });
  s.rect(x + 1, y + 1, sz - 2, sz - 2, { rx: rx - 1, stroke: 'FFFFFF', sw: Math.max(1.2, sz * 0.022), sop: 0.42 });
  if (icon) { const g = sz * 0.56; s.icon(icon, x + (sz - g) / 2, y + (sz - g) / 2, g, 'FFFFFF'); }
}

// Glass sphere with refraction band, specular and rim
function orb(s, cx, cy, r, color, o = {}) {
  if (o.shadow !== false) s.ellipse(cx + r * 0.12, cy + r * 1.08, r * 0.9, r * 0.2, { fill: shade(color, -0.55), op: 0.22, filter: s.blur(r * 0.12) });
  s.circle(cx, cy, r * 1.6, { fill: s.rad([[0, color, 0.22], [1, color, 0]]) });
  s.circle(cx, cy, r, { fill: s.rad([[0, shade(color, 0.55)], [0.45, color], [1, shade(color, -0.45)]], 0.38, 0.32, 0.75, { fx: 0.32, fy: 0.25 }) });
  s.circle(cx, cy, r, { fill: s.rad([[0.6, 'FFFFFF', 0], [0.92, 'FFFFFF', 0.18], [1, 'FFFFFF', 0.45]]) });
  s.ellipse(cx, cy + r * 0.45, r * 0.62, r * 0.28, { fill: s.rad([[0, shade(color, 0.7), 0.5], [1, shade(color, 0.7), 0]]) });
  s.ellipse(cx - r * 0.3, cy - r * 0.42, r * 0.38, r * 0.22, { fill: s.rad([[0, 'FFFFFF', 0.9], [1, 'FFFFFF', 0]]), rot: -28 });
  s.circle(cx + r * 0.42, cy - r * 0.5, r * 0.06, { fill: 'FFFFFF', op: 0.85 });
  if (o.icon) { const g = r * 0.9; s.icon(o.icon, cx - g / 2, cy - g / 2, g, 'FFFFFF'); }
}

function chip(s, th, x, y, w, h, color, o = {}) {
  s.rect(x, y, w, h, { rx: h / 2, fill: 'FFFFFF', op: 0.01, filter: s.drop(Math.max(1, h * 0.08), Math.max(1, h * 0.06), th.glass.shadow ?? '1B2A5E', 0.14) });
  s.rect(x, y, w, h, { rx: h / 2, fill: s.lin([[0, 'FFFFFF', th.mode === 'dark' ? 0.16 : 0.94], [1, th.mode === 'dark' ? color : shade(color, 0.75), th.mode === 'dark' ? 0.2 : 0.96]]) });
  s.rect(x + 1, y + 1, w - 2, h * 0.45, { rx: h / 2, fill: s.lin([[0, 'FFFFFF', 0.55], [1, 'FFFFFF', 0]]) });
  s.rect(x, y, w, h, { rx: h / 2, stroke: color, sw: Math.max(1, h * 0.04), sop: 0.6 });
  s.circle(x + h * 0.5, y + h / 2, h * 0.17, { fill: color }); s.circle(x + h * 0.5, y + h / 2, h * 0.32, { fill: color, op: 0.2 });
  if (o.bar !== false) s.rect(x + h * 0.95, y + h * 0.4, w - h * 1.5, h * 0.2, { rx: h * 0.1, fill: color, op: 0.35 });
}

// Three-colour brand hairline (from the brand pack). Returns nothing; draws three segments.
function brandBar(s, th, x, y, w, h, anchors) {
  const tc = th.mode === 'dark' ? anchors.barDark : anchors.bar; if (!tc) return;
  const seg = [0.62, 0.2, 0.18]; let cx = x;
  seg.forEach((f, i) => { s.rect(cx, y, w * f, h, { fill: tc[i] }); cx += w * f; });
}

module.exports = { backdrop, blob, ribbons, dots, rings, field, fieldLight, fieldDark, glass, glassLight, glassDark, gem, orb, chip, brandBar, SVG, shade, mix };
