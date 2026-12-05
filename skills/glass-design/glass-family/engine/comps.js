// Glass Family hero compositions. Each has back(s, th, box, o) drawn before the backdrop snapshot
// and front(s, th, box, o, bd) drawn after it, so glass in front frosts what lies behind.
const { shade, mix } = require('./svg');
const G = require('./glass');

const DEF_ICONS = ['MdAccountBalance', 'MdPhoneIphone', 'MdStorefront', 'MdVerifiedUser', 'MdHub', 'MdInsights'];
const dark = (th) => th.mode === 'dark';

// ---------- iso ----------
class Iso {
  constructor(s, th, cx, cy, k) { this.s = s; this.th = th; this.cx = cx; this.cy = cy; this.k = k; }
  P(x, y, z = 0) { return [this.cx + (x - y) * 0.866 * this.k, this.cy + (x + y) * 0.5 * this.k - z * this.k]; }
  plate(x0, x1, y0, y1, z, t, color, o = {}) {
    const s = this.s, P = (x, y, zz) => this.P(x, y, zz), D = dark(this.th), k = this.k;
    s.poly([P(x0, y0, z - t - 0.25), P(x1, y0, z - t - 0.25), P(x1, y1, z - t - 0.25), P(x0, y1, z - t - 0.25)].map(([a, b]) => [a + k * 0.15, b + k * 0.4]), { fill: D ? '000000' : this.th.glass.shadow, op: D ? 0.45 : 0.16, filter: s.blur(k * 0.6) });
    s.poly([P(x0, y1, z), P(x1, y1, z), P(x1, y1, z - t), P(x0, y1, z - t)], { fill: s.lin([[0, shade(color, D ? 0 : 0.35), 0.8], [1, shade(color, D ? -0.3 : 0), 0.65]], 0, 0, 1, 0) });
    s.poly([P(x1, y0, z), P(x1, y1, z), P(x1, y1, z - t), P(x1, y0, z - t)], { fill: s.lin([[0, shade(color, D ? -0.2 : 0.15), 0.75], [1, shade(color, D ? -0.45 : -0.1), 0.65]], 0, 0, 1, 0) });
    const top = [P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)];
    s.poly(top, { fill: s.lin(D ? [[0, 'FFFFFF', 0.22], [1, 'FFFFFF', 0.06]] : [[0, 'FFFFFF', 0.92], [1, 'FFFFFF', 0.62]], 0, 0, 0.6, 1) });
    s.poly(top, { fill: s.lin([[0, color, (o.tint ?? 0.1) * (D ? 2.6 : 1)], [1, color, (o.tint ?? 0.1) * (D ? 4 : 2.4)]], 0, 0, 1, 1) });
    if (o.grid) {
      for (let g = x0 + 1; g < x1; g += 1) { const [a, b] = [P(g, y0, z), P(g, y1, z)]; s.path(`M${a[0]},${a[1]} L${b[0]},${b[1]}`, { stroke: D ? 'FFFFFF' : color, sw: Math.max(1, k * 0.016), sop: D ? 0.1 : 0.16 }); }
      for (let g = y0 + 1; g < y1; g += 1) { const [a, b] = [P(x0, g, z), P(x1, g, z)]; s.path(`M${a[0]},${a[1]} L${b[0]},${b[1]}`, { stroke: D ? 'FFFFFF' : color, sw: Math.max(1, k * 0.016), sop: D ? 0.1 : 0.16 }); }
    }
    s.poly(top, { fill: 'FFFFFF', op: 0, stroke: 'FFFFFF', sw: Math.max(1.5, k * 0.042), sop: D ? 0.6 : 0.95 });
    const [l, r] = [P(x0, y1, z), P(x1, y1, z)]; s.path(`M${l[0]},${l[1]} L${r[0]},${r[1]}`, { stroke: 'FFFFFF', sw: Math.max(2, k * 0.052), sop: D ? 0.75 : 1 });
  }
  tile(x, y, z, sz, color, icon, floor) {
    const s = this.s; const [cx, cy] = this.P(x, y, z); const [gx, gy] = this.P(x, y, floor + 0.02);
    s.ellipse(gx, gy, sz * 0.45, sz * 0.16, { fill: shade(color, -0.3), op: 0.22, filter: s.blur(sz * 0.08) });
    const x0 = cx - sz / 2, y0 = cy - sz;
    G.glass(s, this.th, x0, y0, sz, sz, { rx: sz * 0.26, tint: color, tintOp: 0.12, a1: 0.95, a2: 0.78, depth: 0.5, gloss: false });
    G.gem(s, x0 + sz * 0.2, y0 + sz * 0.2, sz * 0.6, color, icon);
  }
}
const iso = {
  back() {},
  front(s, th, b, o) {
    const P = th.pal, ic = o.icons ?? DEF_ICONS; const k = Math.min(b.w / 17.5, b.h / 12.5);
    const I = new Iso(s, th, b.x + b.w / 2, b.y + b.h * 0.6, k);
    const baseCol = dark(th) ? shade(th.orb[0], -0.1) : th.orb[1];
    I.plate(-5, 5, -5, 5, 0, 0.32, baseCol, { grid: true, tint: 0.09 });
    for (const [x, y] of [[-4.0, 1.2], [-1.2, 4.0], [1.2, -4.0], [4.0, -1.2]]) { const [a, c] = I.P(x, y, 0); const [, c2] = I.P(x, y, 2.4); s.path(`M${a},${c} L${a},${c2}`, { stroke: 'FFFFFF', sw: k * 0.065, sop: 0.85 }); s.path(`M${a},${c} L${a},${c2}`, { stroke: P.a1, sw: k * 0.18, sop: 0.14 }); }
    I.plate(-4.6, -0.6, 0.6, 4.6, 2.4, 0.26, P.a2, { tint: 0.12 });
    I.plate(0.6, 4.6, -4.6, -0.6, 2.4, 0.26, P.a3, { tint: 0.12 });
    I.tile(-3.4, 1.7, 3.9, k * 1.5, P.a2, ic[0], 2.4); I.tile(-2.0, 3.4, 3.5, k * 1.35, P.a2, ic[1], 2.4);
    I.tile(1.7, -3.4, 3.8, k * 1.5, P.a3, ic[2], 2.4); I.tile(3.4, -1.8, 4.2, k * 1.35, P.a3, ic[3], 2.4);
    const [ax, ay] = I.P(-1.6, 1.6, 4.4), [bx, by] = I.P(1.4, -1.4, 5.6), [ox, oy] = I.P(0, 0, 8.6);
    const arc = `M${ax},${ay} Q${ox},${oy - k * 1.9} ${bx},${by}`;
    s.path(arc, { stroke: P.a1, sw: k * 0.4, sop: 0.16 });
    s.path(arc, { stroke: s.lin([[0, P.a2], [0.5, P.a1], [1, P.a3]], ax, 0, bx, 0, true), sw: k * 0.12 });
    s.path(arc, { stroke: 'FFFFFF', sw: k * 0.035, sop: 0.9 });
    for (const [x, y, z, c] of [[-1.6, 1.6, 4.4, P.a2], [1.4, -1.4, 5.6, P.a3]]) { const [p, q] = I.P(x, y, 2.4); const [, q2] = I.P(x, y, z); s.path(`M${p},${q} L${p},${q2}`, { stroke: 'FFFFFF', sw: k * 0.04, sop: 0.7, dash: `${k * 0.05} ${k * 0.1}` }); s.circle(p, q2, k * 0.12, { fill: 'FFFFFF' }); s.circle(p, q2, k * 0.08, { fill: c }); }
    const mx = 0.25 * ax + 0.5 * ox + 0.25 * bx, my = 0.25 * ay + 0.5 * (oy - k * 1.9) + 0.25 * by;
    G.orb(s, mx, my, k * 0.95, th.orb[0], { icon: ic[4] ?? 'MdSync', shadow: false });
  },
};

