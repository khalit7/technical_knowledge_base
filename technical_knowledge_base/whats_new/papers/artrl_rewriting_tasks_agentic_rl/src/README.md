# ArtRL: page source

`bash build.sh` writes `../index.html`. The paper is arXiv 2612.21970v1 (14 December 2026; Yichuan Wang and twelve others, UC Berkeley, Meta Superintelligence Labs and Princeton), the only version on 21 December 2026. Every `ax:` link and margin label goes to a real anchor of `https://arxiv.org/html/2612.21970v1` (`inputs/anchors.txt`, checked by `build.sh`); anchors S2 to S8 are the paper's sections 2 to 8, and A1 to A14 its Appendices A to N. Built from `.claude/skills/explainer-page/page-kinds/paper.md` with the shared pieces copied from the MiMiMo page (`build.sh`, `mk_paper.py`, `extract_paper.py`, `01_css`, `02_split`, `05z_errbox`, `10_js_common`, `21_js_rd_common` (RD.anim), `99_js_tabs` with storage key `ar-tab`, `24_js_tables` with a `nodelta` flag, the shape of `check_page.mjs` and `label_ledger.py`). A reference page (paper kind), not a lesson.

## Tabs

| Tab | id | What it holds |
|---|---|---|
| The paper | `t-read` | Card (takeaway, three headline numbers, verdict); the idea in one sentence, You need and new terms beside Fig. 1 (the hero: mixed-group probability against solve rate, static); the rewrite loop beside Fig. 2 (8 steps), with a predict-then-reveal and closed blocks for the recipe and infrastructure and the seed pipeline; one task's lineage beside Fig. 3 (4 steps), easier-rewrite examples closed; results and transfer beside Fig. 4 (four modes), with a predict-then-reveal; why it wins and the ablations (full width, Table F.1 inline, Appendix J closed); How much of this to believe; What it takes (details closed); Since the paper (closed, checked 21 December 2026); Where it sits (beyond the paper). |
| The paper's numbers, rebuilt | `t-tables` | Ten tables transcribed from the text and appendix tables (`mk_tables.py`), and all 50 recompute checks. |
| Further reading | `t-more` | Generated from `paper.json`. |

## Departures from paper.md, and why

- **No live toy.** The method needs a policy, sandboxes and a frontier coding agent; a toy would show only what it was built to show. The released code's offline replay (the IPv4 task's third rewrite) reproduces SDK file writes, not training, so its solve counts are shown in Fig. 3 instead (`viz_ideas.md` .8).
- **The paper's figures are images**: only the values its text and appendix tables print are used; no curve is read by eye.
- **The derived ingredient** is the evaluation noise: one standard error of an avg@5 reading on 89 tasks is between about 2.3 and 5.2 points (equal-difficulty and all-or-nothing bounds), which puts the 9B margin (9.2) clearly outside noise and the 35B-A3B and 122B-A10B margins (6.5, 5.2) at one to three standard errors, before seed variance the paper does not measure.
- **No Then and now** (a week-old paper) and **no 3D**.

## Findings

- Every printed derived number checked reproduces (`recompute.py`: 50 checks, 30 agree, 20 derived, 0 differ). The "more than doubling" of the gain holds at 9B only (2.05x); at 35B-A3B and 122B-A10B the ArtRL gain is 1.82x and 1.66x the fixed-task gain.
- Offline filtering kept 604 of 1,235 seeds (derived from "631 dropped").
- The coding agents cost 5.4% of GPUs plus sandboxes (the paper says "about 5%").

## Files

- `extract_paper.py` (run once by hand on the saved arXiv HTML; writes `inputs/paper_v1.txt` without the reference list, `inputs/anchors.txt`, `inputs/tables_html.json`).
- `mk_tables.py` (`tables.json`), `recompute.py` (`inputs/recompute.json`), `mk_paper.py` (card, Further reading, `window.PAPER`); `build.sh` runs all three.
- `parts/30_js_figs.js` (Figs. 1 to 4), `parts/24_js_tables.js` (the tables tab).
- `check_page.mjs <shots dir>`: every control at 1400 light, 920 light, 390 dark and 1400 reduced motion; splits; text at least 11 px; overlaps; the two animations' autoplay, off-screen pause, stop on a reader control and step lists; every Fig. 4 mode; the tables tab; prose numbers against `recompute.json`.
- `reading.json`: the header's minutes from `html_utils/audit_pages.mjs` and `audit_pages.py`.
- `label_ledger.py`: labels `ledger.json` after `html_utils/ledger.py init`.

## Teaching contract and length

Core sentence, hero, You need and new terms at the top. GRPO, zero-advantage groups and dynamic sampling are linked to RL for LLMs, RL environments to Harnesses for training and evaluation, Terminal-Bench to Agentic benchmarks: the page owns only the paper's method, numbers and evidence. Recipe and infrastructure, the seed pipeline, reward-rule ablations, rewrite examples, lessons, the adoption bullets and the volatile "Since the paper" are closed. Reading: 19 minutes, plus 5 in closed details (measured). The length is set by the mechanism (four designs, each with a failure it prevents), two worked task lineages, results along four axes (sizes, baselines, transfer, hacking) and a trust section with a derived noise estimate. Ledger: 232 units (core 184, depth 39, owned 3, volatile 4, fat 2), problems 0.
