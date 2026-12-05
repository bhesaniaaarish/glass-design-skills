// Glass Family surfaces: one renderer per canvas. Art only; text stays native in Word, PowerPoint and HTML.
// With o.preview = { title, title2, kicker, sub, meta } the renderer bakes sample text for proofs and showcases only.
const fs = require('fs');
const { SVG, wrap, tw, shade, mix, rng, hash, req } = require('./svg');
const G = require('./glass');
const C = require('./comps');
const sharp = req('sharp');

const I = (v) => Math.round(v * 200); // A4 surfaces at 200 dpi
const LIGHT_UI = { mode: 'light', pal: { base: 'FFFFFF' }, glass: { edge: 'FFFFFF', shadow: '000000', frost: ['FFFFFF', 'F3F6FC'] } };
// brand accent bar (three colours, 62/20/18) from the brand pack; none for neutral
const bar = (o) => (o.brandPack && o.brandPack.bar ? { bar: o.brandPack.bar, barDark: o.brandPack.barDark || o.brandPack.bar } : null);
const lightUI = (th) => (th.mode === 'dark' ? { ...LIGHT_UI, pal: { ...th.pal, base: 'FFFFFF' } } : th);
const ink = (th) => (th.mode === 'dark' ? th.text : { title: th.doc.title1, second: th.doc.title2, body: th.doc.subtitle, label: '6B7385', accent: th.doc.month });

async function hero(s, th, compId, box, o) {
  const comp = C[compId] ?? C.orbs;
  comp.back(s, th, box, o);
  const bd = await G.backdrop(s, Math.max(10, Math.round(Math.min(s.W, s.H) * 0.016)));
  comp.front(s, th, box, o, bd);
}
async function ui(s, th, fn) { const bd = await G.backdrop(s, Math.max(10, Math.round(Math.min(s.W, s.H) * 0.016))); fn(bd); }

function txt(s, th, x, y, lines, o) { (Array.isArray(lines) ? lines : [lines]).forEach((l, i) => s.text(x, y + i * (o.lh ?? o.size * 1.12), l, { font: o.font ?? 'Inter', ...o })); }
function logoImg(s, file, x, y, w) { if (!file || !fs.existsSync(file)) return; const b = fs.readFileSync(file); const m = b.readUInt32BE(16), n = b.readUInt32BE(20); s.image('data:image/png;base64,' + b.toString('base64'), x, y, w, (w * n) / m); }

