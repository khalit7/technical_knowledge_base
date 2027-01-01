// exercise.mjs <index.html> <out dir>: the Reading and Advanced tabs at 390 dark and 920 light: every step control to its last step,
// every mode button pressed; fails on a page error, a visible #jsErr, sideways scroll, or NaN/undefined/Infinity in the tab text.
import { createRequire } from 'module'; const { chromium } = createRequire(process.env.HOME + '/tech_knowledge_base/html_utils/package.json')('playwright');
const [page, out] = process.argv.slice(2); let bad = 0;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
for (const [w, scheme] of [[390, 'dark'], [920, 'light']]) {
  const p = await b.newPage({ viewport: { width: w, height: 900 }, colorScheme: scheme }); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && !/favicon|kb_buddy|kb_index|net::/.test(m.text())) errs.push(m.text()) });
  await p.goto('file://' + page); await p.waitForTimeout(700);
  for (const t of ['t-read', 't-adv']) {
    await p.$eval(`button[data-t="${t}"]`, x => x.click()); await p.waitForTimeout(400);
    await p.evaluate(t => { const r = document.getElementById(t);
      r.querySelectorAll('.seg button').forEach(x => x.click());
      r.querySelectorAll('.an-ctl').forEach(c => { const f = c.querySelector('button[aria-label="Next step"]'); for (let i = 0; i < 40; i++) f && f.click() }) }, t);
    await p.waitForTimeout(400);
    const r = await p.evaluate(t => { const el = document.getElementById(t), txt = el.innerText;
      return { words: (txt.match(/\b(NaN|undefined|Infinity)\b/g) || []).length, side: document.documentElement.scrollWidth > innerWidth + 1,
        err: !!(document.getElementById('jsErr') && document.getElementById('jsErr').offsetParent) } }, t);
    console.log(w, scheme, t, JSON.stringify(r)); if (r.words || r.side || r.err) bad++;
    if (t === 't-read') await p.screenshot({ path: `${out}/read-${w}-${scheme}.png`, fullPage: true });
  }
  if (errs.length) { console.log('errors', errs.slice(0, 5)); bad++ } await p.close();
}
await b.close(); console.log(bad ? 'FAIL' : 'ok'); process.exit(bad ? 1 : 0);
