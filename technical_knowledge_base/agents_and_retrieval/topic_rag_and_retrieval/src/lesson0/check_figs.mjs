// Lesson 0's figures in a browser, at 1400 light, 920 light and 390 dark: eight splits, figures inside their frame, no text over other text, links inside the lesson land,
// a clicked step shows its counts, and old addresses of the older tabs land on the last page of the course. Autoplay and step lists: ../check_stages.mjs.
// usage: node src/lesson0/check_figs.mjs [folder for screenshots, outside the repo]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), pp = R('puppeteer');
const url = 'file://' + path.resolve(here, '../../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [], dir = process.argv[2]; if (dir) fs.mkdirSync(dir, { recursive: true });
const NOW = ['106 of 188', 'Reading nothing', '141 from memory', '38 became 51'], ADDRESS = [['l0-course', 't-read'], ['l0-two', 't-read']];
const b = await pp.launch({ headless: 'shell', args: ['--no-sandbox'] });
// the older tabs moved to the last page of the course: old addresses, typed or clicked, must land there on the right tab
const MOVED = [['t-map', 't-map', null], ['map-s-atlas', 't-map', 'map-s-atlas'], ['rd-s4', 't-adv', 'rd-s4'], ['t-adv', 't-adv', null], ['l0-adv', 't-adv', null], ['map%2Ds-atlas', 't-map', 'map-s-atlas'], ['rd-s8', 't-read', 'l0-course']];
for (const [h, tab, el] of MOVED) for (const typed of [true, false]) {
  const p = await b.newPage(); if (typed) await p.goto(url + '#' + h); else { await p.goto(url); await wait(200); await p.evaluate(h => { location.hash = h }, h) } await wait(900);
  const r = await p.evaluate(el => ({ at: location.pathname, tab: [...document.querySelectorAll('.tab')].find(t => !t.hidden)?.id, y: el ? document.getElementById(el)?.getBoundingClientRect().top : 0 }), el);
  if (r.at.includes('choosing_a_retrieval_design') !== (h !== 'rd-s8') || r.tab !== tab || !(Math.abs(r.y) < 400)) bad.push('old address #' + h + (typed ? '' : ' (clicked)') + ' lands on ' + JSON.stringify(r)); await p.close();
}
try {
  for (const [w, scheme] of [[1400, 'light'], [920, 'light'], [390, 'dark']]) {
    const p = await b.newPage(), say = m => bad.push(w + ': ' + m); p.on('pageerror', e => say(e.message));
    await p.setViewport({ width: w, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(url); await wait(400);
    const look = async k => (await p.evaluate(() => { const out = [];
      document.querySelectorAll('#t-read .l0-fig svg').forEach(s => { const f = s.parentElement.id, a = s.getBoundingClientRect(), q = [...s.querySelectorAll('text')].map(x => [x.textContent, x.getBoundingClientRect()]);
        q.forEach(([t, r], i) => { if (r.left < a.left - 1 || r.right > a.right + 1 || r.bottom > a.bottom + 1) out.push(f + ' cuts "' + t + '"');
          q.slice(i + 1).forEach(([u, z]) => { if (Math.min(r.right, z.right) - Math.max(r.left, z.left) > 1 && Math.min(r.bottom, z.bottom) - Math.max(r.top, z.top) > 3) out.push(f + ': "' + t + '" over "' + u + '"') }) });
        s.querySelectorAll('g').forEach(g => { const x = g.querySelector('rect'), t = [...g.querySelectorAll('text')]; if (f === 'l0-pf' && x && t.length < 3) t.forEach(y => { if (y.getBoundingClientRect().width > x.getBoundingClientRect().width - 6) out.push(f + ': "' + y.textContent + '" wider than its box') }) }) });
      return out })).forEach(m => say('step ' + k + ' ' + m));
    for (let i = 0; i < 7; i++) {
      await p.evaluate(i => { const c = (l, k) => document.getElementById(l).children[Math.min(k, document.getElementById(l).children.length - 1)].click(); c('sx-l0-b', i); c('sx-l0-p', i) }, i); await wait(80); await look(i);
      if (i < 4) { const t = await p.$eval('#l0-bn', e => e.textContent); if (!t.includes(NOW[i])) say('count step ' + i + ': ' + t) }
      if (dir && [0, 2, 3, 6].includes(i)) for (const c of ['l0-bc', 'l0-pc']) await (await p.$('#' + c)).screenshot({ path: `${dir}/${c}-${i}-${w}.png` });
    }
    (await p.evaluate(() => { const t = document.getElementById('t-read'), out = [], n = t.querySelectorAll('.s3sp').length; if (n !== 8) out.push('splits ' + n);
      if (/\b(NaN|undefined|Infinity)\b/.test(t.innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
      t.querySelectorAll('a[href^="#"]:not([data-tab])').forEach(a => { if (!document.getElementById(a.getAttribute('href').slice(1))) out.push('dead link ' + a.getAttribute('href')) }); return out })).forEach(say);
    if (dir) await p.screenshot({ path: `${dir}/read-${w}.png`, fullPage: true });
    if (dir) for (const id of await p.$$eval('#t-read section', s => s.map(x => x.id))) { const h = await p.evaluateHandle(id => document.getElementById(id).closest('.s3sp') || document.getElementById(id), id); await h.asElement().screenshot({ path: `${dir}/${id}-${w}.png` }) }
    for (const [h, tab] of ADDRESS) { await p.goto('about:blank'); await p.goto(url + '#' + h); await wait(600);
      const [open, y] = await p.evaluate(h => [document.querySelector('.tab:not([hidden])').id, document.getElementById(h).getBoundingClientRect().top], h); if (open !== tab || (!h.startsWith('t-') && (y < -5 || y > 500))) say('#' + h + ': ' + open + ', ' + Math.round(y) + ' px') }
    await p.close();
  }
} finally { await b.close() }
console.log(bad.join('\n') || 'lesson 0 figures ok'); process.exit(bad.length ? 1 : 0);