const S = {
  // A4 portrait cover, geometry matches the White Glass kit frames (title 2.05 to 3.94 in, date card 5.05, 10.0)
  'cover-a4': { W: I(8.27), H: I(11.69), async draw(s, th, comp, o) {
    const D = th.mode === 'dark';
    G.field(s, th, D ? { ringAt: [0.95, 0.08], ribbonY: 0.62 } : { fadeTop: I(4.35), ringAt: [0.96, 0.42], ribbonY: 0.6, dotRegion: [0, I(4.35), s.W, s.H - I(4.35)] });
    await hero(s, th, comp, { x: I(0.45), y: I(4.5), w: I(7.37), h: I(4.95) }, o);
    await ui(s, th, (bd) => {
      if (D && !o.logoDark) G.glassLight(s, lightUI(th), I(0.5), I(0.42), I(2.64), I(1.13), { rx: I(0.16), a1: 0.97, a2: 0.93, bd });
      G.glassLight(s, lightUI(th), I(5.05), I(10.0), I(2.55), I(1.05), { rx: I(0.12), a1: 0.97, a2: 0.92, accent: th.doc.quote, bd });
      G.glassLight(s, lightUI(th), I(0.62), I(9.62), I(4.25), I(1.43), { rx: I(0.14), a1: 0.97, a2: 0.92, accent: th.pal.a1, bd }); // document control: author, reviewers
    });
    if (bar(o)) G.brandBar(s, th, I(0.78), I(3.98), I(1.6), I(0.05), bar(o));
    else s.rect(I(0.78), I(3.98), I(1.6), I(0.05), { rx: I(0.025), fill: s.lin([[0, th.pal.a1], [1, th.pal.a3]], 0, 0, 1, 0) });
    if (D && o.logoDark) logoImg(s, o.logoDark, I(0.72), I(0.62), I(2.2)); else if (o.logo) logoImg(s, o.logo, I(0.72), I(0.62), I(2.2));
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, I(0.74), I(2.82), p.title ?? 'Document Title', { size: 104 * 200 / 72 * 0.5, color: t.title, w: 'b', font: 'Inter Display' });
    txt(s, th, I(0.76), I(3.42), p.title2 ?? 'Second Line', { size: 60 * 200 / 72 * 0.5, color: t.second, font: 'Inter Display', weight: 600 });
    txt(s, th, I(0.78), I(3.86), p.sub ?? 'Approach Note for Partners', { size: 30 * 200 / 72 * 0.5, color: t.body });
    txt(s, th, I(5.3), I(10.4), p.month ?? 'December 2026', { size: 26 * 200 / 72 * 0.5, color: th.doc.month, w: 'b' });
    txt(s, th, I(5.31), I(10.68), p.type ?? 'Approach Note', { size: 24 * 200 / 72 * 0.5, color: '1B2A5E' });
    txt(s, th, I(5.32), I(10.93), 'Confidential  ·  Version 1.0', { size: 15 * 200 / 72 * 0.5, color: '6B7385' });
    txt(s, th, I(0.86), I(9.98), 'DOCUMENT CONTROL', { size: I(0.085), color: th.doc.num, w: 'b', ls: 3 });
    [['Author', p.author ?? 'Author Name'], ['Reviewed by', p.reviewers ?? 'Reviewer One, Reviewer Two'], ['Status', p.status ?? 'Draft for review']].forEach(([k, v], i) => { txt(s, th, I(0.86), I(10.3 + i * 0.25), k, { size: I(0.09), color: '6B7385' }); txt(s, th, I(2.0), I(10.3 + i * 0.25), v, { size: I(0.095), color: '1B2A5E', w: 'b' }); });
  } },
  'back-a4': { W: I(8.27), H: I(11.69), async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.5, 0.42], ribbonY: 0.72, glowScale: 1.1 });
    await ui(s, th, (bd) => G.glassLight(s, lightUI(th), I(1.35), I(4.1), I(5.57), I(2.35), { rx: I(0.22), a1: 0.95, a2: 0.88, bd }));
    if (bar(o)) G.brandBar(s, th, I(3.17), I(5.72), I(1.9), I(0.04), bar(o));
    else s.rect(I(3.17), I(5.72), I(1.9), I(0.04), { fill: s.lin([[0, th.pal.a1], [1, th.pal.a3]], 0, 0, 1, 0) });
    if (o.logo) logoImg(s, o.logo, I(4.135 - 1.2), I(4.75), I(2.4));
  } },
  // chapter first-page corner, 3.3 x 2.0 in at the top right of a white page
  corner: { W: I(3.3), H: I(2.0), async draw(s, th, comp, o) {
    const L = th.mode === 'dark' ? { ...th, mode: 'light', pal: { ...th.pal, base: 'FFFFFF' }, glass: { edge: 'D6DCE8', shadow: '1B2A5E', frost: ['FFFFFF', 'F3F6FC'] }, field: { ...th.field, dots: ['2F62C9', 0.12] } } : th;
    s.rect(0, 0, s.W, s.H, { fill: 'FFFFFF' });
    G.blob(s, s.W * 0.82, s.H * 0.2, s.W * 0.55, L.pal.a1, 0.3); G.blob(s, s.W * 0.45, s.H * 0.05, s.W * 0.35, L.pal.a3, 0.14); G.blob(s, s.W * 0.95, s.H * 0.85, s.W * 0.35, L.pal.a2, 0.16);
    G.rings(s, s.W, 0, 6, I(0.5), I(0.36), L.pal.a1, 0.14, 2);
    G.dots(s, L.field.dots[0], L.field.dots[1], 36);
    const bd = await G.backdrop(s, 14);
    s.group(() => G.glassLight(s, L, s.W * 0.45, s.H * 0.16, I(1.15), I(1.15), { rx: I(0.22), tint: L.pal.a1, tintOp: 0.1, a1: 0.6, a2: 0.35, bd }), { transform: `rotate(-12 ${s.W * 0.62} ${s.H * 0.45})` });
    G.glassLight(s, L, s.W * 0.66, s.H * 0.3, I(0.95), I(0.95), { rx: I(0.2), tint: L.pal.a3, tintOp: 0.08, a1: 0.75, a2: 0.5, bd });
    G.gem(s, s.W * 0.66 + I(0.27), s.H * 0.3 + I(0.27), I(0.41), L.pal.a1, (o.icons ?? [])[5] ?? 'MdAutoAwesome');
    s.rect(0, 0, s.W * 0.4, s.H, { fill: s.lin([[0, 'FFFFFF', 1], [1, 'FFFFFF', 0]], 0, 0, 1, 0) });
    s.rect(0, s.H * 0.6, s.W, s.H * 0.4, { fill: s.lin([[0, 'FFFFFF', 0], [1, 'FFFFFF', 1]]) });
  } },
  // body page header band 8.27 x 0.86 in (navy glass style headers; dark canvas strip in the theme colours)
  band: { W: I(8.27), H: I(0.86), async draw(s, th, comp, o) {
    const D = th.mode === 'dark' ? th : null;
    if (D) G.fieldDark(s, th, { ribbons: false, beams: false, ringAt: [0.95, 0.1] }); else { s.rect(0, 0, s.W, s.H, { fill: s.lin([[0, mix('FFFFFF', th.pal.a1, 0.08)], [1, 'FFFFFF']], 0, 0, 1, 0) }); G.blob(s, s.W * 0.9, s.H * 0.3, s.W * 0.25, th.pal.a1, 0.2); G.blob(s, s.W * 0.7, s.H, s.W * 0.18, th.pal.a3, 0.12); }
    s.rect(0, 0, s.W, s.H * 0.4, { fill: s.lin([[0, 'FFFFFF', D ? 0.08 : 0.4], [1, 'FFFFFF', 0]]) });
    if (bar(o)) G.brandBar(s, th, 0, s.H - 6, s.W, 6, bar(o)); else s.rect(0, s.H - 6, s.W, 6, { fill: s.lin([[0, th.pal.a1], [1, th.pal.a3]], 0, 0, 1, 0) });
  } },
  // full-page section opener: hero above, title glass below (text native)
  'opener-a4': { W: I(8.27), H: I(11.69), async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.92, 0.1], ribbonY: 0.5 });
    await hero(s, th, comp, { x: I(0.55), y: I(0.7), w: I(7.17), h: I(5.2) }, o);
    await ui(s, th, (bd) => G.glass(s, th, I(0.55), I(6.1), I(7.17), I(2.5), { rx: I(0.28), bd, accent: th.mode === 'dark' ? th.pal.a1 : th.doc.quote, glow: th.pal.a1, glowOp: 0.22 }));
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, I(0.95), I(7.25), p.num ?? '01', { size: I(0.62), color: th.mode === 'dark' ? th.text.accent : th.doc.num, font: 'Inter Display', weight: 200 });
    txt(s, th, I(2.05), I(6.85), (p.kicker ?? 'SECTION 01 · CONTEXT').toUpperCase(), { size: I(0.075), color: th.mode === 'dark' ? th.text.label : th.doc.num, w: 'b', ls: 3 });
    txt(s, th, I(2.05), I(7.32), p.title ?? 'Context and Actors', { size: I(0.24), color: t.title, w: 'b', font: 'Inter Display' });
    txt(s, th, I(2.05), I(7.75), wrap(p.sub ?? 'Who takes part, what each party does and where the flows run.', I(0.1), 'r', I(5.2)), { size: I(0.1), color: t.body, lh: I(0.15) });
  } },
  'slide-title': { W: 2667, H: 1500, async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.98, 0.45], ribbonY: 0.74, glowScale: 0.9, gx: (x) => 0.35 + x * 0.65 });
    if (th.mode !== 'dark') s.rect(0, 0, s.W * 0.55, s.H, { fill: s.lin([[0, th.pal.base, 0.96], [0.75, th.pal.base, 0.75], [1, th.pal.base, 0]], 0, 0, 1, 0) });
    await hero(s, th, comp, { x: s.W * 0.48, y: s.H * 0.1, w: s.W * 0.5, h: s.H * 0.82 }, o);
    s.rect(100, 300, 140, 8, { rx: 4, fill: s.lin([[0, th.pal.a1], [1, th.pal.a3]], 0, 0, 1, 0) });
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, 100, 260, (p.kicker ?? 'PLATFORM STRATEGY').toUpperCase(), { size: 30, color: th.mode === 'dark' ? th.text.accent : th.doc.num, w: 'b', ls: 5 });
    txt(s, th, 100, 460, wrap(p.title ?? 'One Platform for Every Partner', 112, 'b', 1250), { size: 112, color: t.title, w: 'b', font: 'Inter Display', lh: 124 });
    txt(s, th, 100, 760, wrap(p.sub ?? 'Architecture, flows and rollout plan', 44, 'r', 1150), { size: 44, color: t.body, lh: 58 });
  } },
  'slide-section': { W: 2667, H: 1500, async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.9, 0.2], ribbonY: 0.8, glowScale: 0.9 });
    await hero(s, th, comp, { x: s.W * 0.52, y: s.H * 0.14, w: s.W * 0.44, h: s.H * 0.74 }, o);
    await ui(s, th, (bd) => G.glass(s, th, 100, 420, 1180, 640, { rx: 48, bd, accent: th.pal.a1, glow: th.pal.a1, glowOp: 0.2 }));
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, 170, 700, p.num ?? '02', { size: 230, color: th.mode === 'dark' ? th.text.accent : th.doc.num, font: 'Inter Display', weight: 200 });
    txt(s, th, 520, 600, wrap(p.title ?? 'Platform Architecture', 84, 'b', 700), { size: 84, color: t.title, w: 'b', font: 'Inter Display', lh: 96 });
    txt(s, th, 520, 860, wrap(p.sub ?? 'Components, trust boundaries and the message path', 36, 'r', 700), { size: 36, color: t.body, lh: 48 });
  } },
  'slide-content': { W: 2667, H: 1500, async draw(s, th, comp, o) {
    G.field(s, th, { rings: th.mode === 'dark', ribbons: false, glowScale: 0.75, glows: th.field.glows.map(([x, y, r, c, a]) => [x, y, r, c, a * (th.mode === 'dark' ? 0.7 : 0.55)]) });
    s.rect(0, 0, s.W, 6, { fill: s.lin([[0, th.pal.a1], [0.6, th.pal.a2], [1, th.pal.a3]], 0, 0, 1, 0) });
    await ui(s, th, (bd) => { G.glass(s, th, 100, 380, 1180, 960, { rx: 40, bd }); G.glass(s, th, 1387, 380, 1180, 960, { rx: 40, bd }); });
    s.rect(100, 300, 2467, 3, { fill: th.mode === 'dark' ? 'FFFFFF' : th.doc.title1, op: 0.12 }); s.rect(100, 299, 240, 5, { fill: th.pal.a1 });
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, 100, 150, (p.kicker ?? 'ARCHITECTURE').toUpperCase(), { size: 28, color: th.mode === 'dark' ? th.text.accent : th.doc.num, w: 'b', ls: 5 });
    txt(s, th, 100, 245, p.title ?? 'Three layers, one trust model', { size: 64, color: t.title, w: 'b', font: 'Inter Display' });
  } },
  'poster-a4': { W: I(8.27), H: I(11.69), async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.5, 0.5], ribbonY: 0.66, glowScale: 1.1 });
    await hero(s, th, comp, { x: I(0.6), y: I(3.2), w: I(7.07), h: I(5.4) }, o);
    await ui(s, th, (bd) => G.glass(s, th, I(0.6), I(8.9), I(7.07), I(2.2), { rx: I(0.3), bd, accent: th.pal.a1 }));
    const p = o.preview; if (!p) return; const t = ink(th);
    txt(s, th, s.W / 2, I(1.2), (p.kicker ?? 'YOU ARE INVITED').toUpperCase(), { size: I(0.11), color: th.mode === 'dark' ? th.text.accent : th.doc.num, w: 'b', ls: 8, anchor: 'middle' });
    txt(s, th, s.W / 2, I(2.05), wrap(p.title ?? 'Innovation Day', I(0.52), 'b', I(7)), { size: I(0.52), color: t.title, w: 'b', anchor: 'middle', font: 'Inter Display', lh: I(0.6) });
    txt(s, th, I(1.0), I(9.6), p.sub ?? 'Saturday 12 December 2026  ·  10:00 AM', { size: I(0.16), color: t.title, w: 'b' });
    txt(s, th, I(1.0), I(10.05), p.meta ?? 'Main Auditorium, City Centre', { size: I(0.13), color: t.body });
  } },
  'social-portrait': { W: 1080, H: 1350, async draw(s, th, comp, o) { await social(s, th, comp, o, 0.36); } },
  'social-square': { W: 1080, H: 1080, async draw(s, th, comp, o) { await social(s, th, comp, o, 0.4); } },
  og: { W: 1200, H: 630, async draw(s, th, comp, o) { await wide(s, th, comp, o); } },
  'linkedin-banner': { W: 1584, H: 396, async draw(s, th, comp, o) { await wide(s, th, comp, o, true); } },
  'email-banner': { W: 1200, H: 360, async draw(s, th, comp, o) { await wide(s, th, comp, o, true); } },
  'video-title': { W: 1920, H: 1080, async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.98, 0.45], ribbonY: 0.74, glowScale: 0.9 });
    if (th.mode !== 'dark') s.rect(0, 0, s.W * 0.55, s.H, { fill: s.lin([[0, th.pal.base, 0.96], [0.75, th.pal.base, 0.7], [1, th.pal.base, 0]], 0, 0, 1, 0) });
    await hero(s, th, comp, { x: s.W * 0.47, y: s.H * 0.1, w: s.W * 0.5, h: s.H * 0.82 }, o);
    const p = o.preview; if (!p) return; const t = ink(th);
    const lines = wrap(p.title ?? 'Systems Decoded', 96, 'b', s.W * 0.47 - 150), y0 = 520 - (lines.length - 1) * 54;
    if (p.kicker) txt(s, th, 90, y0 - 110, p.kicker.toUpperCase(), { size: 30, color: th.mode === 'dark' ? th.text.accent : th.doc.num, w: 'b', ls: 6 });
    txt(s, th, 90, y0, lines, { size: 96, color: t.title, w: 'b', font: 'Inter Display', lh: 108 });
    txt(s, th, 90, y0 + (lines.length - 1) * 108 + 100, p.sub ?? 'Episode 1', { size: 40, color: t.body });
  } },
  certificate: { W: I(11.69), H: I(8.27), async draw(s, th, comp, o) {
    G.field(s, th, { ringAt: [0.5, 1.05], ribbonY: 0.85, rings: true });
    await ui(s, th, (bd) => {
      G.glass(s, th, I(0.45), I(0.45), I(10.79), I(7.37), { rx: I(0.32), bd, a1: th.mode === 'dark' ? undefined : 0.5, a2: th.mode === 'dark' ? undefined : 0.35 });
      G.glassLight(s, lightUI(th), I(1.0), I(1.0), I(9.69), I(6.27), { rx: I(0.22), bd, a1: 0.95, a2: 0.9 });
    });
    s.rect(I(1.12), I(1.12), I(9.45), I(6.03), { rx: I(0.16), stroke: th.pal.a1, sw: 3, sop: 0.35 });
    G.orb(s, s.W / 2, I(6.55), I(0.42), th.orb[0], { icon: 'MdWorkspacePremium' });
    const p = o.preview; if (!p) return;
    txt(s, th, s.W / 2, I(2.0), (p.kicker ?? 'CERTIFICATE OF EXCELLENCE').toUpperCase(), { size: I(0.13), color: th.doc.num, w: 'b', ls: 9, anchor: 'middle' });
    txt(s, th, s.W / 2, I(3.3), p.title ?? 'Recipient Name', { size: I(0.48), color: '1B2A5E', anchor: 'middle', font: 'Lora', w: 'i' });
    txt(s, th, s.W / 2, I(4.1), p.sub ?? 'For outstanding contribution to the programme', { size: I(0.15), color: '3D4656', anchor: 'middle' });
  } },
  swatch: { W: 900, H: 1240, async draw(s, th, comp, o) {
    G.field(s, th, th.mode === 'dark' ? { ringAt: [0.95, 0.08], ribbonY: 0.66 } : { fadeTop: 380, ringAt: [0.96, 0.42], ribbonY: 0.62, dotRegion: [0, 380, 900, 860] });
    await hero(s, th, comp, { x: 40, y: 440, w: 820, h: 600 }, o);
    await ui(s, th, (bd) => G.glassLight(s, lightUI(th), 40, 1080, 820, 120, { rx: 26, a1: 0.96, a2: 0.9, accent: th.doc.quote, bd }));
    const t = ink(th);
    s.text(60, 120, (th.mode === 'dark' ? 'DARK GLASS' : 'WHITE GLASS'), { font: 'Inter', size: 22, w: 'b', ls: 4, color: th.mode === 'dark' ? th.text.accent : th.doc.num });
    s.text(60, 205, th.name, { font: 'Inter Display', size: 76, w: 'b', color: t.title });
    s.text(60, 262, `Hero: ${comp}`, { font: 'Inter', size: 30, color: t.second, weight: 600 });
    wrap(th.mood, 24, 'r', 640).slice(0, 2).forEach((l, i) => s.text(60, 316 + i * 32, l, { font: 'Inter', size: 24, color: t.body }));
    [th.pal.a1, th.pal.a2, th.pal.a3, th.doc.title2, th.doc.head].forEach((c, i) => { s.circle(92 + i * 70, 1140, 22, { fill: c }); s.circle(92 + i * 70, 1140, 22, { stroke: 'FFFFFF', sw: 3 }); });
    s.text(840, 1150, th.id, { font: 'Inter', size: 22, color: '6B7385', anchor: 'end' });
  } },
};

