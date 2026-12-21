// ---- Figures of the Reading tab: the hero (the article's Figure 1, both models), Fig. 1 (three shapes of one
// problem's budget, a schematic), Fig. 2 (GPT-6.2 Astra swarm sizes, the article's Figure 2), Fig. 3 (models compared,
// the article's Figure 4). Every curve and bar comes from window.ARTICLE.ch (src/inputs/charts.json, the article's own
// chart data, CC BY 4.0). Static figures, drawn at the card's measured width and redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !window.ARTICLE.ch || !document.getElementById('em-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, C = window.ARTICLE.ch;
  const MU = 'var(--mute)', LN = 'var(--line)', INK = 'var(--ink)';
  const COL = { attempt: 'var(--c3)', long_trajectory: 'var(--c1)', swarm32: 'var(--c2)', sw4: 'var(--c5)', sw16: 'var(--c4)' };
  const NAME = { attempt: '32 attempts', long_trajectory: 'long trajectory', swarm32: '32-member swarm', sw4: '4 members ×8', sw16: '16 members ×2' };
  const SHORT = { attempt: 'attempts', long_trajectory: 'long run', swarm32: 'swarm', sw4: '4 ×8', sw16: '16 ×2' };
  const money = v => v >= 1000 ? '$' + (v / 1000) + 'k' : '$' + v;

  // one panel of step curves on a log-dollar axis; returns svg body
  function panel(series, o) {
    const { L, R, y0, h, ymax, title, W, ticks } = o, B = y0 + h;
    const lx = v => L + (Math.log(v) - Math.log(o.xmin)) / (Math.log(o.xmax) - Math.log(o.xmin)) * (R - L);
    const ly = v => B - v / ymax * h;
    let s = t(L, y0 - 8, title, { fs: 12.5, w: 600, fill: INK });
    for (let g = 0; g <= ymax; g += 10) {
      s += '<line x1="' + L + '" x2="' + R + '" y1="' + ly(g) + '" y2="' + ly(g) + '" stroke="' + LN + '" stroke-width="' + (g ? .6 : 1) + '"/>';
      s += t(L - 5, ly(g) + 4, g + '%', { fs: 11, a: 'end', fill: MU });
    }
    ticks.forEach(v => s += t(lx(v), B + 14, money(v), { fs: 11, a: 'middle', fill: MU }));
    if (o.mark) s += '<line x1="' + lx(o.mark) + '" x2="' + lx(o.mark) + '" y1="' + y0 + '" y2="' + B + '" stroke="' + MU + '" stroke-dasharray="3 3"/>' + t(lx(o.mark) + 4, y0 + 10, o.markLab, { fs: 11, fill: MU });
    const ends = [];
    series.forEach(se => {
      const xs = se.x, ys = se.y; let d = '';
      for (let i = 0; i < xs.length; i++) {
        const x = lx(Math.max(o.xmin, xs[i] || o.xmin)), y = ly(ys[i]);
        if (!i) d = 'M' + x.toFixed(1) + ' ' + y.toFixed(1);
        else if (se.step) d += 'H' + x.toFixed(1) + 'V' + y.toFixed(1);
        else d += 'L' + x.toFixed(1) + ' ' + y.toFixed(1);
      }
      s += '<path d="' + d + '" fill="none" stroke="' + COL[se.method] + '" stroke-width="2.2"/>';
      const e = se.end || { x: xs[xs.length - 1], y: ys[ys.length - 1] };
      s += '<circle cx="' + lx(e.x) + '" cy="' + ly(e.y) + '" r="3" fill="' + COL[se.method] + '"/>';
      ends.push({ x: lx(e.x), y: ly(e.y), lab: (o.short ? SHORT : NAME)[se.method] + ' ' + (Math.round(e.y * 10) / 10) + '%', c: COL[se.method] });
    });
    ends.sort((a, b) => a.y - b.y);  // push labels apart vertically
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 13) ends[i].y = ends[i - 1].y + 13;
    ends.forEach(e => s += t(R + 6, e.y + 4, e.lab, { fs: 11.5, w: 600, fill: e.c }));
    return s;
  }

  function hero() {
    const el = $('em-hero-svg'), W = RD.width(el), nw = W < 460, L = 34, R = W - (nw ? 112 : 150), h = nw ? 120 : 140;
    const P = C.fig1, ticks = nw ? [10, 100, 1000, 10000] : [10, 30, 100, 300, 1000, 3000, 10000];
    let s = '';
    P.forEach((p, i) => {
      s += panel(p.series, { L, R, W, short: nw, y0: 22 + i * (h + 48), h, ymax: 30, xmin: 8, xmax: 13000, ticks, mark: 300, markLab: '$300 default',
        title: p.model + (i ? ' (budget $9,600)' : ' (release prices)') });
    });
    s += t(L, 22 + 2 * (h + 48) - 12, 'Spend per problem when solved (log scale)', { fs: 11, fill: MU });
    el.innerHTML = RD.svg(W, 22 + 2 * (h + 48) - 4, s, 'Share of 68 problems solved against spend per problem, for each method and model');
  }

  function sizes() {
    const el = $('em-sizes-svg'), W = RD.width(el), nw = W < 460, L = 34, R = W - (nw ? 112 : 150), h = nw ? 170 : 200;
    const ticks = nw ? [10, 100, 1000, 10000] : [10, 30, 100, 300, 1000, 3000, 10000];
    const order = ['attempt', 'sw4', 'sw16', 'swarm32', 'long_trajectory'];
    const se = order.map(m => C.fig2.find(x => x.method === m)).filter(Boolean);
    let s = panel(se, { L, R, W, short: nw, y0: 22, h, ymax: 30, xmin: 8, xmax: 13000, ticks, title: 'GPT-6.2 Astra, same budget per problem' });
    s += t(L, 22 + h + 32, 'Spend per problem when solved (log scale)', { fs: 11, fill: MU });
    el.innerHTML = RD.svg(W, 22 + h + 40, s, 'GPT-6.2 Astra swarm sizes against spend per problem');
  }

  function shapes() {
    const el = $('em-shapes-svg'), W = RD.width(el), L = 10, R = W - 10, u = (R - L) / 32, rh = 2.6, gap = 1.1;
    let s = '', y = 16;
    const head = (txt, sub) => { s += t(L, y, txt, { fs: 12.5, w: 600, fill: INK }) + t(R, y, sub, { fs: 11, a: 'end', fill: MU }); y += 8; };
    head('32 independent attempts', 'never see each other');
    for (let i = 0; i < 32; i++) s += '<rect x="' + L + '" y="' + (y + i * (rh + gap)) + '" width="' + Math.max(3, u - 1) + '" height="' + rh + '" fill="' + COL.attempt + '"/>';
    s += t(L + u + 8, y + 16 * (rh + gap), 'each $300, from scratch', { fs: 11, fill: MU });
    y += 32 * (rh + gap) + 22;
    head('Long trajectory', 'one agent, in sequence');
    for (let i = 0; i < 32; i++) s += '<rect x="' + (L + i * u) + '" y="' + y + '" width="' + Math.max(1, u - 1) + '" height="12" fill="' + COL.long_trajectory + '"/>';
    s += t(L, y + 26, 'reads its own earlier work; median 21 days', { fs: 11, fill: MU });
    y += 50;
    head('32-member swarm', 'all at once, sharing a board');
    const bx = L + u + 10;
    for (let i = 0; i < 32; i++) {
      const yy = y + i * (rh + gap);
      s += '<rect x="' + L + '" y="' + yy + '" width="' + Math.max(3, u - 1) + '" height="' + rh + '" fill="' + COL.swarm32 + '"/>';
      if (i % 4 === 0) s += '<line x1="' + (L + Math.max(3, u - 1)) + '" x2="' + bx + '" y1="' + (yy + 1) + '" y2="' + (yy + 1) + '" stroke="' + COL.swarm32 + '" stroke-width=".8"/>';
    }
    s += '<rect x="' + bx + '" y="' + y + '" width="8" height="' + (32 * (rh + gap)) + '" rx="2" fill="none" stroke="' + COL.swarm32 + '" stroke-width="1.4"/>';
    s += t(bx + 14, y + 16 * (rh + gap), 'message board (shared files)', { fs: 11, fill: MU });
    y += 32 * (rh + gap) + 16;
    s += '<line x1="' + L + '" x2="' + R + '" y1="' + y + '" y2="' + y + '" stroke="' + LN + '"/>' + t(R, y + 14, 'wall-clock time; each block is $300 of spend', { fs: 11, a: 'end', fill: MU });
    el.innerHTML = RD.svg(W, y + 20, s, 'Three shapes of a 32 times budget: separate attempts, one long run, a simultaneous swarm');
  }

  function models() {
    const el = $('em-models-svg'), W = RD.width(el), nw = W < 460, L = nw ? 116 : 150, R = W - 78, F = C.fig4, xmax = 16;
    const lx = v => L + v / xmax * (R - L);
    const rows = F.bars.bars.map(b => ({ g: 'GPT-6 Astra, $9,600', lab: { attempts: '32 attempts', long_trajectory: 'Long trajectory', swarm32: '32-member swarm' }[b.method] || b.label, b, c: COL[b.method === 'attempts' ? 'attempt' : b.method] }))
      .concat([{ g: 'GPT-6.2 Astra, $300', lab: 'One attempt', b: F.newer.bar, c: 'var(--c6)' }]);
    let s = '', y = 18, last = '';
    [0, 5, 10, 15].forEach(v => s += '<line x1="' + lx(v) + '" x2="' + lx(v) + '" y1="10" y2="' + (rows.length * 30 + 44) + '" stroke="' + LN + '" stroke-width=".6"/>');
    rows.forEach(r => {
      if (r.g !== last) { s += t(6, y + 4, r.g, { fs: 12, w: 600, fill: INK }); y += 14; last = r.g; }
      const v = r.b.share, e = r.b.se;
      s += t(L - 6, y + 13, r.lab, { fs: 11.5, a: 'end', fill: INK });
      s += '<rect x="' + L + '" y="' + y + '" width="' + (lx(v) - L) + '" height="18" rx="3" fill="' + r.c + '" opacity=".85"/>';
      s += '<line x1="' + lx(v - e) + '" x2="' + lx(v + e) + '" y1="' + (y + 9) + '" y2="' + (y + 9) + '" stroke="' + INK + '" stroke-width="1.2"/>';
      s += t(lx(v + e) + 5, y + 13, r.b.solved + ' (' + v.toFixed(1) + '%)', { fs: 11.5, fill: INK });
      y += 26;
    });
    [0, 5, 10, 15].forEach(v => s += t(lx(v), y + 12, v + '%', { fs: 11, a: 'middle', fill: MU }));
    el.innerHTML = RD.svg(W, y + 20, s, 'Problems solved by GPT-6 Astra at $9,600 and GPT-6.2 Astra at $300');
  }

  const all = () => { hero(); shapes(); sizes(); models(); };
  all(); RD.onResize(all);
})();