// ---------- orbs ----------
const orbs = {
  back(s, th, b, o) {
    const P = th.pal, u = Math.min(b.w, b.h), cx = b.x + b.w * 0.5, cy = b.y + b.h * 0.52;
    s.circle(cx, cy, u * 0.55, { fill: s.rad([[0, P.a1, dark(th) ? 0.28 : 0.2], [1, P.a1, 0]]) });
    for (let i = 0; i < 3; i++) s.ellipse(cx, cy, u * (0.46 + i * 0.07), u * (0.15 + i * 0.025), { stroke: dark(th) ? th.field.rings : P.a1, sw: Math.max(1.5, u * 0.003), sop: 0.28 - i * 0.07, rot: -14 });
    G.orb(s, cx - u * 0.2, cy - u * 0.06, u * 0.2, P.a1);
    G.orb(s, cx + u * 0.27, cy - u * 0.2, u * 0.11, P.a3);
    G.orb(s, cx + u * 0.16, cy + u * 0.24, u * 0.075, P.a2);
    G.orb(s, cx - u * 0.38, cy + u * 0.26, u * 0.05, P.a3);
  },
  front(s, th, b, o, bd) {
    const P = th.pal, u = Math.min(b.w, b.h), cx = b.x + b.w * 0.5, cy = b.y + b.h * 0.52, ic = o.icons ?? DEF_ICONS;
    const r = u * 0.24, lx = cx + u * 0.03, ly = cy + u * 0.02;
    s.circle(lx + u * 0.01, ly + u * 0.03, r, { fill: th.glass.shadow ?? '000000', op: dark(th) ? 0.4 : 0.12, filter: s.blur(u * 0.03) });
    const cp = s.clip(`<circle cx="${lx}" cy="${ly}" r="${r}"/>`);
    s.image(bd, 0, 0, s.W, s.H, { clip: cp });
    s.circle(lx, ly, r, { fill: s.lin(dark(th) ? [[0, 'FFFFFF', 0.22], [1, th.glass.tint, 0.35]] : [[0, 'FFFFFF', 0.55], [1, th.glass.frost[1], 0.35]], 0, 0, 0.4, 1) });
    s.circle(lx, ly, r, { fill: s.rad([[0, 'FFFFFF', 0.45], [1, 'FFFFFF', 0]], 0.3, 0.2, 0.6) });
    s.circle(lx, ly, r - u * 0.002, { stroke: s.lin([[0, 'FFFFFF', 1], [0.5, 'FFFFFF', 0.25], [1, 'FFFFFF', 0.7]], 0, 0, 1, 1), sw: Math.max(2, u * 0.006) });
    s.circle(lx, ly, r * 0.82, { stroke: 'FFFFFF', sw: Math.max(1, u * 0.002), sop: 0.35 });
    G.gem(s, lx - r * 0.34, ly - r * 0.34, r * 0.68, P.a1, ic[4] ?? 'MdHub');
    s.path(`M${cx - u * 0.48},${cy + u * 0.05} A${u * 0.5},${u * 0.16} -14 0 0 ${cx + u * 0.5},${cy - u * 0.12}`, { stroke: 'FFFFFF', sw: Math.max(1.5, u * 0.004), sop: 0.75 });
    [[0.46, -0.22, P.a2], [-0.44, 0.12, P.a3], [0.05, 0.36, P.a1]].forEach(([dx, dy, c]) => { s.circle(cx + u * dx, cy + u * dy, u * 0.018, { fill: 'FFFFFF' }); s.circle(cx + u * dx, cy + u * dy, u * 0.011, { fill: c }); s.circle(cx + u * dx, cy + u * dy, u * 0.04, { fill: c, op: 0.18 }); });
    sparkles(s, th, b, o.r, 5);
  },
};

