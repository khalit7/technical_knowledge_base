// Click every control on every tab at 390 px dark and 920 px light; report page errors, NaN/undefined/Infinity in visible text and
// sideways page scroll; check that each 2D animation plays by itself once in view (2026-11-06; 3D stages and reduced motion: check_stages.mjs); step the pruning stepper in every mode
// to their end; compare the page's numbers with recompute_out.json.
// Card screenshots in ../.shots/check/. Run from the repo root:
//   node technical_knowledge_base/engineering_foundations/topic_databases/analytics_columnar_and_lakehouse/src/check_page.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../../../..');
const require = createRequire(path.join(root, 'html_utils', 'package.json'));
const puppeteer = require('puppeteer');
const page = path.resolve(here, '../index.html');
const shots = path.resolve(here, '../.shots/check'); fs.mkdirSync(shots, { recursive: true });
const ref = JSON.parse(fs.readFileSync(path.join(here, 'recompute_out.json'), 'utf8'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const bad = s => /\bNaN\b|\bundefined\b|Infinity|\[object/.test(s);
let problems = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); const errs = [], probs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json/.test(m.text())) errs.push(m.text()) });
  await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} });
  await p.goto('file://' + page); await sleep(400);
  const scan = async tag => { const t = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return v ? v.innerText : '' });
    if (bad(t)) probs.push(tag + ': bad text ' + (t.match(/.{0,40}(NaN|undefined|Infinity|\[object).{0,40}/) || [''])[0]);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1); if (sw) probs.push(tag + ': sideways scroll') };
  const shot = async (sel, name) => { const el = await p.$(sel); if (el) { await el.scrollIntoView(); await sleep(60); await el.screenshot({ path: `${shots}/${name}-${scheme}-${width}.png` }) } };
  const clickAll = async (sel, tag) => { const n = await p.$$eval(sel, es => es.length); for (let i = 0; i < n; i++) { await p.evaluate((s, i) => document.querySelectorAll(s)[i].click(), sel, i); await sleep(30); await scan(tag + ' ' + i) } };
  await p.click('button[data-t=t-adv]'); await sleep(200);
  // Advanced (the old Reading): each animation plays by itself once scrolled into view (autoplay rule, 2026-11-06; inverted from the old never-autoplay check)
  for (const c of ['prCard']) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(1500);
    const t = await p.evaluate(c => document.querySelector('#' + c + ' .an-play').textContent, c); if (!/Pause/.test(t)) probs.push(c + ' did not play when scrolled into view') }
  await shot('#encDiagCard', 'encdiag'); await shot('#lateCard', 'late'); await shot('#asofCard', 'asof');
  await clickAll('#encCols button', 'enc col'); await clickAll('#encOrder button', 'enc order');
  await p.evaluate(() => document.querySelector('#encCols button[data-c=role]').click()); await p.evaluate(() => document.querySelectorAll('#encOrder button')[1].click());
  await shot('#encCard', 'enc');
  await clickAll('#engMode button', 'eng'); await p.evaluate(() => document.querySelector('#engMode button').click()); await sleep(50); await shot('#engCard', 'eng');
  for (const mode of ['off', 'on']) for (const q of ['day', 'chat']) {
    await p.evaluate((m, q) => { document.querySelector('#prMode button[data-m=' + m + ']').click(); document.querySelector('#prQ button[data-m=' + q + ']').click() }, mode, q);
    await p.evaluate(() => { const s = document.getElementById('prCtl-s'); s.value = 0; s.dispatchEvent(new Event('input')) });
    const n = await p.evaluate(() => +document.getElementById('prCtl-s').max);
    for (let i = 0; i < n; i++) { await p.click('#prCtl-f'); await scan(`prune ${mode} ${q} ${i}`) }
    await shot('#prCard', `prune-${mode}-${q}`);
  }
  await p.click('#prCtl-p'); await sleep(300); await p.click('#prCtl-p'); await p.select('#prCtl-v', '2');
  await shot('#vecCard', 'vec'); await clickAll('#sortQ button', 'sort'); await shot('#sortCard', 'sort');
  await clickAll('#httpQ button', 'http'); await shot('#httpCard', 'http'); await shot('#sortCard', 'sort2'); await shot('#prCard', 'prune-final');
  // numbers against recompute.py
  const js = await p.evaluate(() => ({ sd: CHK.speed(true), s1: CHK.speed(false), sum: CHK.sumRatio, d_on: CHK.prune('on', 'day'), d_off: CHK.prune('off', 'day'), c_on: CHK.prune('on', 'chat'), c_off: CHK.prune('off', 'chat') }));
  const cmp = [['speed default', js.sd.join(','), ref.speedup_default.join(',')], ['speed one', js.s1.join(','), ref.speedup_one.join(',')], ['sum ratio', js.sum, ref.sum_ratio_pg1_duck1],
    ['prune day on', js.d_on.by, ref.prune_day_on], ['prune day off', js.d_off.by, ref.prune_day_off], ['prune chat on', js.c_on.by, ref.prune_chat_on], ['prune chat off', js.c_off.by, ref.prune_chat_off], ['day rgs', js.d_on.rd, ref.prune_day_rgs]];
  for (const [k, a, r] of cmp) if (String(a) !== String(r)) probs.push(`JS ${k}=${a} but recompute ${r}`);
  await scan('advanced final');
  // Byte map
  const nr = await p.$$eval('#byMap rect[data-i]', es => [...new Set(es.map(e => e.dataset.i))].length);
  for (let i = 0; i < nr; i++) { await p.evaluate(i => { const r = [...document.querySelectorAll('#byMap rect[data-i]')].find(e => +e.dataset.i === i); r.dispatchEvent(new MouseEvent('click', { bubbles: true })) }, i); await scan('bytes region ' + i) }
  await shot('#byCard', 'bytes');
  // Lab
  await p.click('button[data-t=t-lab]'); await sleep(200);
  for (const s of ['time', 'model', 'chat', 'random']) for (const rg of ['10000', '100000', '1000000']) for (const c of ['uncompressed', 'snappy', 'zstd']) {
    await p.evaluate((s, rg, c) => { document.querySelector('#labSort button[data-m=' + s + ']').click(); document.querySelector('#labRg button[data-m="' + rg + '"]').click(); document.querySelector('#labComp button[data-m=' + c + ']').click() }, s, rg, c);
    await scan(`lab ${s} ${rg} ${c}`) }
  await clickAll('#labQ button', 'labQ'); await p.screenshot({ path: `${shots}/lab-${scheme}-${width}.png`, fullPage: true });
  await p.click('button[data-t=t-more]'); await sleep(100); await scan('more');
  const links = await p.$$eval('a[href^=http]', es => es.filter(a => a.target !== '_blank' || !/noopener/.test(a.rel)).length); if (links) probs.push(links + ' links without target/rel');
  console.log(scheme, width, 'errors', JSON.stringify(errs), 'problems', probs.length); probs.slice(0, 15).forEach(x => console.log('  ' + x));
  problems += errs.length + probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems);
