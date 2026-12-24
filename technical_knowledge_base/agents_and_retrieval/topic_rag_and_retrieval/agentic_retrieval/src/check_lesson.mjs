// Lesson 14's Reading tab in a browser at 390 px dark, 920 px and 1400 px light: every step, every button, the slider, page errors, bad text, sideways scroll, small SVG text,
// one step-list item per step, autoplay in view, nothing moving under reduced motion.   Usage: node check_lesson.mjs <folder for screenshots>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms)), b = await puppeteer.launch({ headless: 'shell' }); let problems = 0;
const ANIM = [['tl-lp', 'tl-lpk', 6, 'sx-tllp', 'the model']], FIGS = ['tl-brf', 'tl-plf', 'tl-run', 'tl-lpf', 'tl-pf', 'tl-ef', 'tl-bf', 'tl-gf'];
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.goto('file://' + page); await sleep(500);
  const val = k => p.evaluate(k => +document.getElementById(k + '-s').value, k), set = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v);
  const scan = async tag => { const r = await p.evaluate(() => { const v = document.getElementById('t-read'); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => x.getBoundingClientRect().width && parseFloat(getComputedStyle(x).fontSize) < 10.5).length, box: !document.getElementById('jsErr').hidden } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small); if (r.box) probs.push(tag + ' error box') };
  const empty = await p.evaluate(F => F.filter(i => document.getElementById(i).getBoundingClientRect().height < 30), FIGS); if (empty.length) probs.push('empty figures ' + empty);
  if (width === 1400) for (const [c, k] of ANIM) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(6300); const v = await val(k); if (reduced ? v !== 0 : v < 1) probs.push(c + (reduced ? ' moves under reduced motion' : ' does not play in view') + ' at ' + v) }
  if (!reduced) {
    for (const [c, k, n, list, end] of ANIM) { const [li, max] = await p.evaluate((l, k) => [document.getElementById(l).children.length, +document.getElementById(k + '-s').max], list, k); if (li !== n || max !== n - 1) probs.push(`${c}: ${li} items, ${max + 1} steps`); const hs = [];
      for (let i = 0; i < n; i++) { await set(k + '-s', i); await sleep(550); await scan(c + ' ' + i); hs.push(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), c)); if (i === 3 || i === n - 1) await (await p.$('#' + c)).screenshot({ path: `${shots}/${c}-${i}-${scheme}-${width}.png` }) }
      if (Math.max(...hs) - Math.min(...hs) > 2) probs.push(`${c} height changes ${hs.join(' ')}`); if (!(await p.evaluate(c => document.getElementById(c).innerText.replace(/\s+/g, ' '), c)).includes(end)) probs.push(c + ' ends without ' + end) }
    for (const w of ['opus', 'wren']) for (const t of ['comparison', 'bridge']) { await p.evaluate((w, t) => { document.querySelector(`#tl-pt [data-m="${t}"]`).click(); document.querySelector(`#tl-pw [data-m="${w}"]`).click() }, w, t); await scan(`pay ${w} ${t}`); if (t === 'bridge') await (await p.$('#tl-pf')).screenshot({ path: `${shots}/pay-${w}-${scheme}-${width}.png` }) }
    for (const m of ['steps C', 'steps']) { await p.evaluate(m => document.querySelector(`#tl-es [data-m="${m}"]`).click(), m); await scan(m); const n = await p.evaluate(() => document.querySelectorAll('#tl-ef .tl-sq i').length); if (n !== 200) probs.push(m + ' squares ' + n) }
    for (const v of [1, 5, 9, 20, 2]) { await set('tl-br', v); await scan('bill ' + v); if (v === 20 || v === 2) await (await p.$('#tl-bf')).screenshot({ path: `${shots}/bill-${v}-${scheme}-${width}.png` }) }
    await p.evaluate(() => scrollTo(0, 0)); const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0, i = 0; y < H; y += 2400, i++) await p.screenshot({ path: `${shots}/read-${scheme}-${width}-${String(i).padStart(2, '0')}.png`, clip: { x: 0, y, width, height: Math.min(2400, H - y) }, captureBeyondViewport: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open') }
  console.log(scheme, width, reduced ? 'reduced' : '', probs.length ? probs : 'ok'); problems += probs.length; await p.close();
}
await b.close(); console.log(problems ? problems + ' problems' : 'all ok'); process.exit(problems ? 1 : 0);