function sparkles(s, th, b, r, n) {
  for (let i = 0; i < n; i++) {
    const x = b.x + b.w * (0.1 + r() * 0.8), y = b.y + b.h * (0.08 + r() * 0.84), z = Math.min(b.w, b.h) * (0.008 + r() * 0.012);
    s.path(`M${x},${y - z * 2} Q${x},${y} ${x + z * 2},${y} Q${x},${y} ${x},${y + z * 2} Q${x},${y} ${x - z * 2},${y} Q${x},${y} ${x},${y - z * 2} Z`, { fill: 'FFFFFF', fop: 0.9 });
    s.circle(x, y, z * 2.2, { fill: 'FFFFFF', op: 0.18, filter: s.blur(z) });
  }
}

// ---------- waves ----------
function wavePath(b, i, n, amp, phase) {
  const x0 = b.x - b.w * 0.1, x1 = b.x + b.w * 1.1, base = b.y + b.h * (0.28 + i * (0.6 / n)), th = b.h * 0.2;
  const seg = 4, step = (x1 - x0) / seg; let top = `M${x0},${base}`;
  for (let j = 0; j < seg; j++) { const xa = x0 + step * j, xb = xa + step, d = (j + phase) % 2 ? amp : -amp; top += ` C${xa + step * 0.35},${base + d} ${xb - step * 0.35},${base + d} ${xb},${base}`; }
  return { d: `${top} L${x1},${base + th} L${x0},${base + th} Z`, top, base };
}
// Waves run past the box sides; where a box edge sits inside the canvas (half-width heroes on video, og and
// banner surfaces) the bands are faded out there instead of ending in a hard edge.
function waveEdges(s, b, fn) {
  const x0 = b.x - b.w * 0.1, yEnd = b.y + b.h * 0.96;
  const left = x0 > 2 ? s.fade(x0, 0, b.x + b.w * 0.18, 0) : null;
  const bottom = yEnd < s.H - 2 ? s.fade(0, yEnd, 0, b.y + b.h * 0.8) : null;
  const inner = () => (bottom ? s.group(fn, { mask: bottom }) : fn());
  return left ? s.group(inner, { mask: left }) : inner();
}
const waves = {
  back(s, th, b) { waveEdges(s, b, () => this._back(s, th, b)); },
  front(s, th, b, o, bd) { waveEdges(s, b, () => this._front(s, th, b, o, bd)); },
  _back(s, th, b) {
    const cols = [th.pal.a1, th.pal.a2];
    cols.forEach((c, i) => { const w = wavePath(b, i, 5, b.h * 0.07, i * 0.6); s.path(w.d, { fill: s.lin([[0, c, dark(th) ? 0.55 : 0.32], [1, c, 0.02]]) }); s.path(w.top, { stroke: shade(c, 0.4), sw: Math.max(2, b.h * 0.004), sop: 0.6 }); });
    G.orb(s, b.x + b.w * 0.78, b.y + b.h * 0.2, Math.min(b.w, b.h) * 0.08, th.pal.a3);
  },
  _front(s, th, b, o, bd) {
    const cols = [th.pal.a2, th.pal.a3, th.pal.a1];
    cols.forEach((c, i) => {
      const w = wavePath(b, i + 2, 5, b.h * (0.065 - i * 0.008), (i + 2) * 0.7);
      s.path(w.d, { fill: th.glass.shadow ?? '000000', op: dark(th) ? 0.4 : 0.1, filter: s.blur(b.h * 0.02) });
      const cp = s.clip(`<path d="${w.d}"/>`);
      s.image(bd, 0, 0, s.W, s.H, { clip: cp });
      s.path(w.d, { fill: s.lin(dark(th) ? [[0, c, 0.34], [0.5, th.glass.tint, 0.4], [1, th.glass.tint, 0.2]] : [[0, 'FFFFFF', 0.6], [0.4, mix('FFFFFF', c, 0.18), 0.5], [1, 'FFFFFF', 0.15]]) });
      s.path(w.d, { fill: s.lin([[0, c, dark(th) ? 0.2 : 0.14], [1, c, 0]]) });
      s.path(w.top, { stroke: 'FFFFFF', sw: Math.max(2.5, b.h * 0.006), sop: 0.95 });
      s.path(w.top, { stroke: c, sw: Math.max(6, b.h * 0.018), sop: 0.18, filter: s.blur(b.h * 0.006) });
    });
    sparkles(s, th, { x: b.x, y: b.y, w: b.w, h: b.h * 0.5 }, o.r, 6);
  },
};

