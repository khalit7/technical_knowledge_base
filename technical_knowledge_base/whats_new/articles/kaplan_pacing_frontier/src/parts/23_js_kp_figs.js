// ---- Static figures of the Reading tab: hero (capability against loss), the two time curves, AECI against Epoch's ECI,
// the gaming diagram, the audit scores, and the AECI minus ECI gap. ----
// Every value comes from window.ARTICLE.fig (the article's own chart data, transcribed by src/transcribe.py) or
// window.ARTICLE.der (src/recompute.py), so nothing is read off an image and src/check_page.mjs can tie each number
// to its caption. Drawn at the card's measured width, redrawn on resize.
(function () {
  if (!window.RD || !window.ARTICLE || !document.getElementById('kp-hero-svg')) return;
  const $ = id => document.getElementById(id), t = RD.t, F = window.ARTICLE.fig, D = window.ARTICLE.der;
  const ANT = 'var(--c1)', OAI = 'var(--c3)', HL = 'var(--c2)', MU = 'var(--mute)', LN = 'var(--line)';
  const lg = (x, y, v) => Math.log(v), fmt = (v, n) => v.toFixed(n);

  // ---- 1. hero: AECI against loss, one panel per lab (the article's Figure 3) ----
  function hero() {
    const el = $('kp-hero-svg'), W = RD.width(el), narrow = W < 520, ph = narrow ? 250 : 236, H = 2 * ph + 36, s = [];
    const panel = (rows, y0, name, col, groups, labels) => {
      const L = 46, R = W - 16, T = y0 + 26, B = y0 + ph - 34;
      const ls = rows.map(r => Math.log(r.loss)), es = rows.map(r => r.aeci);
      let lo = Math.min(...ls), hi = Math.max(...ls); const pad = (hi - lo) * .09; lo -= pad; hi += pad;
      const e0 = Math.min(...es) - 7, e1 = Math.max(...es) + 7;
      const x = v => R - (Math.log(v) - lo) / (hi - lo) * (R - L), y = v => B - (v - e0) / (e1 - e0) * (B - T);
      let o = t(L, y0 + 14, name, { fs: 12.5, w: 600, fill: col });
      [120, 140, 160, 180].forEach(v => { if (v >= e0 && v <= e1) o += '<line x1="' + L + '" x2="' + R + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + LN + '"/>' + t(L - 6, y(v) + 4, v, { fs: 11, a: 'end', fill: MU }); });
      o += t(L, B + 24, 'loss on its own dataset, improves to the right', { fs: 11, fill: MU });
      rows.forEach(r => {
        const top = r.s === 'rel', c = top ? col : MU;
        o += '<circle cx="' + x(r.loss) + '" cy="' + y(r.aeci) + '" r="' + (top ? 4.5 : 3.5) + '" fill="' + (r.s === 'int' ? 'var(--bg)' : c) + '" stroke="' + c + '" stroke-width="1.5"/>';
      });
      // the same-loss groups: a thick vertical run, with the span written beside it
      groups.forEach(([g, side]) => {
        const p = g.map(m => rows.find(r => r.m === m)).filter(Boolean);
        if (p.length < 2) return;
        const ys = p.map(r => y(r.aeci)), y1 = Math.min(...ys), y2 = Math.max(...ys), px = x(p[0].loss);
        o += '<line x1="' + px + '" x2="' + px + '" y1="' + y1 + '" y2="' + y2 + '" stroke="' + HL + '" stroke-width="3"/>';
        const a = side === 'l' ? 'end' : 'start', tx = px + (side === 'l' ? -10 : 10), my = (y1 + y2) / 2;
        o += t(tx, my - 4, p[0].m + ' ' + fmt(p[0].aeci, 1), { fs: 11.5, a: a, fill: HL, w: 600 });
        o += t(tx, my + 11, 'to ' + p[p.length - 1].m + ' ' + fmt(p[p.length - 1].aeci, 1), { fs: 11.5, a: a, fill: HL, w: 600 });
      });
      labels.forEach(([m, dx, dy, a]) => {
        const r = rows.find(z => z.m === m); if (!r) return;
        o += t(x(r.loss) + dx, y(r.aeci) + dy, m + ' ' + fmt(r.aeci, 1), { fs: 11.5, a: a || 'start', fill: r.s === 'rel' ? 'var(--ink)' : MU });
      });
      return o;
    };
    s.push(panel(F.fig3_anthropic, 4, 'Anthropic', ANT,
      [[['3.5 Sonnet', '3.6 Sonnet', '3.7 Sonnet'], 'r']],
      narrow ? [['Claude 3 Opus', 9, 4]] : [['Claude 3 Opus', 9, 4], ['Fable 5.2', -9, 18, 'end']]));
    s.push(panel(F.fig3_openai, ph + 22, 'OpenAI', OAI,
      [[['GPT-4o', 'o1-preview', 'o1'], 'r']],
      narrow ? [['GPT-4', 9, 14], ['GPT-6.2 Astra', -9, 18, 'end']] : [['GPT-4', 9, 14], ['o3', -9, -8, 'end'], ['GPT-4.5', 9, 5], ['GPT-6.2 Astra', -9, 18, 'end']]));
    $('kp-hero-svg').innerHTML = RD.svg(W, H, s.join(''), 'Anthropic capability index against pretraining loss, one panel per lab; thick vertical bars mark models sharing one loss');
  }

  // ---- 2. loss over time (two panels) and AECI over time (one) ----
  function curves() {
    const W = RD.width($('kp-loss-svg')), ph = 150, nw = W < 520;
    const panel = (rows, y0, name, col, marks, ticks) => {
      const L = 48, R = W - 12, T = y0 + 20, B = y0 + ph - 26;
      const vs = rows.map(r => Math.log(r.loss)), lo = Math.min(...vs) - .02, hi = Math.max(...vs) + .02;
      const x = d => L + (d - 2022.1) / (2027 - 2022.1) * (R - L), y = v => T + (hi - Math.log(v)) / (hi - lo) * (B - T);
      let o = t(L, y0 + 11, name, { fs: 12, w: 600, fill: col });
      ticks.forEach(v => o += '<line x1="' + L + '" x2="' + R + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + LN + '"/>' + t(L - 6, y(v) + 4, fmt(v, 2), { fs: 11, a: 'end', fill: MU }));
      [2023, 2024, 2025, 2026, 2027].forEach(d => o += '<line x1="' + x(d) + '" x2="' + x(d) + '" y1="' + T + '" y2="' + B + '" stroke="' + LN + '"/>' + t(x(d), B + 14, d, { fs: 11, a: 'middle', fill: MU }));
      const rel = rows.filter(r => r.s === 'rel');
      o += '<path d="M' + rel.map(r => x(r.date) + ' ' + y(r.loss)).join('L') + '" fill="none" stroke="' + col + '" stroke-width="2"/>';
      rows.forEach(r => o += '<circle cx="' + x(r.date) + '" cy="' + y(r.loss) + '" r="3.4" fill="' + (r.s === 'rel' ? col : 'var(--bg)') + '" stroke="' + col + '" stroke-width="1.4"/>');
      marks.forEach(([m, dx, dy, a, short]) => { const r = rows.find(z => z.m === m); if (r) o += t(x(r.date) + dx, y(r.loss) + dy, (nw && short ? short : m) + ' ' + fmt(r.loss, 4), { fs: 11.5, a: a || 'start' }); });
      return o;
    };
    let s = panel(F.fig1_anthropic_loss, 2, 'Anthropic loss', ANT,
      nw ? [['Claude 1', 7, 13], ['Internal model Nov 2026', -10, 4, 'end', 'internal Nov 2026']] : [['Claude 1', 7, 13], ['Fable 5.2', -7, -13, 'end'], ['Internal model Nov 2026', -10, 4, 'end']], [0.30, 0.28, 0.26, 0.24]);
    s += panel(F.fig1_openai_loss, ph + 8, 'OpenAI loss', OAI,
      nw ? [['GPT-3.5', 7, 13], ['Unreleased model', -10, 4, 'end']] : [['GPT-3.5', 7, 13], ['GPT-6.2 Astra', -7, -13, 'end'], ['Unreleased model', -10, 4, 'end']], [0.95, 0.90, 0.85, 0.80, 0.75]);
    $('kp-loss-svg').innerHTML = RD.svg(W, 2 * ph + 10, s, 'Pretraining loss over time, one panel per lab, each on its own dataset');

    const el2 = $('kp-aeci-svg'), W2 = RD.width(el2), H2 = 196, L = 48, R = W2 - 12, T = 24, B = H2 - 28;
    const x = d => L + (d - 2023.2) / (2027 - 2023.2) * (R - L), y = v => B - (v - 112) / (192 - 112) * (B - T);
    let o = t(L, 12, W2 < 520 ? 'AECI, top released models' : 'Anthropic capability index (AECI) of each lab\'s top released models', { fs: 12, w: 600 });
    [120, 140, 160, 180].forEach(v => o += '<line x1="' + L + '" x2="' + R + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + LN + '"/>' + t(L - 6, y(v) + 4, v, { fs: 11, a: 'end', fill: MU }));
    [2024, 2025, 2026, 2027].forEach(d => o += t(x(d), B + 14, d, { fs: 11, a: 'middle', fill: MU }));
    [['ant', ANT], ['oai', OAI]].forEach(([k, c]) => {
      const p = F.fig2_aeci.filter(r => r.s === k);
      o += '<path d="M' + p.map(r => x(r.date) + ' ' + y(r.aeci)).join('L') + '" fill="none" stroke="' + c + '" stroke-width="2"/>';
      p.forEach(r => o += '<circle cx="' + x(r.date) + '" cy="' + y(r.aeci) + '" r="3.2" fill="' + c + '"/>');
    });
    F.fig2_aeci.filter(r => r.s === 'int').forEach(r => o += '<circle cx="' + x(r.date) + '" cy="' + y(r.aeci) + '" r="3.4" fill="var(--bg)" stroke="' + ANT + '" stroke-width="1.4"/>');
    const mk = (k, m, dx, dy, a, short) => { const r = F.fig2_aeci.find(z => z.s === k && z.m === m); if (r) o += t(x(r.date) + dx, y(r.aeci) + dy, (W2 < 520 && short ? short : m) + ' ' + fmt(r.aeci, 1), { fs: 11.5, a: a || 'start' }); };
    mk('ant', 'Claude 2', 7, 13); mk('oai', 'GPT-4', 7, -7); mk('int', 'Internal model Nov 2026', -7, -7, 'end', 'Internal Nov 2026');
    el2.innerHTML = RD.svg(W2, H2, o, 'Anthropic capability index over time for both labs, plus internal Anthropic models');
  }

  // ---- 3. AECI against Epoch's public ECI, for the models sharing a loss ----
  function eciFig() {
    const el = $('kp-eci-svg'), W = RD.width(el), rows = [
      ['GPT-4o', 'loss 0.9044'], ['o1-preview', ''], ['o1', ''], ['o3', 'loss 0.9024'], ['GPT-4.1', ''],
      ['GPT-4.5', 'loss 0.8765'], ['3.5 Sonnet', 'loss 0.2787'], ['3.6 Sonnet', ''], ['3.7 Sonnet', '']];
    const E = {}; F.epoch_eci.forEach(r => E[r.m] = r);
    const A = {}; F.fig2_aeci.forEach(r => { if (!(r.m in A)) A[r.m] = r.aeci; });
    F.fig3_openai.concat(F.fig3_anthropic).forEach(r => { if (!(r.m in A)) A[r.m] = r.aeci; });
    const narrow = W < 520, lw = narrow ? 92 : 130, L = lw, R = W - 14, row = 26, H = 26 + row * rows.length + 26;
    const lo = 124, hi = 152, x = v => L + (v - lo) / (hi - lo) * (R - L);
    let s = t(0, 12, narrow ? 'index points' : 'index points (both scales are anchored at 3.5 Sonnet 130, GPT-5 150)', { fs: 11, fill: MU });
    [125, 130, 135, 140, 145, 150].forEach(v => s += '<line x1="' + x(v) + '" x2="' + x(v) + '" y1="20" y2="' + (20 + row * rows.length) + '" stroke="' + LN + '"/>' + t(x(v), H - 10, v, { fs: 11, a: 'middle', fill: MU }));
    rows.forEach(([m, note], i) => {
      const y = 20 + i * row + row / 2, a = A[m], e = E[m];
      s += t(lw - 8, y + 4, m, { fs: 11.5, a: 'end', w: 600 });
      if (note && !narrow) s += t(lw - 8, y - 7, note, { fs: 11, a: 'end', fill: MU });
      if (e && e.lo !== null) s += '<line x1="' + x(e.lo) + '" x2="' + x(e.hi) + '" y1="' + y + '" y2="' + y + '" stroke="' + OAI + '" stroke-width="1.5"/>';
      if (e) s += '<circle cx="' + x(e.eci) + '" cy="' + y + '" r="4.5" fill="var(--bg)" stroke="' + OAI + '" stroke-width="2"/>';
      if (a !== undefined) s += '<circle cx="' + x(a) + '" cy="' + y + '" r="4.5" fill="' + ANT + '"/>' + t(x(a), y - 9, fmt(a, 1), { fs: 11, a: 'middle', fill: ANT });
    });
    el.innerHTML = RD.svg(W, H, s, 'Anthropic index against Epoch public index for nine models, grouped by shared pretraining loss');
  }

  // ---- 4. what a loss cap sees, and the three levers that move it ----
  function game() {
    const el = $('kp-game-svg'), W = RD.width(el), bw = Math.min(W - 24, 430), x0 = (W - bw) / 2;
    let s = '', y = 6;
    const box = (h, lines, fill, stroke) => {
      s += '<rect x="' + x0 + '" y="' + y + '" width="' + bw + '" height="' + h + '" rx="8" fill="' + (fill || 'var(--soft)') + '" stroke="' + (stroke || LN) + '"/>';
      lines.forEach((l, i) => s += t(x0 + 12, y + 20 + i * 17, l[0], { fs: l[1] || 12.5, w: l[2], fill: l[3] }));
      y += h;
    };
    const arrow = () => { s += '<line x1="' + (W / 2) + '" x2="' + (W / 2) + '" y1="' + (y + 2) + '" y2="' + (y + 18) + '" stroke="' + MU + '" stroke-width="1.5"/><path d="M' + (W / 2 - 5) + ' ' + (y + 13) + 'l5 6 5-6" fill="none" stroke="' + MU + '" stroke-width="1.5"/>'; y += 23; };
    box(44, [['Pretraining', 12.5, 600], ['next-token prediction on text', 12, '', MU]]);
    arrow();
    box(44, [['Loss on a held-out set: what a cap would read', 12.5, 600, HL], ['a lower bound on capability, never an upper one', 12, '', MU]], 'var(--card)', HL);
    y += 8;
    const lever = (name, note) => {
      s += '<rect x="' + x0 + '" y="' + y + '" width="' + bw + '" height="36" rx="6" fill="var(--card)" stroke="' + LN + '" stroke-dasharray="4 3"/>';
      s += t(x0 + 10, y + 16, name, { fs: 12, w: 600 }) + t(x0 + 10, y + 30, note, { fs: 11.5, fill: MU });
      s += t(x0 + bw - 10, y + 16, 'raises loss', { fs: 11, a: 'end', fill: HL });
      y += 41;
    };
    s += t(x0, y + 10, 'three ordinary choices, each free after RL:', { fs: 11.5, fill: HL }); y += 18;
    lever('Training schedule', 'how the learning rate is brought down at the end');
    lever('Objective', 'auxiliary losses, or not cross-entropy at all');
    lever('Distribution shift', 'evaluation data formatted unlike the training text');
    y += 4;
    arrow();
    box(58, [['RL: science, code, agentic behavior, character', 12.5, 600], ['the stage the loss number cannot see', 12, '', MU], [W < 430 ? 'broken environments train the wrong thing' : 'thousands of environments; broken ones train the wrong thing', 12, '', MU]]);
    arrow();
    box(40, [[W < 430 ? 'Capability after training: what is bought' : 'Capability after training (ECI, AECI): what customers buy', 12.5, 600, ANT], ['making this look worse means a weaker product', 12, '', MU]], 'var(--card)', ANT);
    el.innerHTML = RD.svg(W, y + 6, s, 'A loss limit reads the pretraining stage only; three training choices raise the number without weakening the model after RL');
  }

  // ---- 5. the audit scores (the article's Figure 4) ----
  function audit() {
    const el = $('kp-audit-svg'), W = RD.width(el), A = F.fig4_audit, H = 230;
    const L = 44, R = W - 14, T = 26, B = H - 40, lo = 2.4, hi = 3.4;
    const n = A.length, x = i => L + (i + 0.5) / n * (R - L), y = v => B - (v - lo) / (hi - lo) * (B - T);
    let s = t(0, 12, 'misaligned behavior score (1 to 10 scale, lower is better)', { fs: 11, fill: MU });
    [2.4, 2.6, 2.8, 3.0, 3.2, 3.4].forEach(v => s += '<line x1="' + L + '" x2="' + R + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + LN + '"/>' + t(L - 6, y(v) + 4, fmt(v, 1), { fs: 11, a: 'end', fill: MU }));
    s += '<path d="M' + A.map((r, i) => x(i) + ' ' + y(r.score)).join('L') + '" fill="none" stroke="' + ANT + '" stroke-width="2"/>';
    A.forEach((r, i) => {
      s += '<line x1="' + x(i) + '" x2="' + x(i) + '" y1="' + y(r.score - r.bar) + '" y2="' + y(r.score + r.bar) + '" stroke="' + ANT + '" stroke-width="1.5"/>';
      s += '<circle cx="' + x(i) + '" cy="' + y(r.score) + '" r="5" fill="' + ANT + '"/>';
      s += t(x(i), y(r.score) - 12, fmt(r.score, 2), { fs: 12, a: 'middle', w: 600, fill: ANT });
      s += t(x(i), B + 16, r.m, { fs: 11.5, a: 'middle' });
    });
    const ov = D.audit[0].overlap;
    s += t((x(0) + x(1)) / 2, y((A[0].score + A[1].score) / 2) + 26, ov ? 'bars overlap' : '', { fs: 11, a: 'middle', fill: HL });
    s += t(L, H - 6, 'smaller pretrained model' + (W < 520 ? '' : '  to  larger pretrained model') + ' (same RL era)', { fs: 11, fill: MU });
    el.innerHTML = RD.svg(W, H, s, 'Audit misalignment score for four Claude models with error bars, falling as the pretrained model grows');
  }

  // ---- 6. AECI minus ECI against AECI, for every model both indices score ----
  function gap() {
    const el = $('kp-gap-svg'), W = RD.width(el), G = D.aeci_minus_eci, H = 250;
    const L = 46, R = W - 14, T = 26, B = H - 42, lo = 114, hi = 184, g0 = -2.5, g1 = 10;
    const x = v => L + (v - lo) / (hi - lo) * (R - L), y = v => B - (v - g0) / (g1 - g0) * (B - T);
    let s = t(0, 12, 'AECI minus ECI, index points', { fs: 11, fill: MU });
    [0, 2, 4, 6, 8, 10].forEach(v => s += '<line x1="' + L + '" x2="' + R + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="' + (v === 0 ? MU : LN) + '"' + (v === 0 ? ' stroke-width="1.5"' : '') + '/>' + t(L - 6, y(v) + 4, (v > 0 ? '+' : '') + v, { fs: 11, a: 'end', fill: MU }));
    [120, 140, 160, 180].forEach(v => s += t(x(v), B + 16, v, { fs: 11, a: 'middle', fill: MU }));
    s += t((L + R) / 2, H - 6, 'AECI (Anthropic\'s index)', { fs: 11, a: 'middle', fill: MU });
    // the 150 line: below it the two indices agree, above it they part
    s += '<line x1="' + x(150) + '" x2="' + x(150) + '" y1="' + T + '" y2="' + B + '" stroke="' + HL + '" stroke-dasharray="4 3"/>';
    s += t(x(150) - 6, T + 10, 'mean ' + fmt(D.gap_split.below150, 1), { fs: 11, a: 'end', fill: HL });
    s += t(x(150) + 6, T + 10, 'mean +' + fmt(D.gap_split.above150, 1), { fs: 11, a: 'start', fill: HL });
    G.forEach(r => s += '<circle cx="' + x(r.aeci) + '" cy="' + y(r.gap) + '" r="4.2" fill="' + (r.lab === 'ant' ? ANT : OAI) + '"/>');
    [['Opus 5.5', -8, -6, 'end'], ['Fable 5.1', -8, 6, 'end'], ['GPT-6.2 Astra', -8, 16, 'end']].forEach(([m, dx, dy, a]) => {
      const r = G.find(z => z.m === m); if (r) s += t(x(r.aeci) + dx, y(r.gap) + dy, m + ' ' + (r.gap > 0 ? '+' : '') + fmt(r.gap, 1), { fs: 11.5, a: a || 'start', fill: r.lab === 'ant' ? ANT : OAI });
    });
    el.innerHTML = RD.svg(W, H, s, 'Anthropic index minus Epoch index against the Anthropic index, for 31 models: near zero below 150, rising above it');
  }

  const all = () => { hero(); curves(); eciFig(); game(); audit(); gap(); };
  RD.onRender(all); RD.onResize(all);
})();
