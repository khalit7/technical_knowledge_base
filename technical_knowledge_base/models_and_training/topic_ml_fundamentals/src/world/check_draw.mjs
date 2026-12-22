// Opens demo.html in headless Chrome at 390, 600, 920, 1000, 1100 and 1400 px in light and dark and checks every drawing:
// no script error, NaN or undefined; no sideways scroll; every SVG text at least 12 px, inside its SVG, and clear of every other text;
// text contrast at least 3 : 1 against the card; the strip on one line; COURSE in world_draw.js equal to the table in ../course.md.
// usage: node check_draw.mjs [folder for screenshots]
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const problems = []; let texts = 0, figures = 0;
await import(path.join(here, 'world_draw.js'));
// the course table
const C = globalThis.MLW.COURSE, md = fs.readFileSync(path.join(here, '../course.md'), 'utf8').split('\n').filter(l => l.startsWith('| '));
let part = 0; const seen = [], strip = s => s.replace(/\s*\([^()]*\)$/, '');       // course.md: a part's row is | **Part n** | **name** | question |, a lesson's | n | title (what happens to the page) | question | stage | "slogan" | path |
for (const l of md) { const c = l.split('|').map(s => s.trim()).slice(1, -1), p = (c[0] || '').match(/^\*\*Part (\d)\*\*$/);
  if (p) { part = +p[1]; const q = C.parts[part - 1]; if ('**' + q.name + '**' !== c[1]) problems.push('part name ' + c[1]); if (q.question !== c[2]) problems.push('part question ' + c[2]); continue }
  if (!/^\d+$/.test(c[0]) || c.length !== 6) continue;
  const n = +c[0], L = C.lessons[n]; seen.push(n); if (L.title !== strip(c[1])) problems.push(`lesson ${n} title: ${L.title} / ${strip(c[1])}`); if (L.question !== c[2]) problems.push(`lesson ${n} question`);
  if (n < 15 && L.slogan !== c[4].replace(/^"|"$/g, '')) problems.push(`lesson ${n} slogan`); if (!!L.wider !== (c[5] === 'wider')) problems.push(`lesson ${n} core or wider`); if (n < 15 && globalThis.MLW.partOf(n).n !== part) problems.push(`lesson ${n} part`) }
if (seen.join() !== [...Array(16).keys()].join() || part !== 4) problems.push('course.md rows read: ' + seen); if ((globalThis.MLW.courseMap({}).match(/class="pt/g) || []).length !== 5) problems.push('course map: not five cards');
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
for (const scheme of ['light', 'dark']) for (const width of [390, 600, 920, 1000, 1100, 1400]) {
  const p = await b.newPage(), tag = `${scheme} ${width}`; p.on('pageerror', e => problems.push(tag + ' error ' + e.message)); p.on('console', m => { if (m.type() === 'error') problems.push(tag + ' console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto('file://' + path.join(here, 'demo.html')); if (scheme === 'light' && width === 390) { const e = await p.evaluate(() => [...document.querySelectorAll('.mlw-s li, .mlw-card *, .mlw-map *')].filter(e => e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 12).length); if (e) problems.push(e + ' pieces of HTML text under 12 px') } await new Promise(r => setTimeout(r, 200)); { const e = await p.evaluate(() => document.querySelectorAll('.mlw-unclear').length); if (e) problems.push(width + ' px: ' + e + ' figures with a name nearer to another dot than to its own') }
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
problems.forEach(p => console.log('PROBLEM', p)); console.log((problems.length ? 'FAIL' : 'OK') + `: ${figures} drawings, ${texts} labels, 6 widths, 2 themes, ${problems.length} problems`); process.exit(problems.length ? 1 : 0);
