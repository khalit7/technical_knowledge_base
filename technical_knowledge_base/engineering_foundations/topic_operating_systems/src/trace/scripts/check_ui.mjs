// Exercise every control of the Syscall tracer tab (the start methods) at 390 dark and 920 light; report errors, NaN/undefined text,
// sideways scroll; screenshot each section. Run from the repo root:
//   node technical_knowledge_base/engineering_foundations/topic_operating_systems/src/trace/scripts/check_ui.mjs <outdir>
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('html_utils/package.json'));
const puppeteer = require('puppeteer');
const page = path.resolve('technical_knowledge_base/engineering_foundations/topic_operating_systems/index.html');
const out = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell' });
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page);
  await p.click('button[data-t=t-trace]');
  await sleep(300);
  const checkText = async label => {
    const t = await p.$eval('#t-trace', e => e.innerText);
    for (const w of ['NaN', 'undefined', 'Infinity', '[object']) if (t.includes(w)) { errs.push(label + ': text contains ' + w + ' near "' + t.slice(Math.max(0, t.indexOf(w) - 60), t.indexOf(w) + 20).replace(/\n/g, ' ') + '"'); }
    const sw = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
    if (sw) errs.push(label + ': sideways scroll');
  };
  // every segmented button and every animation control
  const segs = ['tr-sm-mode'];
  for (const s of segs) {
    const n = await p.$$eval('#' + s + ' button', bs => bs.length);
    for (let i = 0; i < n; i++) {
      await p.$$eval('#' + s + ' button', (bs, i) => bs[i].click(), i);
      await sleep(80);
      for (const c of ['tr-sm-ctl']) {
        for (let k = 0; k < 25; k++) await p.click('#' + c + '-f').catch(() => {});
        await p.click('#' + c + '-b').catch(() => {});
        await p.$eval('#' + c + '-s', e => { e.value = e.max; e.dispatchEvent(new Event('input')) });
        await p.$eval('#' + c + '-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) });
        await p.click('#' + c + '-p'); await sleep(30); await p.click('#' + c + '-p');
      }
      await checkText(s + ' #' + i);
    }
  }
  await p.$$eval('#t-trace details', ds => ds.forEach(d => d.open = true));
  await checkText('final');
  // screenshots per section
  for (const id of ['tr-s-sm', 'tr-sm-card']) {
    const el = await p.$('#' + id); if (el) await el.screenshot({ path: path.join(out, `${id}-${scheme}-${width}.png`) });
  }
  const box = await p.evaluate(() => { const d = document.getElementById('jsErr'); return d && !d.hidden ? d.textContent : '' });
  if (box) errs.push('error box: ' + box);
  console.log(scheme, width, errs.length ? errs.slice(0, 12) : 'ok');
  if (errs.length) bad = 1;
  await p.close();
}
await b.close();
process.exit(bad);
