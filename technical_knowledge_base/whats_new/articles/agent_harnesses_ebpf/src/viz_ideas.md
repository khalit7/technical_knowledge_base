# Visuals built and rejected (A-agent_harnesses_ebpf.k)

Scored as `visuals/choosing.md` says. The post's own figures are interactive and embed their data, so a redraw is an exact recompute, not a reading by eye.

## Built
| id | Visual | Why | Score |
|---|---|---|---|
| A-ebpf.1 | **Hero: ext around an unmodified Claude Code** (static diagram, split beside the core idea) | The whole design is a boundary drawing: who writes what, what is checked before loading, which side of the trust line each part sits on. A sentence cannot carry the boundary. Structure, so static, 2D. | 13 |
| A-ebpf.2 | **Acceptance checks: bad edits accepted, good edits rejected** (paired bars, from the post's figure data) | The argument for verification rests on this one table; the paired bars show that a check can fail in two opposite ways, and that the two "exact" rows differ in sample size. | 14 |
| A-ebpf.3 | **The compaction sawtooth** (two runs, redrawn from the post's embedded series) | The failure mode is a shape: refill, compact, refill, breaker. Real data, 150 points, and the one figure where the mechanism is visible at a glance. | 15 |
| A-ebpf.4 | **Spend per run against the $0.30 cap** (dot plot, from the post's table) | Puts the enforced cap and the stated-in-the-prompt budget on one axis, and marks the run that stayed under the cap but answered nothing, which the prose has to qualify anyway. | 12 |

## Rejected
| Visual | Why not |
|---|---|
| A live extLang policy editor with a toy verifier | The teaching value is "a solver proves it for every input", which a hand-written JS checker would fake rather than show; extLang and Z3 are both unreleased, so anything in the browser would be our invention labelled as theirs. The quoted policy is explained in words instead. |
| The reasoning-effort table as a heatmap (11 tasks x 4 levels) | Two numbers per cell (cost and runs solved) and 44 cells, to make one point the sentence makes: no level is both cheap and reliable. The recount it supports (seven tasks at low, not six) sits in the trust section with the numbers. |
| The research-QA dot strip (one dot per run, 102 per setup) | The post's own best figure, but it says what the table row says (33% to 53% full success), and the page already has four figures; a fifth would push the page past its reading budget without adding a mechanism. |
| A diagram of eBPF in the Linux kernel beside ext | The kernel side belongs to {{Topic: operating-systems}}; the comparison is six rows of a table, which reads faster than two drawings. |
| An ext-against-Exo architecture comparison (the post has a 3D stage for it) | Depth carries nothing here: it is a map of named boxes, which `teaching-contract.md` names as the case for 2D. The hero's trust line makes the same point for ext, and the Exo failures are concrete incidents, not a layout. |
