// White Glass: Word helpers (docx-js 9). Paths resolve from this folder: ../art, ../figs; logo from the brand pack
const fs = require('fs');
const D = require(((p) => { try { return require.resolve(p); } catch (e) { return '/opt/npm-tools/node_modules/' + p; } })('docx'));
const {
  Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, ShadingType,
  HorizontalPositionRelativeFrom, VerticalPositionRelativeFrom, TextWrappingType, Bookmark, VerticalAlign, HeightRule,
  LineRuleType, TabStopType, Tab, TableLayoutType, PageNumber, FrameAnchorType,
} = D;

const IN = 1440, EMU = 914400, PX = 96;
const ROOT = require('path').resolve(__dirname, '..') + '/';
const ART = ROOT + 'art/', FIG = ROOT + 'figs/', AS = ROOT + 'assets/';
const TW = 6.47; const TWX = Math.round(TW * IN); // text width
const T = { ink: '17213A', body: '3D4656', muted: '6B7385', navy: '263779', deep: '1B2A5E', blue: '2F62C9', orange: 'EC7B25', orangeD: 'B35A13', green: '188644', rule: 'DCE3F0', zebra: 'F7F9FD', head: 'E9EEF8', key: 'F1F4F9', obs: 'E8F0FD' };
{ const G = require('./theme').docx; for (const k of ['head', 'zebra', 'key', 'obs', 'orange', 'orangeD']) T[k] = G[k]; T.blue = G.num; T.rule2 = G.rule; }
const HEADS = []; let figN = 0, bmN = 0;
const tw = (i) => Math.round(i * IN);
const NB = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const NBS = { top: NB, bottom: NB, left: NB, right: NB, insideHorizontal: NB, insideVertical: NB };
const ex = (tw2) => ({ before: 0, after: 0, line: tw2, lineRule: LineRuleType.EXACT });

function badgeRun(l, pt = 9.5) {
  const f = ART + `badges/b_${l}.png`; if (!fs.existsSync(f)) throw new Error('badge ' + l);
  const h = pt / 72 * 1.18; const w = l.length > 1 ? h * 92 / 64 : h;
  return new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: w * PX, height: h * PX } });
}
// inline markup: **bold**, {badge}
function runs(text, o = {}) {
  const out = []; const re = /(\*\*[^*]+\*\*|\{[0-9A-Za-z]{1,2}\})/g; let last = 0; let m;
  const base = { size: o.size, color: o.color, font: o.font, italics: o.italics, bold: o.bold, characterSpacing: o.cs };
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ ...base, text: text.slice(last, m.index) }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ ...base, text: t.slice(2, -2), bold: true, color: o.boldColor ?? T.ink }));
    else out.push(badgeRun(t.slice(1, -1), (o.size ?? 21) / 2));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ ...base, text: text.slice(last) }));
  return out;
}
const sp = (o, d) => ({ before: o.before ?? d.before ?? 0, after: o.after ?? d.after ?? 140, line: o.line ?? d.line ?? 288, lineRule: LineRuleType.AUTO });
function P(text, o = {}) { return new Paragraph({ children: runs(text, o), alignment: o.align, spacing: sp(o, {}), indent: o.indent, keepNext: o.keepNext, keepLines: o.keepLines }); }
function bullets(items, o = {}) { return items.map((t) => new Paragraph({ children: runs(t, { size: o.size }), numbering: { reference: o.ref ?? 'bul', level: o.level ?? 0 }, spacing: { before: 0, after: o.after ?? 70, line: 276, lineRule: LineRuleType.AUTO }, keepLines: true, keepNext: o.keepNext })); }
let numInst = 0;
function numbered(items, o = {}) { // Swiss-style numbered list with bold lead; restarts per list
  numInst += 1; const inst = numInst;
  const out = [];
  items.forEach((it, i) => {
    const t = typeof it === 'string' ? it : it.t;
    out.push(new Paragraph({ children: runs(t), numbering: { reference: 'num', level: 0, instance: inst }, spacing: { before: 0, after: 110, line: 288, lineRule: LineRuleType.AUTO }, keepLines: true, keepNext: o.keepNext }));
    if (typeof it === 'object' && it.sub) out.push(...bullets(it.sub, { ref: 'sub', after: 40 }), new Paragraph({ children: [], spacing: ex(60) }));
  });
  return out;
}
function bm() { return 'h' + (++bmN).toString().padStart(3, '0'); }

