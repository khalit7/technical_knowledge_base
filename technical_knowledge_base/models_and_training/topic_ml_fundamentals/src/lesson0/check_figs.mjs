// Lesson 0's figures in a browser, at 1400 light and 390 dark: the stepper plays by itself in view, has one list item per stage, holds a clicked stage;
// the slider's count matches the table in the text at every cut; eight splits; the outline and the two crosses are drawn; every strip link and core-idea link lands; an address that left this page is forwarded to its lesson;
// no NaN, undefined, clipped figure or sideways scroll. usage: node src/lesson0/check_figs.mjs
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), pp = R('puppeteer');
const url = 'file://' + path.resolve(here, '../../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const b = await pp.launch({ headless: 'shell', args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
try {
  for (const [w, scheme] of [[1400, 'light'], [390, 'dark']]) {
    const p = await b.newPage(), say = m => bad.push(`${w}: ${m}`); p.on('pageerror', e => say(e.message));
    await p.setViewport({ width: w, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(url); await wait(400);
    const row = await p.evaluate(() => [...document.querySelectorAll('#l0-model table tr:nth-child(2) td')].map(x => +x.textContent));
    for (let c = 1; c <= 10; c++) { const n = await p.evaluate(c => { const r = document.getElementById('l0-mr'); r.value = c; r.dispatchEvent(new Event('input')); return [parseInt(document.getElementById('l0-mn').textContent), document.querySelectorAll('#l0-mf svg').length] }, c); if (n[0] !== row[c - 1] || n[1] !== 1) say(`cut ${c}: figure ${n}, table ${row[c - 1]}`) }
    if ((await p.$$('#sx-l0-t li')).length !== 4) say('step list'); await p.$eval('#l0-tc', e => e.scrollIntoView({ block: 'center' })); await wait(1500);
    if (!(await p.$eval('#l0-tk-p', e => /Pause/.test(e.textContent)))) say('stepper did not play in view');
    for (const [i, t] of [[0, '0.678'], [1, '0.319'], [2, '0.258'], [3, 'no line']]) { await p.evaluate(i => document.querySelectorAll('#sx-l0-t li')[i].click(), i); await wait(100); const s = await p.$eval('#l0-tn', e => e.textContent); if (!s.includes(t)) say(`stage ${i}: ${s}`) }
    if ((await p.$$('#l0-tf .l0-row')).length !== 1 || (await p.$$('#l0-gf .l0-x')).length !== 2) say('outline or crosses missing');
    await wait(7000); if (!(await p.$eval('#l0-tn', e => e.textContent)).includes('no line')) say('a clicked stage did not hold');
    const r = await p.evaluate(() => { const t = document.getElementById('t-read'), out = []; if (/\b(NaN|undefined|Infinity)\b/.test(t.innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
      if (t.querySelectorAll('.s3sp').length !== 8) out.push('splits ' + t.querySelectorAll('.s3sp').length);
      t.querySelectorAll('.l0-fig').forEach(f => { const s = f.querySelector('svg'); if (!s) return out.push('empty ' + f.id); const a = s.getBoundingClientRect(); s.querySelectorAll('text').forEach(x => { const q = x.getBoundingClientRect(); if (q.right > a.right + 2 || q.left < a.left - 2) out.push(f.id + ' cuts ' + x.textContent) }) });
      t.querySelectorAll('a[href^="#"]:not([data-tab])').forEach(a => { if (!document.getElementById(a.getAttribute('href').slice(1))) out.push('dead link ' + a.getAttribute('href')) }); return out }); r.forEach(say);
    await p.click('button[data-t=t-more]'); await p.$eval('#l0-strip a[href="#l0-part-3"]', a => a.click()); await wait(300); if (!(await p.$eval('#t-read', e => !e.hidden))) say('strip link did not open Reading');
    const q = await b.newPage(); for (const [h, d] of [['rd-s5', 'the_map_of_ml'], ['t-lab', 'debugging_training']]) { await q.goto('about:blank'); await q.goto(url + '#' + h); await wait(900); if (!q.url().includes(d + '/') || !q.url().endsWith('#' + h)) say('#' + h + ' was not forwarded: ' + q.url()) } await q.close(); await p.close();
  }
} finally { await b.close() }
console.log(bad.join('\n') || 'lesson 0 figures ok'); process.exit(bad.length ? 1 : 0);
