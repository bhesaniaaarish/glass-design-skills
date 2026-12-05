// White Glass: blank Word template (placeholders in square brackets)
const L = require('./cnlib');
const { T, P, bullets, numbered, H1, H2, H3, table, keyBox, stepCard, quoteBlock, figure, D } = L;
const { Paragraph, TextRun, LineRuleType } = D;
const { render, NOTICE } = require('./doc');

const meta = {
  title1: '[Document Title]', title2: '[Second Line]', subtitle: '[Document Type] for [Audience]',
  month: '[Month Year]', author: '[Author]', reviewers: '[Reviewer], [Reviewer]', status: '[Draft for review]', type: '[Document Type]', version: '[0.1]',
  backLine: '[Document Type]  ·  [Document Title]', docTitle: '[Document Title]', description: 'White Glass blank template',
};

const exec = () => [
  ...H1('', 'Executive Summary', { gap: 300 }),
  P('[Context: the market, the participants and the gap the model closes.]'),
  P('[Model: what is proposed, who takes part and how each flow runs.]'),
  P('[Flows: the flows that carry the model, in one sentence each.]'),
  P('[Outcome: the benefits for participants and the regulator, and the path to a pilot.]'),
];

const ch1 = () => [
  ...H1('1', '[Chapter One Title]'),
  P('[Opening paragraph of the chapter.]'),
  ...quoteBlock('[Pull quote: one sentence that carries the central idea of the chapter.]', [
    '[Paragraph beside the pull quote.]',
    '[Second paragraph beside the pull quote.]',
  ]),
  P('[Body paragraph with a **bold term** where a definition is introduced.]'),
  H2('1.1', '[Section Title]'),
  P('[Body paragraph.]'),
  ...numbered([
    '**[Lead]:** [Principle or step text.]',
    '**[Lead]:** [Principle or step text.]',
    '**[Lead]:** [Principle or step text.]',
  ]),
  H3('[Sub-heading]'),
  ...bullets(['[Bullet point.]', '[Bullet point.]', '[Bullet point.]']),
  new Paragraph({ children: [], spacing: { before: 0, after: 100 } }),
  ...table([1.6, 2.6, 2.57], ['[Column]', '[Column]', '[Column]'], [
    ['[Row label]', '[Text]', '[Text]'],
    ['[Row label]', '[Text]', '[Text]'],
    ['[Row label]', '[Text]', '[Text]'],
  ], { firstBold: true }),
  ...keyBox('Key Message', ['• [Key point.]', '• [Key point.]', '• [Key point.]']),
];

const ch2 = () => [
  ...H1('2', '[Chapter Two Title]'),
  H2('2.1', '[Flow Title]', { before: 0 }),
  ...figure('placeholder.png', '[Caption: what the flow shows]', { width: 5.75, before: 60 }),
  ...numbered([
    '**[Lead]:** [Step text, with the step badge from the figure] {1}',
    '**[Lead]:** [Step text] {2}',
    '**[Lead]:** [Step text] {3a} [and] {3b}',
    '**[Lead]:** [Step text] {4}',
  ]),
  ...keyBox('Key Attributes', ['• [Attribute.]', '• [Attribute.]']),
  H2('2.2', '[Illustrative Transaction]', { pageBreak: true, before: 0 }),
  P('**[Scenario.]** [Who does what, with illustrative amounts.]', { keepNext: true }),
  ...stepCard('1. [Step Title]', '[Left column action] {1}', '[Right column action] {2}'),
  ...stepCard('2. [Step Title]', '[Left column action]', '[Right column action] {3}', { after: 200 }),
  ...table([1.75, 1.3, 1.2, 1.25, 1.27], ['Stage', '[Column]', '[Column]', '[Column]', '[Column]'], [
    ['[Stage]', '[Change]', '[Change]', '[Change]', '[Change]'],
    ['[Stage]', '[Change]', '[Change]', '[Change]', '[Change]'],
    ['Net position', '[Net]', '[Net]', '[Net]', '[Net]'],
  ], { firstBold: true, keep: true }),
  ...keyBox('Key Observations', ['• [Observation.]', '• [Observation.]'], { fill: T.obs }),
];

const ch3 = () => [
  ...H1('3', '[Conclusion and Outlook]'),
  ...quoteBlock('[Closing pull quote.]', ['[Closing paragraph.]', '[Closing paragraph.]']),
  H3('From current gap to benefit', { before: 60 }),
  ...table([2.1, 3.0, 1.67], ['Current gap', 'With the proposed model', 'Depends on'], [
    ['[Gap]', '[Benefit]', '[RC-01]'],
    ['[Gap]', '[Benefit]', '[RC-02]'],
  ], { firstBold: true, mono: [2] }),
  H3('Phased path'),
  P('[Phase 1, Phase 2 and future scope in two sentences.]', { keepNext: true }),
  ...figure('placeholder.png', '[Caption: roadmap]', { width: 5.75 }),
];

const glossary = () => [
  ...H1('', 'Glossary'),
  ...['[Term]', '[Term]', '[Term]'].map((t) => new Paragraph({ children: [new TextRun({ text: t + ': ', bold: true, size: 20, color: T.ink }), new TextRun({ text: '[Definition.]', size: 20 })], spacing: { before: 0, after: 90, line: 264, lineRule: LineRuleType.AUTO }, keepLines: true })),
];

const control = () => [
  ...H1('', 'Document Control'),
  H3('Version history', { before: 0 }),
  ...table([0.7, 2.75, 1.0, 1.25, 1.07], ['Version', 'Changes', 'Date', 'Author', 'Reviewer'], [
    ['[0.1]', '[First draft]', '[DD-MM-YYYY]', '[Author]', '[Reviewer]'],
  ], { firstBold: true }),
  H3('Confidentiality notice'),
  ...keyBox('Confidentiality Notice', NOTICE),
];

const appx = () => [
  ...H1('', 'Appendix: [Title]'),
  H2('1', '[Section Title]', { before: 0 }),
  P('**[Topic.]** [Paragraph.]'),
  H2('2', 'Required Changes'),
  ...table([0.72, 4.0, 1.0], ['ID', 'Change required', 'Owner'], [['RC-01', '[Change]', '[Owner]'], ['RC-02', '[Change]', '[Owner]']], { firstBold: true, mono: [0] }),
  H2('3', 'Open Items'),
  ...table([0.8, 4.6, 1.37], ['ID', 'Item', 'Owner'], [['OI-01', '[Item]', '[Owner]'], ['OI-02', '[Item]', '[Owner]']], { firstBold: true, mono: [0] }),
];

render({ id: 'blank', meta, sections: [{ build: exec }, { build: ch1 }, { build: ch2 }, { build: ch3 }, { build: glossary }, { build: control, chapter: false }, { build: appx }] })
  .catch((e) => { console.error(e); process.exit(1); });
