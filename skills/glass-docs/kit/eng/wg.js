// White Glass: light glass primitives on a soft colour field (SVG, Carlito metrics, sharp raster)
const { S, C, tw, wrap, shade, md } = require('./diag');
const sharp = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('sharp'));

const G = {
  navy: '263779', deep: '1B2A5E', blue: '2F62C9', blueL: '5B8DEF', orange: 'EC7B25', orangeD: 'B35A13',
  green: '188644', greenL: '2FB868', violet: '6D4BC9', teal: '0F7C8C', gold: 'A86A0B', ink: '17213A', body: '3D4656', muted: '6B7385', rule: 'DCE3F0',
};

class WG extends S {
  constructor(W, H) { super(W, H); this.glassDefs(); }
  glassDefs() {
    this.def('gsh', `<filter id="gsh" x="-30%" y="-30%" width="160%" height="180%"><feGaussianBlur in="SourceAlpha" stdDeviation="13"/><feOffset dy="10" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.13"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
    this.def('gsh2', `<filter id="gsh2" x="-30%" y="-40%" width="160%" height="200%"><feGaussianBlur in="SourceAlpha" stdDeviation="6"/><feOffset dy="4" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.2"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
    this.def('bl30', `<filter id="bl30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>`);
    this.def('bl60', `<filter id="bl60" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="60"/></filter>`);
    this.def('bl8', `<filter id="bl8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>`);
    // v3 depth: wide ambient shadow plus a tight contact shadow, so glass floats instead of sitting flat
    this.def('gamb', `<filter id="gamb" x="-30%" y="-30%" width="160%" height="190%"><feGaussianBlur in="SourceAlpha" stdDeviation="22"/><feOffset dy="16" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.12"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
    this.def('gcon', `<filter id="gcon" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="3"/><feOffset dy="2.5" result="o"/><feFlood flood-color="#1B2A5E" flood-opacity="0.10"/><feComposite in2="o" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`);
    this.def('glw', `<filter id="glw" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="5"/></filter>`);
  }
  blob(cx, cy, r, color, op) { this.circle(cx, cy, r, { fill: this.rad([[0, color, op], [0.55, color, op * 0.45], [1, color, 0]]) }); }
  // soft colour field behind glass
  field(o = {}) {
    const W = this.W, H = this.H;
    this.rect(0, 0, W, H, { fill: o.bg ?? 'FFFFFF' });
    const glows = o.glows ?? [[0.1, 0.16, 0.52, G.blueL, 0.19], [0.9, 0.2, 0.46, G.orange, 0.11], [0.16, 0.96, 0.46, G.greenL, 0.11],
      [0.78, 0.92, 0.52, G.blue, 0.13], [0.52, 0.5, 0.38, G.violet, 0.045]];
    for (const [x, y, r, c, a] of glows) this.blob(x * W, y * H, r * Math.max(W, H), c, a);
    if (o.ribbons !== false) { // two soft light ribbons crossing the field, behind everything
      for (const [y0, y1, c, a] of [[0.18, 0.62, 'FFFFFF', 0.55], [0.7, 0.3, G.blueL, 0.06]]) {
        const id = this.uid('rib');
        this.def(id, `<linearGradient id="${id}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#${c}" stop-opacity="0"/><stop offset="0.5" stop-color="#${c}" stop-opacity="${a}"/><stop offset="1" stop-color="#${c}" stop-opacity="0"/></linearGradient>`);
        this.add(`<path d="M0,${y0 * H} C${W * 0.35},${y0 * H - 90} ${W * 0.65},${y1 * H + 90} ${W},${y1 * H} L${W},${y1 * H + 46} C${W * 0.65},${y1 * H + 136} ${W * 0.35},${y0 * H - 44} 0,${y0 * H + 46} Z" fill="url(#${id})" filter="url(#bl8)"/>`);
      }
    }
    if (o.dots ?? true) {
      const id = this.uid('dots');
      this.def(id, `<pattern id="${id}" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#2F62C9" fill-opacity="0.12"/></pattern>`);
      this.add(`<rect x="0" y="0" width="${W}" height="${H}" fill="url(#${id})"/>`);
    }
  }
  // frosted white glass panel
  glass(x, y, w, h, o = {}) {
    const rx = o.rx ?? 22;
    if (o.shadow !== false) {
      this.rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: o.small ? 'gsh2' : 'gamb' });
      this.rect(x, y, w, h, { rx, fill: 'FFFFFF', op: 0.01, filter: 'gcon' });
    }
    // frost: white with a faint cool cast toward the bottom, the way real glass picks up the field
    this.rect(x, y, w, h, { rx, fill: this.lin([[0, 'FFFFFF', o.a1 ?? 0.9], [0.6, 'FBFCFF', ((o.a1 ?? 0.9) + (o.a2 ?? 0.7)) / 2], [1, 'F1F5FD', o.a2 ?? 0.7]], 0, 0, 0.3, 1) });
    if (o.tint) this.rect(x, y, w, h, { rx, fill: this.lin([[0, o.tint, o.tintOp ?? 0.08], [1, o.tint, (o.tintOp ?? 0.08) * 1.6]], 0, 0, 1, 1) });
    // inner light from the top left corner
    this.rect(x, y, w, h, { rx, fill: this.rad([[0, 'FFFFFF', 0.5], [1, 'FFFFFF', 0]], 0.12, 0.05, 0.6) });
    // top sheen and a soft diagonal gloss streak
    this.rect(x, y, w, Math.min(h * 0.5, 60), { rx, fill: this.lin([[0, 'FFFFFF', 0.6], [1, 'FFFFFF', 0]]) });
    if (w > 120 && h > 60 && o.gloss !== false) {
      const gx = x + w * 0.58, gw = Math.min(w * 0.22, 160);
      const gid = this.uid('gl');
      this.def(gid, `<clipPath id="${gid}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}"/></clipPath>`);
      this.add(`<path d="M${gx},${y} L${gx + gw},${y} L${gx + gw - h * 0.55},${y + h} L${gx - h * 0.55},${y + h} Z" fill="#FFFFFF" fill-opacity="0.16" clip-path="url(#${gid})"/>`);
    }
    // rim: bright on top, quieter at the bottom; then the outer hairline in the edge colour
    const rid = this.uid('rim');
    this.def(rid, `<linearGradient id="${rid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="1"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.55"/></linearGradient>`);
    this.add(`<rect x="${x + 0.9}" y="${y + 0.9}" width="${w - 1.8}" height="${h - 1.8}" rx="${rx}" fill="none" stroke="url(#${rid})" stroke-width="2.4"/>`);
    this.rect(x - 0.75, y - 0.75, w + 1.5, h + 1.5, { rx: rx + 0.75, stroke: o.edge ?? 'C9D3E6', sw: 1.3, sop: o.edgeOp ?? 0.8 });
    this.path(`M${x + rx},${y + h - 1.2} H${x + w - rx}`, { stroke: '1B2A5E', sw: 1.2, sop: 0.05 });
    if (o.accent) this.path(`M${x + rx},${y + 1.5} H${x + w - rx}`, { stroke: o.accent, sw: 5, sop: 0.9 });
  }
  // dark navy glass (smart contracts, bridge)
  darkGlass(x, y, w, h, o = {}) {
    const rx = o.rx ?? 20;
    this.rect(x, y, w, h, { rx, fill: '1B2A5E', op: 0.02, filter: 'gsh' });
    this.rect(x, y, w, h, { rx, fill: this.lin([[0, o.top ?? '2F4594', 0.97], [1, o.bot ?? '1B2A5E', 0.97]], 0, 0, 0.4, 1) });
    this.rect(x, y, w, h, { rx, fill: this.rad([[0, o.glow ?? G.blueL, 0.45], [1, o.glow ?? G.blueL, 0]], 0.85, 0.1, 0.9) });
    this.rect(x, y, w, h * 0.5, { rx, fill: this.lin([[0, 'FFFFFF', 0.24], [1, 'FFFFFF', 0]]) });
    this.rect(x, y, w, h, { rx, fill: this.rad([[0, 'FFFFFF', 0.16], [1, 'FFFFFF', 0]], 0.1, 0.0, 0.55) });
    this.rect(x + 1, y + 1, w - 2, h - 2, { rx, stroke: 'FFFFFF', sw: 1.8, sop: 0.5 });
    this.path(`M${x + rx},${y + h - 1.5} H${x + w - rx}`, { stroke: o.glow ?? G.blueL, sw: 2, sop: 0.55 });
  }
  // lane band with outside label column
  lane(y, h, label, sub, color, o = {}) {
    const x0 = o.x0 ?? 262, x1 = this.W - (o.mr ?? 26);
    this.glass(x0, y, x1 - x0, h, { rx: 26, tint: color, tintOp: o.tintOp ?? 0.07, a1: 0.62, a2: 0.48, shadow: false, edge: color, edgeOp: 0.35 });
    this.rect(x0 - 2, y + 14, 15, h - 28, { rx: 7, fill: color, op: 0.18, filter: 'bl8' });
    this.rect(x0 + 2, y + 18, 7, h - 36, { rx: 3.5, fill: this.lin([[0, shade(color, 0.2)], [1, shade(color, -0.1)]]) });
    const lx = o.lx ?? 34; let ly = y + h / 2 - ((sub ? 1 : 0) * 30 + 30) / 2 + 24;
    const ll = wrap(label, 27, 'b', 210);
    if (ll.length > 1) ly -= (ll.length - 1) * 15;
    ll.forEach((l, i) => this.text(lx, ly + i * 30, l, { size: 27, w: 'b', color: color === 'FFFFFF' ? G.ink : shade(color, -0.15), ls: 1.2 }));
    if (sub) wrap(sub, 26, 'r', 215).forEach((l, i) => this.text(lx, ly + ll.length * 30 + 2 + i * 28, l, { size: 26, color: G.muted }));
  }
  chip(x, y, txt, color, o = {}) { // amount chip, x,y = left top
    const sz = o.size ?? 26; const w = tw(txt, sz, 'b') + 28; const h = 38;
    this.rect(x, y, w, h, { rx: 19, fill: 'FFFFFF', op: 0.01, filter: 'gcon' });
    this.rect(x, y, w, h, { rx: 19, fill: this.lin([[0, 'FFFFFF', 0.92], [1, shade(color, 0.72), 0.95]]) });
    this.rect(x, y, w, h, { rx: 19, fill: color, op: (o.op ?? 0.13) * 0.8 });
    this.rect(x + 1, y + 1, w - 2, h * 0.45, { rx: 18, fill: this.lin([[0, 'FFFFFF', 0.6], [1, 'FFFFFF', 0]]) });
    this.rect(x, y, w, h, { rx: 19, stroke: color, sw: 1.5, sop: 0.6 });
    this.text(x + 14, y + 27, txt, { size: sz, w: 'b', color: shade(color, -0.18) });
    return w;
  }
  // white glass card with gem, title, sub and optional chips
  card(x, y, w, h, o) {
    this.glass(x, y, w, h, { rx: 18, small: true, tint: o.tint, tintOp: 0.05, accent: o.accent });
    let tx = x + 22;
    if (o.icon) { const g = o.gem ?? 46; this.gem(x + 18, y + (h - g) / 2 - (o.chips ? 0 : 0), g, o.color ?? G.blue, o.icon); tx = x + 18 + g + 14; }
    const maxW = x + w - tx - 16; const nl = wrap(o.name, o.nsz ?? 27, 'b', maxW); const rl = o.role ? wrap(o.role, 26, 'r', maxW) : [];
    const tot = nl.length * 30 + rl.length * 28; let ty = y + (h - tot) / 2 + 24;
    nl.forEach((l) => { this.text(tx, ty, l, { size: o.nsz ?? 27, w: 'b', color: G.ink }); ty += 30; });
    rl.forEach((l) => { this.text(tx, ty - 2, l, { size: 26, color: G.muted }); ty += 28; });
  }
  darkCard(x, y, w, h, o) {
    this.darkGlass(x, y, w, h, { rx: 18, glow: o.glow });
    let tx = x + 20;
    if (o.icon) { const g = o.gem ?? 44; this.gemW(x + 16, y + (h - g) / 2, g, o.icon); tx = x + 16 + g + 14; }
    const maxW = x + w - tx - 14; const nl = wrap(o.name, 27, 'b', maxW); const rl = o.role ? wrap(o.role, 26, 'r', maxW) : [];
    const tot = nl.length * 30 + rl.length * 28; let ty = y + (h - tot) / 2 + 24;
    nl.forEach((l) => { this.text(tx, ty, l, { size: 27, w: 'b', color: 'FFFFFF' }); ty += 30; });
    rl.forEach((l) => { this.text(tx, ty - 2, l, { size: 26, color: 'C9D6F5' }); ty += 28; });
  }
  gemW(x, y, s, icon) { // frosted white gem on dark glass
    const rx = s * 0.28;
    this.rect(x, y, s, s, { rx, fill: this.lin([[0, 'FFFFFF', 0.32], [1, 'FFFFFF', 0.12]]) });
    this.rect(x + 1, y + 1, s - 2, s - 2, { rx, stroke: 'FFFFFF', sw: 1.4, sop: 0.6 });
    const g = s * 0.58; this.icon(icon, x + (s - g) / 2, y + (s - g) / 2, g, 'FFFFFF');
  }
  // numbered orange badge (matches step numbers in the text)
  ob(cx, cy, label, color = G.orange) {
    const sz = label.length > 1 ? 23 : 25; const r = label.length > 1 ? 21 : 19;
    this.circle(cx, cy, r + 11, { fill: this.rad([[0, color, 0.22], [1, color, 0]]) });
    this.circle(cx, cy + 2, r + 4, { fill: 'FFFFFF', filter: 'gsh2' });
    this.circle(cx, cy, r, { fill: this.lin([[0, shade(color, 0.22)], [1, shade(color, -0.12)]]) });
    this.circle(cx, cy - r * 0.38, r * 0.6, { fill: 'FFFFFF', op: 0.2 });
    this.text(cx, cy + sz * 0.36, label, { size: sz, w: 'b', color: 'FFFFFF', anchor: 'middle' });
  }
  // speech bubble with quoted text; tail at (tx, ty)
  bubble(x, y, w, text, tail) {
    const lines = wrap(text, 26, 'i', w - 44); const h = lines.length * 30 + 26;
    this.glass(x, y, w, h, { rx: 18, small: true, a1: 0.95, a2: 0.86 });
    if (tail && (tail[0] < x || tail[0] > x + w)) { // side tail
      const [tx, ty0] = tail; const left = tx < x; const ex = left ? x + 1.5 : x + w - 1.5;
      const ty = Math.max(y + 22, Math.min(y + h - 22, ty0)); const d = `M${ex},${ty - 13} L${tx},${ty0} L${ex},${ty + 13}`;
      this.path(d, { fill: 'FFFFFF', fop: 0.96 }); this.path(d, { stroke: 'C9D3E6', sw: 1.4 });
      this.path(`M${ex},${ty - 11} V${ty + 11}`, { stroke: 'FFFFFF', sw: 3.2 });
    } else if (tail) {
      const [tx, ty] = tail; const bx = Math.max(x + 30, Math.min(x + w - 60, tx - 15));
      const by = ty > y ? y + h - 1 : y + 1;
      this.path(`M${bx},${by} L${tx},${ty} L${bx + 30},${by}`, { fill: 'FFFFFF', fop: 0.95 });
      this.path(`M${bx},${by} L${tx},${ty} L${bx + 30},${by}`, { stroke: 'C9D3E6', sw: 1.4 });
      this.path(`M${bx + 2},${by} L${bx + 28},${by}`, { stroke: 'FFFFFF', sw: 3 });
    }
    lines.forEach((l, i) => this.text(x + w / 2, y + 34 + i * 30, l, { size: 26, w: 'i', color: G.ink, anchor: 'middle' }));
    return h;
  }
  actor(cx, y, o) { // gem with name and role under it
    const g = o.gem ?? 66; this.circle(cx, y + g / 2 + 4, g * 0.8, { fill: this.rad([[0, o.color, 0.18], [1, o.color, 0]]) });
    this.gem(cx - g / 2, y, g, o.color, o.icon);
    this.text(cx, y + g + 34, o.name, { size: 27, w: 'b', color: G.ink, anchor: 'middle' });
    if (o.role) this.text(cx, y + g + 62, o.role, { size: 26, color: G.muted, anchor: 'middle' });
  }
  label(x, y, text, o = {}) { // small text with white backing
    const sz = o.size ?? 26; const lines = Array.isArray(text) ? text : wrap(text, sz, o.w ?? 'r', o.maxW ?? 400);
    const wmax = Math.max(...lines.map((l) => tw(l, sz, o.w ?? 'r'))); const anchor = o.anchor ?? 'middle';
    const bx = anchor === 'middle' ? x - wmax / 2 - 8 : anchor === 'end' ? x - wmax - 8 : x - 8;
    const lh = lines.length * 29 + 8;
    this.rect(bx, y - sz + 2, wmax + 16, lh, { rx: Math.min(14, lh / 2), fill: 'FFFFFF', op: 0.01, filter: 'gcon' });
    this.rect(bx, y - sz + 2, wmax + 16, lh, { rx: Math.min(14, lh / 2), fill: this.lin([[0, 'FFFFFF', 0.97], [1, 'F3F6FC', 0.92]]) });
    this.rect(bx, y - sz + 2, wmax + 16, lh, { rx: Math.min(14, lh / 2), stroke: 'DCE3F0', sw: 1.1, sop: 0.9 });
    lines.forEach((l, i) => this.text(x, y + i * 29, l, { size: sz, color: o.color ?? G.body, anchor, w: o.w }));
  }
  // v3 gem: colour halo, deeper body, inner shadow at the base, crisp highlight and rim
  gem(x, y, s, color, icon) {
    const rx = s * 0.3;
    this.circle(x + s / 2, y + s / 2 + 3, s * 0.82, { fill: this.rad([[0, color, 0.2], [1, color, 0]]) });
    this.rect(x, y + s * 0.07, s, s, { rx, fill: shade(color, -0.4), filter: 'sh2' });
    this.rect(x, y, s, s, { rx, fill: this.lin([[0, shade(color, 0.34)], [0.5, color], [1, shade(color, -0.24)]], 0, 0, 0.75, 1) });
    this.rect(x, y + s * 0.62, s, s * 0.38, { rx, fill: this.lin([[0, shade(color, -0.3), 0], [1, shade(color, -0.3), 0.35]]) });
    this.rect(x + 2, y + 2, s - 4, s * 0.46, { rx: rx - 2, fill: this.lin([[0, 'FFFFFF', 0.5], [1, 'FFFFFF', 0.04]]) });
    this.rect(x + 1, y + 1, s - 2, s - 2, { rx: rx - 1, stroke: 'FFFFFF', sw: 1.6, sop: 0.42 });
    const g = s * 0.56; this.icon(icon, x + (s - g) / 2, y + (s - g) / 2, g, 'FFFFFF');
  }
  // v3 arrows: a soft glow under every stroke, round caps; dashed and dotted kinds keep their pattern
  arrow(pts, o = {}) {
    const glow = o.glow ?? true;
    super.arrow(pts, { ...o, glow: false, _skip: true });
    if (glow && !o.dash) {
      const color = o.color ?? G.blue; const sw = o.sw ?? 3.6;
      let d = `M${pts[0][0]},${pts[0][1]}`; for (let i = 1; i < pts.length; i++) d += ` L${pts[i][0]},${pts[i][1]}`;
      this.els.splice(this.els.length - (o.head === false ? 1 : 2), 0, `<path d="${d}" fill="none" stroke="#${color}" stroke-opacity="0.16" stroke-width="${sw * 3.4}" stroke-linecap="round" stroke-linejoin="round" filter="url(#glw)"/>`);
    }
  }
  async out(file, scale = 1.6) {
    const buf = Buffer.from(this.toString());
    await sharp(buf, { density: 72 * scale }).flatten({ background: '#FFFFFF' }).png({ compressionLevel: 9, palette: true, quality: 96, colours: 256, dither: 0.6 }).toFile(file);
    return file;
  }
}

module.exports = { WG, G, tw, wrap, shade, md };
