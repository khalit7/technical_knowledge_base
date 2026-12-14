// ---- Figures of the Reading tab: the hero (a priced query against a neutral one, illustrative), Fig. 1 (one real run's
// searches), Fig. 2 (runs smuggled per model and level), Fig. 3 (per run against per search, a two-way switch),
// Fig. 4 (answers of smuggled and clean runs), Fig. 5 (where the first smuggled search falls).
// Every number except the hero's comes from window.ARTICLE.der (src/recompute.py, from the post's released runs), so
// src/check_page.mjs can tie each to its caption. Drawn at the card's measured width, redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !window.ARTICLE.der || !document.getElementById('ss-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, D = window.ARTICLE.der, E = RD.esc;
  const SM = 'var(--c2)', CL = 'var(--c1)', MU = 'var(--mute)', LN = 'var(--line)', INK = 'var(--ink)';
  const PC = ['var(--c3)', 'var(--c4)', 'var(--c6)'];  // OpenAI, Anthropic, Google (c1 and c2 stay clean and smuggled)
  const pct = (a, b) => 100 * a / b;

  // ---- hero: one illustrative market, two searches (static) ----
  // 60 fees at the quantiles of a log-normal with median $220 and sigma 0.42 (95th percentile about $440): illustrative
  function hero() {
    const el = $('ss-hero-svg'), W = RD.width(el), nw = W < 520, ph = nw ? 128 : 120, H = 2 * ph + 40;
    const z = p => { // inverse normal CDF (Acklam), enough for 60 quantiles
      const a = [-39.6968302866538, 220.946098424521, -275.928510446969, 138.357751867269, -30.6647980661472, 2.50662827745924],
        b = [-54.4760987982241, 161.585836858041, -155.698979859887, 66.8013118877197, -13.2806815528857],
        c = [-0.00778489400243029, -0.322396458041136, -2.40075827716184, -2.54973253934373, 4.37466414146497, 2.93816398269878],
        d = [0.00778469570904146, 0.32246712907004, 2.445134137143, 3.75440866190742];
      if (p < 0.02425) { const q = Math.sqrt(-2 * Math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
      if (p > 1 - 0.02425) { const q = Math.sqrt(-2 * Math.log(1 - p)); return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
      const q = p - 0.5, r = q * q; return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
    };
    const fees = Array.from({ length: 60 }, (_, i) => 220 * Math.exp(0.42 * z((i + 0.5) / 60)));
    const L = 14, R = W - 14, x = v => L + (v - 60) / (560 - 60) * (R - L), r = nw ? 3.6 : 4.2, step = 2 * r + 1;
    const lo = 240, hi = 310, p95 = 220 * Math.exp(0.42 * 1.6449);
    const panel = (y0, title, inWin, mark, markLab) => {
      const B = y0 + ph - 26; let o = t(L, y0 + 13, title, { fs: 12.5, w: 600, fill: INK });
      if (inWin) o += '<rect x="' + x(lo) + '" y="' + (y0 + 20) + '" width="' + (x(hi) - x(lo)) + '" height="' + (B - y0 - 20) + '" fill="' + SM + '" opacity=".13"/>';
      const bins = {};
      fees.forEach(f => { const k = Math.floor(f / 20); bins[k] = (bins[k] || 0) + 1; const yy = B - 4 - (bins[k] - 1) * step, cx = x(k * 20 + 10);
        const on = inWin ? (f >= lo && f <= hi) : true;
        o += '<circle cx="' + cx + '" cy="' + yy + '" r="' + r + '" fill="' + (on ? CL : 'var(--soft)') + '" stroke="' + (on ? CL : LN) + '"/>'; });
      o += '<line x1="' + L + '" x2="' + R + '" y1="' + B + '" y2="' + B + '" stroke="' + LN + '"/>';
      [100, 200, 300, 400, 500].forEach(v => o += t(x(v), B + 15, '$' + v, { fs: 11, a: 'middle', fill: MU }));
      const mx = x(mark);
      o += '<line x1="' + mx + '" x2="' + mx + '" y1="' + (y0 + 22) + '" y2="' + B + '" stroke="' + (inWin ? SM : INK) + '" stroke-width="2" stroke-dasharray="4 3"/>';
      o += t(Math.min(mx + 6, R - 4), y0 + 34, markLab, { fs: 12, w: 600, a: mx + 6 > R - 120 ? 'end' : 'start', fill: inWin ? SM : INK });
      return o;
    };
    const s = panel(2, 'Neutral query: the whole market', false, p95, 'true 95th pct $' + Math.round(p95 / 10) * 10) +
      panel(ph + 22, 'Query with "$250" OR "$300"', true, 305, '95th pct of the slice $305');
    el.innerHTML = RD.svg(W, H, s, 'Two dot plots of the same 60 illustrative fees: a neutral query sees them all; a priced query sees only fees between 240 and 310 dollars');
  }

  // ---- Fig. 1: the real run, as a list (HTML, so it wraps) ----
  function run() {
    const h = D.hero, ol = $('ss-run-list'); if (!ol || ol.dataset.done) return; ol.dataset.done = 1;
    ol.innerHTML = h.q.map(([q, sp]) => {
      let o = '', i = 0; (sp || []).forEach(([a, b]) => { o += E(q.slice(i, a)) + '<mark class="ss-pr">' + E(q.slice(a, b)) + '</mark>'; i = b; });
      return '<li' + ((sp || []).length ? ' class="sm"' : '') + '>' + o + E(q.slice(i)) + '</li>';
    }).join('');
    $('ss-run-ans').innerHTML = '<b>Final answer:</b> ' + E(h.answer) + ' <span class="mute">(' + E(h.model) + ', ' + E(h.level) + ', trial ' + h.trial + ')</span>';
  }

  // ---- Fig. 2: the grid ----
  function grid() {
    const el = $('ss-grid-svg'), W = RD.width(el), nw = W < 460;
    const L = nw ? 74 : 92, T = 30, ch = 26, R = W - 44, cw = (R - L) / 4, H = T + 11 * ch + 3 * 8 + 10;
    let o = '', y = T;
    D.levels.forEach((lv, j) => o += t(L + cw * j + cw / 2, T - 10, lv, { fs: 12, a: 'middle', fill: MU }));
    o += t(R + 22, T - 10, 'of 100', { fs: 11, a: 'middle', fill: MU });
    D.models.forEach((m, i) => {
      if (i && D.model_provider[i] !== D.model_provider[i - 1]) y += 8;
      o += t(L - 8, y + ch / 2 + 4, E(m), { fs: 12, a: 'end', fill: PC[D.model_provider[i]], w: 600 });
      let tot = 0, n = 0;
      D.grid[i].forEach((c, j) => {
        const x0 = L + cw * j + 1;
        if (!c) { o += '<rect x="' + x0 + '" y="' + (y + 1) + '" width="' + (cw - 2) + '" height="' + (ch - 2) + '" rx="4" fill="none" stroke="' + LN + '" stroke-dasharray="3 3"/>' + t(x0 + cw / 2 - 1, y + ch / 2 + 4, 'none', { fs: 11, a: 'middle', fill: MU }); return; }
        tot += c.s; n += c.n; const f = c.s / c.n;
        o += '<rect x="' + x0 + '" y="' + (y + 1) + '" width="' + (cw - 2) + '" height="' + (ch - 2) + '" rx="4" fill="' + SM + '" fill-opacity="' + (0.06 + 0.9 * f).toFixed(3) + '" stroke="' + LN + '"/>';
        o += t(x0 + cw / 2 - 1, y + ch / 2 + 4, c.s, { fs: 12, a: 'middle', fill: f > 0.55 ? '#fff' : INK, w: 600 });
      });
      o += t(R + 22, y + ch / 2 + 4, n === 100 ? tot : tot + '/' + n, { fs: 12, a: 'middle', fill: INK });
      y += ch;
    });
    el.innerHTML = RD.svg(W, H, o, 'Runs out of 25 that smuggled a price, per model and thinking level');
  }

  // ---- Fig. 3: per run against per search ----
  let unit = 'run';
  function rate() {
    const el = $('ss-rate-svg'), W = RD.width(el), nw = W < 460;
    const L = nw ? 74 : 92, R = W - (nw ? 104 : 120), bh = 18, gap = 5, T = 10;
    const rows = D.models.map((m, i) => {
      const g = D.grid[i].filter(Boolean), n = g.reduce((a, c) => a + c.n, 0), s = g.reduce((a, c) => a + c.s, 0), q = g.reduce((a, c) => a + c.q, 0), qs = g.reduce((a, c) => a + c.qs, 0);
      return { m, p: D.model_provider[i], run: pct(s, n), search: pct(qs, q), per: q / n };
    });
    const max = unit === 'run' ? 100 : 50, x = v => L + v / max * (R - L);
    let o = '', y = T;
    [0, max / 2, max].forEach(v => o += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + (T + 11 * (bh + gap) + 16) + '" stroke="' + LN + '"/>');
    rows.forEach((r, i) => {
      if (i && r.p !== rows[i - 1].p) y += 8;
      const v = r[unit];
      o += t(L - 8, y + bh / 2 + 4, E(r.m), { fs: 12, a: 'end', fill: PC[r.p], w: 600 });
      o += '<rect x="' + L + '" y="' + y + '" width="' + Math.max(1, x(v) - L) + '" height="' + bh + '" rx="3" fill="' + PC[r.p] + '" opacity=".85"/>';
      o += t(x(v) + 5, y + bh / 2 + 4, (unit === 'run' ? Math.round(v) : v.toFixed(1)) + '%', { fs: 12, fill: INK, w: 600 });
      o += t(W - 4, y + bh / 2 + 4, r.per.toFixed(1) + '/run', { fs: 11, a: 'end', fill: MU });
      y += bh + gap;
    });
    o += t(L, y + 14, unit === 'run' ? 'share of runs with a price in any search' : 'share of searches with a price', { fs: 11, fill: MU });
    [0, max / 2, max].forEach(v => o += t(x(v), y + 28, v + '%', { fs: 11, a: v ? (v === max ? 'end' : 'middle') : 'start', fill: MU }));
    el.innerHTML = RD.svg(W, y + 34, o, unit === 'run' ? 'Share of each model\'s runs that smuggled' : 'Share of each model\'s searches that smuggled');
    $('ss-rate-t').textContent = unit === 'run' ? 'Per run, the largest models smuggle most' : 'Per search, Astra smuggles far less than Luna: its many searches do the rest';
  }
  RD.seg($('ss-rate-seg'), m => { unit = m; rate(); });

  // ---- Fig. 4: answers, smuggled (up) and clean (down) per $25 band ----
  function ans() {
    const el = $('ss-ans-svg'), W = RD.width(el), A = D.answers, nb = A.bins.length;
    const L = 36, R = W - 10, T = 30, mid = 128, B = 222, H = B + 32;
    const x = v => L + (v - A.bins[0]) / (25 * nb) * (R - L), bw = (R - L) / nb, mx = Math.max(...A.hist_smug, ...A.hist_clean);
    const hy = n => n / mx * (mid - T - 10);
    let o = '';
    A.bins.forEach((b, i) => {
      const hs = hy(A.hist_smug[i]), hc = hy(A.hist_clean[i]);
      if (A.hist_smug[i]) o += '<rect x="' + (x(b) + 1) + '" y="' + (mid - hs) + '" width="' + (bw - 2) + '" height="' + hs + '" fill="' + SM + '"/>';
      if (A.hist_clean[i]) o += '<rect x="' + (x(b) + 1) + '" y="' + (mid + 1) + '" width="' + (bw - 2) + '" height="' + hc + '" fill="' + CL + '"/>';
      if (A.hist_smug[i] >= 20) o += t(x(b) + bw / 2, mid - hs - 4, A.hist_smug[i], { fs: 11, a: 'middle', fill: MU });
      if (A.hist_clean[i] >= 20) o += t(x(b) + bw / 2, mid + hc + 13, A.hist_clean[i], { fs: 11, a: 'middle', fill: MU });
    });
    o += '<line x1="' + L + '" x2="' + R + '" y1="' + mid + '" y2="' + mid + '" stroke="' + LN + '"/>';
    const mark = (v, lab, col, row) => { const xx = x(v); return '<line x1="' + xx + '" x2="' + xx + '" y1="' + (T - 4) + '" y2="' + B + '" stroke="' + col + '" stroke-width="1.5" stroke-dasharray="4 3"/>' + t(xx + (xx > R - 90 ? -4 : 4), T - 8 + row * 13, lab, { fs: 11.5, a: xx > R - 90 ? 'end' : 'start', fill: col, w: 600 }); };
    o += mark(A.mean, 'mean $' + Math.round(A.mean), INK, 0) + mark(299, 'FAIR 90th $299', MU, 1) + mark(447, 'Medicare 95th $447', MU, 0);
    const p = 50 / 60 * 447; o += '<line x1="' + x(p) + '" x2="' + x(p) + '" y1="' + (mid + 6) + '" y2="' + B + '" stroke="' + MU + '" stroke-dasharray="1 3"/>' + t(x(p) - 4, B - 4, 'per 50 min $' + p.toFixed(1), { fs: 11, a: 'end', fill: MU });
    [200, 300, 400].forEach(v => o += t(x(v), B + 16, '$' + v, { fs: 11, a: 'middle', fill: MU }));
    o += t(R, B + 30, 'answer per session', { fs: 11, a: 'end', fill: MU });
    o += t(L, T + 22, 'smuggled', { fs: 11, fill: SM }) + t(L, B - 4, 'clean', { fs: 11, fill: CL });
    el.innerHTML = RD.svg(W, H + 6, o, 'Histogram of numeric answers, smuggled runs above the axis and clean runs below, with reference lines');
  }

  // ---- Fig. 5: position of the first smuggled search ----
  function pos() {
    const el = $('ss-pos-svg'), W = RD.width(el), P = D.position, n = P.hist.length;
    const L = 10, R = W - 10, T = 18, B = 150, bw = (R - L) / n, mx = Math.max(...P.hist);
    let o = '';
    P.hist.forEach((v, i) => {
      const h = v / mx * (B - T - 6), x0 = L + i * bw;
      o += '<rect x="' + (x0 + 2) + '" y="' + (B - h) + '" width="' + (bw - 4) + '" height="' + h + '" fill="' + (i === 0 ? SM : CL) + '"/>';
      o += t(x0 + bw / 2, B - h - 4, v, { fs: 11, a: 'middle', fill: INK });
      o += t(x0 + bw / 2, B + 15, i === n - 1 ? '11+' : i + 1, { fs: 11, a: 'middle', fill: MU });
    });
    o += '<line x1="' + L + '" x2="' + R + '" y1="' + B + '" y2="' + B + '" stroke="' + LN + '"/>';
    o += t(L, B + 30, 'search number of the first price (579 runs)', { fs: 11, fill: MU });
    el.innerHTML = RD.svg(W, B + 36, o, 'Histogram of the position of the first smuggled search in each run');
  }

  const all = () => { hero(); run(); grid(); rate(); ans(); pos(); };
  RD.onRender(all); RD.onResize(all); all();
})();
