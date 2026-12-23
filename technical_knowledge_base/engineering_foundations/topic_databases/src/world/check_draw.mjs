// Opens demo.html in headless Chrome at 390, 600, 920, 1000, 1100 and 1400 px in light and dark and checks every drawing:
// no script error, NaN or undefined; no sideways scroll; every SVG text at least 12 px, inside its SVG, and clear of every other text;
// the four SQL boxes run and give what they must; no text of HTML drawings under 12 px or clipped; text contrast at least 3 : 1 against the card; the strip on one line; COURSE in world_draw.js equal to the table in ../course.md.
// usage: node check_draw.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const problems = []; let texts = 0, figures = 0, scripts = 0;
await import(path.join(here, 'world_draw.js'));
// the course table
const C = globalThis.DBW.COURSE, md = fs.readFileSync(path.join(here, '../course.md'), 'utf8').split('\n').filter(l => l.startsWith('| '));
let part = 0; const seen = [], strip = s => s.replace(/\s*\([^()]*\)$/, '');       // course.md: a part's row is | **Part n** | **name** | question |, a lesson's | n | title (what happens to the page) | question | stage | "slogan" | path |
for (const l of md) { const c = l.split('|').map(s => s.trim()).slice(1, -1), p = (c[0] || '').match(/^\*\*Part (\d)\*\*$/);
  if (p) { part = +p[1]; const q = C.parts[part - 1]; if ('**' + q.name + '**' !== c[1]) problems.push('part name ' + c[1]); if (q.question !== c[2]) problems.push('part question ' + c[2]); continue }
  if (!/^\d+$/.test(c[0]) || c.length !== 6) continue;
  const n = +c[0], L = C.lessons[n]; seen.push(n); if (L.title !== strip(c[1])) problems.push(`lesson ${n} title: ${L.title} / ${strip(c[1])}`); if (L.question !== c[2]) problems.push(`lesson ${n} question`);
  if (n < 18 && L.slogan !== c[4].replace(/^"|"$/g, '')) problems.push(`lesson ${n} slogan`); if (!!L.wider !== (c[5] === 'wider')) problems.push(`lesson ${n} core or wider`); if (n < 18 && globalThis.DBW.partOf(n).n !== part) problems.push(`lesson ${n} part`) }
