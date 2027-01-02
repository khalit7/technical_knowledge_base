// node src/check_controls.mjs <page index.html> <shots dir>: every control of the Reading tab (the Attention / Logit lens toggle,
// every step of the patching stepper), in 390 dark, 920 light and 1400 light; fails on a page error, a visible #jsErr, sideways
// scroll, or NaN / undefined / Infinity in a tab's text. Screenshots of each figure at each step go to <shots dir>.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve(process.env.HOME, 'tech_knowledge_base/html_utils/package.json')); const puppeteer = R('puppeteer');
const [page, shots] = process.argv.slice(2); fs.mkdirSync(shots, { recursive: true });
const shot = async (e, f, errs) => { try { await e.scrollIntoView(); await e.screenshot({ path: f }); } catch (x) { errs.push('not visible: ' + f.split('/').at(-1)); } };
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let fails = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index|Fetch API|ERR_FILE/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(page)); await new Promise(r => setTimeout(r, 600));
  await p.$eval('#tabs button[data-t=t-read]', x => x.click()); await new Promise(r => setTimeout(r, 300));  // the last tab opened is remembered
  for (const m of ['attn', 'lens']) {
    await p.$eval(`#it-actmode button[data-m=${m}]`, x => x.click()); await new Promise(r => setTimeout(r, 200));
    await shot(await p.$('#it-actfig'), `${shots}/act_${m}_${scheme}${width}.png`, errs);
  }
  const n = await p.$$eval('#sx-patch li', l => l.length);
  for (let i = 0; i < n; i++) {
    await p.$eval(`#sx-patch li:nth-child(${i + 1})`, li => li.click()); await new Promise(r => setTimeout(r, 250));
    await shot(await p.$('#it-patchcard'), `${shots}/patch${i}_${scheme}${width}.png`, errs);
  }
  for (const id of ['it-stackfig', 'it-worldfig', 'it-posfig', 'it-ctlfig']) { await shot(await p.$('#' + id), `${shots}/${id}_${scheme}${width}.png`, errs); }
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(x => x.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, x => x.click()); await new Promise(r => setTimeout(r, 300));
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    if (bad || side) errs.push(`${t}: ${bad} ${side ? 'sideways' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push(box);
  console.log(scheme, width, 'stepper steps', n, errs.length ? errs : 'clean'); fails += errs.length; await p.close();
}
await b.close(); process.exit(fails ? 1 : 0);
