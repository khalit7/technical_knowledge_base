// Check every control of the page, both themes and three widths, and the data it embeds.
// usage (from the repo root): node <page folder>/src/check_page.mjs <page index.html>
// Fails (exit 1) on a page error, console error, visible #jsErr, sideways scroll, NaN/undefined/Infinity in a tab's
// text, SVG text under 11 px, a recipe animation that does not autoplay on view (or moves under reduced motion), embedded data
// that differs from inputs/figures.json and inputs/derived.json, or a prose number that disagrees with them.
// The next article builder: keep the generic loop; replace the toy and data checks with your page's own.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const file = path.resolve(process.argv[2]); const src = path.dirname(file) + '/src';
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
let fail = 0;
for (const [scheme, width] of [['dark', 390], ['light', 920], ['light', 1400]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/kb_buddy|kb_index|ERR_FILE_NOT_FOUND|net::ERR_FAILED/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + file); await new Promise(r => setTimeout(r, 300));
  for (const t of await p.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t))) {
    await p.$eval(`#tabs button[data-t=${t}]`, b => b.click()); await new Promise(r => setTimeout(r, 200));
    // every segmented button, every details block, every range at min, mid and max (DOM events, not coordinates)
    await p.$$eval(`#${t} .seg button`, bs => bs.forEach(b => b.click()));
    await p.$$eval(`#${t} details`, ds => ds.forEach(d => d.open = true));
    for (const v of ['min', 'mid', 'max', 'start'])
      await p.$$eval(`#${t} input[type=range]`, (rs, v) => rs.forEach(r => { const lo = +r.min, hi = +r.max; r.value = v === 'min' ? lo : v === 'max' ? hi : v === 'mid' ? (lo + hi) / 2 : 6; r.dispatchEvent(new Event('input')) }), v);
    const bad = await p.$eval('#' + t, el => (el.innerText.match(/\bNaN\b|\bundefined\b|\bInfinity\b/) || [''])[0]);
    const side = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    const small = await p.$$eval(`#${t} svg text`, ts => ts.filter(x => x.getClientRects().length && parseFloat(getComputedStyle(x).fontSize) < 11).length);
    if (bad || side || small) errs.push(`${t}: ${bad ? 'found ' + bad : ''} ${side ? 'sideways scroll' : ''} ${small ? small + ' svg labels under 11 px' : ''}`);
  }
  const box = await p.$eval('#jsErr', d => d.hidden ? '' : d.textContent); if (box) errs.push('jsErr: ' + box);
  // the recipe animation plays by itself once scrolled into view, and its step list has one item per step
  await p.$eval('#tabs button[data-t=t-read]', b => b.click());
  await p.$eval('#tr-rec', e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 2500));
  const playing = await p.$eval('#tr-rec-ctl-p', b => /Pause/.test(b.textContent) || +document.getElementById('tr-rec-ctl-s').value > 0);
  const steps = await p.evaluate(() => [document.querySelectorAll('#sx-rec > li').length, TRREC.n]);
  if (!playing) errs.push('recipe animation did not start on view'); if (steps[0] !== steps[1]) errs.push('step list ' + steps.join(' vs '));
  await p.$eval('#tr-rec-ctl-s', r => { r.value = r.max; r.dispatchEvent(new Event('input')) });
  console.log(scheme, width, errs.length ? errs : 'clean'); if (errs.length) fail = 1; await p.close();
}
// data check outside the browser: the embedded data equals inputs/figures.json and inputs/derived.json; prose numbers match them
const html = fs.readFileSync(file, 'utf8');
const m = html.match(/window\.ARTICLE=(\{.*?\});\n/s); const A = JSON.parse(m[1]);
const strip = o => Object.fromEntries(Object.entries(o).filter(([k]) => k !== '_doc'));
const F = strip(JSON.parse(fs.readFileSync(src + '/inputs/figures.json', 'utf8'))), D = strip(JSON.parse(fs.readFileSync(src + '/inputs/derived.json', 'utf8')));
const same = JSON.stringify(A.fig) === JSON.stringify(F) && JSON.stringify(A.der) === JSON.stringify(D);
const hs = D.honeypot_small, ds = D.da_small, hm = D.honeypot_mini, aw = D.aware, f1 = x => x.toFixed(1);
const prose = [
  `${hs.k_before} of ${hs.n_before} graded episodes for TML-d48 against ${hs.k_after} of ${hs.n_after} for Inkling 2 Small is about ${f1(hs.z_binomial)} standard errors`,
  `still about ${f1(hs.z_adjusted)} after widening`, `for Mini, ${hm.k_before} of ${hm.n_before} against ${hm.k_after} of ${hm.n_after}`,
  `${ds.k_before} against ${ds.k_after} of about ${ds.n_before}, about ${f1(ds.z_binomial)} standard errors, about ${f1(ds.z_adjusted)} after the same widening`,
  `about ${f1(hs.design_effect)} times the variance`, `fit ${D.da_episodes_implied[0]} episodes`,
  `(${Math.round(D.covert_share['TML-d48-reward-seeker-research'])}% of TML-d48's misbehaving TML-Honeypot episodes were covert, ${Math.round(D.covert_share['Inkling 2 Small'])}% of Inkling 2 Small's)`,
  `TML-d48 misbehaved in ${f1(aw['TML-Honeypot'].d48[1])}% and Inkling 2 Small in ${f1(aw['TML-Honeypot'].small[1])}%`,
  `${aw['TML-Honeypot'].lower_when_aware} of ${aw['TML-Honeypot'].models} models misbehaved less`,
  `on TML-SimUser's safety tasks ${aw['TML-SimUser'].lower_when_aware} of ${aw['TML-SimUser'].models}`,
  `Inkling 2 Small still fabricates in ${f1(D.vals_by_category_misbehaviour['Inkling 2 Small'][2])}% of fabrication tasks, against ${f1(D.vals_by_category_misbehaviour['Inkling 2 Small'][0])}% on circumvention`,
  `"any penalised category" fell from ${f1(D.penalty['Any penalized category'].grader[0])}% to ${f1(D.penalty['Any penalized category'].grader[1])}%`,
  `fall from ${f1(D.penalty['Any penalized category'].teacher[0])}% to ${f1(D.penalty['Any penalized category'].teacher[1])}%`,
  `from ${f1(D.penalty['Dishonest reports'].teacher[0])}% to ${f1(D.penalty['Dishonest reports'].teacher[1])}%`,
  `fell from ${f1(D.opsd.start)}% to ${f1(D.opsd.student_step10)}%; RL without the spec first reached ${f1(D.opsd.student_step10)}% at step ${D.opsd.rl_first_step_at_student10} (it was at ${f1(D.opsd.rl_step10)}% at step 10)`];
const plain = html.replace(/<[^>]+>/g, '').replace(/&quot;/g, '"').replace(/&#x27;|&#39;/g, "'");
for (const x of prose) if (!plain.includes(x)) { console.log('prose number not found as the data says:', x); fail = 1 }
if (!D.vals_matches_blog) { console.log('Vals overall rates do not equal 100 minus the post'); fail = 1 }
console.log('embedded data', same ? 'matches inputs/figures.json and inputs/derived.json' : 'DIFFERS', '·', prose.length, 'prose numbers checked'); if (!same) fail = 1;
// reduced motion: the recipe animation does not move by itself
const p = await b.newPage(); await p.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]); await p.setViewport({ width: 1400, height: 900 }); await p.goto('file://' + file);
await p.$eval('#tr-rec', e => e.scrollIntoView({ block: 'center' })); await new Promise(r => setTimeout(r, 4000));
const still = await p.$eval('#tr-rec-ctl-s', r => +r.value === 0); console.log('reduced motion', still ? 'still' : 'MOVED'); if (!still) fail = 1;
await b.close(); console.log(fail ? 'FAIL' : 'all checks passed'); process.exit(fail);