function triBar() {
  const BAR = require('./theme').brand.bar; const cells = [[BAR[0], 0.68], [BAR[1], 0.22], [BAR[2], 0.2]];
  return new Table({ width: { size: tw(1.1), type: WidthType.DXA }, columnWidths: cells.map(([, w]) => tw(w)), layout: TableLayoutType.FIXED, borders: NBS,
    rows: [new TableRow({ height: { value: 58, rule: HeightRule.EXACT }, children: cells.map(([c, w]) => new TableCell({ width: { size: tw(w), type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: c, color: 'auto' }, margins: { top: 0, bottom: 0, left: 0, right: 0 }, borders: { top: NB, bottom: NB, left: NB, right: NB }, children: [new Paragraph({ children: [], spacing: ex(20) })] })) })] });
}
// chapter heading (new page)
function H1(num, title, o = {}) {
  const id = bm(); HEADS.push({ id, level: 1, num, title });
  const kids = [];
  if (num) kids.push(new TextRun({ text: num, font: 'Calibri Light', size: 60, color: T.blue }), new TextRun({ children: [new Tab()], size: 60 }));
  kids.push(new TextRun({ text: title, font: 'Calibri Light', size: 60, color: T.deep }));
  return [new Paragraph({ style: 'Heading1', pageBreakBefore: o.pageBreak === true, keepNext: true, tabStops: [{ type: TabStopType.LEFT, position: tw(0.62) }], children: [new Bookmark({ id, children: kids })], spacing: { before: 0, after: 150, line: 264, lineRule: LineRuleType.AUTO } }),
    triBar(), new Paragraph({ children: [], spacing: ex(o.gap ?? 420) })];
}
function H2(num, title, o = {}) {
  const id = bm(); HEADS.push({ id, level: 2, num, title });
  const kids = [];
  if (num) kids.push(new TextRun({ text: num, bold: true, size: 26, color: T.blue }), new TextRun({ children: [new Tab()], size: 26 }));
  kids.push(new TextRun({ text: title, bold: true, size: 26, color: T.deep }));
  return new Paragraph({ style: 'Heading2', keepNext: true, pageBreakBefore: o.pageBreak, tabStops: [{ type: TabStopType.LEFT, position: tw(0.62) }], children: [new Bookmark({ id, children: kids })], spacing: { before: o.before ?? 240, after: 110, line: 264, lineRule: LineRuleType.AUTO } });
}
function H3(title, o = {}) {
  return new Paragraph({ style: 'Heading3', keepNext: true, children: [new TextRun({ text: title, bold: true, size: 21, color: T.ink })], spacing: { before: o.before ?? 220, after: 70, line: 276, lineRule: LineRuleType.AUTO } });
}