async function social(s, th, comp, o, heroTop) {
  G.field(s, th, { ringAt: [0.9, 0.15], ribbonY: 0.7 });
  await hero(s, th, comp, { x: s.W * 0.06, y: s.H * heroTop, w: s.W * 0.88, h: s.H * 0.48 }, o);
  const p = o.preview; if (!p) return; const t = ink(th);
  txt(s, th, 80, 130, (p.kicker ?? 'SYSTEMS DECODED').toUpperCase(), { size: 26, color: th.mode === 'dark' ? th.text.accent : th.doc.num, w: 'b', ls: 5 });
  txt(s, th, 80, 230, wrap(p.title ?? 'How a request really travels', 78, 'b', 900), { size: 78, color: t.title, w: 'b', font: 'Inter Display', lh: 88 });
}
async function wide(s, th, comp, o, thin) {
  G.field(s, th, { ringAt: [0.95, 0.5], ribbonY: 0.7, glowScale: 0.7 });
  if (th.mode !== 'dark') s.rect(0, 0, s.W * 0.55, s.H, { fill: s.lin([[0, th.pal.base, 0.95], [1, th.pal.base, 0]], 0, 0, 1, 0) });
  await hero(s, th, comp, { x: s.W * (thin ? 0.6 : 0.52), y: s.H * 0.08, w: s.W * (thin ? 0.36 : 0.45), h: s.H * 0.84 }, o);
  const p = o.preview; if (!p) return; const t = ink(th);
  txt(s, th, s.W * 0.05, s.H * 0.52, wrap(p.title ?? 'Platform', s.H * 0.14, 'b', s.W * 0.5), { size: s.H * 0.14, color: t.title, w: 'b', font: 'Inter Display', lh: s.H * 0.16 });
}

