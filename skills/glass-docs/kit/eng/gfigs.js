// White Glass: data-driven figure layouts (1600 px wide, palette PNG at scale 1.6)
// Layouts: journey (strips of step cards), roadmap (phased columns), placeholder. Flows and sequences: ../glass/engine/seq.js.
// Run: node gfigs.js samples   (renders the generic sample set into ../figs)
const path = require('path');
const { WG, G, tw, wrap, shade } = require('./wg');
const FIG = path.resolve(__dirname, '..', 'figs') + '/';

const K = { req: G.blue, conf: G.blue, ext: G.violet, value: G.green, item: G.orange, rec: '7A869E' };
const LEG = { req: 'Instruction', conf: 'Confirmation', ext: 'External movement', value: 'Value movement', item: 'Item movement', rec: 'Record visible to the observer' };
function legend(s, y, items, labels = {}, x0 = 34) {
  let x = x0; s.text(x, y + 9, 'KEY', { size: 26, w: 'b', color: G.muted, ls: 2 }); x += 74;
  for (const k of items) {
    const lab = labels[k] ?? LEG[k]; const dash = k === 'rec' ? '3 7' : k === 'conf' ? '10 8' : undefined;
    if (x + 66 + tw(lab, 26) > s.W - 20) { x = x0 + 74; y += 42; }
    s.arrow([[x, y], [x + 54, y]], { color: K[k], sw: 3.4, hs: 14, dash });
    s.text(x + 66, y + 9, lab, { size: 26, color: G.body });
    x += 66 + tw(lab, 26) + 40;
  }
  return y;
}
const arr = (s, pts, kind, o = {}) => s.arrow(pts, { color: K[kind] ?? kind, sw: o.sw ?? 3.6, dash: kind === 'rec' ? '3 8' : kind === 'conf' ? '10 8' : o.dash, glow: kind !== 'rec' && kind !== 'conf' && !o.dash, hs: 17, start: o.start, r: o.r });
const junction = (s, x, y, c = G.navy) => { s.circle(x, y, 9, { fill: 'FFFFFF' }); s.circle(x, y, 6, { fill: c }); };
const participants = (s) => s.text(34, 128, 'PARTICIPANTS', { size: 27, w: 'b', color: G.ink, ls: 1.2 });
const chipR = (s, xr, y, txt, color) => s.chip(xr - tw(txt, 26, 'b') - 28, y, txt, color); // right-aligned chip

// ---------- single-ledger flow: dir 'in' (fiat to reserve, then mint) or 'out' (burn, then fiat paid) ----------
function stepCard(s, x, y, w, h, o) {
  s.glass(x, y, w, h, { rx: 20, small: true, tint: o.color, tintOp: 0.05, accent: o.color });
  s.gem(x + 22, y + 30, 54, o.color, o.icon);
  let bx = x + w - 26; for (const b of [...o.badges].reverse()) { s.ob(bx, y + 34, b); bx -= b.length > 1 ? 50 : 46; }
  const tl = wrap(o.title, 29, 'b', w - 44); let ty = y + 124;
  tl.forEach((l) => { s.text(x + 22, ty, l, { size: 29, w: 'b', color: G.ink }); ty += 33; });
  ty += 6; wrap(o.text, 26, 'r', w - 44).forEach((l) => { s.text(x + 22, ty, l, { size: 26, color: G.body }); ty += 30; });
  let tx = x + 22; const tyy = y + h - 52;
  for (const a of o.tags) { const w2 = tw(a, 26, 'b') + 28; s.rect(tx, tyy, w2, 36, { rx: 18, fill: o.color, op: 0.12, stroke: o.color, sw: 1.4, sop: 0.5 }); s.text(tx + 14, tyy + 26, a, { size: 26, w: 'b', color: shade(o.color, -0.15) }); tx += w2 + 10; }
}
async function journey(o) {
  const W = 1600; const cw = 352, gap = 36, x0 = 50, ch = o.cardH ?? 360; const H = o.strips.length * (ch + 110) + 30;
  const s = new WG(W, H); s.field({ dots: true, glows: [[0.1, 0.15, 0.45, G.blueL, 0.15], [0.9, 0.3, 0.4, G.orange, 0.1], [0.15, 0.9, 0.4, G.greenL, 0.08], [0.85, 0.85, 0.45, G.orange, 0.09]] });
  o.strips.forEach((st, si) => {
    const y = 10 + si * (ch + 110);
    s.rect(x0, y + 10, 8, 40, { rx: 4, fill: st.color });
    s.text(x0 + 22, y + 40, st.title, { size: 30, w: 'b', color: G.ink, ls: 1.5 });
    if (st.end) s.text(W - 50, y + 40, st.end, { size: 26, w: 'b', color: G.orangeD, anchor: 'end' });
    st.cards.forEach((c, i) => {
      const x = x0 + i * (cw + gap); stepCard(s, x, y + 70, cw, ch, c);
      if (i < st.cards.length - 1) s.arrow([[x + cw + 4, y + 70 + ch / 2], [x + cw + gap - 4, y + 70 + ch / 2]], { color: G.blue, sw: 3.6, hs: 15 });
    });
  });
  return s.out(FIG + o.file);
}

