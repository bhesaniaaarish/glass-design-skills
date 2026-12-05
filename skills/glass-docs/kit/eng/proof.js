// White Glass v3 design proof: glass figure, glass sequence diagram and a commented code card
const L = require('./cnlib');
const { P, H1, H2, keyBox, figure } = L;
const { codeBlock } = require('./code');
const { render } = require('./doc');
const code = require('./proof_code.json').code;

const meta = { 
  title1: 'White Glass', title2: 'Design Proof', subtitle: 'Figures, sequence diagrams and specification cards',
  month: 'November 2026', type: 'Design Proof', version: '3.0',
  backLine: 'Design Proof  ·  White Glass v3', docTitle: 'White Glass Design Proof', description: 'White Glass v3 component proof',
};
const s1 = () => [
  ...H1('1', 'Flow Figures'),
  P('Lane figures carry deeper glass: an ambient and a contact shadow, a cool frost, a corner light, a diagonal gloss and a bright rim. Step badges {1} to {5} glow in their own colour and match the steps in the text.'),
  ...figure('s_journey.png', 'Journey from request to completion', { width: 6.0 }),
];
const s2 = () => [
  ...H1('2', 'Sequence Diagrams'),
  P('Sequence diagrams use the same glass: frosted actor cards with role glyphs, activation bars from each request to its response, step badges on the message line near its origin, and API names set in bold in the message colour.'),
  ...figure('seq_proof.png', 'Request and response legs with activation bars', { width: 6.2 }),
];
const s3 = () => [
  ...H1('3', 'Specification Cards'),
  P('Samples sit in an editor card: a tab bar with the message and hop, line numbers, Dark+ colours and green comment lines that name the hop first and explain a non-obvious value second. The text stays native, so it can be searched, copied and edited in Word.'),
  ...codeBlock('CreateOrder, with Ack', code, { lang: 'xml' }),
  ...keyBox('Key Attributes', ['• Comments name the hop and the message, then only what the reader cannot see in the payload.', '• Every sample parses once the comment lines are removed.', '• Ids correlate across the request, the relay and the Acks.']),
];
render({ id: 'proof', meta, sections: [s1, s2, s3].map((b) => ({ build: b })) }).catch((e) => { console.error(e); process.exit(1); });
