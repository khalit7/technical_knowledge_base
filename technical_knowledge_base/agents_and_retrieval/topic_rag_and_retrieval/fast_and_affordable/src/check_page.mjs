// The page in a browser at 390 px dark, 920 px in both and 1400 px light: every control, every step, page errors, bad text, sideways scroll, small SVG text,
// one step-list item per step, autoplay when in view, nothing moving under reduced motion, and the calculators against a second calculation.
// Usage, from the repo root: node <this file> <folder for screenshots>
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../../../../..');
const puppeteer = createRequire(path.join(root, 'html_utils', 'package.json'))('puppeteer');
const page = path.resolve(here, '../index.html'), shots = process.argv[2]; if (!shots) throw new Error('give a folder for the screenshots'); fs.mkdirSync(shots, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }); let problems = 0;
const ANIM = [['fa-tlc', 'fa-tlk', 5, 'sx-fatl', '686 ms'], ['fa-pxc', 'fa-pxk', 4, 'sx-fapx', 'Fixed text first, second request'], ['fa-qc', 'fa-qk', 5, 'sx-faq', 'waits 2.0 s']];
for (const [scheme, width, reduced] of [['light', 1400], ['dark', 390], ['light', 920], ['dark', 920], ['light', 1400, true]]) {
  const p = await b.newPage(), probs = []; p.on('pageerror', e => probs.push('error ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index|ERR_FILE|Failed to load|CORS|Access to/.test(m.text())) probs.push('console ' + m.text()) });
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }]);
  await p.evaluateOnNewDocument(() => { try { localStorage.clear() } catch (e) {} }); await p.goto('file://' + page); await sleep(500);
  const val = k => p.evaluate(k => +document.getElementById(k + '-s').value, k), put = (id, v) => p.evaluate((id, v) => { const s = document.getElementById(id); s.value = v; s.dispatchEvent(new Event('input')) }, id, v);
  const scan = async tag => { const r = await p.evaluate(() => { const v = [...document.querySelectorAll('.tab')].find(x => !x.hidden); return { t: v.innerText, w: document.documentElement.scrollWidth - document.documentElement.clientWidth, small: [...v.querySelectorAll('svg text')].filter(x => { const q = x.getBoundingClientRect(); return q.width && parseFloat(getComputedStyle(x).fontSize) * (x.ownerSVGElement.getBoundingClientRect().width / (x.ownerSVGElement.viewBox.baseVal.width || 1e9)) < 10.5 && x.ownerSVGElement.viewBox.baseVal.width }).length } });
    if (/\bNaN\b|\bundefined\b|Infinity|\[object/.test(r.t)) probs.push(tag + ' bad text'); if (r.w > 1) probs.push(tag + ' sideways ' + r.w); if (r.small) probs.push(tag + ' small svg text ' + r.small) };
  if (reduced || width === 1400) for (const [c, k] of ANIM) { await p.evaluate(c => document.getElementById(c).scrollIntoView({ block: 'center' }), c); await sleep(6000); const v = await val(k); if (reduced ? v !== 0 : v < 1) probs.push(c + (reduced ? ' moves under reduced motion' : ' does not play in view') + ' at ' + v) }
  if (!reduced) {
    const txt = id => p.evaluate(id => document.getElementById(id).innerText, id), shot = (id, n) => p.evaluateHandle(id => document.getElementById(id).closest('.card'), id).then(h => h.screenshot({ path: `${shots}/${n}-${scheme}-${width}.png` }));
    for (const [c, k, n, list, end] of ANIM) { const li = await p.evaluate(l => document.getElementById(l).children.length, list), max = await p.evaluate(k => +document.getElementById(k + '-s').max, k); if (li !== n || max !== n - 1) probs.push(`${c}: ${li} items, ${max + 1} steps`);
      const hs = []; for (let i = 0; i < n; i++) { await put(k + '-s', i); await scan(c + ' ' + i); hs.push(await p.evaluate(c => Math.round(document.getElementById(c).getBoundingClientRect().height), c)); if (i === 1 || i === n - 1) await shot(c, `${c}-${i}`) }
      if (Math.max(...hs) - Math.min(...hs) > 2) console.log('  height changes', c, hs.join(' ')); if (!(await txt(c)).includes(end)) probs.push(c + ' ends without ' + end) }
    await p.click('#fa-f0 button[data-i="1"]'); if (!(await txt('fa-f0')).includes('Your guess: searching')) probs.push('guess'); await shot('fa-f0', 'guess');
    for (const [v, want] of [[1, '5%'], [10, '40%'], [50, '92%']]) { await put('fa-n', v); if (!(await txt('fa-f2b')).includes(want)) probs.push('p95 slider ' + v) } await shot('fa-f2', 'tail');
    // the bill against a second calculation: model, tokens read, written, answers a month (10^x), reranker
    for (const [m, i, o, q, rr] of [[0, 1192, 61, 5, true], [1, 5000, 300, 6, false], [2, 1192, 61, 4, true]]) { await p.evaluate((m, rr) => { const s = document.getElementById('fa-bm'); s.value = m; s.dispatchEvent(new Event('input')); const c = document.getElementById('fa-brr'); c.checked = rr; c.dispatchEvent(new Event('input')) }, m, rr); await put('fa-bi', i); await put('fa-bo', o); await put('fa-bq', q);
      const want = await p.evaluate((m, i, o, q, rr) => { const x = FAD.prices.llm[m]; return (i * x.in + o * x.out + (rr ? FAD.rr * FAD.prices.rerank : 0)) / 1e6 * 10 ** q }, m, i, o, q, rr), got = +(await txt('fa-bt')).replace(/[$,]/g, ''); if (Math.abs(got - want) > Math.max(.01, .006 * want)) probs.push(`bill ${m} ${i} ${o}: ${got} instead of ${want}`); await scan('bill') }
    await p.evaluate(() => { const s = document.getElementById('fa-bm'); s.value = 0; s.dispatchEvent(new Event('input')) }); await put('fa-bq', 5); await shot('fa-f3', 'bill');
    for (const [seg, fig, ms] of [['fa-ws', 'fa-f4', ['u', 'r', 's']], ['fa-acs', 'fa-acf', ['BANKING77', 'SciFact']], ['fa-ls', 'fa-f7b', ['0', 's', '1']]]) { const seen = new Set(); for (const m of ms) { await p.click(`#${seg} button[data-m="${m}"]`); seen.add(await txt(fig)); await scan(seg + ' ' + m); await shot(fig, fig + '-' + m) } if (seen.size !== ms.length) probs.push(seg + ' does not change its figure') }
    for (const v of [80, 99, 95]) { await put('fa-acl', v); await scan('limit ' + v) } if (!(await txt('fa-acf')).includes('224 hits')) probs.push('cache at 0.95');
    await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${shots}/read-${scheme}-${width}.png`, fullPage: true });
    await p.evaluate(() => document.querySelectorAll('#t-read details').forEach(d => d.open = true)); await scan('asides open');
    for (const t of ['t-adv', 't-prdcost', 't-more']) { await p.click(`button[data-t=${t}]`); await sleep(250); await scan(t); if (t !== 't-more') await p.screenshot({ path: `${shots}/${t}-${scheme}-${width}.png`, fullPage: true }) }
    await p.click('button[data-t=t-prdcost]'); const c = await p.evaluate(() => { const E = 30 * .02 / 1e6, R = (30 * 30 + 30 * 256) * .05 / 1e6, L = ((5 * 256 + 30) * .1 + 600 * .01 + 200 * .5) / 1e6, N = (1e7 * 256 * .05 * .02 / 1e6 + 1e7 * 1536 * 4 / 1e9 * .33) / 1e6; return [E + R + L + N, +document.getElementById('pco-out').dataset.total] }); if (Math.abs(c[0] - c[1]) > 1e-3 * c[0]) probs.push('cost calculator ' + c.join(' against '));
  }
  console.log(scheme, width, reduced ? 'reduced motion' : '', 'problems', probs.length); probs.forEach(x => console.log('  ' + x)); problems += probs.length; await p.close();
}
await b.close(); console.log('TOTAL problems', problems); process.exit(problems ? 1 : 0);