// table cell content
function cellParas(content, o = {}) {
  const size = o.size ?? 18; const arr = Array.isArray(content) ? content : String(content).split('\n');
  return arr.map((line) => {
    if (line.startsWith('• ')) return new Paragraph({ children: runs(line.slice(2), { size, color: o.color }), numbering: { reference: 'cbul', level: 0 }, keepNext: o.keepNext, spacing: { before: 0, after: 30, line: 252, lineRule: LineRuleType.AUTO } });
    return new Paragraph({ children: runs(line, { size, color: o.color, bold: o.bold, font: o.font, boldColor: o.boldColor }), alignment: o.align, keepNext: o.keepNext, spacing: { before: 0, after: 40, line: 252, lineRule: LineRuleType.AUTO } });
  });
}
function scale(cols) { const t = cols.reduce((a, b) => a + b, 0); return cols.map((c) => Math.round((c / t) * TWX)); }
function table(cols, head, rows, o = {}) {
  const w = scale(cols); const size = o.size ?? 18;
  const hdr = head ? [new TableRow({ tableHeader: true, cantSplit: true, children: head.map((h, i) => new TableCell({
    width: { size: w[i], type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: T.head, color: 'auto' }, verticalAlign: VerticalAlign.CENTER, margins: { top: 80, bottom: 80, left: 110, right: 110 },
    borders: { top: { style: BorderStyle.SINGLE, size: 12, color: T.rule2 ?? T.blue }, bottom: { style: BorderStyle.SINGLE, size: 4, color: 'B9C6E3' }, left: NB, right: NB },
    children: cellParas(h, { keepNext: o.keep, size, color: T.deep, bold: true, boldColor: T.deep }),
  })) })] : [];
  const body = rows.map((r, ri) => new TableRow({ cantSplit: true, children: r.map((c, i) => {
    const first = (i === 0 && o.firstBold) || (o.boldCols ?? []).includes(i); const mono = (o.mono ?? []).includes(i);
    return new TableCell({ width: { size: w[i], type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: ri % 2 ? T.zebra : 'FFFFFF', color: 'auto' }, verticalAlign: VerticalAlign.TOP, margins: { top: 60, bottom: 60, left: 110, right: 110 },
      borders: { top: NB, left: NB, right: NB, bottom: { style: BorderStyle.SINGLE, size: 4, color: T.rule } },
      children: cellParas(c, { keepNext: o.keep && ri < rows.length - 1, size: mono ? size - 1 : size, bold: first, font: mono ? 'Consolas' : undefined, color: first ? T.ink : T.body, boldColor: first ? (o.firstColor ?? T.ink) : T.ink }) });
  }) }));
  return [new Table({ width: { size: TWX, type: WidthType.DXA }, columnWidths: w, layout: TableLayoutType.FIXED, rows: [...hdr, ...body], borders: NBS }), spacer(o.after ?? 200)];
}
const SPACERS = new WeakSet();
function spacer(t = 120) { const p = new Paragraph({ children: [], spacing: { before: 0, after: 0, line: Math.max(t, 20), lineRule: LineRuleType.EXACT } }); SPACERS.add(p); return p; }
function trimEnd(arr) { while (arr.length && SPACERS.has(arr[arr.length - 1])) arr.pop(); return arr; }

