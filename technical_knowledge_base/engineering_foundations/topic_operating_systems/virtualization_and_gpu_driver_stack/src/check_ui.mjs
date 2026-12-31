// Click every control of the Advanced tab of lesson 19 at 390 dark and 920 light (the 3D stages' own checks are in check_stages.mjs); report page errors,
// NaN/undefined text, sideways scroll; screenshot each tab and each animation card. Run from the repo root:
//   node technical_knowledge_base/engineering_foundations/topic_operating_systems/virtualization_and_gpu_driver_stack/src/check_ui.mjs <outdir>
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('html_utils/package.json'));
const puppeteer = require('puppeteer');
const page = path.resolve('technical_knowledge_base/engineering_foundations/topic_operating_systems/virtualization_and_gpu_driver_stack/index.html');
const out = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const shoot = async (p, sel, file) => { const el = await p.$(sel); await el.evaluate(e => e.scrollIntoView({ block: 'start' })); await sleep(80); try { await el.screenshot({ path: file }) } catch (e) { const r = await el.evaluate(e => JSON.stringify(e.getBoundingClientRect())); throw new Error('screenshot ' + sel + ' ' + r + ' ' + e.message) } };
const b = await puppeteer.launch({ headless: 'shell' });
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page);
  await sleep(300);
  const startTab = await p.evaluate(() => [...document.querySelectorAll('.tab')].find(t => !t.hidden).id);
  if (startTab !== 't-adv') console.log(scheme, 'opened on', startTab, '(remembered in localStorage)');
  await p.click('button[data-t=t-adv]'); await sleep(100);
  // since 2026-11-07 every animation plays by itself once scrolled into view (the stages are checked by check_stages.mjs): the two 2D animations must be playing
  for (const c of ['wk', 'vq']) { await p.$eval('#' + c + '-card', e => e.scrollIntoView({ block: 'center' })); await sleep(1200);
    if (!/Pause/.test(await p.$eval('#' + c + '-ctl-p', e => e.textContent))) errs.push('autoplay: ' + c + '-card did not play when scrolled into view') }
  await p.evaluate(() => scrollTo(0, 0));
  const check = async (tab, label) => {
    const t = await p.$eval('#' + tab, e => e.innerText);
    for (const w of ['NaN', 'undefined', 'Infinity', '[object']) if (t.includes(w)) errs.push(label + ': text contains ' + w + ' near "' + t.slice(Math.max(0, t.indexOf(w) - 60), t.indexOf(w) + 20).replace(/\n/g, ' ') + '"');
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(label + ': sideways scroll');
    const jsErr = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent);
    if (jsErr) errs.push(label + ': error box: ' + jsErr.slice(0, 200));
  };
  const ctl = async c => {
    for (let k = 0; k < 30; k++) await p.$eval('#' + c + '-f', e => e.click());
    await p.$eval('#' + c + '-b', e => e.click());
    await p.$eval('#' + c + '-s', e => { e.value = 0; e.dispatchEvent(new Event('input')) });
    await p.$eval('#' + c + '-s', e => { e.value = e.max; e.dispatchEvent(new Event('input')) });
    await p.$eval('#' + c + '-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) });
    await p.$eval('#' + c + '-p', e => e.click()); await sleep(150); await p.$eval('#' + c + '-p', e => e.click());
  };
  const segs = async (tab, segId, ctls, label, shot) => {
    const n = await p.$$eval('#' + segId + ' button', bs => bs.length);
    for (let i = 0; i < n; i++) {
      await p.$$eval('#' + segId + ' button', (bs, i) => bs[i].click(), i);
      await sleep(60);
      for (const c of ctls) await ctl(c);
      await check(tab, label + ' ' + segId + '[' + i + ']');
      if (shot) await shoot(p, '#' + shot, `${out}/${scheme}_${width}_${shot}_${i}.png`);
    }
  };
  // Reading
  await check('t-adv', scheme + ' read');
  await segs('t-adv', 'wk-mode', ['wk-ctl'], scheme, 'wk-card');
  await segs('t-adv', 'vq-mode', ['vq-ctl'], scheme, 'vq-card');
  const drills = await p.$$eval('#t-adv .drill', d => d.length);
  for (let i = 0; i < drills; i++) await p.$$eval('#t-adv .drill', (d, i) => d[i].querySelector('.ch button').click(), i);
  await p.$$eval('#t-adv details', ds => ds.forEach(d => d.open = true));
  await check('t-adv', scheme + ' read after drills');
  await p.screenshot({ path: `${out}/${scheme}_${width}_read.png`, fullPage: true });
  await p.click('button[data-t=t-more]'); await sleep(150); await check('t-more', scheme + ' more');
  console.log(scheme, width, 'errors', errs.length ? errs : 'none');
  if (errs.length) bad = 1;
  await p.close();
}
await b.close();
process.exit(bad);
