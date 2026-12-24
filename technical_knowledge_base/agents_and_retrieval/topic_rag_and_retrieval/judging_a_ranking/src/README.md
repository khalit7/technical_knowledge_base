# Is this ranking any good?: source

`bash build.sh` writes `../index.html` from `parts/`, the course's world scripts (`../../src/world/world_*.js`), and `build_data.py` (the figures' data, the code of section 5 with its real output, the table of A5, the reading time). This is a **lesson** (lesson 2 of the RAG course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3 to 5), `c` (6 to 8), `d` (9, 10, summary). Ids and classes `jr-*`, CSS `03_jr_css.html`, figures `51_js_jr_figs.js`. **Advanced**: `30_tab_adv` (A1 to A10).
- **Runs**: `runs/rank.py` (the code shown on the page), `runs/measure.py` (from the world's saved rankings, 10 s on one CPU, no model) writes `runs/out.json`. It stops if `rank.py` and the world's metrics differ on any claim, or if a mean differs from the world's `numbers.json`.
- **wren on the reordered list**: `runs/PLAN_reordered_answers.md` (written first), `runs/answers_reordered.py` (GPU; `count` counts again), `runs/answers_reordered.json`.
- **Checks**: `check_numbers.py` (the text against the runs), `check_page.mjs <shots folder>` (steps, autoplay, the five swaps, the switch, three widths, reduced motion).
- **Which claims are counted**: said beside every number; from section 7 on the 188 test claims with evidence. Advanced gives the 300 too.

## 2026-12-23, first build
- **Fresh claims**: two pairs that seemed to change places on the test claims were written down (`runs/PLAN_fresh_claims.md`) before they were tried on 320 training claims. Neither repeated. The pair of section 8 was found by looking at 45 pairs; it could not be repeated on fresh claims without new reranking runs, and the page says how it was found. Its cause (a reordered hundred is the same hundred) holds for every claim.
- **The hole**: 5487448 is marked for no claim of the set. The page supposes a mark; no person judged it.
- **Ledger**: units of the old root page (its sections on measuring, the two recalls, reading MTEB), of the retrieval pipeline (sections 9 and 10) and of the embedding models page (MTEB, the protocol). Units marked fat are not dropped: each note names the lesson they wait for.
- **Not carried over**: "no retrieval change can buy more than 10 answers" (wrong: retrieval changes the answers in more ways than by the first three hits); bge-small against Qwen3 on SciFact is "cannot tell", not a difference.
- **Older runs** (October 2026, other machine) stand in A5, A8 and are called that.

## Review

### 2026-12-23 and 24, round 1 (cold read, checker, expert)
- **Section 10**: wren was run on the reordered list's first three (the plan came first; one run, no second setting). Right of the 188: BM25 125, joined 133, reordered 141; of the 300: 212, 217, 223. A first attempt ran out of GPU memory at 816 of 1,200 prompts and saved nothing; the second used the same batches with PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True. Answered again, BM25's and the marked abstracts' verdicts were all the same, MiniLM's differ on 3 of 300.
- **Section 10, the reason**: none is given. 3 of the 17 claims won over BM25 got a marked abstract only through the reordering; 9 had one with both lists, 5 with neither.
- **Ranges**: the plain ones are printed; all conclusions were tried with claims that share an abstract drawn together (`answers_reordered.json`, `out.json`), and none changes. MiniLM against BM25 on the 188 is then barely clear (A5).
- **Section 7**: the 300 are no longer called another set; the reason for redrawing uses lesson 0's bag. **Section 8**: the aside gives the 6 of 45 pairs and the 112 claims instead of "its reason does not depend on luck". **Section 9**: "close to the claim", and the doubt about the mark stands in the text.
- **Advanced**: ties as trec_eval breaks them (A10), both leaderboards of Craswell and others (A3), linked and pooled claims (A5).
- **Not looked into**: why the 112 are harder for BM25; the text says so.

### 2026-12-24, round 2 (cold read, checker, expert)
- **Section 10** is shorter: recall@3 and the right answers in the table, the conflict of joined against BM25 faced in the text, one piece of advice (recall@3 narrows the choice, the answers decide); after round 3 the 300 and the comparisons with joined are in the aside, and lesson 0's 150 is explained before the table. **Section 7** says what the draws have to do with zero. **Section 4** calls the logarithm a convention. **Section 9** says that holes could move section 7's result too.
- **Not said on the page**: why SciFact claims cite abstracts without evidence; the world's README gives no reason. File names stay in the notes under a section, as in lessons 0 and 1.

### 2026-12-24, rounds 3 and 4
- Section 10's aside holds the 300, the claims won, joined and the checks. Counted but left off the page (`runs/answers_reordered.json`): right by label (supported 96, 101, 107 of 124; contradicted 29, 32, 34 of 64, for BM25, joined, reordered); "Unable" on the 188 (42, 35, 29); reordered minus BM25 on the 112, -4.5 of 100 (-10.4 to 1.0), cannot tell. nDCG@10, hit@1, precision@3, MRR@10 and recall@10 order the three lists as wren's answers do; three lists cannot show which number predicts answers best.
