// Lesson 0's figures in a browser: no script errors, every figure drawn, both steppers play by themselves once in view and reach their last step with one list item per step, nothing moves under reduced motion,
// the strip and old addresses (page/#rd-s4, page/#t-trace) open the right tab. With a folder it also takes pictures of every split and full-width section.
// usage (repo root): node <page>/src/lesson0/check_figs.mjs [shots folder]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const FIGS = ['l0-f1', 'l0-kf', 'l0-tf', 'l0-sf', 'l0-ff', 'l0-w1', 'l0-w2', 'l0-jf'], ST = [['l0-kc', 'l0-kk', 'sx-l0-k', 7], ['l0-jc', 'l0-jk', 'sx-l0-j', 5]];
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const tag = scheme + ' ' + width, p = await b.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_index|kb_buddy|ERR_FILE_NOT_FOUND/.test(m.text() + (m.location().url || '')) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file); await wait(500);
  for (const id of FIGS) { const r = await p.$eval('#' + id, e => { const s = e.querySelector('svg'); return s ? [s.getBoundingClientRect().width, e.getBoundingClientRect().width, Math.min(...[...s.querySelectorAll('text')].map(t => +t.getAttribute('font-size')))] : null }); if (!r || r[0] < 150 || r[0] > r[1] + 1 || r[2] < 11) bad.push(`${tag}: ${id} ${r}`) }
  for (const [card, ctl, list, n] of ST) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1500); if (!/Pause/.test(await p.$eval(`#${ctl}-p`, e => e.textContent))) bad.push(`${tag}: ${card} does not play in view`);
    if (await p.$eval('#' + list, e => e.children.length) !== n || await p.$eval(`#${ctl}-s`, e => +e.max + 1) !== n) bad.push(`${tag}: ${card} steps and list differ`);
    await p.$eval(`#${ctl}-s`, e => { e.value = 0; e.dispatchEvent(new Event('input')) }); const H = [];
    for (let i = 0; i < n; i++) { if (i) await p.$eval(`#${ctl}-f`, e => e.click()); await wait(60); H.push(await p.$eval('#' + card + ' svg', e => e.getBoundingClientRect().height)); if (shots && [0, 1, 2, 4, 5, n - 1].includes(i)) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}_${i + 1}_${width}.png` }) }
    if (await p.$eval('#' + list, e => [...e.children].findIndex(l => l.classList.contains('on'))) !== n - 1) bad.push(`${tag}: ${card} last step not marked`);
    if (Math.max(...H) - Math.min(...H) > 2) bad.push(`${tag}: ${card} changes its height ${H}`) }
  if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) bad.push(tag + ': sideways scroll');
  if (shots) { let k = 0; for (const s of await p.$$('#t-read > .s3sp, #t-read > section')) await s.screenshot({ path: `${shots}/s${String(k++).padStart(2, '0')}_${width}.png` }) }
  if (await p.$eval('#jsErr', e => !e.hidden)) bad.push(tag + ': error box'); if (errs.length) bad.push(tag + ': ' + errs.join(' | ')); await p.close();
}
{ const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.setViewport({ width: 1400, height: 900 }); await p.goto(file);
  for (const [card, ctl] of ST) { await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(1200); if (/Pause/.test(await p.$eval(`#${ctl}-p`, e => e.textContent))) bad.push('reduced motion: ' + card + ' plays') } await p.close();
  for (const [h, t] of [['rd-s4', 't-adv'], ['stg-hero', 't-adv'], ['rd-s6', 't-adv'], ['t-trace', 't-trace'], ['dbg-tree', 't-debug'], ['l0-time', 't-read']]) { const q = await b.newPage(); await q.goto(file + '#' + h); await wait(300); if (await q.$eval('#' + t, e => e.hidden)) bad.push(`#${h} does not open ${t}`); await q.close() } }
await b.close(); console.log(bad.length ? bad.join('\n') : 'figures ok'); process.exit(bad.length ? 1 : 0);