async function render(surface, th, comp, o = {}) {
  const def = S[surface]; if (!def) throw new Error('unknown surface ' + surface + '; one of ' + Object.keys(S).join(', '));
  const s = new SVG(def.W, def.H);
  await def.draw(s, th, comp, { r: rng(hash(o.seed ?? th.id + comp + surface)), ...o });
  const out = o.out ?? `${surface}_${th.id}_${comp}.jpg`;
  let img = sharp(Buffer.from(s.toString()), { density: 72, limitInputPixels: false }).flatten({ background: '#' + (th.pal.base ?? 'FFFFFF') });
  if (o.grain !== false) { // fine grain, as in acrylic and aurora recipes: hides gradient banding, reads as real material
    const n = def.W * def.H; const buf = Buffer.alloc(n * 4); const R = rng(hash('grain' + surface));
    for (let i = 0; i < n; i++) { const v = R() < 0.5 ? 0 : 255; buf[i * 4] = buf[i * 4 + 1] = buf[i * 4 + 2] = v; buf[i * 4 + 3] = Math.floor(R() * (th.mode === 'dark' ? 9 : 6)); }
    img = sharp(await img.png().toBuffer()).composite([{ input: buf, raw: { width: def.W, height: def.H, channels: 4 } }]);
  }
  if (/\.png$/i.test(out)) await img.png({ compressionLevel: 9 }).toFile(out); else await img.jpeg({ quality: 90, chromaSubsampling: '4:2:0', mozjpeg: true }).toFile(out);
  return out;
}

module.exports = { render, SURFACES: S, I };