// ---------- bento ----------
const bento = {
  back(s, th, b) {
    const u = Math.min(b.w, b.h);
    [[0.25, 0.3, th.pal.a1, 0.22], [0.75, 0.25, th.pal.a3, 0.16], [0.6, 0.78, th.pal.a2, 0.2], [0.18, 0.82, th.pal.a3, 0.12]].forEach(([x, y, c, r]) => s.circle(b.x + b.w * x, b.y + b.h * y, u * r, { fill: s.rad([[0, c, dark(th) ? 0.7 : 0.55], [0.6, c, 0.2], [1, c, 0]]) }));
  },
  front(s, th, b, o, bd) {
    const P = th.pal, ic = o.icons ?? DEF_ICONS, g = Math.min(b.w, b.h) * 0.035;
    const cw = (b.w - g * 2) / 3, ch = (b.h - g * 2) / 3; const T = (c, r, sc = 1, sr = 1) => [b.x + c * (cw + g), b.y + r * (ch + g), cw * sc + g * (sc - 1), ch * sr + g * (sr - 1)];
    const tiles = [T(0, 0, 1, 2), T(1, 0, 2, 1), T(1, 1, 1, 1), T(2, 1, 1, 2), T(0, 2, 2, 1)];
    tiles.forEach(([x, y, w, h], i) => {
      const lift = (i % 2 ? -1 : 1) * g * 0.3;
      G.glass(s, th, x, y + lift, w, h, { rx: Math.min(w, h) * 0.12, bd, tint: [P.a1, P.a2, P.a3, P.a1, P.a2][i], tintOp: 0.06, depth: 0.8 });
    });
    const D = dark(th), ink = D ? 'FFFFFF' : shade(P.a1, -0.35);
    { const [x, y, w, h] = tiles[0]; const gs = Math.min(w, h) * 0.34; G.gem(s, x + w * 0.16, y + h * 0.1, gs, P.a1, ic[0]); G.gem(s, x + w * 0.16, y + h * 0.1 + gs * 1.35, gs, P.a2, ic[1]); G.gem(s, x + w * 0.16, y + h * 0.1 + gs * 2.7, gs, P.a3, ic[2]); }
    { const [x, y, w, h] = tiles[1]; const pts = [0.62, 0.5, 0.56, 0.38, 0.44, 0.3, 0.34, 0.18].map((v, i, a) => [x + w * (0.08 + (0.84 * i) / (a.length - 1)), y + h * (0.18 + v * 0.9)]);
      const line = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join(' ');
      s.path(`${line} L${pts[pts.length - 1][0]},${y + h * 0.9} L${pts[0][0]},${y + h * 0.9} Z`, { fill: s.lin([[0, P.a1, 0.3], [1, P.a1, 0]]) });
      s.path(line, { stroke: P.a1, sw: Math.max(3, h * 0.03) }); const lp = pts[pts.length - 1]; s.circle(lp[0], lp[1], h * 0.05, { fill: 'FFFFFF' }); s.circle(lp[0], lp[1], h * 0.032, { fill: P.a1 }); }
    { const [x, y, w, h] = tiles[2]; const cx = x + w / 2, cy = y + h / 2, r = Math.min(w, h) * 0.32, sw = r * 0.26;
      s.circle(cx, cy, r, { stroke: D ? 'FFFFFF' : P.a2, sw, sop: 0.15 }); const a = Math.PI * 2 * 0.72 - Math.PI / 2;
      s.path(`M${cx},${cy - r} A${r},${r} 0 1 1 ${cx + r * Math.cos(a)},${cy + r * Math.sin(a)}`, { stroke: s.lin([[0, P.a2], [1, P.a1]], 0, 0, 1, 1), sw }); G.gem(s, cx - r * 0.45, cy - r * 0.45, r * 0.9, P.a2, ic[3]); }
    { const [x, y, w, h] = tiles[3]; [0.35, 0.6, 0.45, 0.8, 0.62].forEach((v, i) => { const bw = w * 0.1, bx = x + w * (0.14 + i * 0.155), bh = h * 0.6 * v; s.rect(bx, y + h * 0.82 - bh, bw, bh, { rx: bw / 2, fill: s.lin([[0, shade([P.a3, P.a1][i % 2], 0.25)], [1, [P.a3, P.a1][i % 2]]]) }); }); s.rect(x + w * 0.1, y + h * 0.84, w * 0.8, Math.max(2, h * 0.006), { fill: ink, op: 0.25 }); }
    { const [x, y, w, h] = tiles[4]; const chh = h * 0.24; G.chip(s, th, x + w * 0.06, y + h * 0.2, w * 0.4, chh, P.a1); G.chip(s, th, x + w * 0.52, y + h * 0.2, w * 0.4, chh, P.a3); G.chip(s, th, x + w * 0.06, y + h * 0.56, w * 0.56, chh, P.a2); }
  },
};

