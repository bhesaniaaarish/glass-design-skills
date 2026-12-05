#!/usr/bin/env node
// Glass Family CLI.
//   node gf.js list [--mode light|dark]
//   node gf.js pick --seed "<document title>" [--mode light] [--audience regulator,technology]
//   node gf.js recommend --text "<title, summary, audience>" [--tone formal|warm|premium|technical] [--surface doc|deck|poster] 
//   node gf.js ask  --seed "<title>" [--n 3] [--audience ...]      JSON for AskUserQuestion
//   node gf.js render <surface> --theme <id> --comp <id> --out <file> [--brand neutral|<your brand>] [--logo <png>] [--icons A,B,C] [--preview '{"title":"..."}']
//   node gf.js kit --theme <id> --comp <id> --dir <kit/art> [--brand <key>] [--icons ...]   cover.jpg, corner.jpg, back.jpg, badges
//   node gf.js css|docx|pptx|xlsx|audit --theme <id>
//   node gf.js showcase --out <dir>                                    swatch per theme plus one contact sheet
//   node gf.js surfaces
const fs = require('fs');
const path = require('path');
const T = require('./theme');
const { render, SURFACES } = require('./surfaces');
const { req } = require('./svg');
const sharp = req('sharp');

const argv = process.argv.slice(2); const cmd = argv[0];
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i > -1 ? argv[i + 1] : d; };
const csv = (v) => (v ? v.split(',').map((x) => x.trim()).filter(Boolean) : undefined);

async function badges(dir, th) {
  const labels = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'P', 'O', 'R', 'A', 'B', 'C', ...['1', '2', '3', '4', '5', '6'].flatMap((n) => ['a', 'b', 'c', 'd'].map((c) => n + c)), 'O1', 'O2', 'O3'];
  fs.mkdirSync(dir, { recursive: true }); const [c1, c2] = th.doc.badge;
  for (const l of labels) {
    const w = l.length > 1 ? 92 : 64, h = 64, r = 32;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#${c1}"/><stop offset="1" stop-color="#${c2}"/></linearGradient></defs><rect x="1" y="1" width="${w - 2}" height="${h - 2}" rx="${r - 1}" fill="url(#g)"/><rect x="5" y="4" width="${w - 10}" height="${h * 0.42}" rx="${h * 0.21}" fill="#FFFFFF" fill-opacity="0.2"/><text x="${w / 2}" y="${h / 2 + 13}" font-family="Carlito" font-weight="bold" font-size="38" fill="#FFFFFF" text-anchor="middle">${l}</text></svg>`;
    await sharp(Buffer.from(svg), { density: 144 }).png().toFile(path.join(dir, `b_${l}.png`));
  }
  return labels.length;
}

(async () => {
  const brand = opt('brand', 'neutral');
  const B = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../brands/brands.json'), 'utf8'))[brand] ?? {};
  const bp = (f) => (f ? path.resolve(__dirname, '../brands', f) : undefined);
  const base = { brand, brandPack: B, icons: csv(opt('icons')),
    logo: opt('logo') ?? bp(B.logo), logoDark: opt('logo-dark') ?? (B.darkLogoOn === 'direct' ? bp(B.logoDark) : undefined), seed: opt('seed') };
  if (cmd === 'list') { for (const t of T.list({ mode: opt('mode') })) console.log(`${t.id.padEnd(17)} ${t.mode.padEnd(5)} ${t.name.padEnd(17)} comps: ${t.comps.join(', ').padEnd(28)} fit: ${t.fit.join(', ')}`); return; }
  if (cmd === 'surfaces') { console.log(Object.entries(SURFACES).map(([k, v]) => `${k.padEnd(16)} ${v.W} x ${v.H}`).join('\n')); return; }
  if (cmd === 'pick') { const mode = opt('mode') ?? (opt('surface') === 'document-white' ? 'light' : undefined); console.log(JSON.stringify(T.pick({ seed: opt('seed'), mode, audience: csv(opt('audience')), exclude: csv(opt('exclude')), comp: opt('comp') }), null, 1)); return; }
  if (cmd === 'recommend') { console.log(JSON.stringify(T.recommend({ text: opt('text'), tone: opt('tone'), surface: opt('surface'), mode: opt('mode'), seed: opt('seed'), n: +opt('n', 3) }), null, 1)); return; }
  if (cmd === 'ask') { console.log(JSON.stringify(T.ask({ seed: opt('seed'), mode: opt('mode'), audience: csv(opt('audience')), n: +opt('n', 3) }), null, 1)); return; }
  if (cmd === 'slidescss') { console.log(T.slidesCss(T.get(opt('theme', 'pearl')))); return; }
  if (['css', 'docx', 'pptx', 'xlsx', 'audit'].includes(cmd)) { const t = T.get(opt('theme', 'pearl')); const r = T[cmd](t); console.log(typeof r === 'string' ? r : JSON.stringify(r, null, 1)); return; }
  if (cmd === 'render') {
    const t = T.get(opt('theme', 'pearl')); const comp = opt('comp', t.comps[0]); const pv = opt('preview');
    const f = await render(argv[1], t, comp, { ...base, out: opt('out'), preview: pv ? (pv === '1' ? {} : JSON.parse(pv)) : undefined });
    console.log('art', f); return;
  }
  if (cmd === 'kit') {
    const t = T.get(opt('theme', 'pearl')); const comp = opt('comp', t.comps[0]); const dir = opt('dir', '.');
    fs.mkdirSync(dir, { recursive: true });
    await render('cover-a4', t, comp, { ...base, out: path.join(dir, opt('cover', 'cover.jpg')) });
    await render('corner', t, comp, { ...base, out: path.join(dir, 'corner.jpg') });
    await render('back-a4', t, comp, { ...base, out: path.join(dir, 'back.jpg') });
    const n = await badges(path.join(dir, 'badges'), t);
    fs.writeFileSync(path.join(dir, 'glass.json'), JSON.stringify({ theme: t.id, name: t.name, comp, mode: t.mode, brand }, null, 1));
    console.log(`kit art ${t.id}/${comp}: cover, corner, back, ${n} badges -> ${dir}`); return;
  }
  if (cmd === 'showcase') {
    const dir = opt('out', 'showcase'); fs.mkdirSync(dir, { recursive: true }); const files = [];
    const pool = T.list({});
    for (const t of pool) { const comp = opt('comp') ?? t.comps[0]; files.push(await render('swatch', t, comp, { ...base, out: path.join(dir, `swatch_${t.id}.jpg`) })); process.stdout.write('.'); }
    const cols = 4, w = 450, h = 620, g = 24; const rows = Math.ceil(files.length / cols);
    const comps = await Promise.all(files.map(async (f, i) => ({ input: await sharp(f).resize(w, h).toBuffer(), left: g + (i % cols) * (w + g), top: g + Math.floor(i / cols) * (h + g) })));
    await sharp({ create: { width: g + cols * (w + g), height: g + rows * (h + g), channels: 3, background: '#EEF1F6' } }).composite(comps).jpeg({ quality: 88 }).toFile(path.join(dir, 'glass_family_contact_sheet.jpg'));
    console.log('\nshowcase', files.length, '->', dir); return;
  }
  console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 12).join('\n'));
})().catch((e) => { console.error(e.stack || e); process.exit(1); });
