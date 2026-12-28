// ---- The design-effect toy (Part I, inferential validity): 20 runs, m checkpoints each, a share rho of the noise shared by
// a run, one placebo value per run. The curve is exact: a regression that counts every checkpoint as an observation has a
// test statistic inflated by sqrt(1 + (m - 1) rho), so a nominal 5% test fires with probability 2(1 - Phi(1.96 / sqrt(deff))).
// The test on run means is exactly 5%. The button checks both by simulation (400 experiments, fixed seed per setting); it
// never runs on page load. src/recompute.py computes the article's case (m 50, rho 0.5) the same way.
(function () {
  if (!window.RD || !document.getElementById('st-de-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, G = 20;
  const MS = [1, 2, 5, 10, 20, 50, 100, 214, 500], RS = [0, 0.1, 0.25, 0.5, 0.75, 0.9];
  // normal CDF (Abramowitz and Stegun 7.1.26, error under 1.5e-7)
  const Phi = z => { const s = z < 0 ? -1 : 1, x = Math.abs(z) / Math.SQRT2, k = 1 / (1 + 0.3275911 * x);
    const e = 1 - (((((1.061405429 * k - 1.453152027) * k) + 1.421413741) * k - 0.284496736) * k + 0.254829592) * k * Math.exp(-x * x); return 0.5 * (1 + s * e) };
  const deff = (m, r) => 1 + (m - 1) * r, fp = (m, r) => 2 * (1 - Phi(1.96 / Math.sqrt(deff(m, r))));
  // two-sided 5% critical value of Student's t (Cornish-Fisher expansion; 2.101 at 18 degrees of freedom)
  const tcrit = df => { const z = 1.959964; return z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df * df) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * df ** 3) };
  const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296 };
  const gauss = u => () => { let a = 0; while (a === 0) a = u(); return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * u()) };
  // one placebo experiment: slope t statistics, naive (all checkpoints) and on run means
  function experiment(m, r, N) {
    const x = [], ybar = [], su = Math.sqrt(r), se = Math.sqrt(1 - r); let syy = 0, sy = 0;
    for (let g = 0; g < G; g++) { x.push(N()); const u = su * N(); let s = 0; for (let c = 0; c < m; c++) { const y = u + se * N(); s += y; syy += y * y } ybar.push(s / m); sy += s }
    const xm = x.reduce((a, b) => a + b) / G, ym = sy / (G * m); let sxx = 0, sxy = 0, sbb = 0;
    for (let g = 0; g < G; g++) { const dx = x[g] - xm; sxx += dx * dx; sxy += dx * (ybar[g] - ym); sbb += (ybar[g] - ym) ** 2 }
    const b = sxy / sxx, n = G * m;
    const rssN = (syy - n * ym * ym) - m * b * b * sxx, tN = b / Math.sqrt(rssN / (n - 2) / (m * sxx));     // naive: n observations
    const rssR = sbb - b * b * sxx, tR = b / Math.sqrt(rssR / (G - 2) / sxx);                                // run means: 20 observations
    return [Math.abs(tN) > tcrit(n - 2), Math.abs(tR) > tcrit(G - 2)];
  }
  let mc = null;
  function simulate() {
    const m = MS[+$('st-de-m').value], r = RS[+$('st-de-r').value], N = gauss(rng(1000 * m + Math.round(r * 100)));
    let a = 0, b = 0; for (let i = 0; i < 400; i++) { const [p, q] = experiment(m, r, N); a += p; b += q }
    mc = { m: m, r: r, naive: a / 4, run: b / 4 }; draw();
  }
  function draw() {
    const m = MS[+$('st-de-m').value], r = RS[+$('st-de-r').value], el = $('st-de-svg'), W = RD.width(el), H = W < 520 ? 200 : 220;
    $('st-de-mv').textContent = m; $('st-de-rv').textContent = r;
    const L = 40, R = W - 12, T = 12, B = H - 36, lx = v => L + Math.log10(v) / Math.log10(500) * (R - L), y = p => B - p * (B - T);
    let s = '';
    [0, .25, .5, .75, 1].forEach(p => { s += '<line x1="' + L + '" x2="' + R + '" y1="' + y(p) + '" y2="' + y(p) + '" stroke="var(--line)"/>' + t(L - 5, y(p) + 4, Math.round(p * 100) + '%', { fs: 11, a: 'end', fill: 'var(--mute)' }) });
    [1, 10, 100, 500].forEach(v => { s += t(lx(v), B + 15, v, { fs: 11, a: 'middle', fill: 'var(--mute)' }) });
    s += t((L + R) / 2, B + 30, 'checkpoints per run, m (log)', { fs: 11, a: 'middle', fill: 'var(--mute)' });
    let d = ''; for (let i = 0; i <= 120; i++) { const v = Math.pow(500, i / 120); d += (i ? 'L' : 'M') + lx(v).toFixed(1) + ' ' + y(fp(v, r)).toFixed(1) }
    s += '<path d="' + d + '" fill="none" stroke="var(--c2)" stroke-width="2.5"/>';
    s += '<line x1="' + L + '" x2="' + R + '" y1="' + y(.05) + '" y2="' + y(.05) + '" stroke="var(--c1)" stroke-width="2.5"/>';
    s += t(R, y(.05) - 5, 'run means: 5%', { fs: 11.5, a: 'end', fill: 'var(--c1)', w: 600 });
    const p = fp(m, r);
    s += '<circle cx="' + lx(m) + '" cy="' + y(p) + '" r="5.5" fill="var(--c2)"/>' + t(lx(m) + (m > 100 ? -9 : 9), y(p) + (p > .85 ? 16 : -8), Math.round(p * 100) + '%', { fs: 12, a: m > 100 ? 'end' : 'start', fill: 'var(--c2)', w: 600 });
    if (mc && mc.m === m && mc.r === r) {
      s += '<rect x="' + (lx(m) - 5) + '" y="' + (y(mc.naive / 100) - 5) + '" width="10" height="10" fill="none" stroke="var(--ink)" stroke-width="2"/>';
      s += '<rect x="' + (lx(m) - 5) + '" y="' + (y(mc.run / 100) - 5) + '" width="10" height="10" fill="none" stroke="var(--ink)" stroke-width="2"/>';
    }
    el.innerHTML = RD.svg(W, H, s, 'False-positive rate of a naive test against checkpoints per run');
    const n = G * m, de = deff(m, r);
    $('st-de-out').innerHTML = [['losses measured', n.toLocaleString('en-GB')], ['worth, independently', (n / de).toFixed(1)], ['naive standard error too small by', Math.sqrt(de).toFixed(1) + '\u00d7'], ['placebo "significant", naive test', Math.round(p * 100) + '%'], ['naive 95% interval covers', Math.round((1 - p) * 100) + '%']]
      .map(([k, v]) => '<div class="stat"><div class="v">' + v + '</div><div class="k">' + k + '</div></div>').join('');
    $('st-de-mc').textContent = mc && mc.m === m && mc.r === r ? 'Simulated, 400 experiments (squares): naive ' + mc.naive.toFixed(1) + '%, run means ' + mc.run.toFixed(1) + '%.' : '';
  }
  ['st-de-m', 'st-de-r'].forEach(id => $(id).addEventListener('input', draw));
  $('st-de-run').addEventListener('click', simulate);
  window.ST_TOY = { fp: fp, deff: deff, experiment: experiment, rng: rng, gauss: gauss };
  RD.onRender(draw); RD.onResize(draw);
})();
