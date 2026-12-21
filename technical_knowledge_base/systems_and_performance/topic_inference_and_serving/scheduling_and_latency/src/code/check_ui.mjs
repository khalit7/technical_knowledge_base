// node src/code/check_ui.mjs <page folder>: every figure of lesson 5 draws (an SVG or a filled table), in light 1400 and
// dark 390, with no page errors; tabs switch. Exit 1 on a problem.
import { createRequire } from 'node:module'; import path from 'node:path';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page = path.resolve(process.argv[2], 'index.html');
const FIGS = ['sl-desk', 'sl-gaps-off', 'sl-gaps-on', 'sl-budget-svg', 'sl-wave-svg', 'sl-tpot-svg', 'sl-knee-svg', 'sl-good-svg',
  'sl-co-closed', 'sl-co-open', 'sl-tl'];
const b = await puppeteer.launch({ headless: 'shell' }); let bad = 0;
for (const [scheme, width] of [['light', 1400], ['dark', 390]]) {
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => m.type() === 'error' && !/kb_index\.json|Fetch API/.test(m.text()) && errs.push(m.text()));
  await p.setViewport({ width, height: 1000 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + page); await new Promise(r => setTimeout(r, 800));
  const res = await p.evaluate(ids => ids.map(id => { const e = document.getElementById(id); if (!e) return [id, 'missing'];
    const s = e.querySelector('svg') || (e.children.length ? e : null); if (!s) return [id, 'empty']; const n = s.querySelectorAll('circle,rect,polyline,line,path,div').length;
    return [id, n > 3 ? 'ok' : 'empty (' + n + ')']; }), FIGS);
  for (const [id, r] of res) if (r !== 'ok') { bad++; console.log(scheme, width, id, r); }
  const tabs = await p.evaluate(() => [...document.querySelectorAll('[role=tab]')].map(t => t.dataset.t));
  for (const t of ['t-adv', 't-more']) {
    const ok = await p.evaluate(id => { const btn = [...document.querySelectorAll('[role=tab]')].find(x => x.dataset.t === id);
      if (!btn) return 'no tab button'; btn.click(); const el = document.getElementById(id); return el && !el.hidden && el.offsetHeight > 200 ? 'ok' : 'hidden'; }, t);
    if (ok !== 'ok') { bad++; console.log(scheme, width, t, ok, tabs); }
  }
  if (errs.length) { bad += errs.length; console.log(scheme, width, 'errors', errs); }
  await p.close();
}
await b.close(); console.log(bad ? `check_ui: ${bad} problems` : 'check_ui ok'); process.exit(bad ? 1 : 0);
