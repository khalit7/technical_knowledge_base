// check_draw.mjs: world_draw.js against the run data (run: node check_draw.mjs [--browser]; check_world.py runs it).
// 1. figdata.js parses and holds every series the figures draw;
// 2. every figure draws at 390 and 1400 px without throwing, and no SVG is wider than its width;
// 3. no text in an SVG starts left of 0 or (by a rough width estimate) runs past the right edge, at 390 px;
// 4. --browser: demo.html in Chromium (html_utils' Playwright), light and dark, at 390 and 1400 px: no console errors,
//    no sideways scroll, every figure drawn; screenshots in ~/kb_data/inference/world/shots/.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
eval(fs.readFileSync(path.join(here, 'world_draw.js'), 'utf8'));
const F = JSON.parse(fs.readFileSync(path.join(here, 'figdata.js'), 'utf8').replace(/^window\.INFW_FIG=/, '').replace(/;\s*$/, ''));
globalThis.INFW_FIG = F;
const D = globalThis.INFWD; let bad = 0, n = 0;
const fail = (m) => { bad++; console.log('MISMATCH', m); };
for (const k of ['card', 'one', 'static8', 'sweep', 'kv', 'gaps']) { n++; if (!F[k]) fail('figdata missing ' + k); }
const figs = (w) => ({
  timeline: D.requestTimeline({ width: w, rows: [{ label: 'one request', segs: F.one.segs }] }),
  timelineHl: D.requestTimeline({ width: w, rows: [{ label: 'one request', segs: F.one.segs }], hl: 'prefill' }),
  static8: D.requestTimeline({ width: w, rows: F.static8.rows }),
  tput: D.latencyLoad({ width: w, yLabel: 'output tokens per second (log)', series: [{ name: 'vLLM', points: F.sweep.vllm.map(p => [p[0], p[1]]) }, { name: 'SGLang', points: F.sweep.sglang.map(p => [p[0], p[1]]) }], marks: [{ x: 256, label: '256 cap' }] }),
  lat: D.latencyLoad({ width: w, series: [{ name: 'first token', points: F.sweep.vllm.map(p => [p[0], p[2]]) }, { name: 'per token', points: F.sweep.vllm.map(p => [p[0], p[3]]) }], target: { y: 100, label: '100 ms per token' } }),
  kv: D.kvGrid({ width: w, blocks: F.kv.blocks, names: F.kv.names }),
  gapsOn: D.tokenGaps({ width: w, streams: F.gaps.on.streams, marks: F.gaps.on.marks, range: F.gaps.on.range }),
  gapsOff: D.tokenGaps({ width: w, streams: F.gaps.off.streams, marks: F.gaps.off.marks, range: F.gaps.off.range }),
});
for (const w of [390, 1400]) {
  let all;
  try { all = figs(w); } catch (e) { fail('draw threw at ' + w + ': ' + e.message); continue; }
  for (const [k, s] of Object.entries(all)) {
    n++; const m = s.match(/width="([\d.]+)"/); if (!m || +m[1] > w + 0.5) fail(k + ' wider than ' + w + ': ' + (m && m[1]));
    n++; if (/NaN|undefined/.test(s)) fail(k + ' has NaN or undefined at ' + w);
    if (w === 390) {
      for (const t of s.matchAll(/<text ([^>]*)>([^<]*)</g)) {
        const at = (q) => (t[1].match(new RegExp(q + '="([^"]*)"')) || [])[1];
        if (at('transform')) continue;
        n++; const x = +at('x'), fs_ = +at('font-size'), a = at('text-anchor') || 'start', len = t[2].length * fs_ * 0.56;
        const lo = a === 'start' ? x : a === 'middle' ? x - len / 2 : x - len, hi = lo + len;
        if (lo < -2 || hi > w + 2) fail(k + ' text "' + t[2] + '" spans ' + lo.toFixed(0) + '..' + hi.toFixed(0) + ' at ' + w + ' px');
      }
    }
  }
  n++; if (!D.deskCard({}).includes('infwd-card')) fail('desk card');
}
if (process.argv.includes('--browser')) {
  const req = createRequire(path.join(here, '../../../../../html_utils/package.json'));
  const { chromium } = req('playwright');
  const shots = path.join(os.homedir(), 'kb_data/inference/world/shots'); fs.mkdirSync(shots, { recursive: true });
  // Playwright's own browser, else the newest headless shell in its cache (html_utils' playwright may expect an older build)
  let b;
  try { b = await chromium.launch(); } catch (e) {
    const cache = path.join(os.homedir(), '.cache/ms-playwright');
    const shell = fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell-')).sort().pop();
    if (!shell) throw e;
    b = await chromium.launch({ executablePath: path.join(cache, shell, 'chrome-headless-shell-linux64/chrome-headless-shell') });
  }
  for (const scheme of ['light', 'dark']) for (const w of [390, 1400]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 }, colorScheme: scheme });
    const errs = []; p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + path.join(here, 'demo.html'));
    await p.waitForTimeout(300);
    const r = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
      figs: document.querySelectorAll('.fig').length, drawn: [...document.querySelectorAll('.fig')].filter(e => e.innerHTML.length > 50).length }));
    n += 3;
    if (errs.length) fail(scheme + ' ' + w + ': console errors ' + errs.join(' | '));
    if (r.sw > r.cw + 1) fail(scheme + ' ' + w + ': sideways scroll ' + r.sw + ' > ' + r.cw);
    if (r.drawn !== r.figs) fail(scheme + ' ' + w + ': ' + r.drawn + ' of ' + r.figs + ' figures drawn');
    await p.screenshot({ path: path.join(shots, `demo_${scheme}_${w}.png`), fullPage: true });
    await p.close();
  }
  await b.close();
}
console.log((bad ? 'FAIL' : 'OK') + ': ' + n + ' checks, ' + bad + ' mismatches');
process.exit(bad ? 1 : 0);
