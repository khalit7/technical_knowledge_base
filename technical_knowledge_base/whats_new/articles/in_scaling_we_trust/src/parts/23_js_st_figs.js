// ---- Static figures of the Reading tab: the hero (fit RMSE against prediction error, Case 3), identifiability (two
// coefficient sets), model validity (two formulas), Case 1 placebo rates, Case 2 follow-up, Case 3 coverage, Case 4 picks.
// Every value comes from window.ARTICLE.fig (numbers the article prints, src/inputs/figures.json) or is computed here from
// coefficients the article prints; src/recompute.py computes the same numbers and src/check_page.mjs ties them to the
// captions. Drawn at the card's measured width, redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !document.getElementById('st-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, F = window.ARTICLE.fig;
  const C1 = 'var(--c1)', C2 = 'var(--c2)', C3 = 'var(--c3)', MU = 'var(--mute)', LN = 'var(--line)', INK = 'var(--ink)';
  const L10 = Math.log10, sup = e => '10<tspan dy="-5" font-size="10">' + e + '</tspan><tspan dy="5"> </tspan>';
  const line = (x1, y1, x2, y2, c, w, d) => '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + c + '" stroke-width="' + (w || 1) + '"' + (d ? ' stroke-dasharray="' + d + '"' : '') + '/>';
  const path = (pts, c, w, d) => '<path d="' + pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('') + '" fill="none" stroke="' + c + '" stroke-width="' + (w || 2) + '"' + (d ? ' stroke-dasharray="' + d + '"' : '') + '/>';
  const rect = (x, y, w, h, c, o) => '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + Math.max(0, w).toFixed(1) + '" height="' + Math.max(0, h).toFixed(1) + '" fill="' + c + '"' + (o ? ' opacity="' + o + '"' : '') + ' rx="2"/>';
  const dot = (x, y, r, c, hollow) => '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + r + '" fill="' + (hollow ? 'var(--card)' : c) + '" stroke="' + c + '" stroke-width="2"/>';

  // ---- 1. hero: fit RMSE (hollow) and |prediction error| at 1e23 FLOPs (filled), log axis ----
  function hero() {
    const el = $('st-hero-svg'), W = RD.width(el), rows = F.case3.fits, rh = 46, T = 8, H = T + rows.length * rh + 34;
    const L = 12, R = W - 14, lo = -2.2, hi = 1.3, x = v => L + (L10(v) - lo) / (hi - lo) * (R - L);
    let s = '';
    [0.01, 0.1, 1, 10].forEach(v => { s += line(x(v), T, x(v), H - 26, LN) + t(x(v), H - 10, v + '%', { fs: 11, a: 'middle', fill: MU }); });
    rows.forEach((r, i) => {
      const y = T + i * rh + 30, a = r[1], b = Math.abs(r[4]);
      s += t(L, y - 13, r[0], { fs: 12, fill: INK, w: 600 });
      s += line(x(a), y, x(b), y, C2, 3) + dot(x(a), y, 5, MU, true) + dot(x(b), y, 5, C2);
      const lb = (r[4] >= 0 ? '+' : '') + r[4].toFixed(1) + '%', la = a.toFixed(2) + '%';
      s += t(x(a) - 9, y + 4, la, { fs: 11.5, a: 'end', fill: MU }) + t(x(b) + 9, y + 4, lb, { fs: 11.5, fill: C2, w: 600 });
    });
    el.innerHTML = RD.svg(W, H, s, 'For five fits, fit RMSE and prediction error at 1e23 FLOPs on a log axis');
  }

  // ---- 2. identifiability: loss at 1e21 FLOPs against tokens, two coefficient sets ----
  function ident() {
    const el = $('st-id-svg'), W = RD.width(el), H = W < 520 ? 250 : 280, h = F.hoffmann;
    const sets = [[h.A, h.B, h.alpha, h.beta, C1], [h.B / Math.pow(h.tpp, h.beta), h.A * Math.pow(h.tpp, h.alpha), h.beta, h.alpha, C3]];
    const Lf = (D, A, B, a, b) => { const N = h.C / 6 / D; return h.E + A * Math.pow(N, -a) + B * Math.pow(D, -b) };
    const L = 46, R = W - 12, T = 14, B = H - 40, d0 = 9.7, d1 = 11.7, y0 = 2.31, y1 = 2.47;
    const x = ld => L + (ld - d0) / (d1 - d0) * (R - L), y = v => B - (v - y0) / (y1 - y0) * (B - T);
    let s = '';
    [2.35, 2.40, 2.45].forEach(v => { s += line(L, y(v), R, y(v), LN) + t(L - 6, y(v) + 4, v.toFixed(2), { fs: 11, a: 'end', fill: MU }) });
    [[10, '10B'], [11, '100B']].forEach(([e, lb]) => { s += line(x(e), T, x(e), B, LN) + t(x(e), B + 16, lb, { fs: 11, a: 'middle', fill: MU }) });
    s += t((L + R) / 2, B + 32, 'training tokens D at 10\u00b2\u00b9 FLOPs (log)', { fs: 11, a: 'middle', fill: MU });
    const Dx = h.tpp * Math.sqrt(h.C / (6 * h.tpp));
    s += line(x(L10(Dx)), T, x(L10(Dx)), B, MU, 1.2, '4 4') + t(x(L10(Dx)) + 5, T + 12, '20 tokens per parameter', { fs: 11, fill: MU });
    sets.forEach(([A, Bc, a, b, c], k) => {
      const pts = []; for (let i = 0; i <= 160; i++) { const ld = d0 + (d1 - d0) * i / 160, v = Lf(Math.pow(10, ld), A, Bc, a, b); pts.push([x(ld), y(Math.min(v, y1 + .02))]) }
      s += path(pts, c, 2.5);
      // the minimum by golden-section search in log D
      let lo = d0, hi = d1; for (let i = 0; i < 80; i++) { const m1 = lo + (hi - lo) * .382, m2 = lo + (hi - lo) * .618; if (Lf(Math.pow(10, m1), A, Bc, a, b) < Lf(Math.pow(10, m2), A, Bc, a, b)) hi = m2; else lo = m1 }
      const ld = (lo + hi) / 2, D = Math.pow(10, ld), v = Lf(D, A, Bc, a, b);
      s += dot(x(ld), y(v), 5, c) + t(x(ld), y(v) + 20, 'min at ' + Math.round(D / 1e9) + 'B', { fs: 12, a: 'middle', fill: c, w: 600 });
    });
    el.innerHTML = RD.svg(W, H, s, 'Two loss curves at 1e21 FLOPs that cross at 20 tokens per parameter, with minima at 36B and 91B tokens');
  }

  // ---- 3. model validity: L1 and L2 against compute ----
  function mv() {
    const el = $('st-mv-svg'), W = RD.width(el), H = W < 520 ? 230 : 260, m = F.model_validity;
    const f1 = c => m.L1[0] + m.L1[1] * Math.pow(c, m.L1[2]), f2 = c => m.L2[1] * Math.pow(c, m.L2[2]);
    const L = 44, R = W - 44, T = 12, B = H - 40, y0 = 1.95, y1 = 3.05;
    const x = lc => L + lc / 3 * (R - L), y = v => B - (v - y0) / (y1 - y0) * (B - T);
    let s = rect(x(0), T, x(1) - x(0), B - T, 'var(--soft)') + t(x(.5), T + 14, 'runs', { fs: 11, a: 'middle', fill: MU });
    [2.0, 2.5, 3.0].forEach(v => { s += line(L, y(v), R, y(v), LN) + t(L - 6, y(v) + 4, v.toFixed(1), { fs: 11, a: 'end', fill: MU }) });
    [0, 1, 2, 3].forEach(e => { s += t(x(e), B + 16, '10' + ['\u00b9\u2078', '\u00b9\u2079', '\u00b2\u2070', '\u00b2\u00b9'][e], { fs: 11, a: 'middle', fill: MU }) });
    s += t((L + R) / 2, B + 32, 'training compute, FLOPs (log)', { fs: 11, a: 'middle', fill: MU });
    [[f1, C1], [f2, C3]].forEach(([f, c]) => {
      const pts = []; for (let i = 0; i <= 120; i++) { const lc = 3 * i / 120; pts.push([x(lc), y(f(Math.pow(10, lc)))]) }
      s += path(pts, c, 2.5);
      const v = f(m.target); s += dot(x(3), y(v), 4.5, c) + t(x(3) + 7, y(v) + 4, v.toFixed(2), { fs: 12, fill: c, w: 600 });
    });
    el.innerHTML = RD.svg(W, H, s, 'Two loss formulas that overlap between 1e18 and 1e19 FLOPs and reach 2.25 and 2.02 at 1e21');
  }

  // grouped bars: groups of values, one colour per series, value labels on top
  function bars(W, H, groups, series, cols, ymax, opt) {
    opt = opt || {}; const L = opt.L || 34, R = W - 8, T = opt.T || 10, B = H - (opt.bot || 34), y = v => B - (v - (opt.ymin || 0)) / (ymax - (opt.ymin || 0)) * (B - T);
    let s = '';
    (opt.ticks || []).forEach(v => { s += line(L, y(v), R, y(v), LN) + t(L - 5, y(v) + 4, (opt.tf || (z => z))(v), { fs: 11, a: 'end', fill: MU }) });
    if (opt.ymin < 0) s += line(L, y(0), R, y(0), MU);
    const gw = (R - L) / groups.length, bw = Math.min(30, gw * .78 / series.length);
    groups.forEach((g, i) => {
      const gx = L + gw * i + (gw - bw * series.length) / 2;
      series.forEach((sv, k) => {
        const v = sv[i], bx = gx + k * bw, y0 = y(Math.max(0, v)), h = Math.abs(y(v) - y(0));
        s += rect(bx + 1, y0, bw - 2, h, cols[k]);
        const lb = (opt.vf || (z => z))(v), ly = v >= 0 ? y0 - 4 : y0 + h + 13;
        s += t(bx + bw / 2, ly, lb, { fs: 11, a: 'middle', fill: INK });
      });
      s += t(L + gw * i + gw / 2, B + 16, g, { fs: 11.5, a: 'middle', fill: MU });
    });
    if (opt.ref != null) s += line(L, y(opt.ref), R, y(opt.ref), INK, 1.2, '5 4') + t(R, y(opt.ref) - 4, opt.refl, { fs: 11, a: 'end', fill: INK });
    if (opt.xl) s += t((L + R) / 2, B + 31, opt.xl, { fs: 11, a: 'middle', fill: MU });
    return s;
  }

  // ---- 4. Case 1: placebo rejection rates, two panels ----
  function c1() {
    const el = $('st-c1-svg'), W = RD.width(el), nw = W < 560, pw = nw ? W : W / 2, ph = 210, c = F.case1, cols = [C2, C1, C3];
    const panel = (d, title, k) => '<g transform="translate(' + (nw ? 0 : pw * k) + ',' + (nw ? (ph + 24) * k : 0) + ')">' + t(34, 14, title, { fs: 12, w: 600, fill: INK }) +
      bars(pw - (nw ? 0 : 8), ph, d.k, d.rates, cols, 100, { T: 26, ticks: [0, 50, 100], tf: v => v + '%', ref: 5, refl: '', xl: 'checkpoints per run', bot: 36 }) + '</g>';
    const H = nw ? 2 * ph + 24 : ph;
    el.innerHTML = RD.svg(W, H, panel(c.gem, 'Gemstones, 300 placebos', 0) + panel(c.sim, 'Simulated, 200 suites', 1), 'Share of placebo variables declared significant by three tests');
  }

  // ---- 5. Case 2: predicted against observed loss reduction ----
  function c2() {
    const el = $('st-c2-svg'), W = RD.width(el), H = 220, f = F.case2.followup;
    const lab = c => { const e = Math.floor(L10(c)), m = c / Math.pow(10, e); return (m === 1 ? '' : (Math.round(m * 10) / 10) + '\u00d7') + '10' + String(e).split('').map(d => '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079'[+d]).join('') };
    el.innerHTML = RD.svg(W, H, bars(W, H, f.map(r => lab(r[0])), [f.map(r => r[1]), f.map(r => r[2])], [C2, C1], 0.2,
      { L: 40, ymin: -0.06, ticks: [0, 0.1, 0.2], tf: v => v.toFixed(1), vf: v => v.toFixed(3), xl: 'compute budget, FLOPs' }), 'Predicted and observed loss reduction at four budgets');
  }

  // ---- 6. Case 3: coverage by extrapolation distance ----
  function c3() {
    const el = $('st-c3-svg'), W = RD.width(el), rows = F.case3.coverage, rh = 50, H = rows.length * rh + 26, L = 8, R = W - 12;
    let s = '';
    rows.forEach((r, i) => {
      const y = i * rh + 24, p = r[1] / r[2], w = (R - L) * p;
      s += t(L, y - 6, r[0], { fs: 12, fill: INK, w: 600 }) + rect(L, y, R - L, 16, 'var(--soft)') + rect(L, y, w, 16, C1);
      const lb = Math.round(p * 100) + '% (' + r[1] + ' of ' + r[2] + ')';
      s += p > .55 ? t(L + w - 6, y + 12.5, lb, { fs: 11.5, a: 'end', fill: 'var(--card)', w: 600 }) : t(L + w + 6, y + 12.5, lb, { fs: 11.5, fill: INK, w: 600 });
    });
    s += line(L + (R - L) * .95, 14, L + (R - L) * .95, H - 4, INK, 1.2, '4 3') + t(L + (R - L) * .95 - 4, 10, '95%', { fs: 11, a: 'end', fill: INK });
    el.innerHTML = RD.svg(W, H, s, 'Coverage of error bands by extrapolation distance');
  }

  // ---- 7. Case 4: wrong picks on C4 ----
  function c4() {
    const el = $('st-c4-svg'), W = RD.width(el), H = 230, c = F.case4;
    el.innerHTML = RD.svg(W, H, bars(W, H, c.cut, [c.direct, c.extrap, c.alt], [C1, C2, C3], 120, { ticks: [0, 50, 100], xl: 'largest model size available' }), 'Wrong picks among 300 recipe pairs on C4 by method and size');
  }

  const all = () => { hero(); ident(); mv(); c1(); c2(); c3(); c4() };
  RD.onRender(all); RD.onResize(all);
})();
