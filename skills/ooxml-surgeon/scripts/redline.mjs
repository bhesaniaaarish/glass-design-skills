#!/usr/bin/env node
// redline.mjs: compare two DOCX files into one DOCX carrying native Word tracked changes
// (w:ins, w:del, moves), the way Word's Compare does. Engine: docxodus (MIT), the
// maintained WebAssembly build of the Open-XML-PowerTools WmlComparer; it runs offline
// once installed. Called by version_diff.py; usable alone.
//
// Usage: node redline.mjs OLD.docx NEW.docx OUT.docx [--author NAME] [--threshold 0.15]
// Dependency installs once into ~/.cache/vd-docxodus (override with VD_DOCXODUS_CACHE).

import { execFileSync } from 'child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'fs';
import { join } from 'path';
import { homedir } from 'os';
import { pathToFileURL } from 'url';

const PKG = 'docxodus@15.0.0';
const CACHE = process.env.VD_DOCXODUS_CACHE || join(homedir(), '.cache', 'vd-docxodus');
// npm by argument list, never through a command string; Windows needs cmd.exe to start npm.
const npmInstall = pkg => { const a = ['install', '--prefix', CACHE, '--no-audit', '--no-fund', '--loglevel=error', pkg]; process.platform === 'win32' ? execFileSync('cmd.exe', ['/d', '/c', 'npm', ...a], { stdio: 'inherit' }) : execFileSync('npm', a, { stdio: 'inherit' }); };

const a = process.argv.slice(2);
const files = [];
let author = 'Reviewer', threshold = 0.15;
for (let i = 0; i < a.length; i++) {
  if (a[i] === '--author') author = a[++i];
  else if (a[i] === '--threshold') threshold = parseFloat(a[++i]);
  else files.push(a[i]);
}
if (files.length !== 3) {
  console.error('usage: redline.mjs OLD.docx NEW.docx OUT.docx [--author NAME] [--threshold 0.15]');
  process.exit(2);
}

if (!existsSync(join(CACHE, 'node_modules', 'docxodus', 'dist', 'core.js'))) {
  mkdirSync(CACHE, { recursive: true });
  npmInstall(PKG);
}

// The WASM runtime prints jiterpreter warm-up notices on stdout; keep stdout for results.
const origLog = console.log, origWarn = console.warn;
const quiet = (...x) => { if (!String(x[0] ?? '').startsWith('MONO_WASM')) origWarn(...x); };
console.log = quiet; console.warn = quiet;

const dx = await import(pathToFileURL(join(CACHE, 'node_modules', 'docxodus', 'dist', 'core.js')).href);
await dx.initialize();
const red = await dx.compareDocuments(readFileSync(files[0]), readFileSync(files[1]),
  { authorName: author, detailThreshold: threshold });
writeFileSync(files[2], red);
const revs = await dx.getRevisions(red);
console.log = origLog; console.warn = origWarn;
const count = {};
for (const r of revs) count[r.type || r.revisionType || 'other'] = (count[r.type || r.revisionType || 'other'] || 0) + 1;
console.log(JSON.stringify({ out: files[2], revisions: revs.length, byType: count }));
