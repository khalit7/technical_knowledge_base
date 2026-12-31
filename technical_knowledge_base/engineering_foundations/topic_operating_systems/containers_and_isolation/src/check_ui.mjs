// Click every control of the containers page at 390 dark and 920 light; report page errors, NaN/undefined text,
// sideways scroll; screenshot each tab and each animated card. (Autoplay and the 3D stages: check_stages.mjs.) Run from the repo root:
//   node technical_knowledge_base/engineering_foundations/topic_operating_systems/containers_and_isolation/src/check_ui.mjs <outdir>
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('html_utils/package.json'));
const puppeteer = require('puppeteer');
const page = path.resolve('technical_knowledge_base/engineering_foundations/topic_operating_systems/containers_and_isolation/index.html');
const out = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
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
  const check = async (tab, label) => {
    const t = await p.$eval('#' + tab, e => e.innerText);
    for (const w of ['NaN', 'undefined', 'Infinity', '[object']) if (t.includes(w)) errs.push(label + ': text contains ' + w + ' near "' + t.slice(Math.max(0, t.indexOf(w) - 60), t.indexOf(w) + 20).replace(/\n/g, ' ') + '"');
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(label + ': sideways scroll');
    const jsErr = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent);
    if (jsErr) errs.push(label + ': error box: ' + jsErr.slice(0, 200));
  };
  const ctl = async c => {
    for (let k = 0; k < 40; k++) await p.$eval('#' + c + '-f', e => e.click());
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
      if (shot && (i === 0 || i === n - 1 || i === 1)) { const el = await p.$('#' + shot); await el.screenshot({ path: `${out}/${scheme}_${width}_${shot}_${i}.png` }); }
    }
  };
  // Autoplay on view, stepping every stage and animation to its end, and reduced motion: check_stages.mjs (2026-11-07; the never-autoplay block was removed)
  // Advanced (the tab choice is remembered across loads)
  await p.click('button[data-t=t-adv]'); await sleep(200);
  await check('t-adv', scheme + ' read');
  await segs('t-adv', 'rd-stop-mode', ['rd-stop-ctl'], scheme, 'rd-stop-card');
  for (const [seg, c, card] of [['rd-stop-mode', 'rd-stop-ctl', 'rd-stop-card']]) {
    const n = await p.$$eval('#' + seg + ' button', bs => bs.length);
    for (let i = 0; i < n; i++) { await p.$$eval('#' + seg + ' button', (bs, i) => bs[i].click(), i);
      await p.$eval('#' + c + '-s', e => { e.value = e.max; e.dispatchEvent(new Event('input')) }); await sleep(50);
      if (i < 3) await (await p.$('#' + card)).screenshot({ path: `${out}/${scheme}_${width}_${card}_end${i}.png` }); }
  }
  const drills = await p.$$eval('#t-adv .drill', d => d.length);
  for (let i = 0; i < drills; i++) await p.$$eval('#t-adv .drill', (d, i) => d[i].querySelector('.ch button').click(), i);
  await p.$$eval('#t-adv details', ds => ds.forEach(d => d.open = true));
  await check('t-adv', scheme + ' read after drills');
  for (const id of ['rd-nscost', 'rd-rt', 'ct-rt', 'ct-gpu', 'rd-deep']) { const el = await p.$('#' + id); await el.screenshot({ path: `${out}/${scheme}_${width}_${id}.png` }); }
  await p.screenshot({ path: `${out}/${scheme}_${width}_read.png`, fullPage: true });
  // Section 0: the build stepper (moved from its own tab into Reading)
  for (const m of [0, 1]) {
    await p.$$eval('#bl-cmp button', (bs, m) => bs[m].click(), m);
    const n = await p.$$eval('#sx-build li', bs => bs.length);
    for (let i = 0; i < n; i++) { await p.$$eval('#sx-build li', (bs, i) => bs[i].click(), i); await check('t-adv', scheme + ' build step ' + i + ' cmp ' + m); }
    await ctl('bl-ctl');
  }
  for (const i of [4, 9]) { await p.$$eval('#sx-build li', (bs, i) => bs[i].click(), i); await (await p.$('#bl-card')).screenshot({ path: `${out}/${scheme}_${width}_build_${i}.png` }); }
  // Section 3: the overlay is a 3D stage now (check_stages.mjs)
  // Further reading
  await p.click('button[data-t=t-more]'); await sleep(200);
  await check('t-more', scheme + ' more');
  const nlinks = await p.$$eval('a[target=_blank]', as => as.filter(a => !/^https:\/\//.test(a.href)).length);
  if (nlinks) errs.push(nlinks + ' external links without https');
  console.log(scheme, width, errs.length ? 'ERRORS:\n  ' + errs.join('\n  ') : 'ok');
  bad += errs.length;
  await p.close();
}
await b.close();
process.exit(bad ? 1 : 0);
