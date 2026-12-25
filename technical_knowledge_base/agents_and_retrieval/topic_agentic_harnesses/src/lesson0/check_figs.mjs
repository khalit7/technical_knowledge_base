// Lesson 0's figures in a browser, at 1400 light, 920 light and 390 dark: nine splits, two columns at 1400, no text over other text or outside its drawing, every step of the loop shows its message,
// links inside the lesson land, the bars have the widths of the numbers beside them, and old addresses (#rd-s4) open Advanced. Autoplay and step lists: ../check_stages.mjs.
// usage: node src/lesson0/check_figs.mjs [folder for screenshots, outside the repo]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), pp = R('puppeteer');
const url = 'file://' + path.resolve(here, '../../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [], dir = process.argv[2]; if (dir) fs.mkdirSync(dir, { recursive: true });
const NOW = ['Please fix it', 'read_file', 'Amounts of money', 'edit_file', 'Changed kiosk/money.py', 'run_command', 'exit code 0', 'The fix has been applied'];
const ADDRESS = [['l0-course', 't-read'], ['l0-worth', 't-read'], ['rd-s4', 't-adv'], ['rd-iq', 't-adv'], ['rd-s8', 't-adv'], ['t-loop', 't-loop'], ['t-adv', 't-adv']];
const b = await pp.launch({ headless: 'shell', args: ['--no-sandbox'] });
try {
  for (const [w, scheme] of [[1400, 'light'], [920, 'light'], [390, 'dark']]) {
    const p = await b.newPage(), say = m => bad.push(w + ': ' + m); p.on('pageerror', e => say(e.message));
    await p.setViewport({ width: w, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto(url); await p.evaluate(() => localStorage.clear()); await p.goto(url); await wait(400);   // the page remembers its last tab
    const look = async k => (await p.evaluate(() => { const out = [];
      document.querySelectorAll('#t-read .l0-fig svg').forEach(s => { const f = s.closest('.l0-fig').id, a = s.getBoundingClientRect(), q = [...s.querySelectorAll('text')].map(x => [x.textContent, x.getBoundingClientRect()]); if (!a.width) out.push(f + ' has no width');
        q.forEach(([t, r], i) => { if (r.left < a.left - 1 || r.right > a.right + 1 || r.bottom > a.bottom + 1) out.push(f + ' cuts "' + t + '"');
          q.slice(i + 1).forEach(([u, z]) => { if (Math.min(r.right, z.right) - Math.max(r.left, z.left) > 1 && Math.min(r.bottom, z.bottom) - Math.max(r.top, z.top) > 3) out.push(f + ': "' + t + '" over "' + u + '"') }) }) });
      return out })).forEach(m => say('step ' + k + ' ' + m));
    for (let i = 0; i < NOW.length; i++) {
      await p.evaluate(i => document.getElementById('sx-l0-l').children[i].click(), i); await wait(80); await look(i);
      const t = await p.$eval('#l0-lm', e => e.textContent); if (!t.includes(NOW[i])) say('loop step ' + i + ': ' + t.slice(0, 80));
      if (dir && [0, 3, 7].includes(i)) await (await p.$('#l0-lc')).screenshot({ path: `${dir}/loop-${i}-${w}.png` });
    }
    (await p.evaluate(wide => { const t = document.getElementById('t-read'), out = [], sp = [...t.querySelectorAll('.s3sp')]; if (sp.length !== 9) out.push('splits ' + sp.length);
      if (wide) sp.forEach(s => { const l = s.querySelector('.s3L').getBoundingClientRect(), r = s.querySelector('.s3R').getBoundingClientRect(); if (r.left < l.right - 2) out.push('not two columns: ' + s.querySelector('section').id) });
      if (/\b(NaN|undefined|Infinity)\b/.test(t.innerText)) out.push('NaN or undefined'); if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
      t.querySelectorAll('.l0-bar').forEach(x => { const r = x.querySelector('.tr').getBoundingClientRect(), v = x.querySelector('i').getBoundingClientRect().width / r.width; if (x.textContent.includes('%') && Math.abs(v * 100 - parseFloat(x.querySelector('b').textContent)) > 1.5) out.push('bar ' + x.textContent) });
      t.querySelectorAll('a[href^="#"]:not([data-tab])').forEach(a => { if (!document.getElementById(a.getAttribute('href').slice(1))) out.push('dead link ' + a.getAttribute('href')) }); return out }, w === 1400)).forEach(say);
    if (dir) for (const id of await p.$$eval('#t-read section', s => s.map(x => x.id))) { const h = await p.evaluateHandle(id => document.getElementById(id).closest('.s3sp') || document.getElementById(id), id); await h.asElement().screenshot({ path: `${dir}/${id}-${w}.png` }) }
    for (const [h, tab] of ADDRESS) for (const typed of [true, false]) { await p.goto('about:blank'); await p.goto(typed ? url + '#' + h : url); if (!typed) { await wait(200); await p.evaluate(h => { location.hash = h }, h) } await wait(600);
      const [open, y, end] = await p.evaluate(h => [document.querySelector('.tab:not([hidden])').id, document.getElementById(h).getBoundingClientRect().top, innerHeight + scrollY >= document.documentElement.scrollHeight - 2], h);   // end: the page cannot scroll further (the last short sections of a tab)
      if (open !== tab || (!h.startsWith('t-') && (y < -5 || y > (end ? 900 : 500)))) say('#' + h + (typed ? '' : ' (clicked)') + ': ' + open + ', ' + Math.round(y) + ' px') }
    await p.close();
  }
} finally { await b.close() }
console.log(bad.join('\n') || 'lesson 0 figures ok'); process.exit(bad.length ? 1 : 0);
