# src: Mutual information and contrastive bounds (lesson 15)

Ids `mi-` (Reading), `ma-`, `it-`, `stg-mi` (Advanced, from lesson 14's page), shared classes `pz-`, storage key `mutinf-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in `30_tab_adv_b` to `d` and the Further reading tab (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, CPU, seconds; needs the course's prepared stories) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_mi_data.js`. `stories.py` gives the pairs of words. `recompute.py` (standard library) writes `inputs/numbers.json` for the Advanced tab.
- **Checks**: `python -B src/check_numbers.py` (every chain of arithmetic, the numbers, the claims, the printed code rerun); `node src/check_js.mjs`; `node src/check_stages.mjs [shots dir]` (nine steppers); `node src/check_adv_stages.mjs <shots dir>` (the 3D stage, the InfoNCE chart).

## Built as lesson 15 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 9 closed (31 before the first review); Advanced 9 plus 1; Further reading 2. Nine ideas and a build, one figure each. The aim was 31 to 33 for a first draft.
- **Advanced** holds lesson 14's A8 as A1, A9 as A2 and the mutual-information half of A11 as A3, with the same anchors. Lesson 14 still has them until this page is published.
- **Ledger**: 116 units: core 5, depth 104, fat 7, problems 0 (`make_ledger.py` with `rekey.json`, from lesson 14's ledger, ids kept).
- **Choices**: bits in sections 1 to 5, nats from section 6 on. The sensors are described by the size of their error, not by a correlation of 0.99999, and their 5.41 nats come from "223.6 times narrower". Section 6's game is sat against dog, so that 0.405 does not mean two things. The proof of the bound is a closed aside; the main line gives three reasons.
- **2.72 and 5.23, not 2.73 and 5.20**: the older values (course plan, lesson 14, A2's chart) come from one seeded run of 2,048 games. Averages over 200 runs (60 at 1,024) are 2.716 and 5.232. A2 says so beside its chart.
- **After round 1 of the review** (2026-12-22): section 7 gives the bound's reason as an exact split (what the list alone tells + what the place tells = 0.0425; `list_alone` in `compute.py`), which also explains why more candidates tighten it; section 8 says why a surprise may be taken of a density and why only the average of the ln is ln 223.6, and that 224 candidates give 4.76 and 4,096 give 5.36; the stories are "at least about 1.75, probably a little below 1.88", never an interval; 20 moments are 0.149 bits by exact enumeration (a simulation had given 0.150); A3 separates the limit by batch size from the limit by number of samples.
- **Conditions of the bound that the page states**: average over fresh pairs, strangers drawn independently from the ordinary distribution, no chosen hard ones.
- **After round 2** (2026-12-22): section 7 works the split on the page: the splitting rule, a table of the six possible lists in 32nds (sum 0.0212; `six_lists` in `compute.py`), then 0.0425 - 0.0212 = 0.0213. Section 8's figure opens with the two bells (narrow one drawn 8 times narrower, not 223.6), the 1/2 nat is in a closed aside, and the shortfall at 224 has its reason: a stranger near the first reading in about 3 of 4 games (`sensor.near`). Build it's third block gives its message first; the cell counts are gone; pairs redrawn from the counted table add 0.02 (`redrawn_adds`). "Hear" is used only for the next word.
- **After round 3** (2026-12-22): section 7 asks one question in one direction (what the word before tells about the list, then about the place) and shows the saving as 0.6931 - 0.6718; the six lists are in a closed aside. Section 8 compares each reading with the peak of its own bell. Build it gives random parts of the stories (1 million pairs 1.94, 2 million 1.90, all 1.88; `stories.parts`; contiguous halves give 1.905 and 1.906) in place of redrawn pairs, which understate the error because they never contain a pair the table has not seen. The number of different pairs, real against shuffled, is `stories.kinds`; unlinked sets of 20 that show 0.149 or more, `twenty_unlinked`.
- **After round 4** (2026-12-22): section 1 has the pair rule (1 + 1.5 = 2.5 bits) in the main line; section 7 writes it without and with the word before and subtracts (`split` in `compute.py`; the list there is the shuffled one, order kept, because "the place" needs an order: with the order ignored the place would cost ln 2 in both rows). The list keeps about 1/N of the whole for a weak link. Section 8 averages over all pairs of readings.
- **After round 5** (2026-12-22): the entropy table of round 4 is gone from section 7 (its first two rows had no source for a newcomer). The argument is now one game of section 6 and section 5's rule: list and place are made from the partner and dice, the list part and the place part add up, the game pays for the place. The proof in letters has the same five steps. Hard strangers: picked by the partner they break step 3 (the list gives the place away), picked by the word before they break step 1. A is the next word and B the word before in sections 1 to 3; section 7 names them Y and X.
- **Final polish after round 6** (2026-12-22): section 7 shows the subtraction as a small table, with `w` for what the list costs without the word before; the stranger is drawn without looking at the partner, which is why the list alone does not help. Section 8 ties the ceiling to the split: the place pays for at most ln N, the rest (5.41 - 2.72 = 2.69 nats at 16 candidates) stays in the list. Section 3 closes the loop to H(A) - H(A | B). Build it calls the two columns `prev` and `nxt`.

### Review rounds and scores (records in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 |
|---|---|---|---|---|---|---|
| Opening | 4 | |  |  |  |  |
| 1 Conditional entropy | 5 | |  |  | 5 |  |
| 2 Mutual information | 4 | 5 |  |  |  |  |
| 3 Mutual information as a KL | 4 | 4 |  |  |  | 4.5 |
| 4 Correlation | 5 | |  |  |  |  |
| 5 Data processing inequality | 4 | |  |  |  |  |
| 6 InfoNCE | 4 | 4 | 4 |  |  |  |
| 7 The contrastive bound | 3 | 3 (the bound 4, the "why" 2) | 3 | 3.5 | 3 (the claim and table 4 to 5, the argument 2 to 3) | 3.5 (the claim and table 4.5, the argument 3) |
| 8 The ln N ceiling | 3 | 3 (the ceiling 5, the 5.41 2 to 3) | 3 (the ceiling 5, the 5.41 2) | 4 |  |  |
| 9 Plug-in bias | 5 | 4 | 4 |  |  |  |
| Build it | 4 | 4 (third block 3) | 3 (last output 2 to 3) | 4 |  |  |
| Summary | 5 | 5 |  |  |  |  |
| Interview | 4 | |  |  |  |  |

Rounds 2 to 6 scored only the sections that had changed. The final polish after round 6 has not been scored. Expert: one error in round 2 (Further reading, item 4) and one weak argument in round 3 (the redraw in Build it), both corrected; in round 4 two brackets that called a rule "chance", corrected. In round 5 the 1/N rule was too general (weak links only), corrected. In round 6 one incomplete reason (why the list alone does not give the place away), corrected. No wrong number in rounds 2 to 6.