async function roadmap(o) {
  const W = 1600, H = 820; const s = new WG(W, H); s.field({ dots: true });
  const cw = 480, gap = 40, x0 = 40, top = 150; const pc = [G.green, G.orange, G.blue];
  s.rect(x0 + 40, 92, W - 2 * x0 - 80, 10, { rx: 5, fill: s.lin([[0, G.green], [0.5, G.orange], [1, G.blue]], 0, 0, 1, 0) });
  o.cols.forEach((c, i) => {
    const color = pc[i]; const x = x0 + i * (cw + gap); const cxm = x + cw / 2;
    s.circle(cxm, 97, 34, { fill: 'FFFFFF', filter: 'gsh2' }); s.circle(cxm, 97, 28, { fill: s.lin([[0, shade(color, 0.25)], [1, shade(color, -0.15)]]) });
    s.circle(cxm, 86, 16, { fill: 'FFFFFF', op: 0.2 }); s.text(cxm, 107, String(i + 1), { size: 30, w: 'b', color: 'FFFFFF', anchor: 'middle' });
    s.glass(x, top, cw, 560, { rx: 22, tint: color, tintOp: 0.06, accent: color });
    s.gem(x + 26, top + 30, 58, color, c.icon);
    s.text(x + 100, top + 58, c.t.toUpperCase(), { size: 27, w: 'b', color: shade(color, -0.15), ls: 1.5 });
    wrap(c.h, 30, 'b', cw - 130).forEach((l, j) => s.text(x + 100, top + 92 + j * 33, l, { size: 30, w: 'b', color: G.ink }));
    let ty = top + 170; c.items.forEach((it) => { s.circle(x + 36, ty - 9, 6, { fill: color }); wrap(it, 27, 'r', cw - 80).forEach((l) => { s.text(x + 56, ty, l, { size: 27, color: G.body }); ty += 32; }); ty += 14; });
  });
  const bw = 2 * cw + gap; s.glass(x0, 730, bw, 70, { rx: 18, small: true, tint: G.navy, tintOp: 0.08 });
  s.gem(x0 + 18, 744, 42, G.navy, 'MdPolicy'); s.text(x0 + 76, 774, o.bands[0], { size: 27, w: 'b', color: G.deep });
  const x3 = x0 + 2 * (cw + gap); s.glass(x3, 730, cw, 70, { rx: 18, small: true, tint: G.blue, tintOp: 0.06 });
  s.gem(x3 + 18, 744, 42, G.blue, 'MdGavel'); s.text(x3 + 76, 774, o.bands[1], { size: 27, w: 'b', color: G.deep });
  return s.out(FIG + o.file);
}

