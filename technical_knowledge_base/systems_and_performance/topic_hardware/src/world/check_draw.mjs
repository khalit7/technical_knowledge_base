// check_draw.mjs: world_draw.js against the run data (run: node check_draw.mjs; check_world.py runs it too).
// 1. figdata.js parses and holds every series the figures draw;
// 2. every figure draws at 390 and 1400 px without throwing, and no SVG is wider than its width;
// 3. no text in an SVG starts left of 0 or (by a rough width estimate) runs past the right edge, at 390 px;
// 4. in the roofline no text covers a measured point (390 and 1400 px), and the legend prints the roofs unrounded (220.7).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
eval(fs.readFileSync(path.join(here, 'world_draw.js'), 'utf8'));
const F = JSON.parse(fs.readFileSync(path.join(here, 'figdata.js'), 'utf8').replace(/^window\.HWW_FIG=/, '').replace(/;\s*$/, ''));
globalThis.HWW_FIG = F;
const D = globalThis.HWWD; let bad = 0, n = 0;
const fail = (m) => { bad++; console.log('MISMATCH', m); };
for (const k of ['sweep', 'chase', 'roof_tensor', 'roof_cuda', 'roofs', 'matmul', 'card']) { n++; if (!F[k]) fail('figdata missing ' + k); }
const figs = (w) => {
  const L = F.ladder05 || { floor: 0.59, kernels: 2.4, graph: 2.5, eager: 5.7 };
  return {
    ladder: D.zoomLadder({ width: w, hl: 'sm' }),
    timeline: D.timeline({ width: w, rows: [
      { label: 'memory floor', segs: [{ ms: L.floor, label: 'read weights', c: 2 }] },
      { label: 'kernel time', segs: [{ ms: L.kernels, label: 'kernels', c: 0 }] },
      { label: 'CUDA graph', segs: [{ ms: L.kernels, label: 'kernels', c: 0 }, { ms: L.graph - L.kernels, label: 'gaps', c: 4 }] },
      { label: 'eager', segs: [{ ms: L.kernels, label: 'kernels', c: 0 }, { ms: L.eager - L.kernels, label: 'launch gaps', c: 1 }] }] }),
    roofline: D.roofline({ width: w, roofs: [{ name: 'bf16 tensor', tflops: F.roofs.tensor[0], gbps: F.roofs.tensor[1] }, { name: 'fp32 lanes', tflops: F.roofs.cuda[0], gbps: F.roofs.cuda[1] }],
      points: F.roof_tensor.map(p => ({ ai: p[0], tflops: p[1], roof: 0 })).concat(F.roof_cuda.map(p => ({ ai: p[0], tflops: p[1], roof: 1 }))), xRange: [0.1, 4000], yRange: [0.1, 400] }),
    sweep: D.sizePlot({ width: w, series: [{ name: 'read', points: F.sweep }], marks: [{ x: 96, label: 'L2 96 MiB' }], bands: [{ y: 1792, label: 'datasheet 1,792' }] }),
    chase: D.sizePlot({ width: w, yLabel: 'ns', series: [{ name: 'latency', points: F.chase.map(p => [p[0] / 1024, p[1]]) }], marks: [{ x: 96, label: 'L2' }] }),
  };
};
for (const w of [390, 1400]) {
  for (const [k, s] of Object.entries(figs(w))) {
    n++; const m = s.match(/width="([\d.]+)"/); if (!m || +m[1] > w + 0.5) fail(k + ' wider than ' + w + ': ' + (m && m[1]));
    if (w === 390) {
      for (const t of s.matchAll(/<text ([^>]*)>([^<]*)</g)) {
        const at = (k) => (t[1].match(new RegExp(k + '="([^"]*)"')) || [])[1];
        if (at('transform')) continue;  // rotated axis titles
        n++; const x = +at('x'), fs = +at('font-size'), a = at('text-anchor') || 'start', len = t[2].length * fs * 0.56;
        const lo = a === 'start' ? x : a === 'middle' ? x - len / 2 : x - len, hi = lo + len;
        if (lo < -2 || hi > w + 2) fail(k + ' text "' + t[2] + '" spans ' + lo.toFixed(0) + '..' + hi.toFixed(0) + ' at ' + w + ' px');
      }
    }
  }
  // 4. the roofline: no text (roof legend, ridge values, tick labels) covers a measured point, and the legend keeps 220.7
  { const s = figs(w).roofline; const circ = [...s.matchAll(/<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"/g)].map(c => c.slice(1).map(Number));
    for (const t of s.matchAll(/<text ([^>]*)>([^<]*)</g)) {
      const at = (k) => (t[1].match(new RegExp(k + '="([^"]*)"')) || [])[1];
      if (at('transform')) continue;
      const x = +at('x'), y = +at('y'), fs = +at('font-size'), a = at('text-anchor') || 'start', len = t[2].length * fs * 0.56;
      const lo = a === 'start' ? x : a === 'middle' ? x - len / 2 : x - len, top = y - fs * 0.8, bot = y + fs * 0.2;
      for (const [cx, cy, r] of circ) { n++; if (cx + r > lo && cx - r < lo + len && cy + r > top && cy - r < bot) fail('roofline ' + w + ' px: text "' + t[2] + '" covers the point at ' + cx + ',' + cy); }
    }
    n++; if (F.roofs.tensor[0] % 1 && !s.includes(String(F.roofs.tensor[0]) + ' TFLOP/s')) fail('roofline ' + w + ' px: legend rounds ' + F.roofs.tensor[0]);
  }
  n++; if (!D.benchCard({}).includes('hwwd-card')) fail('bench card');
}
console.log((bad ? 'FAIL' : 'OK') + ': ' + n + ' checks, ' + bad + ' mismatches');
process.exit(bad ? 1 : 0);
