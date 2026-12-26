// The page in a browser at 1400 and 920 px light, 390 px dark, and 1400 under reduced motion: every control and step, page errors, bad text, sideways scroll, small or cut SVG text, autoplay. usage: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell' }); let problems = 0;
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); const mine = [...v.querySelectorAll('svg text')].filter(x => x.closest('.tg-fig'));
      return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: mine.filter(x => +x.getAttribute('font-size') < 12).length, out: mine.filter(x => { const a = x.getBoundingClientRect(), s = x.ownerSVGElement.getBoundingClientRect(); return a.width && (a.left < s.left - 1 || a.right > s.right + 1 || a.bottom > s.bottom + 1) }).map(x => x.textContent) } });
    if (/\bNaN\b|\bundefined\b|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.out.length) probs.push(tag + ' svg text cut: ' + r.out.slice(0, 3)) };
  const at = () => p.$eval('#tg-what-ctl-s', e => +e.value);
  await p.evaluate(() => document.getElementById('tg-what-card').scrollIntoView({ block: 'center' })); await sleep(6500); const v = await at(); if (reduced ? v !== 0 : v < 1) probs.push('autoplay at ' + v);
  if (!reduced) {
    for (const [id, list, n] of [['tg-what', 'sx-tgwhat', 5], ['tg-gym', 'sx-tggym', 6]]) for (let i = 0; i < n; i++) { await p.evaluate((l, i) => document.querySelectorAll('#' + l + '>li')[i].click(), list, i); if (await p.$eval(`#${id}-ctl-s`, e => +e.value) !== i) probs.push(id + ' step ' + i); await scan(id + ' step ' + i); await (await p.$(`#${id}-card`)).screenshot({ path: `${shots}/${id}-${i}-${scheme}-${width}.png` }) }
    await p.evaluate(() => document.querySelectorAll('#tg-mask-fig button').forEach(b => { if (b.getAttribute('aria-expanded') === 'false') b.click() })); await scan('blocks open'); if (await p.$$eval('#tg-mask-fig pre', x => x.filter(e => e.hidden).length)) probs.push('a block stays closed'); await p.evaluate(() => document.querySelectorAll('#tg-mask-fig button').forEach((b, i) => { if (i !== 4) b.click() }));
    for (const [seg, want] of [['tg-proxy-seg', [[108, 95], [108, 80], [108, 0]]], ['tg-token-seg', [27, 26]]]) for (let i = 0; i < want.length; i++) { await p.evaluate((s, i) => document.querySelectorAll('#' + s + ' button')[i].click(), seg, i); await scan(seg + ' ' + i); const got = seg === 'tg-proxy-seg' ? await p.$$eval('#tg-proxy-fig .v', x => x.map(e => +e.textContent)) : await p.$$eval('#tg-token-fig span', x => x.length); if (JSON.stringify(got) !== JSON.stringify(want[i])) probs.push(seg + ' ' + i + ' shows ' + got); await (await p.$('#' + seg.replace('-seg', '-fig'))).screenshot({ path: `${shots}/${seg}-${i}-${scheme}-${width}.png` }) }
    for (const id of ['tg-mask-bar', 'tg-sieve', 'tg-group-one', 'tg-group-fig', 'tg-other-fig']) if (!(await p.evaluate(id => document.getElementById(id).innerHTML.length > 200, id))) probs.push(id + ' empty');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    await p.click('button[data-t=t-adv]'); await sleep(400); await p.evaluate(() => document.querySelectorAll('#t-adv details').forEach(d => d.open = true)); await scan('advanced'); await p.screenshot({ path: `${shots}/adv-${scheme}-${width}.png`, fullPage: true });
    await p.click('button[data-t=t-more]'); await scan('more');
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
