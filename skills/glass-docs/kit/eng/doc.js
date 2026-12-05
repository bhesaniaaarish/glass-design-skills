// White Glass document assembly: cover, contents, chapter sections, back cover (docx-js 9)
// render({ id, meta, sections }) writes build/<id>/raw.docx and build/<id>/heads.json
const fs = require('fs');
const path = require('path');
const L = require('./cnlib');
const { D, T, tw, ex, TWX, floatImg, framed, header, footer, emptyHeader, emptyFooter, HEADS, NBS } = L;
const { Paragraph, TextRun, AlignmentType, LineRuleType, TabStopType, Tab, InternalHyperlink, LevelFormat, Table, TableRow, TableCell, WidthType, ShadingType, TableLayoutType, HeightRule } = D;
const ROOT = path.resolve(__dirname, '..') + '/';

const BRAND = require('./theme').brand;
const NOTICE = `Confidentiality: the contents are confidential${BRAND.name ? ' and proprietary to ' + BRAND.name : ''}. No part may be reproduced, shared or transmitted in any form or by any means without prior written permission. Contents are subject to change without notice and are provided without warranty of any kind. Product and company names may be trademarks of their respective owners.`;

const W = (t, o = {}) => new TextRun({ text: t, ...o });
const GC = require('./theme').cover;
function cover(m) {
  return [
    new Paragraph({ children: [floatImg(L.ART + (m.coverArt ?? 'cover.jpg'), 'jpg', 0, 0, 8.27, 11.69, 1), ...(L.LOGO ? [floatImg(L.LOGO, 'png', 0.72, 0.62, 2.2, 2.2 / L.LOGO_AR, 3, false)] : [])], spacing: ex(20) }),
    framed(0.74, 2.05, 6.9, 0.95, [W(m.title1, { size: 104, color: GC.title1 })], { line: tw(0.95), exact: true }),
    framed(0.76, 2.98, 6.9, 0.6, [W(m.title2, { size: 60, color: GC.title2 })], { line: tw(0.6), exact: true }),
    framed(0.78, 3.58, 6.9, 0.36, [W(m.subtitle, { size: 30, color: GC.subtitle })], { line: tw(0.36), exact: true }),
    framed(5.3, 10.18, 2.2, 0.3, [W(m.month, { size: 26, bold: true, color: GC.month })], { line: tw(0.3), exact: true }),
    framed(5.31, 10.48, 2.19, 0.27, [W(m.type, { size: 24, color: T.deep })], { line: tw(0.27), exact: true }),
    framed(5.32, 10.76, 2.18, 0.22, [W(`Confidential  ·  Version ${m.version}`, { size: 15, color: T.muted })], { line: tw(0.22), exact: true }),
    ...docControl(m),
  ];
}
// Document control on page 1: author and reviewers always shown on the cover (glass card at 0.62, 9.62 in)
function docControl(m) {
  const rev = Array.isArray(m.reviewers) ? m.reviewers.join(', ') : m.reviewers;
  const rows = [['Author', m.author ?? '[Author]'], ['Reviewed by', rev ?? '[Reviewers]'], ['Status', m.status ?? `Version ${m.version}`]];
  return [framed(0.86, 9.8, 3.9, 0.24, [W('DOCUMENT CONTROL', { size: 15, bold: true, color: T.blue, characterSpacing: 40 })], { line: tw(0.24), exact: true }),
    ...rows.map(([k, v], i) => framed(0.861 + i * 0.002, 10.1 + i * 0.27, 3.9, 0.26, [W(k, { size: 17, color: T.muted }), new TextRun({ children: [new Tab()], size: 17 }), W(v, { size: 17, bold: true, color: T.deep })], { line: tw(0.26), exact: true, tabs: [{ type: TabStopType.LEFT, position: tw(1.14) }] }))];
}
function contents(pm) {
  const out = [new Paragraph({ children: [], spacing: ex(tw(0.5)) })];
  for (const h of HEADS.filter((x) => x.level === 1)) {
    out.push(new Paragraph({ style: 'TOC1', tabStops: [{ type: TabStopType.LEFT, position: tw(0.62) }, { type: TabStopType.RIGHT, position: TWX }], spacing: { before: 0, after: 0, line: tw(0.42), lineRule: LineRuleType.EXACT },
      border: { bottom: { style: 'single', size: 4, color: T.rule, space: 4 } },
      children: [new InternalHyperlink({ anchor: h.id, children: [
        W(h.num ?? '', { size: 24, color: T.blue, bold: true }), new TextRun({ children: [new Tab()], size: 24 }),
        W(h.title, { size: 24, color: T.deep }), new TextRun({ children: [new Tab(), String(pm[h.id] ?? '')], size: 24, color: T.deep }),
      ] })] }));
  }
  return out;
}
function backCover(m) {
  return [
    new Paragraph({ children: [floatImg(L.ART + 'back.jpg', 'jpg', 0, 0, 8.27, 11.69, 1), ...(L.LOGO ? [floatImg(L.LOGO, 'png', 4.135 - 1.2, 4.75, 2.4, 2.4 / L.LOGO_AR, 3, false)] : [])], spacing: ex(20) }),
    new Paragraph({ alignment: AlignmentType.CENTER, children: [W(m.backLine, { size: 19, bold: true, color: T.deep })], spacing: { before: tw(5.92 - 0.5) - 20, after: 0, line: tw(0.28), lineRule: LineRuleType.EXACT } }),
    new Paragraph({ alignment: AlignmentType.CENTER, children: [W(m.copyright ?? (BRAND.copyright || 'Confidential'), { size: 16, color: T.muted })], spacing: { before: 0, after: 0, line: tw(0.26), lineRule: LineRuleType.EXACT } }),
  ];
}
const triBarSmall = () => new Table({ width: { size: tw(1.1), type: WidthType.DXA }, columnWidths: [tw(0.68), tw(0.22), tw(0.2)], layout: TableLayoutType.FIXED, borders: NBS,
  rows: [new TableRow({ height: { value: 58, rule: HeightRule.EXACT }, children: [[BRAND.bar[0], 0.68], [BRAND.bar[1], 0.22], [BRAND.bar[2], 0.2]].map(([c, w]) => new TableCell({ width: { size: tw(w), type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: c, color: 'auto' }, margins: { top: 0, bottom: 0, left: 0, right: 0 }, children: [new Paragraph({ children: [], spacing: ex(20) })] })) })] });