// Key Message / Key Observations / Key Attributes boxes
function keyBox(title, lines, o = {}) {
  const fill = o.fill ?? T.key;
  const kids = [new Paragraph({ children: [new TextRun({ text: title, size: 26, color: T.deep })], spacing: { before: 0, after: 120 }, keepNext: true })];
  for (const l of (Array.isArray(lines) ? lines : [lines])) {
    if (l.startsWith('• ')) kids.push(new Paragraph({ children: runs(l.slice(2), { size: 20 }), numbering: { reference: 'kbul', level: 0 }, spacing: { before: 0, after: 70, line: 276, lineRule: LineRuleType.AUTO } }));
    else kids.push(new Paragraph({ children: runs(l, { size: 20, color: T.ink }), spacing: { before: 0, after: 110, line: 288, lineRule: LineRuleType.AUTO } }));
  }
  return [new Table({ width: { size: TWX, type: WidthType.DXA }, columnWidths: [TWX], layout: TableLayoutType.FIXED, borders: NBS,
    rows: [new TableRow({ cantSplit: true, children: [new TableCell({ width: { size: TWX, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill, color: 'auto' }, margins: { top: tw(0.16), bottom: tw(0.09), left: tw(0.26), right: tw(0.26) }, borders: { top: NB, bottom: NB, left: NB, right: NB }, children: kids })] })] }), spacer(o.after ?? 240)];
}
// step card with two labelled columns (labels: o.left, o.right)
function stepCard(title, off, on, o = {}) {
  const half = Math.round(TWX / 2);
  const cell = (label, items) => new TableCell({ width: { size: half, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: T.key, color: 'auto' }, margins: { top: 30, bottom: tw(0.09), left: tw(0.22), right: tw(0.18) }, borders: { top: NB, bottom: NB, left: NB, right: NB },
    children: (Array.isArray(items) ? items : [items]).map((t, i) => new Paragraph({ children: [new TextRun({ text: i === 0 ? label + ': ' : '', bold: true, size: 19, color: T.ink }), ...runs(t, { size: 19 })], numbering: { reference: 'obul', level: 0 }, spacing: { before: 0, after: 50, line: 264, lineRule: LineRuleType.AUTO } })) });
  return [new Table({ width: { size: TWX, type: WidthType.DXA }, columnWidths: [half, TWX - half], layout: TableLayoutType.FIXED, borders: NBS,
    rows: [
      new TableRow({ cantSplit: true, children: [new TableCell({ columnSpan: 2, width: { size: TWX, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: T.key, color: 'auto' }, margins: { top: tw(0.1), bottom: 40, left: tw(0.22), right: tw(0.22) }, borders: { top: NB, bottom: NB, left: NB, right: NB }, children: [new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, children: [new TextRun({ text: title, size: 22, color: T.deep, bold: true })], spacing: { before: 0, after: 0 } })] })] }),
      new TableRow({ cantSplit: true, children: [cell(o.left ?? 'Before', off), cell(o.right ?? 'After', on)] }),
    ] }), spacer(o.after ?? 100)];
}
// pull quote beside body text
function quoteBlock(quote, paras) {
  const qw = tw(2.15), bw = TWX - qw;
  const q = new TableCell({ width: { size: qw, type: WidthType.DXA }, margins: { top: tw(0.05), bottom: 0, left: 0, right: tw(0.3) }, borders: { top: NB, bottom: NB, left: NB, right: NB }, verticalAlign: VerticalAlign.TOP,
    children: [new Paragraph({ children: [new TextRun({ text: '“', font: 'Calibri Light', size: 64, color: T.orange })], spacing: ex(tw(0.36)) }), new Paragraph({ children: [new TextRun({ text: quote, font: 'Calibri Light', size: 27, color: T.orangeD })], spacing: { before: 0, after: 0, line: 300, lineRule: LineRuleType.AUTO } })] });
  const b = new TableCell({ width: { size: bw, type: WidthType.DXA }, margins: { top: 0, bottom: 0, left: 0, right: 0 }, borders: { top: NB, bottom: NB, left: NB, right: NB }, children: paras.map((t) => P(t)) });
  return [new Table({ width: { size: TWX, type: WidthType.DXA }, columnWidths: [qw, bw], layout: TableLayoutType.FIXED, borders: NBS, rows: [new TableRow({ cantSplit: true, children: [q, b] })] }), spacer(120)];
}
function figure(file, caption, o = {}) {
  const [pw, ph] = require('child_process').execFileSync('identify', ['-format', '%w %h', FIG + file]).toString().split(' ').map(Number);
  let wIn = o.width ?? TW; let hIn = (wIn * ph) / pw;
  if (o.maxH && hIn > o.maxH) { hIn = o.maxH; wIn = (hIn * pw) / ph; }
  figN += 1;
  return [
    new Paragraph({ children: [new ImageRun({ type: 'png', data: fs.readFileSync(FIG + file), transformation: { width: wIn * PX, height: hIn * PX } })], alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: o.before ?? 160, after: 90, line: 240, lineRule: LineRuleType.AUTO } }),
    new Paragraph({ style: 'Caption', children: [new TextRun({ text: `Figure ${figN}: `, bold: true, size: 17, color: T.deep }), new TextRun({ text: caption, size: 17, color: T.muted })], spacing: { before: 0, after: o.after ?? 260 } }),
  ];
}
function floatImg(file, type, xIn, yIn, wIn, hIn, z = 1, behind = true) {
  return new ImageRun({ type, data: fs.readFileSync(file), transformation: { width: wIn * PX, height: hIn * PX },
    floating: { horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: Math.round(xIn * EMU) }, verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: Math.round(yIn * EMU) }, behindDocument: behind, allowOverlap: true, lockAnchor: true, layoutInCell: true, wrap: { type: TextWrappingType.NONE }, zIndex: z } });
}
// framed text on cover and back cover
function framed(xIn, yIn, wIn, hIn, children, o = {}) {
  return new Paragraph({ frame: { type: 'absolute', position: { x: tw(xIn), y: tw(yIn) }, width: tw(wIn), height: tw(hIn), anchor: { horizontal: FrameAnchorType.PAGE, vertical: FrameAnchorType.PAGE }, rule: HeightRule.EXACT }, alignment: o.align, children, tabStops: o.tabs, spacing: { before: 0, after: 0, line: o.line ?? 240, lineRule: o.exact ? LineRuleType.EXACT : LineRuleType.AUTO } });
}
const BR = require('./theme').brand; const LOGO = BR.logo; const LOGO_AR = BR.logoAR;

