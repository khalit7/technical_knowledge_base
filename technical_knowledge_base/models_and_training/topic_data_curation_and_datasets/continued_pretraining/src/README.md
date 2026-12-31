# Lesson 13 source: Continued pretraining: adding a domain without forgetting

Build: `bash src/build.sh` (runs `lesson/make_l13.py`, then joins `parts/` into `../index.html`, fills every `@@key@@` from
`data/facts.json` and expands `{{text|link}}`; it prints PENDING for any fact still waiting for a run, and fails on an em-dash).
Page prefix `cp` (the former Data mixing page's CPT code), lesson prefix `l13`. New page, 2026-12-28.

## The runs (Reading sections 2 to 7, Advanced A0)
- `runs/make_data.py`: the continued-training data, from the course world (`DC_WORLD`, here `~/kb_data/data/l13/w` with links
  into the shared world): German pages of the pool (language ID, exact dedup, held-out split), Wikipedia articles kept apart from
  the world's Wikipedia measuring set, and FineWeb rows the base never read (the replay pool and the "unseen FineWeb rows" set).
  Output: `~/kb_data/data/l13/work/data.json` and the token files in the world folder.
- `runs/leak_check.py` (2026-12-30): MinHash (lesson 6's settings) of each held-out page against the training pages; a held-out page with exact 5-gram Jaccard >= 0.5 to a training page is dropped (German 106 of 1,278, unseen FineWeb rows 3 of 986; Wikipedia 0 of 823, report only).
- `runs/cpt.py`: one continued run per arm (30M tokens, 915 steps, fresh AdamW, the base's weights), measured 6 times;
  `runs/gpu_queue.sh` runs the ten arms on card 1 under the `gpu1` lock in holds under 25 min.
- `lesson/collect.py` copies the results into `data/runs.json`; `lesson/make_l13.py` writes `data/facts.json` (the prose's numbers and
  verdicts, with the course's noise floor) and `parts/23_js_l13_data.js` (window.L13, for the figures).
- `lesson_plan.md`: the experiment plan, written before the runs, and the lesson plan.

## Parts
- `01_head`, `02_split`, `04_old_css`, `05z_errbox`, `21_js_rd_common`, `25_js_s3`, `99_js_tabs`: the course's template parts (as lesson 5).
- `03_l13_css`: the lesson's look. `04_mx2_css`: the former Data mixing page's rules its copied sections use.
- `10_header`; Reading: `20_read_a` (opening, 1), `20_read_b` (2, 3), `20_read_c` (4), `20_read_d` (5, 6), `20_read_e` (7), `20_read_z` (checklist, Summary for later).
- `24_js_l13_figs`: the lesson's figures (stages, forgetting curve, the two axes three times, schedules, published shares, tables, samples).
- Advanced: `30_tab_adv_a` (A0, the runs), `30_tab_adv_b`, `_c`, `_d` (copied, below), `30_tab_adv_z`. `36_tab_rcp` + `37_js_cp_rcp`: CPT recipes compared. `39_tab_more`: Further reading.

## Copied from the Data mixing page and the course root (HEAD 3b82b89ed; `old_cpt/copy_old.py`, run once)
| Here | Source id | From |
|---|---|---|
| Advanced A1 | mx2-s6 (section 6 intro) | data_mixing `20_read_d.html` |
| Advanced A2 | mx2-s6a (6a. Forgetting, watched), with its figure `sx-fg` and the 3D stage `stg-ty` | same |
| Advanced A3 | mx2-s6b, mx2-s6b2 (6b. The two levers), with the replay toy `sx-ty` | same |
| Advanced A4 | mx2-s6c (6c. Schedules that resume without re-warming) | same |
| Advanced A5 | mx2-s6d, mx2-s6d2 (6d. CMR and D-CPT laws); its CMR calculator `cmCard` moved to Reading section 7, A5 keeps a pointer | same |
| Advanced A6 | 6e. What labs did | same |
| Advanced A7 | mx2-s7 (checklist for a CPT run) | data_mixing `20_read_e.html` |
| Advanced A8 | mx2-s8-cpt: the CPT items of section 8 (six common mistakes) and the legal-domain interview question | same |
| Advanced A9 | mx-s6 (the root's Mixing lab note on continued pretraining), its ownership sentence rewritten | root `src/parts/34_tab_mix_d.html` |
| CPT recipes compared tab | t-rcp | data_mixing `36_tab_rcp.html`, `37_js_cp_rcp.js` |
| JS | `26_js_cpt_data`, `27_js_cp_plot`, `28_js_cp_{cm,fg,fill,fr,sc,toy}`, `29_js_sc_ty`, `22_js_rd_page` (old `21_js_rd_page`) | data_mixing parts |
`old_cpt/` keeps the former page's CPT inputs and `recompute_cpt.py` (the packed data in `26_js_cpt_data.js`), and the character-level
toy of A2 and A3 (`old_cpt/toy/train.py`, its runs in `old_cpt/toy/runs/`). The toy's corpus is not committed: twelve Project Gutenberg
books, public domain in the United States, used under the Project Gutenberg licence, fetched with
`curl -sL https://www.gutenberg.org/cache/epub/<id>/pg<id>.txt`: English (the corpus of the LLM training course's Pretraining toy)
ids 1342, 11, 1661, 84, 98, 2701; German ids 2229, 22367, 5323, 2403, 69327, 34811.
The recipes tab's Thomson Reuters (arXiv 2608.27147, section 3.3 and Table 1) and Periodic Neon (periodic.com post, 15 Sep 2026)
rows were checked again against their sources on 2026-12-30.
Edits made in copying: section numbers to A1 to A9 and their in-page links; one sentence of A1 rewritten in general terms
("Domain projects usually follow the same shape", "often with a private in-house benchmark"); stale paths (`src/cpt/` to `src/old_cpt/`)
and section pointers fixed on 2026-12-30.

## Checks
`node src/check_page.mjs <shot dir>` (every control in every tab, script errors, embedded numbers against `data/runs.json`),
`python3 html_utils/term_order.py <page>` with `src/terms.json`, `python3 html_utils/ledger.py check <page>`.
