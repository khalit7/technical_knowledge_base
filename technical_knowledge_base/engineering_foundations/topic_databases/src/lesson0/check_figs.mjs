// Lesson 0's figures in a browser, at 1400 light and 390 dark: both steppers play by themselves in view, have one list item per stage and hold a clicked stage;
// the live boxes run and agree with PostgreSQL's recorded answer, also with the 4 changed to a 1; nine splits; every link inside the lesson lands; a strip link opens Reading;
// old addresses open the right tab at the right place (Advanced for rd-* and g-*); no NaN, undefined, clipped figure, cut-off code or sideways scroll.
// usage: node src/lesson0/check_figs.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), R = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), pp = R('puppeteer');
const url = 'file://' + path.resolve(here, '../../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const STEPS = [
  { card: 'l0-kc', ctl: 'l0-kk', list: 'sx-l0-k', now: 'l0-kn', says: ['10,000 messages', 'empty', 'Half', 'Killed', 'JSONDecodeError'] },
  { card: 'l0-wc', ctl: 'l0-wk', list: 'sx-l0-w', now: 'l0-wn', says: ['8 messages', '8 messages', "ninth is Emma's", "ninth is Karim's"] }];
const ADDRESS = [['rd-s4', 't-adv'], ['rd-kids', 't-adv'], ['g-wal', 't-adv'], ['t-sql', 't-sql'], ['t-atlas', 't-atlas'], ['l0-course', 't-read'], ['t-read', 't-read']];
const b = await pp.launch({ headless: 'shell', args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
try {
  for (const [w, scheme] of [[1400, 'light'], [390, 'dark']]) {
    const p = await b.newPage(), say = m => bad.push(w + ': ' + m);
    const text = s => p.$eval(s, e => e.textContent), click = (l, i) => p.evaluate((l, i) => document.querySelectorAll('#' + l + ' li')[i].click(), l, i);
    p.on('pageerror', e => say(e.message));
    await p.setViewport({ width: w, height: 900 });
    await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
    await p.goto(url); await wait(400);
    for (const s of STEPS) {
      if ((await p.$$('#' + s.list + ' li')).length !== s.says.length) say(s.list + ' items');
      await p.$eval('#' + s.card, e => e.scrollIntoView({ block: 'center' })); await wait(1200);
      if (!(await text('#' + s.ctl + '-p')).includes('Pause')) say(s.ctl + ' did not play in view');
      for (let i = 0; i < s.says.length; i++) { await click(s.list, i); await wait(60); const t = await text('#' + s.now); if (!t.includes(s.says[i])) say(s.list + ' ' + i + ': ' + t) }
      await click(s.list, 1); await wait(5200);
      if (!(await text('#' + s.now)).includes(s.says[1])) say(s.list + ': a clicked stage did not hold');
    }
    const run = id => p.evaluate(async id => { const e = document.getElementById(id); await e.runSql(); return e.querySelector('.res').innerText }, id);
    for (const id of ['l0-q1', 'l0-q2']) { const s = await run(id); if (!s.includes('PostgreSQL 18.7 gave the same')) say(id + ': ' + s) }
    await p.$eval('#l0-q1 textarea', e => { e.value = e.value.replace('= 4', '= 1') });
    if (!(await run('l0-q1')).includes('4 rows')) say('chat 1 does not give 4 rows');
    const found = await p.evaluate(() => {
      const t = document.getElementById('t-read'), out = [], n = t.querySelectorAll('.s3sp').length;
      if (/\b(NaN|undefined|Infinity)\b/.test(t.innerText)) out.push('NaN or undefined');
      if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
      if (n !== 9) out.push('splits ' + n);
      t.querySelectorAll('.l0-fig').forEach(f => {
        const s = f.querySelector('svg');
        if (!s) { if (!f.querySelector('.dbw-t,.dbw-tl')) out.push('empty ' + f.id); return }
        const a = s.getBoundingClientRect();
        s.querySelectorAll('text').forEach(x => { const q = x.getBoundingClientRect(); if (q.right > a.right + 2 || q.left < a.left - 2) out.push(f.id + ' cuts ' + x.textContent) });
      });
      if (innerWidth > 1000) t.querySelectorAll('pre').forEach(e => { if (e.offsetParent && e.scrollWidth > e.clientWidth + 1) out.push('code cut off: ' + (e.id || e.textContent.slice(0, 30))) });
      t.querySelectorAll('a[href^="#"]:not([data-tab])').forEach(a => { if (!document.getElementById(a.getAttribute('href').slice(1))) out.push('dead link ' + a.getAttribute('href')) });
      return out;
    });
    found.forEach(say);
    await p.click('button[data-t=t-more]');
    await p.$eval('#l0-strip a[href="#l0-part-3"]', a => a.click()); await wait(300);
    if (!(await p.$eval('#t-read', e => !e.hidden))) say('strip link did not open Reading');
    for (const [h, tab] of ADDRESS) {
      await p.goto('about:blank'); await p.goto(url + '#' + h); await wait(700);
      const [open, y] = await p.evaluate(h => [document.querySelector('.tab:not([hidden])').id, document.getElementById(h).getBoundingClientRect().top], h);
      if (open !== tab || (!h.startsWith('t-') && (y < -5 || y > 450))) say('#' + h + ': ' + open + ', ' + Math.round(y) + ' px');
    }
    await p.close();
  }
} finally { await b.close() }
console.log(bad.join('\n') || 'lesson 0 figures ok');
process.exit(bad.length ? 1 : 0);
