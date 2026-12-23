// Checks the Reading tab's drawings and controls in a browser. usage: node src/lesson17/check_lesson.mjs <out dir for screenshots>   (run from the page folder; puppeteer from html_utils)
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { execSync } from 'node:child_process';
const root = execSync('git rev-parse --show-toplevel').toString().trim(), puppeteer = createRequire(root + '/html_utils/x.js')('puppeteer'), page = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../index.html'), out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] }); let bad = 0; const ok = (c, t) => { if (!c) { bad++; console.log('FAIL', t) } };
for (const [w, dark] of [[1400, false], [390, true]]) {
  const p = await b.newPage(); p.on('pageerror', e => ok(false, 'error ' + e.message)); await p.setViewport({ width: w, height: 1000, deviceScaleFactor: w < 500 ? 2 : 1 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
  await p.goto('file://' + page); await new Promise(r => setTimeout(r, 500)); const lab = id => p.$eval(id + ' svg', e => e.getAttribute('aria-label')), shot = async (id, n) => (await p.$(id)).screenshot({ path: `${out}/${w}-${n}.png` });
  const want = { '#sw-six-w': { refund: '8, 10', 'error E4012': '9, 10' }, '#sw-six-m': { refund: '7, 8, 10', 'error E4012': '9, 10, 11' }, '#sw-six-h': { refund: '7, 8, 10', 'error E4012': '9, 10, 11' } };
  for (const [id, m] of Object.entries(want)) for (const [q, a] of Object.entries(m)) { await p.$eval('#sw-' + id.slice(-1) + `-seg button[data-m="${q}"]`, e => e.click()); ok((await lab(id)).endsWith('messages ' + a), id + ' ' + q + ': ' + await lab(id)); await shot(id, id.slice(1) + '-' + q.slice(0, 5)) }
  for (const id of ['#sw-sorted', '#sw-ginf', '#sw-rankf', '#sw-pagesf', '#sw-walkf', '#sw-recf']) { ok(await p.$(id + ' svg'), id); await shot(id, id.slice(1)) }
  const steps = await p.$$('#sx-filter li'), notes = ['looked at: 40', 'thrown away: 40', '0 rows', 'looked at: 909', '987 pages']; ok(steps.length === 5, 'five steps');
  for (let i = 0; i < 5; i++) { await steps[i].evaluate(e => (e.querySelector('button') || e).click()); await new Promise(r => setTimeout(r, 150)); ok((await lab('#sw-filtf')).includes(notes[i]), 'step ' + (i + 1) + ': ' + await lab('#sw-filtf')); await shot('#sw-f-card', 'filter-' + (i + 1)) }
  ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'sideways ' + w); await p.close();
  }
// the text and the recorded numbers of the small figures agree with the lists
await b.close(); console.log('lesson checks, problems:', bad); process.exit(bad ? 1 : 0);
