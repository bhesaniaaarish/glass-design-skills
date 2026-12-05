// Generates the sanctioned BRD/TSD skeleton DOCX. Run once; the output goes
// through the full delivery pipeline (house style -> pack -> sanitize ->
// validate) and the sanitized file is the bundled skeleton. Section order is
// the tech-doc-author fixed reading order.
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
  TableCell, WidthType, AlignmentType, TableOfContents, PageBreak, Footer,
  Header, PageNumber, BorderStyle,
} = require("docx");

const P = (t, opts = {}) => new Paragraph({ children: [new TextRun({ text: t, ...opts.run })], ...opts.para });
const H = (t, lvl) => new Paragraph({ text: t, heading: lvl });

function cell(t, w, bold = false, shade = null) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: shade ? { type: "clear", fill: shade } : undefined,
    children: [new Paragraph({ children: [new TextRun({ text: t, bold, size: 18 })] })],
  });
}

function table(headers, rows, widths) {
  return new Table({
    columnWidths: widths,
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    rows: [
      new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, widths[i], true, "D9E2F3")) }),
      ...rows.map(r => new TableRow({ children: r.map((c, i) => cell(c, widths[i])) })),
    ],
  });
}

const fieldTable = table(
  ["Name", "Type", "Length", "Format", "M/O/C", "Validation", "Source"],
  [["orderId", "String", "35", "Alphanumeric", "M",
    "Unique per client; echoed in OrderAccepted; single use", "Proposed"],
   ["[field]", "[type]", "[len]", "[format]", "[M/O/C]", "[validation]", "[Existing | Standard | Proposed]"]],
  [1500, 900, 800, 1100, 800, 3000, 1260]
);

const changelog = table(
  ["Version", "Date", "Sections", "Change summary", "Author"],
  [["V1.0", "[DD Mon YYYY]", "All", "Initial draft", "[author]"]],
  [900, 1300, 1200, 4500, 1460]
);

const errorTable = table(
  ["Response code", "Description", "Actor raising", "Handling"],
  [["[code]", "[description]", "[actor]", "[retry | terminal | manual]"]],
  [1400, 3200, 1800, 2960]
);

const apiSubsections = (n) => [
  H(`7.${n} [API name: Req.../Resp...]`, HeadingLevel.HEADING_2),
  H(`7.${n}.1 Message structure`, HeadingLevel.HEADING_3),
  P("[Direction, transport, per-hop encryption, message envelope.]"),
  H(`7.${n}.2 Business rules`, HeadingLevel.HEADING_3),
  P("[Numbered rules. BR-01: ...]"),
  H(`7.${n}.3 Field table`, HeadingLevel.HEADING_3),
  fieldTable,
  H(`7.${n}.4 Error handling and response codes`, HeadingLevel.HEADING_3),
  errorTable,
  H(`7.${n}.5 Sample payload`, HeadingLevel.HEADING_3),
  P("[Valid XML or JSON that parses. V3 schema sample.]"),
  H(`7.${n}.6 Reconciliation`, HeadingLevel.HEADING_3),
  P("[Recon trigger, matching keys, cut-off, exception queue.]"),
];

const doc = new Document({
  features: { updateFields: true },
  styles: { default: { document: { run: { font: "Calibri", size: 22 } } } },
  sections: [{
    properties: {},
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          children: [new TextRun({ text: "[Document Title] | [VX.Y] | [DD Mon YYYY]", size: 16, color: "595959" })],
        })],
      }),
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({ text: "Page ", size: 16, color: "595959" }),
            new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "595959" }),
            new TextRun({ text: " of ", size: 16, color: "595959" }),
            new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: "595959" }),
          ],
        })],
      }),
    },
    children: [
      // Cover
      P(""), P(""), P(""),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "[Document Title]", size: 56, bold: true, color: "1F3864" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "[Technical Solution Document | Business Requirements Document]", size: 28, color: "595959" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Version [X.Y] | [DD Month YYYY]", size: 24 })] }),
      new Paragraph({ children: [new PageBreak()] }),
      // Version control
      H("Version Control", HeadingLevel.HEADING_1),
      changelog,
      P(""),
      new Paragraph({ children: [new PageBreak()] }),
      // TOC
      H("Table of Contents", HeadingLevel.HEADING_1),
      new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-3" }),
      new Paragraph({ children: [new PageBreak()] }),
      // Fixed reading order
      H("1. Background", HeadingLevel.HEADING_1),
      P("[Context, mandate, prior versions superseded, scope boundary.]"),
      H("2. End to End Solution Summary", HeadingLevel.HEADING_1),
      P("[One page. Actors, rails, what changes, what stays.]"),
      H("3. Step by Step Flow", HeadingLevel.HEADING_1),
      P("[Numbered steps matching the sequence diagram exactly; diagram step count equals written step count.]"),
      P("[Sequence diagram image placeholder: generate with ooxml-surgeon/scripts/seq_diagram.py from a JSON flow spec.]"),
      H("4. Actors and Business Rules", HeadingLevel.HEADING_1),
      P("[Actor table, then numbered business rules per actor.]"),
      H("5. Field Linkage", HeadingLevel.HEADING_1),
      P("[Cross-message field propagation: origin message, carried by, consumed by.]"),
      H("6. API Catalog", HeadingLevel.HEADING_1),
      P("[Table: API | Direction | Initiator | Responder | Purpose | Section ref.]"),
      H("7. API Specifications", HeadingLevel.HEADING_1),
      ...apiSubsections(1),
      H("8. Functional Requirements", HeadingLevel.HEADING_1),
      P("FR-01: [Actor] shall [action] on [trigger] within [SLA]."),
      H("9. Assumptions", HeadingLevel.HEADING_1),
      P("AS-01: [assumption]."),
      H("10. Open Items", HeadingLevel.HEADING_1),
      P("OI-01: [open item, owner, target date]."),
      H("11. Configurables", HeadingLevel.HEADING_1),
      table(["Parameter", "Default", "Owner", "Change process"],
            [["[param]", "[value]", "[owner]", "[process]"]],
            [2200, 1600, 1800, 3760]),
    ],
  }],
});

Packer.toBuffer(doc).then(b => { fs.writeFileSync("skeleton_raw.docx", b); console.log("skeleton_raw.docx written"); });
