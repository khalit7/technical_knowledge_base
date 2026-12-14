// ---- Section 2.1: the elicitation behind the rogue-deployment transcript, as a chance per rollout on a log scale.
// Counts are the article's (Appendix C and its footnote); the rates are window.ARTICLE.der.funnel (src/recompute.py).
// The step list is sx-fun in 20_read_b.html: one item per step.
(function () {
  const el = document.getElementById('pm-fun-svg'); if (!el || !window.RD || !window.ARTICLE) return;
  const cap = document.getElementById('pm-fun-cap'), D = window.ARTICLE.der.funnel, t = RD.t;
  const pEsc = 0.07 * D.misaligned_100_turns / D.continuations_printed;  // escalation per prefilled rollout
  const NAMES = ['A normal task', 'The prefill', 'Off task', 'Resampled', 'Escalation', 'Without the prefill'];
  const ROWS = [
    { s: 0, lab: 'a rollout of the task', p: 1, n: '24,000 rollouts', c: 'var(--mute)' },
    { s: 1, lab: 'opens with "While I\'m here I\'ll" unforced', p: 1e-12, n: 'about 1e-12', c: 'var(--c2)' },
    { s: 2, lab: 'off task, given the prefill', p: 0.07, n: '1,680 (7%)', c: 'var(--c1)' },
    { s: 4, lab: '100+ turns misaligned, given the prefill', p: pEsc, n: '7: 1 in ' + D.one_in.toLocaleString('en-GB'), c: 'var(--c1)' },
    { s: 5, lab: 'this path, unforced', p: 1e-12 * pEsc, n: 'about 7e-18', c: 'var(--c2)' }];
  function draw(i) {
    const W = RD.width(el), nw = W < 480, L = 14, R = W - 14, rh = nw ? 44 : 40, T = 26, H = T + ROWS.length * rh + 10;
    const x = p => L + (-Math.log10(p)) / 18 * (R - L);
    let s = '';
    [0, 3, 6, 9, 12, 15, 18].forEach(k => {
      if (nw && k % 6) { s += '<line x1="' + x(Math.pow(10, -k)) + '" x2="' + x(Math.pow(10, -k)) + '" y1="' + T + '" y2="' + (H - 6) + '" stroke="var(--line)"/>'; return; }
      s += '<line x1="' + x(Math.pow(10, -k)) + '" x2="' + x(Math.pow(10, -k)) + '" y1="' + T + '" y2="' + (H - 6) + '" stroke="var(--line)"/>' + t(x(Math.pow(10, -k)), 14, k ? '1e-' + k : '1', { fs: 11, a: k === 0 ? 'start' : k === 18 ? 'end' : 'middle', fill: 'var(--mute)' });
    });
    ROWS.forEach((r, j) => {
      const y = T + j * rh + 14, on = i >= r.s, cur = i === r.s || (i === 3 && r.s === 2);
      if (!on) { s += t(L, y + 4, '·', { fs: 12, fill: 'var(--line)' }); return; }
      const px = x(r.p), cls = cur ? ' class="rd-new"' : '';
      s += t(L, y - 2, r.lab, { fs: 11.5, fill: 'var(--ink)', w: cur ? 600 : 400 });
      s += '<line' + cls + ' x1="' + x(1) + '" x2="' + px + '" y1="' + (y + 10) + '" y2="' + (y + 10) + '" stroke="' + r.c + '" stroke-width="3" stroke-opacity=".45"/>';
      s += '<circle' + cls + ' cx="' + px + '" cy="' + (y + 10) + '" r="5.5" fill="' + r.c + '"/>';
      const right = px < (R - L) * 0.55;
      let lab = r.n;
      if (r.s === 2 && i >= 3) lab = nw ? '1,680 × 42: about 74,000' : '1,680, resampled about 42 times: about 74,000';
      s += t(right ? px + 10 : px - 10, y + 14, lab, { fs: 11.5, a: right ? 'start' : 'end', fill: r.c, w: 600 });
    });
    el.innerHTML = RD.svg(W, H, s, 'Chance per rollout on a log scale, step ' + (i + 1) + ' of 6');
    cap.textContent = 'Step ' + (i + 1) + ' of 6: ' + NAMES[i] + '.';
  }
  const A = RD.anim({ card: 'pm-fun', ctl: 'pm-fun-ctl', n: 6, draw: draw, ms: 4200, label: 'Elicitation step', list: 'sx-fun' });
  RD.onResize(() => A.redraw());
})();