function header(chapter) {
  const kids = LOGO ? [floatImg(LOGO, 'png', 0.9, 0.36, 1.25, 1.25 / LOGO_AR, 3, false)] : [];
  if (chapter) kids.unshift(floatImg(ART + 'corner.jpg', 'jpg', 8.27 - 3.3, 0, 3.3, 2.0, 1));
  return new D.Header({ children: [new Paragraph({ children: kids, spacing: ex(20) })] });
}
function footer() {
  const bar = new Table({ width: { size: TWX, type: WidthType.DXA }, columnWidths: scale([62, 20, 18]), layout: TableLayoutType.FIXED, borders: NBS,
    rows: [new TableRow({ height: { value: 30, rule: HeightRule.EXACT }, children: [[BR.bar[0], 62], [BR.bar[1], 20], [BR.bar[2], 18]].map(([c], i) => new TableCell({ width: { size: scale([62, 20, 18])[i], type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: c, color: 'auto' }, margins: { top: 0, bottom: 0, left: 0, right: 0 }, children: [new Paragraph({ children: [], spacing: ex(20) })] })) })] });
  const txt = new Paragraph({ tabStops: [{ type: TabStopType.CENTER, position: Math.round(TWX / 2) }, { type: TabStopType.RIGHT, position: TWX }], spacing: { before: 90, after: 0 },
    children: [new TextRun({ text: 'Confidential', bold: true, size: 16, color: T.navy }), new TextRun({ children: [new Tab(), BR.footer], size: 16, color: T.muted }), new TextRun({ children: [new Tab(), 'Page ', PageNumber.CURRENT, ' of ', PageNumber.TOTAL_PAGES], size: 16, color: T.muted })] });
  return new D.Footer({ children: [bar, txt] });
}
function emptyHeader() { return new D.Header({ children: [new Paragraph({ children: [] })] }); }
function emptyFooter() { return new D.Footer({ children: [new Paragraph({ children: [] })] }); }

module.exports = { trimEnd, D, IN, PX, TW, TWX, T, HEADS, tw, ex, NB, NBS, runs, P, bullets, numbered, H1, H2, H3, table, spacer, keyBox, stepCard, quoteBlock, figure, floatImg, framed, header, footer, emptyHeader, emptyFooter, ART, FIG, LOGO, LOGO_AR, badgeRun, cellParas, scale, resetFig: () => { figN = 0; bmN = 0; numInst = 0; HEADS.length = 0; } };
