# Source of the deduplication child page (prefix dp)

Build: `sh build.sh` (runs `build_data.py`, which merges `data/out/*.json` and four root Dedup lab outputs into
`data/dp_data.json`, embedded as `window.DP`). Check: from the repo root,
`sh html_utils/checkpage.sh <this page folder>` and `node <this folder>/src/check_page.mjs [shot dir]` (every control at
390 dark and 920 light, embedded data equals the file, JS reproduces datasketch's (b, r) rule and the published
S-curve points, prose numbers equal data).

## Measurements (run order; shared env, CPU only, `nice -n 15`, 4 threads)

```sh
export DC_SCRATCH=<the shared dc setup folder> HF_HOME=$DC_SCRATCH/hf OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1
PY="nice -n 15 $DC_SCRATCH/venv/bin/python -I -B"
# needs the root lab's dd_pairs.py and dd_semantic.py outputs (pairs.npz, shingles.pkl, emb.npy) in $DC_SCRATCH/dedup/
$PY scripts/dp_mh.py          # 1,024-hash signatures (seed 2), estimator spread, equality masks for the Band designer
$PY scripts/dp_mh_seeds.py    # 24 real pairs x 2,000 hash families: estimate histograms, candidate rate vs S-curve
$PY scripts/dp_mhdemo.py      # the three pairs of the MinHash animation (datatrove's own signer, checked)
$PY scripts/dp_uf.py          # datatrove's bucket + union-find steps replayed; equals run0's remove file
$PY scripts/dp_ufscale.py     # union-find memory per node (dict) and scipy connected components timing (rough)
$PY scripts/dp_simhash.py     # 64-bit SimHash on the same shingles, Hamming for all 3.6M pairs
$PY scripts/dp_sa.py tokens scope corpora   # suffix arrays: tokens vs bytes, scope growth, four corpora (Google tool)
$PY scripts/dp_sem.py         # SemDeDup with three encoders, D4 prototype pruning vs quality scores
$PY scripts/dp_compare.py     # every combination of exact / fuzzy / semantic / suffix array on the 2,692 documents
$PY scripts/snippet_exact.py; $PY scripts/snippet_minhash.py   # the code shown in the Reading tab, with its output
```

GPU run: `scripts/run_pending.sh d4-fwedu50k` (SemDeDup and D4 on 50,000 FineWeb-Edu rows), run 2026-10-15 on MPS in
float32 (2,037 s of embedding); its output `data/out/dp_d4_fw50k.json` is embedded and replaces the pending box.

## Shape (rebuilt 2026-10-24 to the teaching contract; see below)

Child-page method (`.claude/skills/explainer-page/page-kinds/topic-child.md`). The root's Dedup lab already ran every method once
(overlap table, 14-document before/after, S-curve sliders over 112-bit masks, suffix-array toy, Bloom toy, cost
calculator); this page does not rebuild those and goes deeper: variance, the (b, r) rule, union-find replayed,
SimHash, tokens vs bytes, scope growth, encoder sensitivity, D4, combinations in sequence, published evidence and costs.

## Sources

Research notes with table numbers and URLs (read 2026-10-15) were collected in the session scratch; every number on
the page links its paper or names its file and line at a pinned version. Published tables quoted: Lee et al. Tables
2-5, 12, 13; Kandpal et al. Table 1; Pythia Tables 7-8; Muennighoff et al. Table 14; DCLM Tables 4, 17-23; FineWeb
Section 3.4 and Appendix E; Nemotron-CC Table 4; SemDeDup Table A12; D4 Table 1; DeepSeek LLM Table 1; SlimPajama-DC
Table 2.

## Privacy

Only hostnames and the text of three boilerplate pairs (forum software, a shop template, a network banner) reach the
page; text passes through the running example's PII formatter. `dp_common.save` refuses outputs containing local paths.

## The 2026-10-24 rebuild: what changed and why

Rebuilt to `.claude/skills/explainer-page/teaching/teaching-contract.md` (editing only; no new runs). This page owns
deduplication: exact hashing, MinHash and LSH, SimHash, union-find clusters, suffix-array substring dedup, Bloom filters
and BFF, semantic dedup (SemDeDup, D4), what dedup does to quality and memorisation, cross-crawl dedup and FineWeb's
surprise.

