// check_controls.mjs: every control of the page, clicked in a headless browser, with no script error.
//   node <page folder>/src/check_controls.mjs   (uses html_utils' puppeteer)
// Checks: every Reading figure has drawn; the push animation (card #lfx, Advanced A3) steps forward and back, changes its counter,
// switches mode and jumps from its step list; the four tabs open; the family tree selects a node and filters a lane.
import { fileURLToPath } from 'url';
import { createRequire } from 'module';
import path from 'path';
const here = path.dirname(fileURLToPath(import.meta.url));
const page = path.resolve(here, '..', 'index.html');
const puppeteer = createRequire(path.resolve(here, '../../../../../html_utils/package.json'))('puppeteer');
const b = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox'] });
const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
const wait = ms => new Promise(r => setTimeout(r, ms));
await p.goto('file://' + page); await wait(800);
const fails = [];
const ok = (c, m) => { if (!c) fails.push(m) };
await p.evaluate(() => document.querySelector('[data-t="t-read"]')?.click()); await wait(300);
for (const id of ['pt-f0', 'pt-f1', 'pt-f1b', 'pt-f2', 'pt-f3', 'pt-f4', 'pt-f5', 'pt-f6', 'pt-f7', 'pt-pipe'])
  ok(await p.evaluate(i => { const e = document.getElementById(i); return !!e && !!e.querySelector('svg,.ltwd-card') }, id), 'figure not drawn: ' + id);
await p.evaluate(() => document.querySelector('[data-t="t-adv"]').click()); await wait(400);   // the push figure is in Advanced A3
ok(await p.evaluate(() => !!document.querySelector('#lfxSvg svg') && document.getElementById('lfxSvg').getBoundingClientRect().width > 200), 'figure not drawn: lfxSvg');
const cnt = () => p.evaluate(() => document.getElementById('lfxCnt').textContent);
const c0 = await cnt();
const n = await p.evaluate(() => document.querySelectorAll('#lfxCtl button').length);
ok(n >= 3, 'push animation: controls missing');
if (n >= 3) {
  await p.evaluate(() => document.querySelectorAll('#lfxCtl button')[2].click()); await wait(400);
  ok((await cnt()) !== c0, 'push animation: forward did not change the counter');
  await p.evaluate(() => document.querySelectorAll('#lfxCtl button')[0].click()); await wait(400);
}
await p.evaluate(() => document.querySelector('#lfxM button[data-m="loss"]').click()); await wait(300);
ok(await p.evaluate(() => document.querySelector('#lfxM button[data-m="loss"]').classList.contains('on')), 'push animation: mode switch');
await p.evaluate(() => document.querySelectorAll('#sx-lfx li')[3].click()); await wait(400);
ok(await p.evaluate(() => document.querySelectorAll('#sx-lfx li')[3].classList.contains('on')), 'push animation: step list jump');
for (const t of ['t-adv', 't-tree', 't-more', 't-read']) {
  await p.evaluate(x => document.querySelector(`[data-t="${x}"]`).click(), t); await wait(300);
  ok(await p.evaluate(x => !document.getElementById(x).hidden, t), 'tab did not open: ' + t);
  if (t === 't-tree') {
    await p.evaluate(() => document.querySelector('#trW .tr-node[data-id="ipo"]').dispatchEvent(new MouseEvent('click', { bubbles: true }))); await wait(300);
    ok(await p.evaluate(() => /IPO/.test(document.getElementById('trD').textContent)), 'tree: node click');
    await p.evaluate(() => document.querySelectorAll('#trF button')[2].click()); await wait(300);
    ok(await p.evaluate(() => document.querySelectorAll('#trF button')[2].classList.contains('on')), 'tree: lane filter');
  }
}
ok(errs.length === 0, 'script errors: ' + errs.join(' | '));
console.log(fails.length ? 'FAIL\n - ' + fails.join('\n - ') : 'controls: all pass');
await b.close(); process.exit(fails.length ? 1 : 0);
