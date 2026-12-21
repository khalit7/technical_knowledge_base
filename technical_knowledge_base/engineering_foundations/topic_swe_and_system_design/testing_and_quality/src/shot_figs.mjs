// Screenshot each Reading figure in 390 px dark and 920 px light. Run from the repo root:
//   node <page>/src/shot_figs.mjs <page folder> <out dir>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const [dir, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
// Reading (lesson 3) figures; the earlier version's figures (Advanced tab) are listed after them and shot with that tab open
const ids = ['l3-sys', 'l3-fig-unit', 'l3-fig-race', 'l3-fig-int', 'l3-fig-prop', 'l3-fig-fault','l3-fig-cut', 'l3-fig-pyr', 'tq-cvm', 'ml-card', 'l3-fig-flaky', 'l3-fig-ci', 'l3-sumsys'];
const adv = ['lay-card', 'tq-beh', 'tq-pact', 'tq-int', 'tq-llm', 'tq-ml3', 'tq-smoke', 'tq-fcause', 'fl-card'];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined });
for (const [scheme, width] of [['dark', 390], ['light', 920]]) {
  const p = await b.newPage(); await p.setViewport({ width, height: 900 });
  await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }]);
  await p.goto('file://' + path.resolve(dir, 'index.html'));
  await p.evaluate(() => document.querySelector('#tabs button[data-t="t-read"]').click());   // the last pass may have left Advanced open
  await new Promise(r => setTimeout(r, 300));
  for (const id of ids.concat(adv)) { if (id === adv[0]) { await p.evaluate(() => document.querySelector('#tabs button[data-t="t-adv"]').click()); await new Promise(r => setTimeout(r, 300)); }
    const el = await p.$('#' + id); if (!el) { console.log('missing', id); continue; }
    const t = (await p.evaluateHandle(e => e.closest('.fig') || e, el)).asElement();
    await t.scrollIntoView(); await t.screenshot({ path: path.join(out, id + '-' + scheme + '-' + width + '.png') }); }
  await p.close();
}
await b.close();
