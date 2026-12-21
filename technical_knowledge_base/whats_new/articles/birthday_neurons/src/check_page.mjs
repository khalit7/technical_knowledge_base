// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, embedded data that differs from src/inputs/derived.json, a derived number that does not
// match the post's printed one, or a figure number missing from the page text. Clicks every segmented button.
// Adapted from the reference article folder: the generic loop kept, the data checks are this page's.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const src = path.dirname(file) + '/src';
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let fail = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_buddy|ERR_FILE_NOT_FOUND/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + file); await new Promise(r => setTimeout(r, 300));
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, b => b.click()); await new Promise(r => setTimeout(r, 200));
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const bt of await p.$$(`#${t} .seg button`)) { await bt.evaluate(x => x.click()); await new Promise(r => setTimeout(r, 80)); }
    await new Promise(r => setTimeout(r, 120));
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  // every figure drew something, in both themes and at every width
  const empty = await p.$$eval('#t-read .wp-fig div[id$="-svg"]', ds => ds.filter(d => !d.querySelector('svg')).map(d => d.id));
  if (empty.length) errs.push('empty figures: ' + empty.join(', '));
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// ---- data checks outside the browser ----
const html = fs.readFileSync(file, 'utf8');
const caps = html.replace(/<script[\s\S]*?<\/script>/g, ' ');
const Dd = JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8'));
// 1. the page embeds exactly the derived numbers
const emb = JSON.parse(html.match(/window\.ARTICLE=(\{[\s\S]*?\});\n/)[1]);
if (JSON.stringify(emb.der) !== JSON.stringify(Dd)) { console.log('embedded derived data differs'); fail = 1 }
// 2. the derived numbers match what the post and methods.md print
const F = Dd.fame, sum = F.reduce((a, f) => a + f.known, 0);
if (sum !== 768474) { console.log('known people', sum); fail = 1 }
if (JSON.stringify(F.map(f => f.half)) !== JSON.stringify([1, 1.6, 4.2, 17, 50, 92, 152])) { console.log('halves', F.map(f => f.half)); fail = 1 }
if (Math.round(100 * F[0].one) !== 54 || F[0].nec_half !== 29 || F[6].nec_half !== 60) { console.log('one / necessity', F[0].one, F[0].nec_half, F[6].nec_half); fail = 1 }
const S = Dd.cloud.steps.find(x => x.k === 200);
if (Math.round(100 * S.rec) !== 93 || S.rank !== 1 || Dd.cloud.stays_top_from !== 171) { console.log('Skrekis at 200', S.rec, S.rank, Dd.cloud.stays_top_from); fail = 1 }
const plotted = { 'Nemotron 3 Ultra': [1, 120], 'Qwen3.6 35B': [3.7, 110], 'Gemma 4 31B': [7.6, 260], 'DeepSeek V4 Pro': [37, 1600], 'Mistral Large 4': [1, 3700], 'Inkling 975B': [61, 1900], 'gpt-oss-120b': [230, 150], 'Llama 3.1 405B': [1400, 190000] };
for (const m of Dd.models) if (JSON.stringify([m.famous, m.obscure]) !== JSON.stringify(plotted[m.name])) { console.log('model differs from methods.md Plotted column', m); fail = 1 }
// 3. every number a figure draws is in the page text (captions, steps)
const pc = v => { const p = 100 * v; return (p < 10 ? p.toFixed(1) : String(Math.round(p))) + '%' };
const loc = v => v >= 1000 ? Math.round(v).toLocaleString('en-US') : String(v);
const need = ['768,474'];
F.forEach(f => { need.push(String(f.half)); need.push(pc(f.one)); need.push(f.known.toLocaleString('en-US')) });
Dd.cloud.steps.forEach(x => { need.push(pc(x.rec)) });
need.push('25th after 1 neuron, 34th after 10, 12th after 50, 3rd after 100 and 1st from 171 on');
Dd.models.forEach(m => need.push(m.name + ' ' + loc(m.famous) + ' and ' + loc(m.obscure)));
Dd.choices.forEach(c => need.push((c[1][0] === c[1][1] ? c[1][0] + '%' : c[1][0] + '-' + c[1][1] + '%') + ' and ' + c[2]));
Dd.facts.forEach(f => need.push(f.name + ' ' + loc(f.famous) + ' and ' + loc(f.obscure)));
for (const n of need) if (!caps.includes(n)) { console.log('number missing from the page text:', n); fail = 1 }
// 4. one animation (Fig. 3); nothing moves under reduced motion
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
await new Promise(r => setTimeout(r, 1500));
const n = await p.$$eval('.an-ctl', x => x.length), still = await p.$eval('#bn-cloud-cap', x => x.textContent);
console.log('animations', n, '(Fig. 3 expected)'); if (n !== 1 || !/^1 neuron/.test(still)) { console.log('reduced motion: Fig. 3 moved or missing:', still); fail = 1 }
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
