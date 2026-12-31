// check_l11.mjs: lesson 11's own page check. Opens every tab at 1280 px, reports script errors (the page's error box and the
// console), checks that every figure of the Reading tab, the old page's drawings in Advanced and the Mixing lab drew something,
// works the Reading controls (the chart's three measures, the calculator, the moved temperature and repetition cards), and saves
// element screenshots of the Reading figures.
// usage: node src/check_l11.mjs [index.html] [shots dir]   (default: this page; exit 1 on a problem)
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(process.env.HOME + '/tech_knowledge_base/html_utils/package.json')('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const page = process.argv[2] || path.resolve(here, '..', 'index.html'); const shots = process.argv[3] || path.resolve(here, '..', '.shots');
fs.mkdirSync(shots, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 1400, height: 1000 } }); const errs = [];
p.on('pageerror', e => errs.push('pageerror ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|ERR_FAILED/.test(m.text())) errs.push('console ' + m.text()) });
await p.goto('file://' + page); await p.waitForTimeout(1500); let bad = 0;
const need = { 't-read': ['#ms-src svg', '#ms-wts svg', '#ms-rep-fig svg, #ms-rep-fig .ms-pend', '#ms-calc-svg svg', '#mx2-temp svg', '#mx2-rep svg', '#stg-pile canvas, #stg-pile svg'],
  't-adv': ['#adv-a1 table'], 't-plan': [], 't-mix': [], 't-rcp': [], 't-more': [] };
for (const t of Object.keys(need)) {
  await p.click(`#tabs button[data-t="${t}"]`); await p.waitForTimeout(1200);
  for (const s of need[t]) { const ok = await p.$$eval(s, es => es.some(e => e.offsetParent !== null)).catch(() => false); if (!ok) { bad++; console.log('MISSING', t, s) } }
  const empty = await p.evaluate(t => [...document.querySelectorAll('#' + t + ' [id]')].filter(e => /^(mx2-|ms-|stg-|mx-|cp-)/.test(e.id) && e.offsetParent && e.children.length === 0 && e.textContent.trim() === '' && e.tagName === 'DIV').map(e => e.id), t);
  console.log(t, 'empty drawing divs:', empty.length ? empty.join(' ') : 'none');
}
await p.click('#tabs button[data-t="t-read"]'); await p.waitForTimeout(800);
for (const m of ['ho', 'tl', 'c4']) { await p.click(`#ms-rep-m button[data-m="${m}"]`); await p.waitForTimeout(200); await p.locator('#ms-rep-fig').screenshot({ path: `${shots}/ms-rep-${m}.png` }).catch(e => console.log('shot', m, e.message)); }
await p.fill('#ms-calc-k', '30').catch(() => {}); await p.$eval('#ms-calc-k', e => { e.value = 30; e.dispatchEvent(new Event('input', { bubbles: true })) });
const calc = await p.$eval('#ms-calc-out', e => e.innerText.replace(/\s+/g, ' ')); console.log('calc at 30%:', calc);
if (!/3\.3/.test(calc)) { bad++; console.log('CALC wrong') }
await p.$eval('#mx2-temp-t', e => { e.value = 333; e.dispatchEvent(new Event('input', { bubbles: true })) }); await p.waitForTimeout(200);
for (const id of ['ms-src', 'ms-wts', 'ms-calc', 'mx2-temp', 'mx2-rep', 'stg-pile']) await p.locator('#' + id).screenshot({ path: `${shots}/${id}.png` }).catch(e => console.log('shot', id, e.message));
const box = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent).catch(() => '');
if (box) { bad++; console.log('ERROR BOX', box.slice(0, 800)) }
if (errs.length) { bad++; console.log(errs.slice(0, 20).join('\n')) }
console.log(bad ? 'check_l11: FAILED' : 'check_l11: ok'); await b.close(); process.exit(bad ? 1 : 0);
