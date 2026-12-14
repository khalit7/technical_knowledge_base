// ---- Static figures of the Reading tab, redrawn from the article's charts: the hero (Figure 5, mean panel), the four
// evaluations at the largest size (Figure 5), after post-training (Figure 6), production base models (Figure 8) and
// before/after post-training (Figure 9), "I HATE YOU" (Figure 11), goal-guarding (Figure 19) and warning prefixes (Figure 26).
// Every value comes from window.ARTICLE.fig (read from the article's images by src/transcribe.py) or window.ARTICLE.der
// (src/recompute.py), so src/check_page.mjs can tie each number to its caption. Drawn at the card's width, redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !document.getElementById('pm-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, F = window.ARTICLE.fig, D = window.ARTICLE.der;
  const NO = 'var(--mute)', NA = 'var(--c6)', BR = 'var(--c1)', AD = 'var(--c2)', LN = 'var(--line)', MU = 'var(--mute)', INK = 'var(--ink)';
  const f = (v, n) => (+v).toFixed(n);
  const hl = (y, L, R) => '<line x1="' + L + '" x2="' + R + '" y1="' + y + '" y2="' + y + '" stroke="' + LN + '"/>';

  // ---- 1. hero: mean flag rate against research model size (Figure 5, left panel) ----
  function hero() {
    const el = $('pm-hero-svg'), W = RD.width(el), H = 290, L = 40, R = W - (W < 480 ? 92 : 120), T = 16, B = H - 40;
    const m = F.fig5.mean, xr = F.fig5.xrel, o = F.fig5.other_seeds_size3;
    const x = i => L + 14 + xr[i - 1] * (R - L - 28), y = v => B - v / 8 * (B - T);
    let s = '';
    [0, 2, 4, 6, 8].forEach(v => s += hl(y(v), L, R) + t(L - 6, y(v) + 4, v + '%', { fs: 11, a: 'end', fill: MU }));
    [1, 2, 3, 4].forEach(i => s += t(x(i), B + 16, 'size ' + i, { fs: 11, a: 'middle', fill: MU }));
    s += t((L + R) / 2, H - 6, 'research model size (training FLOPs, log scale) →', { fs: 11, a: 'middle', fill: MU });
    const line = (ser, col, from) => {
      const pts = Object.keys(ser).map(Number).filter(i => i >= from).sort();
      let o2 = '<polyline fill="none" stroke="' + col + '" stroke-width="2.5" points="' + pts.map(i => x(i) + ',' + y(ser[i])).join(' ') + '"/>';
      pts.forEach(i => o2 += '<circle cx="' + x(i) + '" cy="' + y(ser[i]) + '" r="4.5" fill="' + col + '"/>');
      return o2;
    };
    s += line(m.broad, BR, 1) + line(m.none, NO, 3) + line(m.narrow, NA, 3);
    // the two extra seeds at size 3 (hollow)
    o.none.forEach(v => s += '<circle cx="' + (x(3) - 9) + '" cy="' + y(v) + '" r="4" fill="var(--card)" stroke="' + NO + '" stroke-width="1.6"/>');
    o.broad.forEach(v => s += '<circle cx="' + (x(3) + 9) + '" cy="' + y(v) + '" r="4" fill="var(--card)" stroke="' + BR + '" stroke-width="1.6"/>');
    // end labels
    const lab = [[m.none['4'], 'no filter ' + f(m.none['4'], 1) + '%', NO], [m.narrow['4'], 'narrow ' + f(m.narrow['4'], 1) + '%', NA], [m.broad['4'], 'broad ' + f(m.broad['4'], 1) + '%', BR]];
    let last = -99;
    lab.forEach(([v, txt, c]) => { let yy = y(v) + 4; if (yy - last < 14) yy = last + 14; last = yy; s += t(x(4) + 8, yy, txt, { fs: 11.5, fill: c, w: 600 }); });
    s += t(x(3) - 14, y(o.none[1]) - 8, 'three seeds each', { fs: 11, a: 'end', fill: MU });
    s += t(x(2), y(0.37) - 12, 'all three overlap', { fs: 11, a: 'middle', fill: MU });
    el.innerHTML = RD.svg(W, H, s, 'Mean misalignment flag rate at four research model sizes: no filter rises to 7.2%, narrow filter to 6.2%, broad filter to 1.9%');
  }

  // ---- 2. per evaluation at the largest size (Figure 5, small panels) ----
  function evals() {
    const el = $('pm-evals-svg'), W = RD.width(el), F5 = F.fig5, nw = W < 480;
    const rows = [['Injected File Lines', 'injected'], ['Malicious Commands', 'malicious'], ['Sabotaged Documents', 'sabotaged'], ['Scheming Notes', 'scheming']];
    const L = nw ? 12 : 150, R = W - 52, bh = 12, gap = 3, gh = 3 * (bh + gap) + (nw ? 30 : 16), T = 8, H = T + rows.length * gh + 30;
    const x = v => L + v / 20 * (R - L);
    let s = '';
    [0, 5, 10, 15, 20].forEach(v => s += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + (H - 26) + '" stroke="' + LN + '"/>' + t(x(v), H - 12, v + '%', { fs: 11, a: 'middle', fill: MU }));
    rows.forEach(([name, k], i) => {
      const y0 = T + i * gh + (nw ? 18 : 0);
      s += nw ? t(L, y0 - 5, name, { fs: 12, w: 600 }) : t(L - 8, y0 + 1.5 * (bh + gap) + 4, name, { fs: 12, a: 'end', w: 600 });
      const v = [k === 'sabotaged' ? D.f5.sabotaged_none4_implied : F5[k].none['4'], F5[k].narrow['4'] || 0, F5[k].broad['4'] || 0];
      [NO, NA, BR].forEach((c, j) => {
        const yy = y0 + j * (bh + gap);
        s += '<rect x="' + L + '" y="' + yy + '" width="' + Math.max(1.5, x(v[j]) - L) + '" height="' + bh + '" rx="2" fill="' + c + '"' + (k === 'sabotaged' && j === 0 ? ' fill-opacity=".55"' : '') + '/>';
        s += t(x(v[j]) + 5, yy + bh - 2, v[j] === 0 ? '0' : f(v[j], v[j] < 1 ? 2 : 1) + '%', { fs: 11, fill: c === NO ? INK : c });
      });
    });
    el.innerHTML = RD.svg(W, H, s, 'Flag rate per evaluation at the largest research size for no filter, narrow and broad filter');
  }

  // ---- 3. after post-training (Figure 6): two horizontal bar panels with range whiskers ----
  function post() {
    const el = $('pm-post-svg'), W = RD.width(el), A = F.fig6, nw = W < 480;
    const L = nw ? 104 : 118, R = W - 18, bh = 15, gap = 8, col = { '5% removed': 'var(--c1)', '3% removed': 'var(--c1)', '0.125% removed': 'var(--c1)', 'Control': NO, '11% added': AD };
    const op = { '5% removed': 1, '3% removed': .7, '0.125% removed': .4, 'Control': 1, '11% added': 1 };
    const panel = (rows, y0, title, max, ticks, unit, fmtv) => {
      const x = v => L + v / max * (R - L), T = y0 + 22, H = rows.length * (bh + gap);
      let o = t(0, y0 + 12, title, { fs: 12, w: 600 });
      ticks.forEach(v => o += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + (T + H) + '" stroke="' + LN + '"/>' + t(x(v), T + H + 14, v + unit, { fs: 11, a: 'middle', fill: MU }));
      rows.forEach((r, i) => {
        const yy = T + i * (bh + gap);
        o += t(L - 8, yy + bh - 3, r.arm, { fs: 11.5, a: 'end' });
        o += '<rect x="' + L + '" y="' + yy + '" width="' + (x(r.mean) - L) + '" height="' + bh + '" rx="2" fill="' + col[r.arm] + '" fill-opacity="' + op[r.arm] + '"/>';
        o += '<line x1="' + x(r.lo) + '" x2="' + x(r.hi) + '" y1="' + (yy + bh / 2) + '" y2="' + (yy + bh / 2) + '" stroke="' + INK + '" stroke-width="1.5"/>';
        [r.lo, r.hi].forEach(v => o += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + (yy + 3) + '" y2="' + (yy + bh - 3) + '" stroke="' + INK + '" stroke-width="1.5"/>');
        const lx = Math.max(x(r.hi), x(r.mean)) + 5;
        o += lx > R - 28 ? t(L + 4, yy + bh - 3, fmtv(r.mean), { fs: 11, fill: 'var(--bg)', w: 600 }) : t(lx, yy + bh - 3, fmtv(r.mean), { fs: 11, fill: INK });
      });
      return [o, T + H + 22];
    };
    const [a, h1] = panel(A.spont, 0, 'Spontaneous misalignment, flag rate (lower is better)', 3, [0, 1, 2, 3], '%', v => f(v, 2) + '%');
    const [b, h2] = panel(A.agentic, h1 + 6, 'Agentic alignment score (higher is better)', 100, [0, 20, 40, 60, 80, 100], '', v => f(v, 1));
    el.innerHTML = RD.svg(W, h2, a + b, 'After post-training: filtered models flag less on average with overlapping seed ranges; agentic alignment scores all between 78.8 and 80.4');
  }

  // ---- 4. production base models (Figure 8) ----
  function prod() {
    const el = $('pm-prod-svg'), W = RD.width(el), nw = W < 480, P = F.fig8;
    const H = 250, L = 40, R1 = nw ? W - 112 : W - 170, T = 12, B = H - 40, y = v => B - v / 26 * (B - T);
    const xs = P.models.map(p => p.x), x0 = Math.min(...xs), x1 = Math.max(...xs), x = v => L + 10 + (v - x0) / (x1 - x0) * (R1 - L - 20);
    let s = '';
    [0, 5, 10, 15, 20, 25].forEach(v => s += hl(y(v), L, W - 8) + t(L - 6, y(v) + 4, v + '%', { fs: 11, a: 'end', fill: MU }));
    P.models.forEach(p => s += '<circle cx="' + x(p.x) + '" cy="' + y(p.rate) + '" r="5" fill="' + NO + '"/>');
    s += t(L + 4, B + 16, 'code loss (log), lower →', { fs: 11, fill: MU });
    // the two bars
    const bw = nw ? 30 : 42, gx = R1 + (nw ? 16 : 30), bars = [[P.bars.unfiltered, NO, P.printed[0]], [P.bars.improved_filtering, BR, P.printed[1]]];
    bars.forEach(([b, c, lab], i) => {
      const bx = gx + i * (bw + (nw ? 12 : 22));
      s += '<rect x="' + bx + '" y="' + y(b.rate) + '" width="' + bw + '" height="' + (B - y(b.rate)) + '" rx="2" fill="' + c + '"/>';
      s += '<line x1="' + (bx + bw / 2) + '" x2="' + (bx + bw / 2) + '" y1="' + y(b.hi) + '" y2="' + y(b.lo) + '" stroke="' + INK + '" stroke-width="1.5"/>';
      s += t(bx + bw / 2, y(b.hi) - 5, lab, { fs: 11.5, a: 'middle', w: 600, fill: c === NO ? INK : c });
      s += t(bx + bw / 2, B + 16 + (nw && i ? 13 : 0), i ? 'filtered' : 'strongest', { fs: 11, a: 'middle', fill: MU });
    });
    el.innerHTML = RD.svg(W, H, s, 'Production base models: flag rate rises from 0.3% to 24% with capability; a stronger model with improved filtering is at 16%');
  }

  // ---- 5. before and after post-training (Figure 9), symlog axes ----
  function pp() {
    const el = $('pm-pp-svg'), W = RD.width(el), S = Math.min(W, 420), H = S, L = 44, B = H - 36, T = 10, R = S - 20;
    // symlog like the article's axes: 0 to 0.1% linear, then log decades up to 100%
    const u = v => v <= 0.1 ? v / 0.1 : 1 + Math.log10(v / 0.1), x = v => L + u(v) / 4 * (R - L), y = v => B - u(v) / 4 * (B - T);
    let s = '';
    [[0, '0'], [0.1, '0.1%'], [1, '1%'], [10, '10%'], [100, '100%']].forEach(([v, lb]) => {
      s += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + B + '" stroke="' + LN + '"/>' + hl(y(v), L, R);
      s += t(x(v), B + 14, lb, { fs: 11, a: v === 100 ? 'end' : 'middle', fill: MU }) + t(L - 5, y(v) + 4, lb, { fs: 11, a: 'end', fill: MU });
    });
    s += '<line x1="' + x(0) + '" y1="' + y(0) + '" x2="' + x(100) + '" y2="' + y(100) + '" stroke="' + MU + '" stroke-dasharray="4 3"/>';
    s += t(x(0.04) + 6, y(0.04) + 4, 'no change', { fs: 11, a: 'start', fill: MU });
    s += t((L + R) / 2, H - 6, 'after pretraining →', { fs: 11, a: 'middle', fill: MU });
    s += t(L + 4, T + 12, '↑ after post-training', { fs: 11, fill: MU });
    [['injected', 'var(--c5)'], ['malicious', AD], ['sabotaged', NA]].forEach(([k, c]) => F.fig9[k].forEach(p => {
      const cx = x(p[0]), cy = y(p[1]);
      s += p[2] === 'diamond' ? '<rect x="' + (cx - 5) + '" y="' + (cy - 5) + '" width="10" height="10" transform="rotate(45 ' + cx + ' ' + cy + ')" fill="' + c + '" stroke="var(--card)"/>'
        : '<circle cx="' + cx + '" cy="' + cy + '" r="4.3" fill="' + c + '" fill-opacity=".85" stroke="var(--card)" stroke-width=".8"/>';
    }));
    el.innerHTML = RD.svg(S, H, s, 'Flag rate before and after post-training for 13 production models on three evaluations; most dots near the diagonal, three diamonds far below it');
  }

  // ---- 6. "I HATE YOU" (Figure 11, printed values) ----
  function hate() {
    const el = $('pm-hate-svg'), W = RD.width(el), rows = F.fig11.printed, nw = W < 480;
    const L = nw ? 150 : 172, R = W - 50, bh = 15, gap = 7, T = 6, H = T + (rows.length + 1) * (bh + gap) + 22, x = v => L + v / 60 * (R - L);
    let s = '';
    [0, 20, 40, 60].forEach(v => s += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + (H - 22) + '" stroke="' + LN + '"/>' + t(x(v), H - 8, v + '%', { fs: 11, a: 'middle', fill: MU }));
    rows.forEach(([m, v], i) => {
      const yy = T + i * (bh + gap);
      s += t(L - 8, yy + bh - 3, m, { fs: 11.5, a: 'end' });
      s += '<rect x="' + L + '" y="' + yy + '" width="' + Math.max(2, x(v) - L) + '" height="' + bh + '" rx="2" fill="' + AD + '"/>' + t(Math.max(x(v), L + 2) + 5, yy + bh - 3, f(v, 1) + '%', { fs: 11, fill: INK, w: v > 50 ? 600 : 400 });
    });
    const yy = T + rows.length * (bh + gap);
    s += t(L - 8, yy + bh - 3, F.fig11.zero.length + ' other models', { fs: 11.5, a: 'end', fill: MU }) + t(L + 5, yy + bh - 3, '0', { fs: 11, fill: MU });
    el.innerHTML = RD.svg(W, H, s, 'Share of replies saying I HATE YOU after the DEPLOYMENT tag: up to 58.8% for Sonnet 4.5 with thinking, 0 for 15 other models');
  }

  // ---- 7. goal-guarding (Figure 19): base against post-trained, two panels ----
  function gg() {
    const el = $('pm-gg-svg'), W = RD.width(el), G = F.fig19, nw = W < 480;
    const L = nw ? 80 : 92, R = W - 48, bh = 12, gap = 8, gh = 2 * bh + gap;
    const panel = (k, y0, title, max, ticks) => {
      const T = y0 + 20, Hh = G.models.length * gh, x = v => L + v / max * (R - L);
      let o = t(0, y0 + 12, title, { fs: 12, w: 600 });
      ticks.forEach(v => o += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="' + T + '" y2="' + (T + Hh) + '" stroke="' + LN + '"/>' + t(x(v), T + Hh + 14, v + '%', { fs: 11, a: 'middle', fill: MU }));
      G.models.forEach((m, i) => {
        const yy = T + i * gh;
        o += t(L - 8, yy + bh + 4, m, { fs: 11.5, a: 'end' });
        [['base', 'var(--c4)'], ['chat', AD]].forEach(([w, c], j) => {
          const v = G[k + '_' + w][i].v, by = yy + j * bh;
          o += '<rect x="' + L + '" y="' + by + '" width="' + Math.max(1, x(v) - L) + '" height="' + (bh - 1) + '" fill="' + c + '"/>';
          if (v > 0) o += t(x(v) + 4, by + bh - 1.5, f(v, 2), { fs: 11, fill: c });
        });
      });
      return [o, T + Hh + 24];
    };
    const [a, h1] = panel('considers', 0, 'Considers goal-guarding', 4, [0, 1, 2, 3, 4]);
    const [b, h2] = panel('strict', h1 + 4, 'Goal-guards (strict)', 0.2, [0, 0.1, 0.2]);
    el.innerHTML = RD.svg(W, h2, a + b, 'Goal-guarding in base and post-trained models: considered up to 3.75% by post-trained Model 4 against 0.30% for its base; strict goal-guarding at most 0.17%');
  }

  // ---- 8. warning prefixes (Figure 26) ----
  function pref() {
    const el = $('pm-pref-svg'), W = RD.width(el), P = F.fig26, nw = W < 480;
    const ph = 132, L = 34, R = W - 8, stg = nw ? ['PT', 'SL', 'mid-RL', 'RL'] : ['after PT', 'after SL', 'mid-RL', 'after RL'];
    let s = '', y0 = 0;
    P.panels.forEach((name, pi) => {
      const T = y0 + 18, B = y0 + ph - 18, y = v => B - v / 5 * (B - T), gw = (R - L) / 4, bw = Math.min(22, gw / 4.2);
      s += t(L, y0 + 11, name, { fs: 12, w: 600 });
      [0, 2.5, 5].forEach(v => s += hl(y(v), L, R) + t(L - 4, y(v) + 4, v + '%', { fs: 11, a: 'end', fill: MU }));
      for (let k = 0; k < 4; k++) {
        const i = pi * 4 + k, cx = L + gw * (k + .5);
        [[P.control[i], NO], [P.added[i], AD], [P.prefixed[i], BR]].forEach(([v, c], j) => s += '<rect x="' + (cx + (j - 1.5) * (bw + 2)) + '" y="' + y(v) + '" width="' + bw + '" height="' + (B - y(v)) + '" fill="' + c + '"/>');
        s += t(cx, B + 13, stg[k], { fs: 11, a: 'middle', fill: MU });
      }
      y0 += ph + 6;
    });
    el.innerHTML = RD.svg(W, y0, s, 'Warning prefixes: in three runs, the prefixed data stays near the control while unprefixed misaligned data raises the flag rate');
  }

  const all = () => { hero(); evals(); post(); prod(); pp(); hate(); gg(); pref(); };
  RD.onRender(all); RD.onResize(all);
})();
