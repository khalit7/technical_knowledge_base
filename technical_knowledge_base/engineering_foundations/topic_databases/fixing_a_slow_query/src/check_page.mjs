// The page in a browser: the switch of the statement list, the OFFSET stepper (plays when seen, one list item per screen, reaches its end), every figure drawn in both tabs, no errors, NaN, undefined, sideways scroll or label outside its drawing.
// usage: node check_page.mjs      (needs html_utils' node_modules)
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const b = await puppeteer.launch({ headless: 'shell' });
for (const [scheme, width] of [['light', 1400], ['dark', 1000], ['dark', 390]]) {
  const p = await b.newPage(), t = scheme + ' ' + width; p.on('pageerror', e => bad.push(t + ': ' + e.message));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(file + '#t-read'); await wait(500);
  const first = () => p.$eval('#fq-bars', e => e.querySelector('text').textContent);
  if (await first() !== 'daily report') bad.push(t + ': by one call, the first is ' + await first());
  await p.$eval('#fq-bars-seg button[data-m="total"]', e => e.click()); if (await first() !== 'start screen, list') bad.push(t + ': by the total, the first is ' + await first());
  await p.$eval('#fq-off-card', e => e.scrollIntoView({ block: 'center' })); await wait(700);
  if (!/Pause/.test(await p.$eval('#fq-off-ctl-p', e => e.textContent))) bad.push(t + ': the stepper did not play when seen');
  if (await p.$eval('#sx-off', e => e.children.length) !== 4) bad.push(t + ': steps');
  await p.$eval('#sx-off li:last-child', e => e.click()); const o = await p.$eval('#fq-off', e => e.textContent); if (!o.includes('497 pages') || !o.includes('5 pages')) bad.push(t + ': last screen: ' + o);
  for (const tab of ['t-read', 't-adv']) {
    await p.$eval(`#tabs button[data-t="${tab}"]`, e => e.click()); await wait(400);
    bad.push(...(await p.evaluate(tab => { const out = [], el = document.getElementById(tab); if (document.documentElement.scrollWidth > innerWidth + 1) out.push('sideways scroll');
      if (/\bNaN\b|undefined/.test(el.innerText)) out.push('NaN or undefined');
      const ids = tab === 't-read' ? ['fq-bars', 'fq-order', 'fq-hour1', 'fq-trips', 'fq-day', 'fq-off', 'fq-spillf', 'fq-hour'] : ['rd-page', 'rd-app', 'rd-n1-bars', 'rd-spill', 'rd-par', 'rd-gen'];
      ids.forEach(i => { if (!document.getElementById(i)?.innerHTML.trim()) out.push(i + ' is empty') });
      if (tab === 't-read') el.querySelectorAll('.fq-fig svg').forEach(s => { const r = s.getBoundingClientRect(); s.querySelectorAll('text').forEach(x => { const q = x.getBoundingClientRect(); if (q.right > r.right + 1.5 || q.left < r.left - 1.5) out.push('outside its drawing: ' + x.textContent) }) }); return out }, tab)).map(x => `${t} ${tab}: ${x}`));
  }
  await p.close();
}
await b.close(); bad.forEach(x => console.log(x)); console.log('problems:', bad.length); process.exit(bad.length ? 1 : 0);
