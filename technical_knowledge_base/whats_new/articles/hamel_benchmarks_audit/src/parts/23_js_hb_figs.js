// ---- Figures of the Reading tab, all static SVG drawn at the card's measured width and redrawn on resize:
// the hero (the score's path in five steps, each of the eleven findings at its step), Fig. 1 (the post's 19 Epoch reviews against Epoch's whole list),
// Fig. 2 (a trace viewer, schematic), Fig. 3 (RTEB: the credited twin and the duplicate counts), Fig. 4 (GDPx attempts).
// Numbers come from window.ARTICLE.der (src/recompute.py, from public data) so src/check_page.mjs can tie them to the captions.
(function () {
  if (!window.RD || !window.ARTICLE || !window.ARTICLE.der || !document.getElementById('hb-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, D = window.ARTICLE.der;
  const A = 'var(--c2)', B = 'var(--c1)', MU = 'var(--mute)', LN = 'var(--line)', INK = 'var(--ink)', SOFT = 'var(--soft)', CARD = 'var(--card)';
  const box = (x, y, w, h, fill, stroke, rx) => '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (rx == null ? 6 : rx) + '" fill="' + fill + '" stroke="' + stroke + '"/>';
  // wrap a label into lines of at most n characters
  const wrap = (s, n) => { const w = s.split(' '), L = []; let c = ''; w.forEach(x => { if ((c + ' ' + x).trim().length > n && c) { L.push(c); c = x } else c = (c + ' ' + x).trim() }); if (c) L.push(c); return L; };
  const lines = (x, y, arr, o, lh) => arr.map((s, i) => t(x, y + i * (lh || 14), s, o)).join('');

  // ---- hero: six steps top to bottom, the findings beside each ----
  function hero() {
    const el = $('hb-hero-svg'), W = RD.width(el);
    const S = [
      ['Prompt', [['a 4,561-character "short" prompt', 'DeepSWE']]],
      ['Agent and harness', [['clones the repo, reads "infeasible"', 'OSWorld'], ['downloads the gold workbook', 'OSWorld'], ['keeps a known bug for hidden tests', 'Open-SWE']]],
      ['Grader', [['fails a warning without "invalid"', 'DeepSWE'], ['overwrites the agent\'s test file', 'DeepSWE'], ['scores only the exit word on an impossible task', 'OSWorld']]],
      ['Answer key', [['SELECT COUNT for an air date', 'RTEB'], ['1,856 of 1,998 documents duplicated', 'RTEB']]],
      ['Reporting', [['8-hour runs marked not timed out', 'GDPx'], ['0, 1.0, 0.034 reported as 0.345', 'GDPx']]]
    ];
    const lw = Math.min(118, Math.max(92, W * 0.27)), gx = lw + 18, fw = W - gx - 4, cpl = Math.max(18, Math.floor((fw - 12) / 6.6));
    let y = 4, o = '';
    S.forEach((s, i) => {
      const rows = s[1].map(f => wrap(f[0] + ' (' + f[1] + ')', cpl));
      const h = Math.max(34, rows.reduce((a, r) => a + r.length * 14 + 8, 6));
      o += box(0, y, lw, h, SOFT, LN) + lines(10, y + h / 2 - (wrap(s[0], 12).length - 1) * 7 + 4, wrap(s[0], 12), { fs: 12.5, w: 600, fill: INK });
      let yy = y + 16;
      rows.forEach(r => { o += '<circle cx="' + (gx + 4) + '" cy="' + (yy - 4) + '" r="3.5" fill="' + A + '"/>' + lines(gx + 14, yy, r, { fs: 12, fill: INK }); yy += r.length * 14 + 8; });
      o += '<line x1="' + lw + '" x2="' + (gx - 2) + '" y1="' + (y + h / 2) + '" y2="' + (y + h / 2) + '" stroke="' + LN + '"/>';
      if (i < S.length - 1) o += '<path d="M' + (lw / 2) + ' ' + (y + h + 1) + 'v8" stroke="' + MU + '" stroke-width="1.5"/><path d="M' + (lw / 2 - 4) + ' ' + (y + h + 5) + 'l4 5l4-5" fill="none" stroke="' + MU + '" stroke-width="1.5"/>';
      y += h + 12;
    });
    o += t(2, y + 6, 'the number on the leaderboard', { fs: 12, fill: MU });
    el.innerHTML = RD.svg(W, y + 12, o, 'The steps from a benchmark task to its reported score, prompt to reporting, with the post\'s eleven findings placed at the step where each broke');
  }

  // ---- Fig. 1: two stacked bars ----
  function epoch() {
    const el = $('hb-epoch-svg'), W = RD.width(el), E = D.epoch, L = 4, R = W - 4;
    const bars = [['The post\'s list (19)', [['Flawed', E.article_list.Flawed, A], ['Verified', E.article_list.Verified, B]], 19],
      ['Epoch\'s whole list, 21 Dec (' + E.total + ')', [['Flawed', E.all.Flawed, A], ['Verified', E.all.Verified, B], ['Not enough info', E.all['Not enough info'], SOFT]], E.total]];
    const sc = (R - L) / Math.max(19, E.total);
    let o = '', y = 4;
    bars.forEach(b => {
      o += t(L, y + 12, b[0], { fs: 12.5, w: 600, fill: INK }); y += 18; let x = L;
      b[1].forEach(s => { const w = s[1] * sc; o += box(x, y, w, 26, s[2], s[2] === SOFT ? LN : s[2], 3);
        const lab = s[1] + (w > 92 ? ' ' + s[0] : w > 46 ? '' : '');
        o += t(x + w / 2, y + 17, lab, { fs: 12, a: 'middle', w: 600, fill: s[2] === SOFT ? INK : CARD }); x += w; });
      y += 34;
    });
    o += '<rect x="' + L + '" y="' + (y + 2) + '" width="11" height="11" rx="2" fill="' + A + '"/>' + t(L + 15, y + 12, 'Flawed', { fs: 12, fill: MU });
    o += '<rect x="' + (L + 72) + '" y="' + (y + 2) + '" width="11" height="11" rx="2" fill="' + B + '"/>' + t(L + 87, y + 12, 'Verified', { fs: 12, fill: MU });
    o += '<rect x="' + (L + 150) + '" y="' + (y + 2) + '" width="11" height="11" rx="2" fill="' + SOFT + '" stroke="' + LN + '"/>' + t(L + 165, y + 12, 'Not enough info', { fs: 12, fill: MU });
    el.innerHTML = RD.svg(W, y + 18, o, 'Stacked bars: the post shows 12 Flawed and 7 Verified; Epoch lists 16 Flawed, 10 Verified and 10 Not enough info of 36');
  }

  // ---- Fig. 2: viewer schematic ----
  function viewer() {
    const el = $('hb-viewer-svg'), W = RD.width(el), nw = W < 420, c1 = nw ? W - 8 : W * 0.38, gap = 10;
    let o = '';
    const panel = (x, y, w, h, title, items, hl) => { o += box(x, y, w, h, CARD, LN) + t(x + 10, y + 18, title, { fs: 12.5, w: 600, fill: INK });
      items.forEach((s, i) => { o += box(x + 10, y + 28 + i * 26, w - 20, 20, i === hl ? 'color-mix(in srgb,var(--c2) 18%,transparent)' : SOFT, i === hl ? A : LN, 4) + t(x + 16, y + 42 + i * 26, s, { fs: 11.5, fill: INK }); }); };
    if (nw) {
      panel(4, 4, W - 8, 82, 'Task', ['prompt', 'hidden tests (grader only)'], 1);
      panel(4, 96, W - 8, 112, 'Agent steps', ['1 read files', '2 edit, run tests', '3 final message'], -1);
      panel(4, 218, W - 8, 82, 'Verdict', ['score 0', 'check that failed: compile error'], 1);
      el.innerHTML = RD.svg(W, 304, o, 'Schematic trace viewer: task, agent steps and verdict stacked'); return;
    }
    panel(4, 4, c1, 82, 'Task', ['prompt', 'hidden tests'], 1);
    panel(4, 96, c1, 82, 'Verdict', ['score 0', 'check: compile error'], 1);
    const x2 = 4 + c1 + gap, w2 = W - x2 - 4;
    panel(x2, 4, w2, 174, 'Agent steps, in order', ['1 read the task, open files', '2 write feature and own tests', '3 run tests: all pass', '4 final message', '5 grader swaps diff_test.go'], 4);
    el.innerHTML = RD.svg(W, 182, o, 'Schematic trace viewer: task and verdict on the left, the agent\'s steps on the right, the step that explains the verdict highlighted');
  }

  // ---- Fig. 3: RTEB ----
  function rteb() {
    const el = $('hb-rteb-svg'), W = RD.width(el), R = D.rteb, L = 4, Rr = W - 4;
    let o = t(L, 14, 'Query 00063: ranked list', { fs: 12.5, w: 600, fill: INK });
    const row = (y, rank, id, note, cred) => { o += box(L, y, Rr - L, 26, cred ? 'color-mix(in srgb,var(--c1) 16%,transparent)' : SOFT, cred ? B : LN, 4);
      o += t(L + 8, y + 17, rank, { fs: 12, w: 600, fill: INK }) + t(L + 34, y + 17, 'doc ' + id, { fs: 12, fill: INK }) + t(Rr - 8, y + 17, note, { fs: 12, a: 'end', fill: cred ? INK : MU }); };
    row(22, '1', '000000169', 'identical copy: 0 credit', false);
    row(52, '2', '000000063', 'credited: gain 1/log2(3)', true);
    o += t(L, 98, 'nDCG@10 = ' + R.ndcg_rank2.toFixed(3) + ' instead of 1.000', { fs: 12.5, w: 600, fill: A });
    // the duplicate bar
    const y = 122, sc = (Rr - L) / R.docs, wd = R.docs_with_duplicate * sc;
    o += t(L, y, 'All ' + R.docs.toLocaleString('en-US') + ' documents in the task', { fs: 12.5, w: 600, fill: INK });
    o += box(L, y + 8, wd, 26, A, A, 3) + box(L + wd, y + 8, Rr - L - wd, 26, SOFT, LN, 3);
    o += t(L + wd / 2, y + 25, R.docs_with_duplicate.toLocaleString('en-US') + ' have an exact twin', { fs: 12, a: 'middle', w: 600, fill: CARD });
    o += t(Rr, y + 50, (R.docs - R.docs_with_duplicate) + ' unique', { fs: 12, a: 'end', fill: MU });
    o += t(L, y + 50, R.dup_groups + ' groups; 1 credited document per query', { fs: 12, fill: MU });
    el.innerHTML = RD.svg(W, y + 56, o, 'Ranked list for query 00063 with the uncredited copy first, and a bar of 1,856 duplicated documents out of 1,998');
  }

  // ---- Fig. 4: GDPx ----
  function gdpx() {
    const el = $('hb-gdpx-svg'), W = RD.width(el), G = D.gdpx, L = 22, R = W - 8;
    let o = t(4, 14, 'Claude Opus 5.5, three attempts (score 0 to 1)', { fs: 12.5, w: 600, fill: INK });
    const T = 40, Bt = 140, bw = (R - L) / 3;
    G.opus_scores.forEach((s, i) => { const h = Math.max(1.5, s * (Bt - T)), x = L + i * bw + bw * 0.2;
      o += box(x, Bt - h, bw * 0.6, h, B, B, 2) + t(x + bw * 0.3, Bt - h - 5, s === 1 ? '1.0' : String(+s.toFixed(3)), { fs: 12, a: 'middle', w: 600, fill: INK }) + t(x + bw * 0.3, Bt + 15, 'attempt ' + (i + 1), { fs: 11.5, a: 'middle', fill: MU }); });
    const my = Bt - G.opus_mean * (Bt - T);
    o += '<line x1="' + L + '" x2="' + R + '" y1="' + my + '" y2="' + my + '" stroke="' + A + '" stroke-width="2" stroke-dasharray="5 4"/>' + t(R, my - 5, 'mean ' + G.opus_mean.toFixed(3), { fs: 12, a: 'end', w: 600, fill: A });
    o += '<line x1="' + L + '" x2="' + R + '" y1="' + Bt + '" y2="' + Bt + '" stroke="' + LN + '"/>';
    // run lengths against the limit
    const y0 = Bt + 44; o += t(4, y0, 'Gemini 4 Argon, minutes per run (limit 480)', { fs: 12.5, w: 600, fill: INK });
    const sc = (R - L) / 480;
    G.argon_minutes.forEach((m, i) => { const y = y0 + 12 + i * 24; o += box(L, y, m * sc, 16, SOFT, LN, 3) + t(L - 4, y + 12, String(i + 1), { fs: 11.5, a: 'end', fill: MU }) + t(L + 8, y + 12, m.toFixed(1) + ' min', { fs: 12, fill: INK }); });
    const lx = L + 480 * sc;
    o += '<line x1="' + lx + '" x2="' + lx + '" y1="' + (y0 + 6) + '" y2="' + (y0 + 84) + '" stroke="' + A + '" stroke-width="2"/>' + t(lx, y0 + 98, 'limit, 480', { fs: 11.5, a: 'end', fill: A });
    el.innerHTML = RD.svg(W, y0 + 104, o, 'Bars of three attempt scores 0, 1.0 and 0.034 with their mean 0.345, and three run lengths just under the 480-minute limit');
  }

  const all = () => { hero(); epoch(); viewer(); rteb(); gdpx(); };
  RD.onRender(all); RD.onResize(all); all();
})();
