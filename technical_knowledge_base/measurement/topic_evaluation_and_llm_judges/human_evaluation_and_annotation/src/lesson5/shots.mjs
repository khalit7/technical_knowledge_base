// Screenshot every block of a tab (each split and full-width section) at the given width and scheme.
// node src/lesson5/shots.mjs <out dir> [tab=t-read] [width=1400] [scheme=light]   (run from the repository root)
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const R = createRequire(path.resolve('html_utils/package.json')); const puppeteer = R('puppeteer');
const page_ = path.resolve('technical_knowledge_base/measurement/topic_evaluation_and_llm_judges/human_evaluation_and_annotation/index.html');
const [out, tab = 't-read', w = '1400', scheme = 'light'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const b = await puppeteer.launch({ headless: 'shell' });
const p = await b.newPage(); await p.setViewport({ width: +w, height: 1000 });
await p.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }]);
await p.goto('file://' + page_); await p.click(`button[data-t=${tab}]`); await new Promise(r => setTimeout(r, 600));
const n = await p.$$eval(`#${tab} > .s3sp, #${tab} > section`, els => els.length);
for (let i = 0; i < n; i++) {
  const el = (await p.$$(`#${tab} > .s3sp, #${tab} > section`))[i];
  await el.scrollIntoView(); await new Promise(r => setTimeout(r, 300));
  await el.screenshot({ path: path.join(out, `${tab}_${w}_${String(i).padStart(2, '0')}.png`) });
}
console.log(n, 'blocks'); await b.close();