// ---------- arch ----------
function archPath(cx, base, w, h) { const r = w / 2; return `M${cx - r},${base} V${base - h + r} A${r},${r} 0 0 1 ${cx + r},${base - h + r} V${base} Z`; }
const arch = {
  back(s, th, b) {
    const P = th.pal, cx = b.x + b.w / 2, base = b.y + b.h * 0.84, aw = Math.min(b.w * 0.5, b.h * 0.42), ah = Math.min(b.h * 0.72, aw * 1.65);
    s.ellipse(cx, base, aw * 1.3, aw * 0.22, { fill: s.rad([[0, P.a1, dark(th) ? 0.5 : 0.35], [1, P.a1, 0]]) });
    for (let i = -3; i <= 3; i++) s.poly([[cx, base - ah * 0.55], [cx + i * aw * 0.42 - aw * 0.08, b.y + b.h * 1.05], [cx + i * aw * 0.42 + aw * 0.08, b.y + b.h * 1.05]], { fill: 'FFFFFF', op: dark(th) ? 0.06 : 0.22, filter: s.blur(aw * 0.04) });
    s.path(archPath(cx, base, aw * 0.78, ah * 0.92), { fill: s.rad([[0, 'FFFFFF', 1], [0.45, mix('FFFFFF', P.a2, 0.35), 0.95], [1, P.a1, 0.85]], 0.5, 0.62, 0.7) });
    G.orb(s, cx - aw * 0.95, base - ah * 0.55, aw * 0.1, P.a3); G.orb(s, cx + aw * 0.98, base - ah * 0.78, aw * 0.07, P.a2);
  },
  front(s, th, b, o, bd) {
    const P = th.pal, ic = o.icons ?? DEF_ICONS, cx = b.x + b.w / 2, base = b.y + b.h * 0.84, aw = Math.min(b.w * 0.5, b.h * 0.42), ah = Math.min(b.h * 0.72, aw * 1.65), t = aw * 0.11;
    const outer = archPath(cx, base, aw, ah), inner = archPath(cx, base, aw - t * 2, ah - t);
    s.path(outer, { fill: th.glass.shadow ?? '000000', op: dark(th) ? 0.5 : 0.14, filter: s.blur(aw * 0.04) });
    const frame = `${outer} ${inner}`; const cp = s.clip(`<path d="${frame}" clip-rule="evenodd" fill-rule="evenodd"/>`);
    s.image(bd, 0, 0, s.W, s.H, { clip: cp });
    s.add(`<path d="${frame}" fill-rule="evenodd" fill="${s.lin(dark(th) ? [[0, 'FFFFFF', 0.3], [1, th.glass.tint, 0.5]] : [[0, 'FFFFFF', 0.75], [1, th.glass.frost[1], 0.5]], 0, 0, 0.3, 1)}"/>`);
    s.add(`<path d="${frame}" fill-rule="evenodd" fill="${s.lin([[0, P.a1, 0.0], [1, P.a1, 0.16]], 0, 0, 0, 1)}"/>`);
    s.path(outer, { stroke: 'FFFFFF', sw: Math.max(2, aw * 0.012), sop: 0.95 }); s.path(inner, { stroke: 'FFFFFF', sw: Math.max(1.5, aw * 0.008), sop: 0.7 });
    for (let i = 0; i < 3; i++) { const w = aw * (1.5 + i * 0.32), h = aw * 0.07, y = base + i * h * 1.05; G.glass(s, th, cx - w / 2, y, w, h, { rx: h / 2, bd, depth: 0.4, gloss: false, tint: P.a1, tintOp: 0.06 }); }
    G.gem(s, cx - aw * 0.17, base - ah * 0.5, aw * 0.34, P.a1, ic[4] ?? 'MdInsights');
    sparkles(s, th, { x: cx - aw, y: base - ah, w: aw * 2, h: ah * 0.9 }, o.r, 6);
  },
};

