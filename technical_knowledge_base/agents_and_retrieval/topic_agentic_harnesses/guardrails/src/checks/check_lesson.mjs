// The Reading tab in a browser at 1400, 920 (light) and 390 px (dark): both animations play by themselves, each step says the right counts, the cards keep their height, no text is cut or tiny, printed code fits.
// usage: node src/checks/check_lesson.mjs <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder'); fs.mkdirSync(shots, { recursive: true });
const wait = ms => new Promise(r => setTimeout(r, ms)), b = await puppeteer.launch({ headless: 'shell' }); let bad = [];
for (const [scheme, width] of [['light', 1400], ['light', 920], ['dark', 390]]) {
  const p = await b.newPage(), t = scheme + ' ' + width; p.on('pageerror', e => bad.push(t + ' error ' + e.message)); await p.setViewport({ width, height: 950 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto(file); await wait(400);
  const set = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v), h = id => p.$eval('#' + id, e => Math.round(e.getBoundingClientRect().height)), txt = id => p.$eval('#' + id, e => e.textContent.replace(/\s+/g, ' '));
  const scan = async w => (await p.evaluate(() => { const o = [], v = document.getElementById('t-read'); if (document.documentElement.scrollWidth > innerWidth) o.push('sideways'); if (/NaN|undefined/.test(v.innerText)) o.push('bad text');
    v.querySelectorAll('svg text').forEach(x => { const q = x.getBoundingClientRect(), s = x.ownerSVGElement.getBoundingClientRect(); if (q.width && (q.right > s.right + 2 || q.left < s.left - 2)) o.push('cut: ' + x.textContent); if (q.width && parseFloat(getComputedStyle(x).fontSize) < 11) o.push('small: ' + x.textContent) }); return o })).forEach(x => bad.push(`${t} ${w}: ${x}`));
  for (const [card, ctl, n] of [['gr-line-card', 'gr-line-ctl', 5], ['gr-pl-card', 'gr-pl-ctl', 5]]) {
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(6000); if (+(await p.$eval(`#${ctl}-s`, e => e.value)) < 1) bad.push(`${t}: ${card} does not play by itself`);
    const hs = []; for (let i = 0; i < n; i++) { await set(ctl + '-s', i); await scan(card + ' step ' + i); hs.push(await h(card)); if (i === 0 || i === 2 || i === 4) await (await p.$('#' + card)).screenshot({ path: `${shots}/${card}-${i}-${scheme}-${width}.png` }) } if (Math.max(...hs) - Math.min(...hs) > 2) bad.push(`${t}: ${card} jumps ${hs}`);
    if (card === 'gr-line-card') { const list = await p.$$eval('#sx-grline>li', l => l.map(x => x.textContent)), D = await p.evaluate(() => GRL.curve); for (const [i, th] of [.5, .99, .01, .0001, .000001].entries()) { const c = D.find(c => Math.abs(c[0] - th) < 1e-9); for (const v of [c[1], c[2]]) if (!new RegExp('(^|\\D)' + v + '(\\D|$)').test(list[i])) bad.push(`threshold step ${i + 1} lacks ${v}`) } }
  }
  for (const [m, w] of [[1, '1'], [100, '50'], [1000, '92'], [10, '9']]) { await p.click(`#gr-rare-seg button[data-m="${m}"]`); const s = await txt('gr-rare-fig'); if (!s.includes(w + ' real')) bad.push(`${t}: rare ${m}: ${s}`) }
  if (!(await p.$eval('#gr-lap', e => e.innerHTML.length > 400))) bad.push(t + ': the lap is empty'); await (await p.$('#gr-lap')).screenshot({ path: `${shots}/lap-${scheme}-${width}.png` });
  for (const pre of await p.$$eval('#t-read pre.gr-code', x => x.map(e => e.scrollWidth - e.clientWidth))) if (width > 800 && pre > 0) bad.push(`${t}: code wider than its box by ${pre}`);
  await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true }); await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open'); await p.close();
}
for (const width of [820, 1024, 1180]) { const p = await b.newPage(); await p.setViewport({ width, height: 900 }); await p.goto(file); await wait(300); const o = await p.$$eval('#t-read pre.gr-code', x => x.map(e => e.scrollWidth - e.clientWidth)); if (o.some(v => v > 0)) bad.push(`${width}: code wider than its box ${o}`); await p.close() }
await b.close(); console.log('problems', bad.length); bad.forEach(x => console.log(' -', x)); process.exit(bad.length ? 1 : 0);