async function placeholder(o = {}) {
  const W = 1600, H = o.h ?? 760; const s = new WG(W, H); s.field({ dots: true });
  s.glass(60, 50, W - 120, H - 100, { rx: 28, a1: 0.82, a2: 0.62 });
  s.rect(92, 82, W - 184, H - 164, { rx: 20, stroke: '9FB0D6', sw: 2.4, dash: '14 10' });
  s.gem(W / 2 - 50, H / 2 - 110, 100, G.blue, 'MdInsertPhoto');
  s.text(W / 2, H / 2 + 46, o.title ?? '[Figure]', { size: 40, w: 'b', color: G.deep, anchor: 'middle' });
  s.text(W / 2, H / 2 + 92, o.sub ?? 'White glass figure, 1600 px wide, placed at 5.75 in', { size: 27, color: G.muted, anchor: 'middle' });
  return s.out(FIG + (o.file ?? 'placeholder.png'));
}

// ================= generic sample set =================
// ================= generic sample set =================
const SAMPLES = {
  journey: () => journey({ file: 's_journey.png', strips: [
    { title: 'PARTNER ONBOARDING', color: G.blue, cards: [
      { badges: ['1'], icon: 'MdHandshake', color: G.blue, title: 'Agreement signed', text: 'Terms accepted and contacts named before any access is given', tags: ['Partner', 'Legal'] },
      { badges: ['2'], icon: 'MdVerifiedUser', color: G.blue, title: 'Identity verified', text: 'Checks run once and the result is reused by every team', tags: ['Operations'] },
      { badges: ['3'], icon: 'MdTune', color: G.blue, title: 'Limits configured', text: 'Order, volume and credit limits set for the partner category', tags: ['Operations'] },
      { badges: ['4'], icon: 'MdLink', color: G.green, title: 'Systems connected', text: 'Sandbox tested, production keys issued, monitoring switched on', tags: ['Technology'] },
    ] },
    { title: 'FIRST ORDER', color: G.orange, end: 'Next: settlement and reporting', cards: [
      { badges: ['1'], icon: 'MdShoppingCart', color: G.orangeD, title: 'Order placed', text: 'The customer orders through the partner channel', tags: ['Customer'] },
      { badges: ['2'], icon: 'MdFactCheck', color: G.orange, title: 'Order validated', text: 'Stock, limits and rules checked in one call', tags: ['Platform'] },
      { badges: ['3'], icon: 'MdLocalShipping', color: G.green, title: 'Order fulfilled', text: 'Dispatch confirmed and tracking shared with the customer', tags: ['Partner'] },
      { badges: ['4'], icon: 'MdTaskAlt', color: G.orangeD, title: 'Order closed', text: 'Delivery confirmed; the shared record updates for everyone', tags: ['Platform'] },
    ] },
  ] }),
  roadmap: () => roadmap({ file: 's_roadmap.png',
    cols: [
      { t: 'Phase 1', h: 'Foundation', icon: 'MdFoundation', items: ['Core platform deployed', 'First partners connected', 'Monitoring and support in place', 'UAT and production'] },
      { t: 'Phase 2', h: 'Scale', icon: 'MdLayers', items: ['More partners and regions', 'Self-service onboarding', 'Reporting for every stakeholder', 'UAT and production'] },
      { t: 'Future scope', h: 'New capabilities', icon: 'MdRocketLaunch', items: ['Automation and rules in code', 'Analytics and forecasting', 'New channels', 'Open APIs for third parties'] },
    ], bands: ['Pilot with a small partner group', 'After the pilot review'] }),
  placeholder: () => placeholder({ file: 'placeholder.png' }),
};
async function samples() { for (const [k, f] of Object.entries(SAMPLES)) { await f(); console.log('ok', k); } }

module.exports = { journey, roadmap, placeholder, legend, samples, SAMPLES };
if (require.main === module) (async () => {
  const a = process.argv.slice(2);
  if (a[0] === 'samples') return samples();
  for (const k of a) { await SAMPLES[k](); console.log('ok', k); }
})();