// sections: [{ build: () => children[], chapter: true|false }]
async function render({ id, meta, sections }) {
  const BD = ROOT + 'build/' + id + '/'; fs.mkdirSync(BD, { recursive: true });
  const pm = fs.existsSync(BD + 'pagemap.json') ? JSON.parse(fs.readFileSync(BD + 'pagemap.json')) : {};
  L.resetFig();
  const coverC = cover(meta);
  const built = sections.map((s) => ({ children: s.build(), chapter: s.chapter !== false }));
  const TOC = contents(pm);
  const A4 = { width: 11906, height: 16838 };
  const margin = { top: tw(1.25), right: tw(0.9), bottom: tw(0.95), left: tw(0.9), header: tw(0.35), footer: tw(0.4) };
  const flat = { top: tw(0.5), right: tw(0.7), bottom: tw(0.3), left: tw(0.7), header: 0, footer: 0 };
  const body = ({ children, chapter }) => (L.trimEnd(children), { properties: { page: { size: A4, margin }, titlePage: chapter }, headers: chapter ? { first: header(true), default: header(false) } : { default: header(false) }, footers: { first: footer(), default: footer() }, children });
  const tocTitle = [new Paragraph({ children: [W('Contents', { font: 'Calibri Light', size: 60, color: T.deep })], spacing: { before: 0, after: 150, line: 264, lineRule: LineRuleType.AUTO } }), triBarSmall()];
  const doc = new D.Document({
    creator: meta.creator ?? meta.author ?? BRAND.name ?? '', keywords: 'glass:' + require('./theme').id, title: meta.docTitle, description: meta.description ?? '',
    styles: {
      default: { document: { run: { font: 'Calibri', size: 21, color: T.body }, paragraph: { spacing: { after: 140, line: 288 } } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri Light', size: 60, color: T.deep }, paragraph: { outlineLevel: 0, keepNext: true, spacing: { before: 0, after: 150, line: 264 } } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 26, bold: true, color: T.deep }, paragraph: { outlineLevel: 1, keepNext: true, spacing: { before: 300, after: 130, line: 264 } } },
        { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 21, bold: true, color: T.ink }, paragraph: { outlineLevel: 2, keepNext: true, spacing: { before: 220, after: 70, line: 276 } } },
        { id: 'Caption', name: 'caption', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { size: 17, color: T.muted }, paragraph: { spacing: { before: 0, after: 260 } } },
        { id: 'TOC1', name: 'toc 1', basedOn: 'Normal', next: 'Normal', run: { size: 24, color: T.deep } },
      ],
    },
    numbering: { config: [
      { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 220 } }, run: { color: '2F62C9' } } }] },
      { reference: 'sub', levels: [{ level: 0, format: LevelFormat.BULLET, text: '·', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 700, hanging: 200 } }, run: { color: '2F62C9', bold: true } } }] },
      { reference: 'kbul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '·', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 200, hanging: 200 } }, run: { color: '2F62C9', bold: true } } }] },
      { reference: 'obul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 200, hanging: 200 } }, run: { color: 'EC7B25' } } }] },
      { reference: 'cbul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 200, hanging: 160 } }, run: { color: '2F62C9' } } }] },
      { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 400 } }, run: { bold: true, color: T.deep } } }] },
    ] },
    features: { updateFields: false },
    sections: [
      { properties: { page: { size: A4, margin: flat } }, headers: { default: emptyHeader() }, footers: { default: emptyFooter() }, children: coverC },
      { properties: { page: { size: A4, margin } }, headers: { default: header(false) }, footers: { default: footer() }, children: [...tocTitle, ...TOC] },
      ...built.map(body),
      { properties: { page: { size: A4, margin: flat } }, headers: { default: emptyHeader() }, footers: { default: emptyFooter() }, children: backCover(meta) },
    ],
  });
  const buf = await D.Packer.toBuffer(doc);
  fs.writeFileSync(BD + 'raw.docx', buf);
  fs.writeFileSync(BD + 'heads.json', JSON.stringify(HEADS.filter((h) => h.level === 1), null, 1));
  console.log('built', id, buf.length, 'heads', HEADS.length);
}

module.exports = { render, NOTICE };
