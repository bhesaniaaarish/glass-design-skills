// White Glass code card: specification samples as a VS Code Dark+ editor card in Word.
// codeBlock(title, code, { lang: 'xml' | 'json' | 'text', numbers: true, after })
//   title   the tab label, for example 'CreateOrder, client to gateway'
//   code    the sample; lines that start with # (or XML <!-- --> and JSON // comments) are comments
// Native Word text throughout (selectable, searchable, editable); nothing is an image.
// Comment writing rules: one line per sample naming the message, the sender and the receiver.
const { D, TWX, tw, NB, spacer } = require('./cnlib');
const { Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType, LineRuleType, TabStopType, TableLayoutType } = D;

const K = { // VS Code Dark+
  bg: '1E1E1E', bar: '252526', tab: '2D2D2D', gutter: '858585', text: 'D4D4D4', punct: '808080', tag: '569CD6', ns: '4EC9B0',
  attr: '9CDCFE', str: 'CE9178', num: 'B5CEA8', kw: '569CD6', comment: '6A9955', title: 'E7E7E7', chip: '9CDCFE', rule: '3C3C3C',
};
const FONT = 'Consolas'; const SZ = 17; // 8.5 pt
const r = (text, color, o = {}) => new TextRun({ text, color, font: FONT, size: SZ, italics: o.i, bold: o.b });

function xmlTokens(line, st) {
  const out = []; let s = line;
  if (/^\s*#/.test(s)) return [[s, K.comment, { i: true }]];
  while (s.length) {
    if (st.inComment) {
      const e = s.indexOf('-->'); if (e < 0) { out.push([s, K.comment, { i: true }]); return out; }
      out.push([s.slice(0, e + 3), K.comment, { i: true }]); s = s.slice(e + 3); st.inComment = false; continue;
    }
    if (st.inTag) {
      let m;
      if ((m = s.match(/^\s+/))) { out.push([m[0], K.text]); s = s.slice(m[0].length); continue; }
      if ((m = s.match(/^\/?>/))) { out.push([m[0], K.punct]); s = s.slice(m[0].length); st.inTag = false; continue; }
      if ((m = s.match(/^[\w:.\-]+/))) { out.push([m[0], K.attr]); s = s.slice(m[0].length); continue; }
      if ((m = s.match(/^=/))) { out.push([m[0], K.text]); s = s.slice(1); continue; }
      if ((m = s.match(/^("[^"]*"?|'[^']*'?)/))) { out.push([m[0], K.str]); s = s.slice(m[0].length); continue; }
      out.push([s[0], K.text]); s = s.slice(1); continue;
    }
    let m;
    if (s.startsWith('<!--')) { st.inComment = true; continue; }
    if ((m = s.match(/^<\/?/))) {
      out.push([m[0], K.punct]); s = s.slice(m[0].length);
      const t = s.match(/^([\w.\-]+:)?([\w.\-]+)/);
      if (t) { if (t[1]) out.push([t[1], K.ns]); out.push([t[2], K.tag]); s = s.slice(t[0].length); }
      st.inTag = true; continue;
    }
    const nx = s.indexOf('<'); const chunk = nx < 0 ? s : s.slice(0, nx);
    out.push([chunk, K.text]); s = s.slice(chunk.length);
  }
  return out;
}
function jsonTokens(line) {
  const out = []; let s = line; let m;
  if (/^\s*(#|\/\/)/.test(s)) return [[s, K.comment, { i: true }]];
  while (s.length) {
    if ((m = s.match(/^\s+/))) { out.push([m[0], K.text]); s = s.slice(m[0].length); continue; }
    if ((m = s.match(/^"(?:[^"\\]|\\.)*"/))) { const key = /^\s*:/.test(s.slice(m[0].length)); out.push([m[0], key ? K.attr : K.str]); s = s.slice(m[0].length); continue; }
    if ((m = s.match(/^-?\d+(\.\d+)?([eE][+-]?\d+)?/))) { out.push([m[0], K.num]); s = s.slice(m[0].length); continue; }
    if ((m = s.match(/^(true|false|null)\b/))) { out.push([m[0], K.kw]); s = s.slice(m[0].length); continue; }
    if ((m = s.match(/^\/\/.*/))) { out.push([m[0], K.comment, { i: true }]); s = ''; continue; }
    out.push([s[0], K.text]); s = s.slice(1);
  }
  return out;
}

function codeBlock(title, code, o = {}) {
  const lang = (o.lang ?? (code.trim().startsWith('{') || code.trim().startsWith('[') ? 'json' : 'xml')).toLowerCase();
  const lines = code.replace(/\t/g, '  ').replace(/\s+$/, '').split('\n');
  const numbers = o.numbers ?? true; const gw = String(lines.length).length;
  const gutterTw = numbers ? Math.round((gw + 2) * 0.55 * 8.5 * 20) : 0;
  const st = {};
  const paras = lines.map((ln, i) => {
    const toks = lang === 'json' ? jsonTokens(ln) : lang === 'xml' ? xmlTokens(ln, st) : (/^\s*#/.test(ln) ? [[ln, K.comment, { i: true }]] : [[ln, K.text]]);
    const kids = [];
    if (numbers) kids.push(r(String(i + 1).padStart(gw, ' ') + '  ', K.gutter));
    for (const [t, c, f] of toks) if (t) kids.push(r(t, c, f || {}));
    if (!ln.length) kids.push(r(' ', K.text));
    return new Paragraph({ children: kids, spacing: { before: 0, after: 0, line: 232, lineRule: LineRuleType.EXACT },
      indent: numbers ? { left: gutterTw, hanging: gutterTw } : undefined, keepLines: true, keepNext: i < lines.length - 1 && lines.length <= 40 });
  });
  const chipTxt = lang.toUpperCase();
  const bar = new Paragraph({
    children: [
      new TextRun({ text: '● ', color: 'EC7B25', size: 16, font: 'Calibri' }),
      new TextRun({ text: title, color: K.title, size: 17, font: 'Calibri', bold: true }),
      new TextRun({ text: '\t' + chipTxt, color: K.chip, size: 15, font: 'Calibri', bold: true, characterSpacing: 20 }),
    ],
    tabStops: [{ type: TabStopType.RIGHT, position: TWX - tw(0.5) }], spacing: { before: 0, after: 0 }, keepNext: true,
  });
  const edge = { style: BorderStyle.SINGLE, size: 6, color: K.rule };
  const table = new Table({
    width: { size: TWX, type: WidthType.DXA }, columnWidths: [TWX], layout: TableLayoutType.FIXED,
    borders: { top: edge, bottom: edge, left: edge, right: edge, insideHorizontal: NB, insideVertical: NB },
    rows: [
      new TableRow({ cantSplit: true, children: [new TableCell({ width: { size: TWX, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: K.bar, color: 'auto' }, margins: { top: 70, bottom: 70, left: tw(0.16), right: tw(0.16) },
        borders: { top: { style: BorderStyle.SINGLE, size: 18, color: '2F62C9' }, bottom: { style: BorderStyle.SINGLE, size: 4, color: K.rule }, left: NB, right: NB },
        children: [bar] })] }),
      new TableRow({ cantSplit: lines.length <= 40, children: [new TableCell({ width: { size: TWX, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: K.bg, color: 'auto' }, margins: { top: tw(0.1), bottom: tw(0.1), left: tw(0.16), right: tw(0.16) },
        borders: { top: NB, bottom: NB, left: NB, right: NB }, children: paras })] }),
    ],
  });
  return [table, spacer(o.after ?? 220)];
}

module.exports = { codeBlock, K };
