// The page in a browser: every tab in three widths without errors, NaN or sideways scroll; the drawing plays by itself in view, stops at a control, has one list item for each step, stays still under reduced motion,
// and no text leaves its box; every closed block opens; every link inside the page lands; no login name, host name or local path in the files.   usage: node src/check_stages.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const file = 'file://' + path.resolve(here, '../index.html'), shots = process.argv[2], problems = [], wait = ms => new Promise(r => setTimeout(r, ms));
if (shots) fs.mkdirSync(shots, { recursive: true });
const user = os.userInfo().username, host = os.hostname(), all = [];
const walk = d => fs.readdirSync(d, { withFileTypes: true }).forEach(e => e.isDirectory() ? walk(path.join(d, e.name)) : all.push(path.join(d, e.name))); walk(path.resolve(here, '..'));
for (const f of all.filter(f => /\.(html|js|mjs|md|py|sh|json)$/.test(f))) { const s = fs.readFileSync(f, 'utf8');
  if (new RegExp('(^|[^A-Za-z0-9_])' + user + '([^A-Za-z0-9_]|$)').test(s) || (host.length > 2 && new RegExp('\\b' + host + '\\b').test(s)) || /\/home\/\w|\/Users\/\w|\/tmp\/cl/.test(s)) problems.push('privacy: ' + path.relative(here, f)); }
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'], executablePath: process.env.CHROME_PATH || undefined }); let figs = 0;
for (const [scheme, width, still] of [['light', 1400], ['light', 920], ['dark', 390], ['light', 1400, 1]]) {
  const p = await b.newPage(), tag = `${scheme} ${width}${still ? ' still' : ''}`; p.on('pageerror', e => problems.push(tag + ' ' + e.message)); p.on('console', m => m.type() === 'error' && !/kb_index\.json/.test(m.text()) && problems.push(tag + ' ' + m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }]); await p.goto(file); await p.evaluate(() => localStorage.clear()); await p.goto(file);   await wait(400);   // cleared because the page remembers the last tab
  const pos = () => p.$eval('#md-wctl input[type=range]', r => +r.value);
  await p.$eval('#md-wcard', e => e.scrollIntoView({ block: 'center' })); const a = await pos(); let c = a; for (let k = 0; k < 24 && c === a && !(still && k > 12); k++) { await wait(500); c = await pos() }
  if (still ? c !== a : c === a) problems.push(`${tag}: the drawing ${still ? 'moves under reduced motion' : 'does not play in view'}`);
  const [n, li] = await p.evaluate(() => [+document.querySelector('#md-wctl input[type=range]').max - +document.querySelector('#md-wctl input[type=range]').min + 1, document.querySelectorAll('#sx-md > li').length]); if (n !== li) problems.push(`${tag}: ${n} steps, ${li} list items`);
  for (let s = 0; s < n; s++) { await p.$eval('#md-wctl input[type=range]', (r, s) => { r.value = +r.min + s; r.dispatchEvent(new Event('input', { bubbles: true })) }, s); await wait(60); figs++;
    const o = await p.evaluate(() => { const v = document.querySelector('#md-wfig svg').getBoundingClientRect(), t = [...document.querySelectorAll('#md-wfig svg text')].map(x => [x.textContent, x.getBoundingClientRect()]), bad = [];
      t.forEach(([s, r], i) => { if (r.right > v.right + 1 || r.left < v.left - 1 || r.bottom > v.bottom + 1) bad.push('outside: ' + s); t.slice(i + 1).forEach(([s2, q]) => { if (r.right - 1 > q.left && q.right - 1 > r.left && r.bottom - 4 > q.top && q.bottom - 4 > r.top) bad.push(s + ' over ' + s2) }) }); return bad });
    o.forEach(x => problems.push(`${tag} step ${s + 1}: ${x}`)); }
  const h = await pos(); await wait(5200); if (await pos() !== h) problems.push(`${tag}: goes on after a control`);
  for (const t of await p.$$eval('#tabs button', x => x.map(y => y.dataset.t))) { await p.click(`button[data-t=${t}]`); await wait(300); await p.$$eval(`#${t} details`, x => x.forEach(d => d.open = true)); await wait(150);
    const r = await p.evaluate(t => { const c = document.getElementById(t).cloneNode(true); c.querySelectorAll('pre,code,style,script').forEach(x => x.remove()); const e = document.getElementById('jsErr'); return [/\b(NaN|undefined|Infinity)\b/.test(c.textContent), document.documentElement.scrollWidth > innerWidth + 1, !e.hidden && e.textContent] }, t); if (r.some(Boolean)) problems.push(`${tag} ${t}: ${r}`);
    if (shots) await p.screenshot({ path: `${shots}/${t}_${width}_${scheme}.png`, fullPage: true }); }
  if (width === 920) for (const id of await p.$$eval('a[href^="#md-"]', x => [...new Set(x.map(y => y.getAttribute('href').slice(1)))])) { await p.goto('about:blank'); await p.goto(file + '#' + id); await wait(250); if (!await p.evaluate(id => { const e = document.getElementById(id); return e && e.getBoundingClientRect().height > 0 }, id)) problems.push('hash does not open: ' + id); }
  await p.close(); }
await b.close(); console.log(`${figs} drawings looked at; problems ${problems.length}`); problems.forEach(x => console.log(' ', x)); process.exit(problems.length ? 1 : 0);