// ---------- network ----------
// Glass nodes on a ring around a frosted hub lens, every node linked: shared trust, one network.
function ringPts(cx, cy, R, n, sy = 0.78, a0 = -90) { return Array.from({ length: n }, (_, i) => { const a = ((a0 + (360 * i) / n) * Math.PI) / 180; return [cx + R * Math.cos(a), cy + R * sy * Math.sin(a)]; }); }
const network = {
  back(s, th, b) {
    const P = th.pal, u = Math.min(b.w, b.h), cx = b.x + b.w / 2, cy = b.y + b.h * 0.52, R = u * 0.4;
    const pts = ringPts(cx, cy, R, 6); const cols = [P.a1, P.a2, P.a3, P.a1, P.a2, P.a3];
    s.circle(cx, cy, u * 0.5, { fill: s.rad([[0, P.a1, dark(th) ? 0.26 : 0.16], [1, P.a1, 0]]) });
    s.ellipse(cx, cy, R, R * 0.78, { stroke: dark(th) ? th.field.rings : P.a1, sw: Math.max(1.5, u * 0.003), sop: 0.25 });
    for (let i = 0; i < 6; i++) for (let j = i + 1; j < 6; j++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[j];
      s.path(`M${x1},${y1} L${x2},${y2}`, { stroke: cols[i], sw: Math.max(4, u * 0.012), sop: 0.12, filter: s.blur(u * 0.004) });
      s.path(`M${x1},${y1} L${x2},${y2}`, { stroke: dark(th) ? 'FFFFFF' : shade(cols[i], -0.05), sw: Math.max(1.2, u * 0.0028), sop: dark(th) ? 0.45 : 0.5 });
    }
    pts.forEach(([x, y], i) => { s.path(`M${cx},${cy} L${x},${y}`, { stroke: 'FFFFFF', sw: Math.max(1.5, u * 0.004), sop: 0.7, dash: `${u * 0.012} ${u * 0.012}` }); });
    pts.forEach(([x, y], i) => G.orb(s, x, y, u * (i % 2 ? 0.055 : 0.068), cols[i]));
  },
  front(s, th, b, o, bd) {
    const P = th.pal, u = Math.min(b.w, b.h), cx = b.x + b.w / 2, cy = b.y + b.h * 0.52, r = u * 0.17, ic = o.icons ?? DEF_ICONS;
    s.circle(cx + u * 0.01, cy + u * 0.03, r, { fill: th.glass.shadow ?? '000000', op: dark(th) ? 0.45 : 0.13, filter: s.blur(u * 0.03) });
    const cp = s.clip(`<circle cx="${cx}" cy="${cy}" r="${r}"/>`);
    s.image(bd, 0, 0, s.W, s.H, { clip: cp });
    s.circle(cx, cy, r, { fill: s.lin(dark(th) ? [[0, 'FFFFFF', 0.24], [1, th.glass.tint, 0.4]] : [[0, 'FFFFFF', 0.6], [1, th.glass.frost[1], 0.4]], 0, 0, 0.4, 1) });
    s.circle(cx, cy, r, { fill: s.rad([[0, 'FFFFFF', 0.45], [1, 'FFFFFF', 0]], 0.3, 0.2, 0.6) });
    s.circle(cx, cy, r - u * 0.002, { stroke: s.lin([[0, 'FFFFFF', 1], [0.5, 'FFFFFF', 0.3], [1, 'FFFFFF', 0.75]], 0, 0, 1, 1), sw: Math.max(2, u * 0.006) });
    G.gem(s, cx - r * 0.42, cy - r * 0.42, r * 0.84, P.a1, ic[4] ?? 'MdHub');
    sparkles(s, th, b, o.r, 4);
  },
};

module.exports = { iso, orbs, waves, bento, arch, network, DEF_ICONS };
