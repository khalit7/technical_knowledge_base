// Screenshots of the Reading tab's sections and figures, light 1400 and dark 390, plus a check for NaN, the error box,
// sideways scroll and SVG text outside its box. usage: node src/synth/shots.mjs <out dir outside the repo>
import puppeteer from '../../../../../../html_utils/node_modules/puppeteer/lib/esm/puppeteer/puppeteer.js';
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); const page = path.resolve(here, '../../index.html');
const out = process.argv[2]; if (!out) { console.error('usage: node src/synth/shots.mjs <out dir>'); process.exit(2); } fs.mkdirSync(out, { recursive: true });
const b = await puppeteer.launch({ args: ['--no-sandbox'] }); let bad = 0;
for (const [scheme, width] of [['light', 1400], ['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page); await p.evaluate(() => localStorage.clear()); await p.goto('file://' + page); await new Promise(r => setTimeout(r, 600));
  const r = await p.evaluate(() => { const t = document.getElementById('t-read'); const o = [];
    document.querySelectorAll('#t-read svg').forEach(s => { const bb = s.getBoundingClientRect(); s.querySelectorAll('text').forEach(x => { const q = x.getBoundingClientRect(); if (q.width && (q.right > bb.right + 1 || q.left < bb.left - 1)) o.push(x.textContent.slice(0, 40)) }) });
    return { nan: (t.innerText.match(/.{0,30}\b(NaN|undefined|Infinity)\b.{0,30}/g) || []), side: document.documentElement.scrollWidth > innerWidth, box: document.getElementById('jsErr').hidden ? '' : document.getElementById('jsErr').textContent, over: o,
      figs: ['rc-fig-go', 'rc-fig-six', 'rc-fig-dz'].map(id => (document.getElementById(id) || {}).innerHTML ? 1 : 0), splits: [...document.querySelectorAll('#t-read .s3sp')].map(x => getComputedStyle(x).display) } });
  if (r.nan.length) errs.push('NaN: ' + r.nan.join(' | ')); if (r.side) errs.push('sideways scroll'); if (r.box) errs.push('error box: ' + r.box); if (r.over.length) errs.push('svg text out: ' + r.over.join(' | '));
  if (r.figs.includes(0)) errs.push('a figure is empty ' + r.figs); if (width === 1400 && r.splits.some(d => d !== 'grid')) errs.push('split not two columns ' + r.splits);
  if (width !== 920) {
    for (const id of ['rc-top', 'rc-read', 'rc-choose', 'rc-trained', 'rc-mis', 'rc-design', 'rc-int', 'rc-fig-go', 'rc-fig-six', 'rc-fig-dz']) { const el = await p.$('#' + id); if (!el) { errs.push('missing ' + id); continue } await el.scrollIntoView(); await new Promise(r => setTimeout(r, 200)); await el.screenshot({ path: path.join(out, `${id}-${scheme}-${width}.png`) }) }
    await p.click('#tabs button[data-t=t-gal]'); await new Promise(r => setTimeout(r, 600)); const g = await p.$('#gal-dated'); if (g) await g.screenshot({ path: path.join(out, `gal-dated-${scheme}-${width}.png`) });
  }
  console.log(scheme, width, errs.length ? errs : 'clean'); bad += errs.length; await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
