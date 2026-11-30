// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html> <shots dir outside the repo>
// Fails (exit 1) on a page error, console error (the AI buddy's index fetch under file:// excepted), visible #jsErr, sideways
// scroll, NaN/undefined/Infinity in a tab's text, SVG text under 11 px, a fingerprint toy that disagrees with
// inputs/fingerprints.json (written by recompute.py with Python's own json) on any bug combination, an animation that does not
// autoplay or moves under reduced motion, a step list of the wrong length, or embedded data that differs from inputs/.
// It also screenshots each figure (first and last step) into the shots dir.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const src = path.dirname(file) + '/src';
const shots = process.argv[3]; if (!shots) { console.log('usage: check_page.mjs <index.html> <shots dir>'); process.exit(2) }
fs.mkdirSync(shots, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ANIMS = { 'mr-shadow': 6, 'mr-loops': 7 };
let fail = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_buddy|kb_index|ERR_FILE_NOT_FOUND|ERR_FAILED|CORS/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + file); await sleep(300);
  for (const id of ['mr-match', 'mr-path', 'mr-shadow', 'mr-fp', 'mr-loops']) {
    const e = await p.$('#' + id); await e.scrollIntoView(); await sleep(150);
    await e.screenshot({ path: `${shots}/${id}-${scheme}-${width}.png` });
  }
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, b => b.click()); await sleep(200);
    await p.$$eval(`#${t} .mr-bugs button`, bs => bs.forEach(b => { b.click(); b.click() }));
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const st of await p.$$eval(`#${t} .an-ctl`, cs => cs.map(c => c.id))) { // step every animation to its last step
      for (let k = 0; k < 8; k++) await p.$eval(`#${st}-f`, b => b.click());
    }
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  await p.$eval('#tabs button[data-t=t-read]', b => b.click()); await sleep(200);
  for (const id of Object.keys(ANIMS)) { const e = await p.$('#' + id); await e.scrollIntoView(); await sleep(150); await e.screenshot({ path: `${shots}/${id}-last-${scheme}-${width}.png` }) }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  if (scheme === 'dark') {
    // the toy equals recompute.py (Python's json) on every bug combination
    const bad = await p.evaluate(() => { const F = window.ARTICLE.fp, e = [];
      for (const [k, recs] of Object.entries(F.cases)) { const bugs = k === 'none' ? [] : k.split('+');
        F.requests.forEach((r, i) => { const a = JSON.stringify(window.MR_FP.record(r, bugs)), x = JSON.stringify(recs[i]); if (a !== x) e.push(k + ' #' + r.id + ' ' + a + ' vs ' + x) }) }
      return e });
    if (bad.length) errs.push('toy vs recompute: ' + bad.join('; '));
    // each animation plays by itself once in view (fresh page), and has one step-list item per step
    const q = await b.newPage(); await q.setViewport({ width, height: 900 }); await q.goto('file://' + file); await sleep(300);
    for (const id of Object.keys(ANIMS)) {
      await q.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await sleep(1500);
      const lab = await q.$eval('#' + id + '-ctl .an-play', b => b.textContent);
      if (!/Pause/.test(lab)) { const sc = await q.$eval('#' + id + '-ctl input', r => +r.value); if (sc === 0) errs.push(id + ' did not autoplay') }
    }
    await q.close();
    const lists = await p.$$eval('ol.sx', ls => ls.map(l => l.id + ':' + l.children.length));
    const want = { 'sx-shadow': 6, 'sx-loops': 7 };
    for (const l of lists) { const [id, n] = l.split(':'); if (+n !== want[id]) errs.push('step list ' + l) }
    if (lists.length !== 2) errs.push('step lists found: ' + lists.join(' '));
  }
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// data check outside the browser: the embedded toy data equals inputs/fingerprints.json; prose numbers match it
const html = fs.readFileSync(file, 'utf8');
const m = html.match(/window\.ARTICLE=(\{.*?\});\n/s); const A = JSON.parse(m[1]);
const E = JSON.parse(fs.readFileSync(src + '/inputs/fingerprints.json', 'utf8'));
const same = JSON.stringify(A.fp) === JSON.stringify(E);
console.log('embedded data', same ? 'matches inputs/fingerprints.json' : 'DIFFERS'); if (!same) fail = 1;
const all = E.cases['desc+order+emoji'].filter(r => !r.match).length, n = E.requests.length;
const r8 = E.cases['emoji'].find(r => r.id === 8), r5 = E.cases['emoji'].find(r => r.id === 5);
for (const [onPage, ok] of [['six of eight requests differ', all === 6 && n === 8], ["adds 3 escaped bytes to the emoji's 8", (r8.py - r8.rs) === 11 && (r5.py - r5.rs) === 8]])
  if (!ok || !html.includes(onPage.replace("'", '&#x27;')) && !html.includes(onPage)) { console.log('prose number wrong or missing:', onPage); fail = 1 }
// reduced motion: nothing moves by itself
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.goto('file://' + file);
for (const id of Object.keys(ANIMS)) { await p.$eval('#' + id, e => e.scrollIntoView({ block: 'center' })); await sleep(1500) }
const moved = await p.$$eval('.an-ctl input[type=range]', rs => rs.map(r => +r.value).filter(v => v > 0).length);
console.log('reduced motion:', moved ? 'an animation MOVED' : 'nothing moves by itself'); if (moved) fail = 1;
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
