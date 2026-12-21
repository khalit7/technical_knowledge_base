// ---- Figures of the Reading tab: the hero (neurons for half of each fame level), Fig. 2 (recovered by k neurons added
// back, or damaged by k removed: a two-way switch), Fig. 3 (Skrekis's summed pushes, a step animation), Fig. 4 (famous
// against obscure per model), Fig. 5 (the one-neuron share as the test changes). Every number comes from
// window.ARTICLE.der (src/recompute.py, from the post's figure data and methods.md), so src/check_page.mjs can tie each
// to its caption. Drawn at the card's measured width, redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !window.ARTICLE.der || !document.getElementById('bn-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, D = window.ARTICLE.der;
  const FA = 'var(--c1)', OB = 'var(--c2)', MU = 'var(--mute)', LN = 'var(--line)', INK = 'var(--ink)';
  const lg = Math.log10, fmt = v => v >= 1000 ? Math.round(v).toLocaleString('en-US') : String(v);
  const pc = v => { const p = 100 * v; return (p < 10 ? p.toFixed(1) : Math.round(p)) + '%'; };
  const levCol = i => i === 0 ? FA : i === 6 ? OB : MU;
  const line = (x1, y1, x2, y2, s, o) => '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="' + s + '"' + (o || '') + '/>';

  // ---- hero: neurons for half, by fame level (static) ----
  function hero() {
    const el = $('bn-hero-svg'), W = RD.width(el), nw = W < 480, H = nw ? 290 : 270;
    const L = nw ? 36 : 46, R = W - 14, T = 22, B = H - (nw ? 74 : 64);
    const F = D.fame, x = i => L + (i + .5) * (R - L) / F.length, y = v => B - (lg(v) - 0) / 3 * (B - T);
    let s = '';
    [1, 10, 100, 1000].forEach(v => { s += line(L, y(v), R, y(v), LN); s += t(L - 6, y(v) + 4, fmt(v), { fs: 11, a: 'end', fill: MU }); });
    s += t(L, 12, 'neurons for half of the level to recover', { fs: 11.5, fill: MU });
    let path = '';
    F.forEach((f, i) => { path += (i ? 'L' : 'M') + x(i) + ' ' + y(f.half); });
    s += '<path d="' + path + '" fill="none" stroke="' + MU + '" stroke-width="1.5" opacity=".6"/>';
    F.forEach((f, i) => {
      const c = levCol(i) === MU ? INK : levCol(i);
      s += '<circle cx="' + x(i) + '" cy="' + y(f.half) + '" r="6" fill="' + (i === 0 ? FA : i === 6 ? OB : 'var(--card)') + '" stroke="' + c + '" stroke-width="2"/>';
      s += t(x(i), y(f.half) - 11, fmt(f.half), { fs: 12, a: 'middle', w: 600, fill: c });
      s += t(x(i), B + 16, f.label, { fs: nw ? 11 : 12, a: 'middle', fill: c, w: i === 0 || i === 6 ? 600 : '' });
      s += t(x(i), B + 32, pc(f.one), { fs: 11, a: 'middle', fill: c });
    });
    s += t((L + R) / 2, B + 50, nw ? 'famous ← wiki pages → obscure' : 'famous ← wiki pages (fame) → obscure · second row: one neuron suffices for', { fs: 11, a: 'middle', fill: MU });
    if (nw) s += t((L + R) / 2, B + 64, 'second row: one neuron suffices for', { fs: 11, a: 'middle', fill: MU });
    el.innerHTML = RD.svg(W, H, s, 'Dot chart: neurons needed for half of each fame level to recover its birth year, from 1 for 100+ wiki pages to 152 for 1 to 4');
  }

  // ---- Fig. 2: recovered by k added back, or damaged by k removed (two-way switch) ----
  let sufMode = 'suf';
  const SUF_T = { suf: 'Famous people recover with a few neurons; obscure people need hundreds', nec: 'Removed, no single neuron matters: every level needs dozens gone before half are damaged' };
  function suf() {
    const el = $('bn-suf-svg'), W = RD.width(el), nw = W < 480, H = nw ? 250 : 270;
    const L = 40, R = W - (nw ? 70 : 90), T = 12, B = H - 34;
    const nec = sufMode === 'nec', ks = nec ? D.ks_nec : D.ks, xmax = nec ? 3000 : 10000;
    const x = k => L + lg(k) / lg(xmax) * (R - L), y = v => B - v * (B - T);
    let s = '';
    [0, .25, .5, .75, 1].forEach(v => { s += line(L, y(v), R, y(v), LN); s += t(L - 6, y(v) + 4, Math.round(v * 100) + '%', { fs: 11, a: 'end', fill: MU }); });
    [1, 10, 100, 1000].concat(nec ? [] : [10000]).forEach(k => s += t(x(k), B + 15, fmt(k), { fs: 11, a: 'middle', fill: MU }));
    s += t((L + R) / 2, B + 30, nec ? 'top neurons removed (log scale)' : 'top neurons added back (log scale)', { fs: 11, a: 'middle', fill: MU });
    const order = [1, 2, 3, 4, 5, 0, 6];
    order.forEach(i => {
      const v = nec ? D.fame[i].nec : D.fame[i].rec, end = i === 0 || i === 6;
      const d = v.map((p, j) => (j ? 'L' : 'M') + x(ks[j]).toFixed(1) + ' ' + y(p).toFixed(1)).join('');
      s += '<path d="' + d + '" fill="none" stroke="' + levCol(i) + '" stroke-width="' + (end ? 2.6 : 1.2) + '" opacity="' + (end ? 1 : .55) + '"/>';
    });
    const lab = (i, j, dy) => { const v = (nec ? D.fame[i].nec : D.fame[i].rec)[j]; return t(x(ks[j]) + 6, y(v) + dy, D.fame[i].label + ' pages', { fs: 12, w: 600, fill: levCol(i) }); };
    if (nec) { s += t(R + 4, y(D.fame[0].nec.at(-1)) + 4, 'all levels', { fs: 11.5, fill: MU });
      s += t(x(1) + 6, y(.9), '100+ pages: half damaged at ' + D.fame[0].nec_half, { fs: 12, w: 600, fill: FA });
      s += t(x(1) + 6, y(.9) + 17, '1-4 pages: at ' + D.fame[6].nec_half, { fs: 12, w: 600, fill: OB });
      s += t(x(1) + 6, y(.9) + 34, 'one neuron: ' + pc(D.fame[0].nec_one) + ' and ' + pc(D.fame[6].nec_one), { fs: 11.5, fill: MU }); }
    else { s += t(x(1) + 8, y(D.fame[0].one) + 4, '100+ pages: ' + pc(D.fame[0].one), { fs: 12, w: 600, fill: FA }); s += lab(6, 16, 18); }
    el.innerHTML = RD.svg(W, H, s, nec ? 'Line chart: share of people damaged as top neurons are removed, similar for every fame level' : 'Line chart: share of people recovered as top neurons are added back, famous far above obscure');
  }
  RD.seg($('bn-suf-seg'), m => { sufMode = m; $('bn-suf-t').textContent = SUF_T[m]; suf(); });

  // ---- Fig. 3: Skrekis's summed pushes, a step animation ----
  const C = D.cloud;
  function cloudDraw(i) {
    const el = $('bn-cloud-svg'), W = RD.width(el), nw = W < 480, H = nw ? 190 : 210;
    const st = C.steps[i], L = 8, R = W - 8, T = 10, B = H - 26, mid = (T + B) / 2;
    const m = Math.max.apply(null, st.tot.map(Math.abs)), bw = (R - L) / 100, e = C.year % 100;
    let s = line(L, mid, R, mid, LN);
    st.tot.forEach((v, j) => {
      const h = v / m * (mid - T), on = j === e;
      s += '<rect x="' + (L + j * bw + .4).toFixed(1) + '" y="' + (h > 0 ? mid - h : mid).toFixed(1) + '" width="' + Math.max(1, bw - .8).toFixed(1) + '" height="' + Math.max(.5, Math.abs(h)).toFixed(1) + '" fill="' + (on ? OB : MU) + '" opacity="' + (on ? 1 : .5) + '"/>';
    });
    const xe = L + (e + .5) * bw, he = st.tot[e] / m * (mid - T);
    const right = xe < R - 50;
    s += t(right ? xe + bw / 2 + 4 : xe - bw / 2 - 4, Math.max(T + 10, (he > 0 ? mid - he : mid) + 10), '1945', { fs: 12, w: 600, a: right ? 'start' : 'end', fill: OB });
    [0, 25, 50, 75, 99].forEach(j => s += t(L + (j + .5) * bw, B + 16, String(1900 + j), { fs: 11, a: j === 0 ? 'start' : j === 99 ? 'end' : 'middle', fill: MU }));
    el.innerHTML = RD.svg(W, H, s, 'Bar chart of the summed push on each year 1900 to 1999 after ' + st.k + ' neurons; 1945 ranks ' + st.rank);
    $('bn-cloud-cap').innerHTML = '<b>' + st.k + (st.k === 1 ? ' neuron' : ' neurons') + '</b>: 1945 ranks ' + st.rank + ' of 100 years · damage undone ' + pc(st.rec);
  }
  const A = RD.anim({ card: 'bn-cloud', ctl: 'bn-cloud-ctl', n: C.steps.length, draw: cloudDraw, ms: 3600, label: 'Neurons summed', list: 'sx-cloud' });

  // ---- Fig. 4: famous against obscure, per model (static dumbbell) ----
  function mod() {
    const el = $('bn-mod-svg'), W = RD.width(el), nw = W < 480, M = D.models, row = nw ? 40 : 34;
    const L = nw ? 30 : 132, R = W - (nw ? 52 : 50), T = 18, H = T + M.length * row + 26, x = v => L + lg(v) / 6 * (R - L);
    let s = '';
    [1, 10, 100, 1000, 10000, 100000, 1000000].forEach(v => { s += line(x(v), T - 4, x(v), H - 24, LN); s += t(x(v), H - 8, v >= 1e6 ? '1M' : v >= 1e5 ? '100k' : v >= 1e4 ? '10k' : fmt(v), { fs: 11, a: 'middle', fill: MU }); });
    M.forEach((m, i) => {
      const yy = T + i * row + (nw ? 26 : 14), a = x(m.famous), b = x(m.obscure);
      s += nw ? t(L, yy - 13, m.name, { fs: 12, fill: INK }) : t(L - 8, yy + 4, m.name, { fs: 12, a: 'end', fill: INK });
      s += line(a, yy, b, yy, MU, ' stroke-width="2" opacity=".6"');
      s += '<circle cx="' + a + '" cy="' + yy + '" r="5.5" fill="' + FA + '"/><circle cx="' + b + '" cy="' + yy + '" r="5.5" fill="' + OB + '"/>';
      const left = a < b, la = fmt(m.famous), lb = fmt(m.obscure);
      s += t(left ? a - 8 : a + 8, yy + 4, la, { fs: 11.5, a: left ? 'end' : 'start', fill: FA, w: 600 });
      s += t(left ? b + 8 : b - 8, yy + 4, lb, { fs: 11.5, a: left ? 'start' : 'end', fill: OB, w: 600 });
    });
    s += t((L + R) / 2, T - 6, 'neurons added back for half to recover (log scale)', { fs: 11, a: 'middle', fill: MU });
    el.innerHTML = RD.svg(W, H, s, 'Dumbbell chart: neurons for half of famous and of obscure people in eight models');
  }

  // ---- Fig. 5: the one-neuron share as the test changes (static bars) ----
  function rob() {
    const el = $('bn-rob-svg'), W = RD.width(el), nw = W < 520, Cs = D.choices, row = nw ? 36 : 22;
    const L = nw ? 8 : Math.min(225, W * .42), Rr = W - (nw ? 70 : 84), T = 18, H = T + Cs.length * row + 22, x = v => L + v / 100 * (Rr - L);
    let s = '';
    [0, 50, 100].forEach(v => { s += line(x(v), T - 4, x(v), H - 20, LN); s += t(x(v), H - 6, v + '%', { fs: 11, a: 'middle', fill: MU }); });
    s += t(L, T - 6, 'famous: one neuron suffices', { fs: 11, fill: MU }); s += t(W - 4, T - 6, 'obscure: half', { fs: 11, a: 'end', fill: MU });
    Cs.forEach((c, i) => {
      const yy = T + i * row + (nw ? 16 : 0), lo = c[1][0], hi = c[1][1], first = i === 0;
      if (nw) s += t(L, yy + 1, c[0], { fs: 11.5, fill: first ? INK : MU, w: first ? 600 : '' });
      else s += t(L - 8, yy + 13, c[0], { fs: 11.5, a: 'end', fill: first ? INK : MU, w: first ? 600 : '' });
      const by = nw ? yy + 5 : yy + 4;
      if (hi > lo) s += '<rect x="' + x(lo) + '" y="' + by + '" width="' + (x(hi) - x(lo)) + '" height="12" rx="3" fill="' + FA + '" opacity=".45"/>';
      s += '<rect x="' + L + '" y="' + by + '" width="' + Math.max(1.5, x(lo) - L) + '" height="12" rx="2" fill="' + FA + '" opacity="' + (first ? 1 : .75) + '"/>';
      s += t(x(hi) + 5, by + 10, lo === hi ? lo + '%' : lo + '-' + hi + '%', { fs: 11.5, fill: INK, w: first ? 600 : '' });
      s += t(W - 4, by + 10, c[2], { fs: 11.5, a: 'end', fill: OB, w: first ? 600 : '' });
    });
    el.innerHTML = RD.svg(W, H, s, 'Bar chart: share of famous people recovered by one neuron under 16 versions of the test, with neurons for half of obscure people');
  }

  const all = () => { hero(); suf(); A.redraw(); mod(); rob(); };
  all(); RD.onRender(all); RD.onResize(all);
})();
