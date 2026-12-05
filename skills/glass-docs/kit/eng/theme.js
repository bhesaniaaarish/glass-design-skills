// Glass Family bridge for the White Glass Word kit.
// Theme: GLASS_THEME env, then ../art/glass.json (written by `node ../glass/engine/gf.js kit`), then pearl.
// Brand: GLASS_BRAND env (a key in ../glass/brands/brands.json), then ../art/glass.json brand, then neutral (no marks).
const fs = require('fs'); const path = require('path');
const T = require('../glass/engine/theme');
let rec = {}; try { rec = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../art/glass.json'))); } catch (e) { /* none */ }
const id = process.env.GLASS_THEME || rec.theme || 'pearl';
const th = T.get(id);
const packs = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../glass/brands/brands.json')));
const key = process.env.GLASS_BRAND || rec.brand || 'neutral';
const B = packs[key] || packs.neutral;
const logoFile = B.logo ? path.resolve(__dirname, '../glass/brands', B.logo) : null;
let logoAR = 3;
if (logoFile && fs.existsSync(logoFile)) { const b = fs.readFileSync(logoFile); logoAR = b.readUInt32BE(16) / b.readUInt32BE(20); }
const brand = {
  key, name: B.name || '', footer: B.footer || '', logo: logoFile && fs.existsSync(logoFile) ? logoFile : null, logoAR,
  copyright: (B.copyright || '').replace('{year}', String(new Date().getFullYear())),
  bar: B.bar || [th.pal.a1, th.pal.a2, th.pal.a3].map((c) => c),
};
module.exports = { id, th, brand, docx: T.docx(th), cover: { title1: th.doc.title1, title2: th.doc.title2, subtitle: th.doc.subtitle, month: th.doc.month } };
