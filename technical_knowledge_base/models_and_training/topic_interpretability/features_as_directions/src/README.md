# Features as directions: source

Lesson 2 of the interpretability course (a lesson page, not a reference). Prefix `it2`; storage key `it2-tab`. Build with `bash src/build.sh` (runs `src/lesson/make_l2.py` first, which turns `src/data/*.json` into `data/facts.json` and `parts/22_js_it2_data.js`).

## Parts
- `01_head.html`, `02_split.html`, `05z_errbox.js.html`, `21_js_rd_common.js`, `99_js_tabs.js`: templates, unchanged (title set; storage key `it2-tab`).
- `03_it2_css.html`: the lesson's styles (from the data course's lesson 15, prefix changed, unused rules dropped).
- `10_header.html`; Reading: `20_read_a` (opening) to `20_read_h` (summary), `20_read_z` closes the tab.
- `23_js_it2_figs.js`: every figure.
- Advanced: `30_tab_adv_a.html` (opens the tab; A1 to A4, magpie's numbers), `31_tab_adv_src.html` (A5 to A8, published work), `34_tab_adv_z.html` (A9 reproduce; closes the tab). `39_tab_more.html`: Further reading.

## Runs (`src/runs/`)
See the Advanced tab, A9. Large outputs (activations) in `~/kb_data/interp/l2/` (outside the repo); small outputs in `src/data/`.

## Rebuilt as lesson 2 (2027-01-01 course)
New page (no older page to carry). Reading 28 min, plus 4 in closed asides; Advanced 13 min (audit_pages.mjs, 230 words a minute). Ledger (`src/ledger.json`): 348 units, 263 core, 78 depth, 7 fat (the header and tab names only); check passes.

Sections: opening (the puzzle on Wade Vesrow: where is the country written?); 1 Feature (two places: the name's last piece and the answer position); 2 The linear representation hypothesis (scatter); 3 Linear probe; 4 Difference-in-means direction; 5 Control task and selectivity (split by person against split by frame, network probes); 6 Decodable against used (wired model, then erasure on magpie, the two-hop half); Summary for later.

What changed from the plan after the runs (PROGRESS in ~/kb_data/interp/l2/): the plan read only at the name; there the country of held-out people is barely readable (a few points above untrained magpie), so a second place was added, the last token of the country question, where it is read best after block 6 and where erasure was run. Population for sections 2 to 4 and 6: the 180 people of the known half on rungs 100 to 1,000. Verdicts use lesson 1's rule in its paired form (aside at the end of section 6). Runs on the CPU, except the erasure and the network probes of seeds 1 and 2 (card 1, lock gpu1). Not done: a held-out erasure (fit on 4 folds, erase for the fifth), iterated erasure; the planned reprobe after erasure was dropped.

## Round 1 fixes (2027-01-02, expert review)
Erasure rerun held out (`runs/erase_heldout.py`: 5 folds by person, 3 seeds, card 1): one projection (one INLP step), INLP for 20 rounds, LEACE, each against the same eraser fit on the made-up countries (the fair control; random directions understate the damage of fitted erasers). Reading 30 min, plus 16 in closed asides; Advanced 16 min. Ledger 438 units (348 core, 83 depth, 7 fat), 0 problems. Also: TransformerLens block numbering note, Hewitt and Liang's default dependency selectivities, untrained cosine, chance agreement on the two-hop half, single-frame number at the name, untrained row at the name in A1, LayerNorm bias.

Expert review v2 (2027-01-02): erasure verdicts compare whole counts of the 180 people, so a tie fails (INLP 20 after block 4: cannot tell); the single frame at the name is given for all 600 people and for the 180; `runs/erase_sizematch.py` (CPU) scales each made-up twin's edit to at least the real eraser's size after blocks 5 and 6: every verdict survives, LEACE after block 5 by only 2 to 3 points. Edit sizes are in the numbers aside.

Cold reads v3 (2027-01-02): section 6 rebuilt as one chain (subspace and projection defined, projection and LEACE step lists, one results table for blocks 5 and 6 against the size-matched twins; INLP, random directions, unscaled twins and the town in one closed aside). After block 6 the output reads the same directions, so that drop is nearly by construction (LEACE fit and scored in sample: chance, `runs/erase_why.py`); block 5 is the informative result (LEACE 2 to 3 points below its size-matched twin). `runs/erase_why.py` also shows the 52 to 55% left after LEACE comes from the held-out people (first piece and answer-position-only erasure give the same). `runs/noise_probe.py`: a probe on noise with the same folds scores 7 to 18%, so untrained magpie's 7 to 9% is reading nothing.

Cold read v4 (2027-01-02): block 5 rerun fresh (`runs/erase_rerun5.py`: folds seed 1, made-up countries numpy seed 54321, CPU). LEACE minus scaled twin, in people of 180: first run −4, −6, −4; rerun +3, −3, +15, so block 5 is cannot tell (at the edge), shown per seed in section 6; erasure shows use only after block 6, nearly by construction. The name is no longer said to come before the question (question words precede it); the bare-name frame (`extra_checks.py` name_frame0) gives 14 to 21%. Opening heading now "Is the country already written at the name?"; page title unchanged.

Cold read v5 (2027-01-02): section 6 gives the outcome first and one comparison (real eraser against its size-matched made-up twin) in text, table and figure; the figure now draws the scaled twin at every block (`erase_sizematch.py ... 1,2,3,4` writes data/erase_sm14_*). Before block 5 no eraser lowers the answer more than its scaled twin (block 3's projection leaves 3 to 5 more people right). Verdict at the name: cannot tell beyond the commonest-country line.

Expert review v3 (2027-01-02): complete erasure is removing the mean-difference directions (LEACE Thm 4.1, mean projection); whitening makes the edit smallest (Thm 4.2). Edit sizes now in float64; seed 2 block 5 has one borderline person (147 here, 146 in float64 end to end). Block-5 rows marked superseded. At-the-name verdict rests on the held-out commonest rule (11%) and the noise-probe range (7 to 18%): cannot tell.
