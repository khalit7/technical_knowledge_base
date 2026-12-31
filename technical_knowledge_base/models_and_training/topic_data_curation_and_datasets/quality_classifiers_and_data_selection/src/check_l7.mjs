// check_l7.mjs: lesson 7's own page check. Opens every tab at 1280 px, reports script errors (the page's error box and the
// console), and checks that every figure of the Reading tab, the old page's drawings in Advanced and the Quality lab drew something.
// usage: node src/check_l7.mjs   (from the page folder or anywhere; exit 1 on a problem)
import { createRequire } from 'module'; import path from 'path'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(process.env.HOME + '/tech_knowledge_base/html_utils/package.json')('playwright');
const page = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'index.html');
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 1280, height: 1000 } }); const errs = [];
p.on('pageerror', e => errs.push('pageerror ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/kb_index\.json|ERR_FAILED/.test(m.text())) errs.push('console ' + m.text()) });   // the buddy's index fetch fails under file://, as on every page
await p.goto('file://' + page); await p.waitForTimeout(1500); let bad = 0;
const need = { 't-read': ['#ql-dia svg', '#ql-ftv .ql-tok', '#ql-hist svg', '#ql-tld svg', '#ql-voc svg', '#ql-dots svg'], 't-adv': ['#ql-allres table'], 't-qual': [], 't-more': [] };
for (const t of Object.keys(need)) {
  await p.click(`#tabs button[data-t="${t}"]`); await p.waitForTimeout(1200);
  for (const s of need[t]) { const ok = await p.$eval(s, e => e.offsetParent !== null).catch(() => false); if (!ok) { bad++; console.log('MISSING', t, s) } }
  const empty = await p.evaluate(t => [...document.querySelectorAll('#' + t + ' [id]')].filter(e => /^(qc-|stg-|q-)/.test(e.id) && e.offsetParent && e.children.length === 0 && e.textContent.trim() === '' && e.tagName === 'DIV').map(e => e.id), t);
  console.log(t, 'empty drawing divs:', empty.length ? empty.join(' ') : 'none');
}
const box = await p.$eval('#jsErr', e => e.hidden ? '' : e.textContent).catch(() => '');
if (box) { bad++; console.log('ERROR BOX', box.slice(0, 800)) }
if (errs.length) { bad++; console.log(errs.slice(0, 20).join('\n')) }
console.log(bad ? 'check_l7: FAILED' : 'check_l7: ok'); await b.close(); process.exit(bad ? 1 : 0);