if (seen.join() !== [...Array(19).keys()].join() || part !== 5) problems.push('course.md rows read: ' + seen); if ((globalThis.DBW.courseMap({}).match(/class="pt/g) || []).length !== 6) problems.push('course map: not six cards');
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
for (const scheme of ['light', 'dark']) for (const width of [390, 600, 920, 1000, 1100, 1400]) {
  const p = await b.newPage(), tag = `${scheme} ${width}`; p.on('pageerror', e => problems.push(tag + ' error ' + e.message)); p.on('console', m => { if (m.type() === 'error') problems.push(tag + ' console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto('file://' + path.join(here, 'demo.html')); if (scheme === 'light' && width === 390) { const e = await p.evaluate(() => [...document.querySelectorAll('.fig *, .sql *')].filter(e => e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 12).length); if (e) problems.push(e + ' pieces of HTML text under 12 px') } await p.evaluate(() => window.READY); { const e = await p.evaluate(() => { const o = [], q = [...document.querySelectorAll('.sql')], t = q.map(x => x.textContent); if (!t[0].includes('gave the same')) o.push('box 1: not the same as PostgreSQL'); if (!t[1].includes('differ here')) o.push('box 2: no difference shown'); if (!t[2].includes('26')) o.push('box 3'); if (!t[3].includes('no such table') || !t[3].includes('1 row')) o.push('box 4'); for (const x of q) for (const y of x.querySelectorAll('*')) if (y.scrollWidth > y.clientWidth + 1 && getComputedStyle(y).display !== 'inline') o.push('SQL box clipped: ' + y.className + ' ' + y.textContent.slice(0, 30)); return o }); e.forEach(x => problems.push(tag + ' ' + x)) }
  if (scheme === 'light' && width === 390) { const rec = JSON.parse(fs.readFileSync(path.join(here, 'runs/recorded.json'), 'utf8')), wide = fs.readFileSync(path.join(here, 'by_hand.py'), 'utf8').match(/WIDE_SQL = '(.*)'/)[1].replace(/\\n/g, '\n');   // every by-hand script on the page's engine against PostgreSQL's record
    const d = await p.evaluate(async (rec, wide) => { const o = []; for (const [k, v] of Object.entries(rec)) { const a = (await DBW.runFresh(v.sql, k.startsWith('wide') ? wide : '')).pop(), b = v.pg[v.pg.length - 1]; if (JSON.stringify(a.rows) !== JSON.stringify(b.rows) || a.error) o.push(k) } return o }, rec, wide); scripts = Object.keys(rec).length; if (d.join() !== 'window.top_nulls') problems.push('scripts whose answer differs between the page and PostgreSQL: ' + d) }
  const r = await p.evaluate(() => {
    const out = [], rgb = s => { const m = s.match(/[\d.]+/g).map(Number); return s.startsWith('color(srgb') ? m.slice(0, 3).map(v => v * 255) : m }, lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2] };
    const card = lum(rgb(getComputedStyle(document.querySelector('.card')).backgroundColor)); let texts = 0, figures = 0;
    if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
    if (/NaN|undefined|Infinity/.test([...document.querySelectorAll('svg')].map(s => s.outerHTML).join() + [...document.querySelectorAll('.fig')].map(f => f.querySelector('svg') ? '' : f.innerHTML).join())) out.push('NaN or undefined');
    for (const f of document.querySelectorAll('.fig')) { figures++; const name = f.previousElementSibling.textContent, s = f.querySelector('svg');
      if (!f.innerHTML) out.push(name + ': empty');
      if (!s) { for (const e of f.querySelectorAll('*')) if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && !(e.classList.contains('nm') && e.clientWidth <= 1)) out.push(name + ': clipped ' + e.className + ' ' + e.textContent.slice(0, 40)); if (f.dataset.kind === 'strip' && [...f.querySelectorAll('li')].some(e => e.getBoundingClientRect().right > f.getBoundingClientRect().right + 1 || e.scrollWidth > e.clientWidth + 1)) out.push(name + ': strip wider than its place'); if (f.dataset.kind === 'strip' && f.querySelector('ol').offsetHeight > 36) out.push(name + ': strip not on one line'); continue }
      const box = s.getBoundingClientRect(), k = box.width / s.viewBox.baseVal.width, T = [...s.querySelectorAll('text')].map(t => ({ t: t.textContent, b: t.getBoundingClientRect(), fs: parseFloat(t.getAttribute('font-size')) * k, c: lum(rgb(getComputedStyle(t).fill)), on: t.getAttribute('fill') === 'var(--on)' }));
      if (k < .999) out.push(name + ': scaled down to ' + k.toFixed(3));
      T.forEach((a, i) => { texts++; if (a.fs < 11.99) out.push(`${name}: "${a.t}" at ${a.fs.toFixed(1)} px`);
        if (a.b.left < box.left - 1 || a.b.right > box.right + 1 || a.b.top < box.top - 1 || a.b.bottom > box.bottom + 2) out.push(`${name}: "${a.t}" leaves the drawing`);
        const cr = (Math.max(a.c, card) + .05) / (Math.min(a.c, card) + .05); if (!a.on && cr < 3) out.push(`${name}: "${a.t}" contrast ${cr.toFixed(1)}`);
        for (const q of T.slice(i + 1)) { const w = Math.min(a.b.right, q.b.right) - Math.max(a.b.left, q.b.left), h = Math.min(a.b.bottom, q.b.bottom) - Math.max(a.b.top, q.b.top); if (w > 1 && h > 3.5) out.push(`${name}: "${a.t}" over "${q.t}"`) } }) }
    return { out, texts, figures } });
  texts += r.texts; figures += r.figures; r.out.forEach(o => problems.push(tag + ' ' + o));
  if (shots) await p.screenshot({ path: path.join(shots, `demo_${scheme}_${width}.png`), fullPage: true }); await p.close() }
await b.close();
problems.forEach(p => console.log('PROBLEM', p)); console.log((problems.length ? 'FAIL' : 'OK') + `: ${scripts} scripts on the page's SQLite, ${figures} drawings, ${texts} labels, 6 widths, 2 themes, ${problems.length} problems`); process.exit(problems.length ? 1 : 0);
