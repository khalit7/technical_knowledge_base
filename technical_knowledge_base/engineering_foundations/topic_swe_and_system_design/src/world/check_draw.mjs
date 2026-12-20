// check_draw.mjs: world_draw.js against the run data (run: node check_draw.mjs [--no-browser]; check_world.py runs it too).
// 1. figdata.js parses and holds every series the figures draw;
// 2. every figure draws at 390 and 1400 px without throwing, and no SVG is wider than its width;
// 3. no text in an SVG starts left of 0 or (by a rough width estimate) runs past the right edge, at 390 px;
// 4. no label in a figure reads as notation (a bare N, R, W, L or lambda as a word);
// 5. in a browser (Chromium from html_utils' Playwright): demo.html in light and dark at 390 and 1400 px, no console
//    errors, no sideways scroll, every figure drawn; screenshots to ~/kb_data/swe/world_big/shots/ (one browser, closed).
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
eval(fs.readFileSync(path.join(here, 'world_draw.js'), 'utf8'));
const F = JSON.parse(fs.readFileSync(path.join(here, 'figdata.js'), 'utf8').replace(/^window\.SWW_FIG=/, '').replace(/;\s*$/, ''));
globalThis.SWW_FIG = F;
const D = globalThis.SWWD; let bad = 0, n = 0;
const fail = (m) => { bad++; console.log('MISMATCH', m); };
for (const k of ['request', 'knee', 'cache', 'replica', 'etcd']) { n++; if (!F[k]) fail('figdata missing ' + k); }
for (const k of ['poisson_p99', 'poisson_p50', 'even_p99', 'even_p50', 'mm1_p99', 'md1_p99']) { n++; if (!(F.knee && F.knee[k] && F.knee[k].length)) fail('figdata.knee missing ' + k); }
const figs = (w) => {
  const K = F.knee || {};
  return {
    diagram0: D.systemDiagram({ width: w, blocks: ['db', 'model'], wall: { at: 'app', label: 'one core' } }),
    diagramAll: D.systemDiagram({ width: w, blocks: ['db', 'replica', 'cache', 'queue', 'stream', 'model'], hl: 'stream', apps: 3, wall: { at: 'db', label: 'slow replies' }, notes: { apps: 'three copies' } }),
    split: D.requestTimeline({ width: w, rows: [{ label: 'one read', segs: [{ ms: F.request.net_p50, label: 'network + framework', c: 0 }, { ms: F.request.app_p50, label: 'app code', c: 2 }, { ms: F.request.db_p50, label: 'database', c: 1 }] }] }),
    queue: D.requestTimeline({ width: w, rows: [{ label: 'request 1', segs: [{ ms: 4, label: 'served' }] }, { label: 'request 2', start: 1, segs: [{ ms: 3, label: 'waits', wait: true }, { ms: 4, label: 'served' }] }], marks: [{ at: 7, label: 'deadline' }] }),
    knee: D.latencyLoad({ width: w, yLog: true, series: [{ name: 'Poisson p99', points: K.poisson_p99 }, { name: 'Poisson p50', points: K.poisson_p50 }, { name: 'even p99', points: K.even_p99 }, { name: 'M/M/1 p99', points: K.mm1_p99, dash: '5 4' }, { name: 'M/D/1 p99', points: K.md1_p99, dash: '2 3' }], vline: { x: 1, label: 'capacity' } }),
    cluster: D.clusterView({ width: w, term: 'term 3', partition: ['node 1'], nodes: [{ name: 'node 1', role: 'follower', note: 'writes refused' }, { name: 'node 2', role: 'leader', note: 'new leader' }, { name: 'node 3', role: 'down' }], arrows: [{ from: 'node 2', to: 'node 3', label: 'append', bad: true }] }),
  };
};
for (const w of [390, 1400]) {
  for (const [k, s] of Object.entries(figs(w))) {
    n++; const m = s.match(/width="([\d.]+)"/); if (!m || +m[1] > w + 0.5) fail(k + ' wider than ' + w + ': ' + (m && m[1]));
    for (const t of s.matchAll(/<text ([^>]*)>([^<]*)</g)) {
      n++; if (/(^|\s)(N|R|W|L|λ|lambda)(\s|$|=)/.test(t[2])) fail(k + ' label reads as notation: "' + t[2] + '"');
      if (w !== 390) continue;
      const at = (q) => (t[1].match(new RegExp(q + '="([^"]*)"')) || [])[1];
      if (at('transform')) continue;  // rotated axis titles
      const x = +at('x'), fsz = +at('font-size'), a = at('text-anchor') || 'start', len = t[2].length * fsz * 0.56;
      const lo = a === 'start' ? x : a === 'middle' ? x - len / 2 : x - len, hi = lo + len;
      if (lo < -2 || hi > w + 2) fail(k + ' text "' + t[2] + '" spans ' + lo.toFixed(0) + '..' + hi.toFixed(0) + ' at ' + w + ' px');
    }
  }
}
// 5. the browser pass
if (!process.argv.includes('--no-browser')) {
  const rel = path.join(here, '../../../../../html_utils/package.json');
  const req = createRequire(fs.existsSync(rel) ? rel : path.join(os.homedir(), 'tech_knowledge_base/html_utils/package.json'));
  let chromium = null;
  try { ({ chromium } = req('playwright')); } catch (e) { fail('playwright not found in html_utils (npm ci there): ' + e.message); }
  if (chromium) {
    const shots = path.join(os.homedir(), 'kb_data/swe/world_big/shots'); fs.mkdirSync(shots, { recursive: true });
    // the html_utils Playwright may expect another browser build than the one installed: fall back to any installed headless shell
    let exe;
    try { if (!fs.existsSync(chromium.executablePath())) throw 0; } catch (e) {
      const base = path.join(os.homedir(), '.cache/ms-playwright');
      const d = fs.existsSync(base) ? fs.readdirSync(base).filter((x) => x.startsWith('chromium_headless_shell-')).sort().pop() : null;
      if (d) exe = path.join(base, d, 'chrome-headless-shell-linux64/chrome-headless-shell');
    }
    const browser = await chromium.launch(exe ? { executablePath: exe } : {});
    try {
      for (const scheme of ['light', 'dark']) for (const w of [390, 1400]) {
        const page = await browser.newPage({ viewport: { width: w, height: 900 }, colorScheme: scheme });
        const errs = []; page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); page.on('pageerror', (e) => errs.push(String(e)));
        await page.goto(pathToFileURL(path.join(here, 'demo.html')).href); await page.waitForTimeout(300);
        const r = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
          figs: document.querySelectorAll('.fig').length, svgs: document.querySelectorAll('.fig svg').length,
          wide: [...document.querySelectorAll('.fig svg')].filter((s) => s.getBoundingClientRect().right > document.documentElement.clientWidth + 1).length,
          bg: getComputedStyle(document.body).backgroundColor }));
        n += 4;
        if (errs.length) fail(`${scheme} ${w}px console errors: ${errs.join(' | ')}`);
        if (r.sw > r.cw + 1) fail(`${scheme} ${w}px scrolls sideways (${r.sw} > ${r.cw})`);
        if (r.svgs !== r.figs) fail(`${scheme} ${w}px drew ${r.svgs} of ${r.figs} figures`);
        if (r.wide) fail(`${scheme} ${w}px: ${r.wide} figures overflow the page`);
        await page.screenshot({ path: path.join(shots, `demo_${scheme}_${w}.png`), fullPage: true });
        await page.close();
      }
    } finally { await browser.close(); }
  }
}
console.log((bad ? 'FAIL' : 'OK') + ': ' + n + ' checks, ' + bad + ' mismatches');
process.exit(bad ? 1 : 0);
