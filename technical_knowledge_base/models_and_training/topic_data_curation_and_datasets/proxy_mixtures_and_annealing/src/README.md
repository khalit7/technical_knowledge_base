# Choosing weights with small proxy runs; stages and annealing: source

`bash build.sh` writes `../index.html` from `parts/`, `data/l12_data.json` (as `window.PM`) and `data/l12_facts.json` (every `@@key@@` in the prose: numbers, verdict sentences and result tables; a missing key is reported). Both data files are written by `runs/make_data.py` (world venv), which reads the runs under `~/kb_data/data/l12` and writes "queued" for any result not there yet. Kind: **lesson** (lesson 12 of the data curation course). Plan, rules and predictions written before the runs: `lesson_plan.md`; terms: `terms.json` (`html_utils/term_order.py`: 0 problems); visuals: `viz_ideas.md`; ledger: `ledger.json`.

- **Reading**: `20_read_a` (start, 1), `b` (2, 3), `c` (4, the check on sparrow), `d` (5, 6), `e` (7, 8), `f` (the steps, Summary for later; closes the tab). Ids and classes `pm-*`; CSS `03_pm_css.html`; figures `30_js_pm_figs.js` (the swarm stepper uses `RD.anim` with the step list `#sx-pm-sw`).
- **Advanced**: `30_tab_adv_a` (A1 every run, A2 transfer, A3 stages), `37_tab_adv_old` (taken over, below), `37_tab_adv_z` (closes the tab).
- **Mixing lab**: `38_tab_mix_a` to `d` (taken over, below). **Further reading**: `39_tab_more.html`.

## Runs (`runs/`, world venv; card 1 under lock gpu1, one run per hold)
- `make_sources.py` (CPU): the four sources. edu = FineWeb rows the world's FineWeb-Edu pool keeps; qa = top 10% of the remaining rows by the DCLM classifier (`pipeline/quality.py`); web = the rest; their tokens are sliced from the world's `tok/fineweb.bin`, so web + qa + edu are exactly the world's FineWeb rows. wiki = English Wikipedia (`wikimedia/wikipedia`, revision b04c8d1ceb2f5cd4588862100d08de323dccfbaa, 20231101.en, train-00001-of-00041.parquet, sha256 6cd57a5825312ca966313d4a1b614690b5c4fb53cee9b124bc0e999977eb36cf, CC-BY-SA-3.0 and GFDL; lesson 7's download), seeded order, reference-set overlaps (url or text hash) left out, until 30M tokens. Output in `~/kb_data/data/l12/w/tok/src_*.bin` and `work/sources.json`.
- `mixstream.py`: a token stream for a mix (per-source seeded permutations, reshuffled per pass, all pieces shuffled together).
- `plan_swarm.py`: 40 flat Dirichlet mixes (seed 12) and the three baselines (`work/swarm_mixes.json`).
- `swarm.py`: the proxies (4 layers, width 128, 2 heads, 2,950,272 weights; 762 steps of 32 x 1,024 tokens = 24,969,216; lr 3e-3; seed 0), budgeted per hold, skipping finished proxies; `--best` trains one more proxy on fit.py's chosen mix (`proxy_best`), so the check compares measured proxies.
- `fit.py` (CPU): linear and quadratic mixture regressions and the data mixing law, 5-fold cross-validation, the grid search under the 4-pass cap (`work/fit.json`). Rules fixed in its header before the swarm ran.
- `train_mix.py`: the world's `train.py` unchanged, its token stream replaced by a mix (`mix_best`, `mix_natural`, `mix_equal`, `mix_webonly`): all four arms read through `mixstream.py`. The world's `fineweb_s0..s2` (its own loader) are kept only as a loader contrast in A1.
- `anneal.py`: sparrow on FineWeb rows with warmup-stable-decay to 90%, then three endings from the same state (decay on the anneal mix, decay on old data, no decay), seeds 0 and 1. Trunk and branches all read through `mixstream.py`; both the control and the anneal start, in every source, where the trunk stopped (`start=`), so no branch repeats a trunk document.
- `mixstream.py`: the one loader: each source its own seeded reading order (`[seed, source index]`), a run takes the next tokens of each by weight, then all pieces are shuffled; `start=` continues a source where an earlier stretch stopped (2026-12-30, expert fix list v1).
- `gpu_queue.sh`: the queue (lowest priority: waits for a free card for 60 s; releases between runs; stops on failure). Logs in `~/kb_data/data/l12/logs/`.
- Overlay: `~/kb_data/data/l12/w` links the world's folders and adds `tok/src_*` and `runs/` (`DC_WORLD` points there).