| Tab | Parts | What |
|---|---|---|
| Reading `t-read` | `20_read_a` (core idea, hero, you need, new terms, the six-method table closed) to `20_read_l` (interview, closed); JS `21_js_rd_common.js` (skill template: never autoplays), `24_js_rd.js`, `25_js_rd_sa.js` (new; replaced on 2026-11-09 by the `43_js_sc_sa.js` stage), `31_js_mh.js`, `32_js_band.js`, `33_js_uf.js` | sections 1 to 10 core with closed depth blocks; 11 interview (closed) |
| Method comparer `t-cmp` | `34_tab_cmp.html`, `34_js_cmp.js` | kept as a tab: it combines every method of the page, so it is a tool used across the page |
| Further reading `t-more` | `39_tab_more.html` | unchanged |

- **Top**: the core idea in one sentence, a hero ("four keys, four kinds of copy": each step's key and what it catches, one WARC against web scale, numbers from the comparer and Dolma 3), "You need", new terms. The old "In one screen" table is a closed reference block; its "three things to remember" became the core sentence and section 1's opening.
- **Moved inline** (they each explain one mechanism): the MinHash step-by-step stepper and the Band designer into section 3, the union-find replay into section 4 (the 31-cluster table and the 2,000-family histograms in closed blocks). The MinHash, Band designer and Union-find tabs are gone; their CSS is rescoped to `#rd-mh`, `#rd-band`, `#rd-uf` in `02_style.html`, their render hooks now register on `t-read`, and charts in closed blocks redraw when the block opens.
- **New visuals** for mechanisms that had none: the FineWeb 2013-48 bars to scale (section 1), a word-level suffix-array diagram computed in the page from two illustrative pages (section 6, `25_js_rd_sa.js`; since 2026-11-09 the 3D stage `43_js_sc_sa.js`), a Bloom-filter bit diagram (section 7, illustrative), DCLM Table 22 as bars (section 7, published).
- **Concrete, then picture, then formula**: section 3 now starts from the forum pair (43 of 73 shingles, J = 0.589), then the stepper, then the min-hash proof, the variance law and the S-curve with the designer.
- **Closed depth**: study-by-study evidence, leftover duplication in finished corpora, the FineWeb shard join, exact-dedup code and line-dedup practice, the band rule's derivation and preset sources, the real-tool code, components at scale, SimHash's index and measured deviations, SA-IS and costs, Bloom memory arithmetic, D4 details and the GPU run, the published costs table, the 17-corpus recipe table, test overlap in standard splits, interview questions.
- **Deleted as fat** (38 ledger units, each with a note): wind-ups, old headings and nav, pointers to removed tabs, tab "Try" lines, the obsolete pending-GPU box, and the Common mistakes section, whose eight items restated core points (the sample-rate point moved to section 1's closed block; the dolma flag stays in section 7's).
- **No autoplay**: `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (storage key `dp-tab`); checked with normal motion that no stepper moves until pressed.
- `check_page.mjs` gained a check of the hero's numbers against the comparer data (exact 50, MinHash 25, semantic 6, suffix array 14.1 kB from 25 documents).

### Length judgement
| | Before (2026-10-23 audit) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 42.9 min | 32.1 min |
| Reading, closed details | 3.2 min | 22.8 min |
| Other tabs, core (excluding Further reading) | MinHash 2.7 + Band 2.2 + Union-find 3.5 + Comparer 2.1 = 10.4 min | Comparer 2.1 min |
| Core total, excluding Further reading | 53.3 min | 34.2 min |
| Visuals in Reading (svg counted by the audit) | 4 | 8, plus 7 HTML figures and calculators (hero, FineWeb bars, suffix-array list, Bloom bits, Table 22 bars, repeated-span bars, the MinHash signature grid) |

Why 32 minutes is right: the page teaches six methods plus the evidence and the scope question, each with a picture
beside it; about 13 of the 32 minutes are the text inside the visuals (the stepper's two real documents and shingles,
the designer's counters and source note, 25 hostnames of the union-find legend, the suffix-array list, the scale table),
and the prose is about 18 minutes. Everything a first reading does not need (per-study tables, costs, recipes, code,
derivations, interview answers) is closed; the closed time grew because material that sat in the open Reading flow and
in tabs now lives there.

### Knowledge ledger (`ledger.json`, `python3 html_utils/ledger.py check`: problems 0)
449 units: core 270, depth 141, fat 38. 433 were drafted by `ledger.py init` from the old page; keys were matched by the
longest word window of each unit found in the new page (core or closed), then checked by hand for short keys; 16 were
added by hand for script-rendered visuals and the new figures. No unit is labelled owned or volatile: contamination
detection belongs to the decontamination page, and this page keeps only what dedup has to do with it.

### Departures from the page-kind shape
- No real image: the page is about algorithms; diagrams carry every mechanism, and no paper figure is the reference people cite here.
- The Method comparer stays a tab because it runs every method of the page together.

## Topic close (2026-10-24)
The root was rebuilt as a map; this page's Further reading now quotes the root as "31 min, plus 7" and siblings as their headers, and its ledger keys that quoted old times were re-keyed. Card times were inline; all set to headers (the root's Dedup lab is 32 min).

## 2026-11-09: split layout, four 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** copied unchanged: `02_split.html` (after `02_style.html` in `build.sh`), `25_js_s3.js` (renderer v2), `21_js_rd_common.js`, `99_js_tabs.js` (key `dp-tab`). `build.sh` writes its em-dash check from octal bytes. Dead CSS of the old 2D stepper, replay, suffix list and bit row removed from `02_style.html`.
- **Fig. 1 `stg-mh`** (section 3, 7 steps, `41_js_sc_mh.js`; replaces the 13-step 2D MinHash stepper): the pair's shingle sets as two tile rows (shared shingles in one column), Jaccard, hash 1's values as bars with each page's minimum flowing to its signature slot, hashes 2 to 8 replayed one by one during step 4, the two 112-value signatures as glass plates (8 columns by 14 bands, a cell's depth its minimum, blue where the pages agree), the bands, and an equal band's bucket bridging the plates. The pair switch stays; the step list's numbers follow it. The old exact-Jaccard mode became step 2's text and its counters steps 2 and 5. Data: `DP.mhdemo` (datatrove's own signer).
- **Fig. 2 `stg-uf`** (section 4, 7 steps, `42_js_sc_uf.js`; replaces the 25-frame 2D replay and its cluster and check toggles): the 25-page cookie-banner cluster in a ring, the root in the middle, run0's 24 unions in three stretches (band 1 ops 1 to 10, 11 to 19, then bands 2, 5 and 9) with the pair chord, a flow into the set and parent arcs; then removal, heights as Jaccard with the kept page, and the 0.8 check as a glass plane. Data: `DP.uf.anim[0]`.
- **Fig. 3 `stg-sa`** (section 6, 6 steps, `43_js_sc_sa.js`; replaces the HTML suffix list): two illustrative pages as word tiles, the 22 suffixes as a stack in page order, sorted, LCP at L = 4, the matches flowing back to both pages, the span cut. Computed in the page.
- **Fig. 4 `stg-bl`** (section 7, 4 steps, `44_js_sc_bl.js`; replaces the HTML bit row): 16 bit cells on a glass plate, "Home" and "Search" setting bits by flows, "Login" a false positive. Illustrative hash values, labelled.
- **Splits** (Reading): the core idea and "You need" beside the hero (2 by 2); 1 with the DCLM Table 17 chart; 1's FineWeb surprise with the 2013-48 bars; 2 with the hash-size calculator; 3 (stage), 3's minimum and variance chart, 3's LSH and the Band designer; 4 (stage); 5 with the SimHash chart; 6 (stage) and its scope chart; 7 (stage) and the BFF bars; 8 with the encoder chart; 9 with the scale calculator. Full width: new terms, the six-method table, every closed block, 10 (no visual) and 11. Method comparer: its notes left, the card right (a widget: `auto:false`, opens on its last step); "Every combination at a glance" full width.
- **Kept 2D**: the hero (a four-way comparison), the DCLM and FineWeb bars, the hash-size and scale calculators (tables), the variance and SimHash charts, the Band designer (a curve and a slider), the scope and BFF bars, the encoder chart, the closed histograms, the comparer grid. Semantic dedup has no 3D stage: the page embeds no embedding coordinates, and inventing them would show made-up geometry.
- **Corrected**: the chaining sentence said a stove page had Jaccard 0.49 with the kept page; the data has the least similar member at 0.60 with the kept page (noe.one-voice.fr) and 0.49 as the lowest similarity between any two members. The sentence and Fig. 2 now say that; the stove detail was dropped because no field in the data identifies that page.
- **Checks**: `check_stages.mjs` (new, from Data mixing's): stages autoplay on view, step to the end with one list item per step, stop off screen, never move under reduced motion; the comparer never plays; splits two columns at 1400 px; every number in the step lists against `window.DP` for all three MinHash pairs and the union-find cluster. `check_page.mjs` unchanged except its screenshot list.
- **Ledger**: 8 keys re-keyed (6 for the replaced 2D steppers, 2 Further-reading keys that ended in a quoted minutes figure), 8 units added for the stages (section "added 2026-11-09"). 457 units: core 278, depth 141, fat 38; problems 0.
- **Length** (`audit_pages.mjs`, 230 wpm): Reading core 7,381 to 7,810 words (32.1 to 34.0 min), closed 5,249 unchanged (22.8); comparer 478 to 502 (2.1 to 2.2). The growth is the four step lists (about 900 words), which replace captions that scripts wrote and the audit did not count. Visuals drawn in Reading 8 to 11.

## Rebuilt as lesson 5 (2026-12-16 course)

Rebuilt in place on 2026-12-28 as lesson 5 of the data curation course, "Exact deduplication: hashes of documents and
lines" (plan: `lesson_plan.md`). Build is now `sh build.sh`: it runs `lesson/make_l5.py` (writes `data/facts.json`, every
`@@key@@` of the prose, and `parts/26_js_l5_data.js`) and the older `build_data.py`; the build reports any fact left
unfilled or `PENDING(...)`.

- Reading (parts `20_read_a` to `20_read_z`, figures in `27_js_l5_figs.js`, styles `03_l5_css.html`): 7 core ideas on the
  course's world, the WET recipe. Section 3 holds the older page's hash-size calculator and section 7 its Bloom-filter
  stage (`stg-bl`, step list `sx-bl`), both moved; notes in Advanced say where they went.
- Advanced (`30_tab_adv_*`): A1 the older sections this lesson takes over (rd-top, rd-why, rd-exact, rd-sa, rd-bloom,
  rd-scale, rd-prod), A2 those for lesson 6 (rd-mh, rd-uf, rd-sim, rd-sem, rd-iq; Method comparer tab unchanged),
  A3 a copy of the course root's Dedup lab (dd-s0 to dd-s10, JS `36_js_dd_*`; the root keeps its own), A4 this lesson in depth.
  All older ids kept. `04_old_css.html` holds the older template rules those sections use.
- Measurements (world venv, `nice -n 15`, CPU, at most 4 processes): `lesson/l5_pool.py` (every pool page hashed; asserts its
  rerun of `exact_dedup()` equals the world's removed list), `l5_stage_detail.py` (streams one WARC at a time; the six-page
  walk with `L5_WALK`), `l5_lines.py`, `l5_hash.py`. Memorization: `l5_memo_build.py` (two 160M-token sets in
  `~/kb_data/data/l5/w/tok`), `gpu_queue.sh` (4 sparrow runs on card 1, lock gpu1, one run per hold),
  `l5_memo_eval.py` (greedy 50 tokens after 32), results to `lesson/out/l5_runs.json` via `make_l5.py`.
- Checks: `html_utils/term_order.py` with `terms.json`; `check_page.mjs` ignores the AI buddy's `kb_index.json` fetch
  error under file://; `check_stages.mjs` opens the tab that holds each stage.

## Review

### 2026-12-28, round 1 (cold read, checker, expert; copies in `review/`)
- **Expert errors 1 to 9**: the opening counts copies by the lesson's own definition (257,722 pages share a text, in 44,035 texts; 213,687 are copies, raw text). Section 4's aside splits removals against the page kept for each (7,769 same raw text, 1,599 equal only after the rules' line edits; `l5_stage_detail.py` now records both splits), and says the 6 kept copies lost their first page to the URL filter. "What is still open" now uses this pool (stage 6 removes 18,021 more pages after exact dedup's 9,368, `l5_stages.py`) and DCLM (13% against 24% with MinHash). Lee et al.'s text is a 61-word wedding-decoration template sentence; XL numbers from Table 4 (1.93% against 0.14% and 0.19%); ACL 2022. A4's 7.18% is the share inside duplicated 50-token spans, kept copy included. FineWeb E.3's four variants are given with their shares (in a closed box), E.2's example with units (1B-token sample of 20T). SHA-1's 2017 collision (SHAttered) is in the hash aside. The TV presenter's name is masked in the recited-advert figure (`l5_memo_text.py`).
- **Section 6 setup**: the 208,398-page set named (stage 5's 226,419 after the next lesson's stage 6); groups named by the set with copies (copied 100/30/10 times, read once, never read); the verdict rule in a short paragraph before the table; the table has "gap (copies minus dedup)" and "favours"; contrasts get verdicts with their floors (0.0139, 0.0102): cannot tell.
- **Section 5**: C4, CS336 and FineWeb separated; FineWeb's less-data confound said; the line-dedup loop written out (in-page repeats, trimming only, the set holds lines); "Skip to content" counted in times, not pages.
- **Section 7**: the Bloom dedup loop, k hashes as k seeds, 1% at design size, DCLM's document rule; MinHash and suffix arrays in a clause; the checklist says a Bloom filter cannot tell which item a copy matches.
- **Smaller**: the captcha page passes at 54 words against the bot screen's 11; the WET-text reason in a closed box; 235,787's source; 4.7 MB is digests, the printed dictionary about 38 MB (`l5_dictmem.py`); DCLM rows one run each; lesson 4's 4.2% is its own recipe over 41 files; the pipeline named "the first pipeline without quality, on WET text".
- **Length**: 27 min after the fixes, back to 25 by moving the scope, the WET reason and FineWeb's variants into closed boxes and shortening the walk, captions and recaps.

### 2026-12-28, round 2 (cold read, expert; copies in `review/`, the presenter's name removed)
- **Expert error**: the captcha page has 74 words by the rule's own count on the unedited text (54 after the line edits; `l5_captcha_words.py`).
- **Privacy**: the TV presenter's name is masked by a pattern in `make_l5.py` before run examples reach `lesson/out/l5_runs.json`; no file under `src/` or `index.html` holds it.
- **Section 6**: why reciting matters (leaks, capacity); the memorization table has a column of sparrow's bits per byte on each group's pages (1.28 to 0.14 at 100 copies) and one line reading it; one reason for the main measures' blindness in the main line (FineWeb's sample argument, copies 2.6% of tokens), the 4.0% dose in a closed box; spreads printed to two digits (HellaSwag 0.83 from the unrounded accuracies; 0.85 came from the rounded table values).
- **Section 4 aside**: which text each count compares; the 108 pages with a raw twin that is not the kept page (`st_mixed`).
- **Section 5**: definition and loop agree (in-page repeats deleted); scope and FineWeb's per-crawl MinHash in the main line; the verdict limited to deleting every repeated line across a dataset (Llama 3's threshold and in-page rules are milder), in the recap and summary too; FineWeb's 10-word variant also drops pages under 3 sentences (Reading and A4). Lee et al.: "a 61-word sequence".
- **Smaller**: "without quality" means before stage 7, the top-10% quality filter; the best k's reason.
- **Length**: 25 min (5,848 core words) after shortening recaps and the experiment's setup.

### 2026-12-28, round 3, final polish (cold read, expert: no errors; copies in `review/`)
- Section 7: the best-k reason in the expert's wording; DCLM's BFF removes paragraphs, a coarser piece than lines, and helped at its scale.
- Section 6: FineWeb's example as arithmetic (200 billion distinct tokens; a 1-billion-token sample is 1 in 20,000; a second copy about once in 200, 99/20,000); the pool is 200 of the crawl's 90,000 WARC files, so stage 5 finds 4.0% against Dolma 3's 67%, and the experiment plants copies (the closed box that said this is removed); perplexity in a clause; each measure's own floor.
- Section 5: FineWeb trains 1.71B-weight models on an equal token count from each version; E.3 gives no budget, but its smallest version (2.9T tokens) exceeds its largest ablation budget (350B), so the loss is not from repetition (closed box); what changes is which text remains.
- Section 1: "first" is the lowest doc id. Section 4: one main-line clause for 9,368 against 7,883; the aside's chain as a list (7,883, 6 kept, 7,877 = 7,769 + 108, 1,491, 9,368 and 1,599). Lesson 4's 4.2% in a closed box.
- Dentist figure: lines marked with a check or a cross and the word, not only colour. Summary: line dedup "would remove" (the pipeline does not run it).
- Length: 25 min (main line).
