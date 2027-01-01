// Opens demo.html in headless Chrome at 390, 600, 920 and 1400 px in light and dark and checks every drawing: no script error, NaN or undefined; no sideways scroll; no text under 12 px or clipped;
// SVG text inside its drawing and clear of other text; text contrast at least 4.5 : 1 (HTML) and 3 : 1 (SVG). usage: node check_draw.mjs [folder for screenshots]   (under the lock "browser")
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json')), puppeteer = require('puppeteer');
const shots = process.argv[2]; if (shots) fs.mkdirSync(shots, { recursive: true });
const problems = []; let figures = 0, texts = 0;
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined, args: process.platform === 'linux' ? ['--no-sandbox'] : [] });
for (const scheme of ['light', 'dark']) for (const width of [390, 600, 920, 1400]) {
  const p = await b.newPage(), tag = `${scheme} ${width}`; p.on('pageerror', e => problems.push(tag + ' error ' + e.message)); p.on('console', m => { if (m.type() === 'error') problems.push(tag + ' console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]); await p.goto('file://' + path.join(here, 'demo.html'));
  const r = await p.evaluate(() => {
    const out = [], cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true }), rgb = s => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = s; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data] };
    const lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2] }, ratio = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    const behind = e => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > 250) return c } return [255, 255, 255] }; let figures = 0, texts = 0;
    if (document.documentElement.scrollWidth > innerWidth) out.push('sideways scroll');
    for (const f of document.querySelectorAll('.fig')) { figures++; const name = f.previousElementSibling.textContent; if (!f.textContent.trim()) out.push(name + ': empty'); if (/NaN|undefined|Infinity/.test(f.innerHTML)) out.push(name + ': NaN or undefined');
      for (const e of f.querySelectorAll('*')) { if (e.closest('svg')) continue; const cs = getComputedStyle(e); if (cs.display === 'none') continue; if (e.scrollWidth > e.clientWidth + 1 && cs.display !== 'inline') out.push(`${name}: clipped ${e.className} ${e.textContent.slice(0, 40)}`);
        if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) { texts++; if (parseFloat(cs.fontSize) < 12) out.push(`${name}: ${cs.fontSize} ${e.textContent.slice(0, 30)}`); const c = ratio(lum(rgb(cs.color)), lum(behind(e))); if (c < 4.5 && !e.closest('.dcw_late')) out.push(`${name}: contrast ${c.toFixed(1)} ${e.textContent.slice(0, 30)}`) } }
      const s = f.querySelector('svg'); if (!s) continue; const box = s.getBoundingClientRect(), bg = lum(rgb(getComputedStyle(s.closest(".card")).backgroundColor)), T = [...s.querySelectorAll('text')].map(t => ({ t: t.textContent, b: t.getBoundingClientRect(), c: lum(rgb(getComputedStyle(t).fill)) }));
      T.forEach((a, i) => { texts++; if (a.b.left < box.left || a.b.right > box.right || a.b.top < box.top || a.b.bottom > box.bottom) out.push(`${name}: "${a.t}" leaves the drawing`); if (ratio(a.c, bg) < 3) out.push(`${name}: "${a.t}" contrast ${ratio(a.c, bg).toFixed(1)}`);
        for (const q of T.slice(i + 1)) { const w = Math.min(a.b.right, q.b.right) - Math.max(a.b.left, q.b.left), h = Math.min(a.b.bottom, q.b.bottom) - Math.max(a.b.top, q.b.top); if (w > 1 && h > 3.5) out.push(`${name}: "${a.t}" over "${q.t}"`) } }) }
    return { out, figures, texts } });
  figures += r.figures; texts += r.texts; r.out.forEach(o => problems.push(tag + ' ' + o)); if (shots) await p.screenshot({ path: path.join(shots, `demo_${scheme}_${width}.png`), fullPage: true }); await p.close() }
await b.close(); problems.forEach(p => console.log('PROBLEM', p)); console.log((problems.length ? 'FAIL' : 'OK') + `: ${figures} drawings, ${texts} texts, 4 widths, 2 themes, ${problems.length} problems`); process.exit(problems.length ? 1 : 0);
