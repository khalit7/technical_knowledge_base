// ---- The chain of the memory animation (M9; pure functions, no DOM). Checked by src/check_js.mjs against src/expected.json (from src/recompute.py). ----
window.MC = (function () {
  // ---- the chain used by the memory animation: h_k = tanh(w_k h_{k-1}), loss = (h_n - t)^2 / 2 (illustrative) ----
  const CHAIN = { w: [1.5, -1.2, 0.9, 1.1, -0.8, 1.3, 0.7, -1.4, 1.0, 1.2, -0.9, 0.8, 1.1, -1.3, 0.9, 1.0], h0: 0.5, t: 0.2 };
  function chainVals(n) {
    const h = [CHAIN.h0];
    for (let k = 1; k <= n; k++) h.push(Math.tanh(CHAIN.w[k - 1] * h[k - 1]));
    const loss = 0.5 * (h[n] - CHAIN.t) ** 2, gh = new Array(n + 1).fill(0), gw = new Array(n).fill(0);
    gh[n] = h[n] - CHAIN.t;
    for (let k = n; k >= 1; k--) { const a = gh[k] * (1 - h[k] * h[k]); gw[k - 1] = a * h[k - 1]; gh[k - 1] = a * CHAIN.w[k - 1]; }
    return { h, loss, gh, gw };
  }
  // A schedule is a list of events: {t:'f'|'r'|'b', k} = forward-evaluate h_k (first time), recompute h_k, backward through layer k.
  // Memory counts held activations h_0..h_n (h_0 is the input, always held).
  function chainSchedule(n, mode, seg) {
    const ev = [], held = new Set([0]); let peak = 1, fw = 0, rc = 0, bw = 0;
    const snap = e => { peak = Math.max(peak, held.size); ev.push(Object.assign({ held: [...held].sort((a, b) => a - b), now: held.size, peak, fw, rc, bw }, e)); };
    const stored = k => k === 0 || mode === 'all' || (mode === 'ckpt' && k % seg === 0);
    const keep = mode !== 'none';
    function ensure(k) {
      if (held.has(k)) return;
      let j = k - 1; while (!held.has(j)) j--;
      for (let i = j + 1; i <= k; i++) { held.add(i); rc++; snap({ t: 'r', k: i }); if (!keep && i - 1 > j) held.delete(i - 1); }
    }
    for (let k = 1; k <= n; k++) { held.add(k); fw++; snap({ t: 'f', k }); if (!stored(k - 1)) held.delete(k - 1); }
    if (mode === 'infer') return { ev, peak, fw, rc, bw };
    for (let k = n; k >= 1; k--) { ensure(k); ensure(k - 1); bw++; snap({ t: 'b', k }); held.delete(k); }
    return { ev, peak, fw, rc, bw };
  }

  return { CHAIN, chainVals, chainSchedule };
})();