## Units taken over from older pages (not edited there; copied by `lesson/make_old.py`, then corrected by `lesson/fix_old.py`)
| Here | Source page, id | What |
|---|---|---|
| Advanced, `#adv-old` heading | new | names the October page and the root's section |
| Advanced, mx2-s3 (3a to 3d) with its figures | `data_mixing`, Advanced "lesson 12" part (`32_tab_adv_l12.html`), section mx2-s3 | DoReMi on five pools (measured, M1 Pro), data mixing laws, RegMix on its released runs (refit in the browser), the baseline check |
| Advanced, mx2-s5 | `data_mixing`, section mx2-s5 | curricula, stages and mid-training; OLMo 2's anneal repeats its small sources |
| Advanced, rd-s7 | topic root, Reading section rd-s7 | mixing and staging (personal clause about work removed; heading renamed; its predict control converted to the mx2 style) |
| Mixing lab, mx-s2, mx-s3, mx-s4 | topic root, Mixing lab (`34_tab_mix_*.html`, `34_js_mx_*.js`) | choosing weights, the running example's proxy experiment, staging; mx-s0, s1, s5, s6, s7 left out with their nav links |
| scripts | `data_mixing`: `04_mx2_css.html`, `mx2_data.json`, `21_js_rd_page.js`, `23_js_mx2_rd.js` (predict handler), `24_js_mx2_rd2.js`, `25_js_mx2_dr.js`, `25_js_mx2_fit.js`, `25_js_s3.js`, `29_js_sc_rm.js`; root `34_js_mx_*.js` | the figures above, alive; element lookups made null-safe |

## Things to know about the numbers
- Every comparison of sparrow runs is at fixed compute: 60,060,800 weights, 160M tokens (4,882 steps of 32 x 1,024).
- Verdicts divide by the pooled spread of the two mixes compared, never below the course floor (C4 0.0114; HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053; Wikipedia 0.0139 and FineWeb-Edu 0.0102 for the contrasts); a mix with one seed takes the floor. Under 3: cannot tell.
- The proxies answer the tests at chance; the swarm steers by C4 bits per byte only.
- RegMix, DataDecide, Aioli, DoReMi, Data Mixing Laws, Llama 3, Olmo 3: from `~/kb_data/data/inv/facts_b.md` (research b, 2026-12-28). Blakeney et al.: abstract only. MiniCPM: as the October page summarised it, not re-read.
- OLMo 2's anneal split is owned by the LLM training course's "Pretraining a real model"; quoted here as that page gives it.

## Built as lesson 12 (2026-12-28; trimmed 2026-12-30)
- **Ledger**: 646 units, the whole page: core 323 (Reading), depth 306 (Advanced, taken-over sections, Mixing lab, Further reading), fat 17 (page header, tab and section menus, and six "queued" placeholders that the run results replace). Keys are word runs found in both the queued build and a full build on test results, so the check holds before and after the runs; `ledger.py check`: 0 problems on both.
- **Length**: Reading main line 23.9 min in the queued build, 24.9 min with results filled in (5,721 visible words outside closed boxes at 230 a minute, tables, captions and code included); about 2,000 words in closed boxes. The 2026-12-30 trim moved the FLOP arithmetic, why the swarm steers by bits per byte, why the cap, why the excess loss, the law's one-target form and fitted t, why the best data goes last, and the proxy-against-sparrow order into closed "Why ...?" boxes, and shortened the recaps and opening excerpts; nothing was dropped.
