// Every step animation of the page: plays by itself once in view, one list item per step, reaches its last step, stands still under
// reduced motion; no errors, NaN or sideways scroll. Usage (repo root): node <this file>
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), require = createRequire(path.resolve(here, '../../../../../html_utils/package.json'));
const pp = require('puppeteer'), file = 'file://' + path.resolve(here, '../index.html'), wait = ms => new Promise(r => setTimeout(r, ms)), bad = [];
const A = [['t-read', 'mp-map-card', 'mp-map-ctl', 'sx-map'], ['t-read', 'mp-ex-card', 'mp-ex-ctl', 'sx-ex'], ['t-num', 'rd-est-card', 'rd-est-ctl', 'sx-est'], ['t-num', 'nm-bud-card', 'nm-bud-ctl', null], ['t-cases', 'cf-an', 'cf-an-ctl', null]];
const b = await pp.launch({ headless: 'shell', args: ['--no-sandbox'] });
for (const [w, scheme, motion] of [[1400, 'light', 'no-preference'], [390, 'dark', 'no-preference'], [1400, 'light', 'reduce']]) {
  for (const [t, card, ctl, list] of A) {
    const p = await b.newPage(), tag = `${w} ${motion} ${card}`; p.on('pageerror', e => bad.push(tag + ' ' + e.message));
    await p.setViewport({ width: w, height: 900 }); await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: motion }]);
    await p.goto(file); await p.evaluate(t => document.querySelector(`button[data-t="${t}"]`).click(), t); await wait(300);
    const pos = () => p.$eval(`#${ctl} input[type=range]`, e => +e.value), p0 = await pos();
    await p.$eval('#' + card, e => e.scrollIntoView({ block: 'center' })); await wait(7000); const p1 = await pos();
    if (motion === 'reduce' ? p1 !== p0 : p1 === p0) bad.push(`${tag}: position ${p0} -> ${p1}`);
    const n = await p.$eval(`#${ctl} input[type=range]`, e => { e.value = e.max; e.dispatchEvent(new Event('input', { bubbles: true })); return +e.max + 1 });
    await wait(150); const r = await p.evaluate((card, list) => ({ li: list ? document.getElementById(list).children.length : 0, nan: /NaN|undefined/.test(document.getElementById(card).innerHTML), side: document.documentElement.scrollWidth > innerWidth }), card, list);
    if (list && r.li !== n) bad.push(`${tag}: ${n} steps, ${r.li} items`); if (r.nan) bad.push(tag + ': NaN'); if (r.side) bad.push(tag + ': sideways'); await p.close();
  }
}
await b.close(); console.log(bad.length ? bad.join('\n') : 'figures ok: 5 animations, 3 settings'); process.exit(bad.length ? 1 : 0);
