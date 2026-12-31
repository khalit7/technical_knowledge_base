// Click every control of the crash page (from lesson 15's src) at 390 dark and 920 light; report page errors, NaN/undefined text,
// sideways scroll; screenshot each tab. The 3D stages and their step lists: check_stages.mjs. Run from the repo root:
//   node technical_knowledge_base/engineering_foundations/topic_operating_systems/surviving_a_crash/src/check_ui.mjs <outdir>
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('html_utils/package.json'));
const puppeteer = require('puppeteer');
const page = path.resolve('technical_knowledge_base/engineering_foundations/topic_operating_systems/surviving_a_crash/index.html');
const out = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let bad = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page);
  await p.evaluate(() => { try { localStorage.clear() } catch (e) { } }); await p.goto('file://' + page); // the last run's tab is remembered: start on Reading
  await p.click('button[data-t=t-adv]'); await sleep(400);   // since 2026-12-31 the former Reading tab is the Advanced tab
  const check = async (tab, label) => {
    const t = await p.$eval('#' + tab, e => e.innerText);
    for (const w of ['NaN', 'undefined', 'Infinity', '[object']) if (t.includes(w)) errs.push(label + ': text contains ' + w + ' near "' + t.slice(Math.max(0, t.indexOf(w) - 60), t.indexOf(w) + 20).replace(/\n/g, ' ') + '"');
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(label + ': sideways scroll');
    const jsErr = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent);
    if (jsErr) errs.push(label + ': error box: ' + jsErr.slice(0, 200));
  };
  const ctl = async c => {
    for (let k = 0; k < 70; k++) await p.$eval('#' + c + '-f', e => e.click());
    await p.$eval('#' + c + '-b', e => e.click());
    await p.$eval('#' + c + '-s', e => { e.value = 0; e.dispatchEvent(new Event('input')) });
    await p.$eval('#' + c + '-s', e => { e.value = e.max; e.dispatchEvent(new Event('input')) });
    await p.$eval('#' + c + '-v', e => { e.value = '2'; e.dispatchEvent(new Event('change')) });
    await p.$eval('#' + c + '-p', e => e.click()); await sleep(150); await p.$eval('#' + c + '-p', e => e.click());
  };
  const segs = async (tab, segId, ctls, label) => {
    const n = await p.$$eval('#' + segId + ' button', bs => bs.length);
    for (let i = 0; i < n; i++) {
      await p.$$eval('#' + segId + ' button', (bs, i) => bs[i].click(), i);
      await sleep(60);
      for (const c of ctls) await ctl(c);
      await check(tab, label + ' ' + segId + '[' + i + ']');
    }
  };
  // Motion (2026-11-06 rule): the 2D steppers play by themselves once in view; the crash lab is a widget and never does. check_stages.mjs covers the 3D stages and reduced motion.
  for (const c of ['rd-fe-ctl']) {
    await p.$eval('#' + c, e => e.scrollIntoView({ block: 'center' })); await sleep(1600);
    if (!/Pause/.test(await p.$eval('#' + c + '-p', e => e.textContent))) errs.push(scheme + ': ' + c + ' did not play when scrolled into view');
  }
  await p.$eval('#cr-ctl', e => e.scrollIntoView({ block: 'center' })); await sleep(1600);
  if (/Pause/.test(await p.$eval('#cr-ctl-p', e => e.textContent))) errs.push(scheme + ': the crash lab played by itself');
  // Reading
  await check('t-adv', scheme + ' read');
  await segs('t-adv', 'rd-fs-mode', [], scheme);
  await segs('t-adv', 'rd-sc-mode', [], scheme);
  await segs('t-adv', 'rd-fe-mode', ['rd-fe-ctl'], scheme);
  await segs('t-adv', 'rd-jb-mode', [], scheme);
  await segs('t-adv', 'cr-proto', ['cr-ctl'], scheme);
  if (scheme === 'light') { const n = await p.$$eval('#cr-proto button', bs => bs.length);
    for (let i = 0; i < n; i++) { await p.$$eval('#cr-proto button', (bs, i) => bs[i].click(), i); console.log('  crash lab: ' + await p.$eval('#cr-sum', e => e.textContent)); } }
  // the crash simulator, the traced checkpoint, and every other button of these two
  for (const id of ['sim-s5', 'tr-ck-card']) { const n = await p.$$eval('#' + id + ' button', b => b.length); for (let i = 0; i < n; i++) { await p.$$eval('#' + id + ' button', (b, i) => b[i] && b[i].click(), i); await sleep(60) } await check('t-adv', scheme + ' ' + id) }
  const drills = await p.$$eval('#t-adv .drill', d => d.length);
  for (let i = 0; i < drills; i++) await p.$$eval('#t-adv .drill', (d, i) => d[i].querySelector('.ch button').click(), i);
  await p.$$eval('#t-adv details', ds => ds.forEach(d => d.open = true));
  await check('t-adv', scheme + ' read after drills');
  await p.screenshot({ path: `${out}/${scheme}_${width}_read.png`, fullPage: true });
  // Further reading
  await p.click('button[data-t=t-more]'); await sleep(200);
  await check('t-more', scheme + ' more');
  await p.screenshot({ path: `${out}/${scheme}_${width}_more.png`, fullPage: true });
  const nlinks = await p.$$eval('a[target=_blank]', as => as.filter(a => !/^https:\/\//.test(a.href)).length);
  if (nlinks) errs.push(nlinks + ' external links without https');
  console.log(scheme, width, errs.length ? 'ERRORS:\n  ' + errs.join('\n  ') : 'ok');
  bad += errs.length;
  await p.close();
}
await b.close();
process.exit(bad ? 1 : 0);
