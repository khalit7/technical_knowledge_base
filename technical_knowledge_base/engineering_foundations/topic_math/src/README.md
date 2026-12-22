# Source of "Topic: math"

## Rebuilt as lesson 0 (2026-12-16 course), 2026-12-22
The current state; the sections after "Length" record the page before. On 2026-12-22, when lesson 22 (`../the_map_and_how_to_read_a_paper/`) was published, the Advanced tab, the Notation decoder and the Gradient lab left for it, with `notation/`, `grad/` and their checks. An old address (`#t-notation`, `#t-grad`, `#rd-*`) opens the lesson (`parts/99_js_tabs.js`); the line under the title says where they are.

**Build and check**
- `bash build.sh` writes `../index.html`. It first runs `node lesson0/make_static.mjs`, which writes the strip (`parts/11_strip.html`) and the course map (`parts/20_read_k_map.html`) from `world/world_draw.js`. Page ids are in `LINKS`, header times in `TIMES` there: when a lesson's header time changes, change it there and rebuild.
- `lesson0/l0_numbers.py` (CPU, NumPy) writes `lesson0/l0.json` and `parts/22_js_m0_data.js`; `lesson0/numpy_step.py` and `torch_step.py` with their `.out` files are put on the page by the build (`@@file@@`).
- `python lesson0/check_lesson.py` (from `src/`, an environment with NumPy and PyTorch): code and output on the page are the files, the scripts still print them, every decimal of the Reading tab is known.
- `node check_stages.mjs <shots dir>` (from `src/`; the steppers, old addresses, lesson 22's card), `html_utils/term_order.py`, `ledger.py check`, `checkpage.sh`, `verify_layout.mjs` (its only messages are the AI buddy's `kb_index.json`, which a `file://` page cannot load; every page has them).

**Tabs and parts**
| Tab | Parts |
|---|---|
| Reading `t-read` | `20_read_a` (styles, opening), `b` (1 Scores, 2 Softmax), `c` (3 The loss, 4 The gradient), `d` (5 The update, 6 code, 7 real size), `e` (8 the seven parts, summary, interview questions, map heading), `k_map` (generated), `m` (where the earlier pages went); figures `23_js_m0.js` |
| Further reading `t-more` | `39_tab_more`: this lesson's sources, the last page of the course, the lessons that grew out of the earlier pages, a reading path, related pages, primary sources |

**Corrected in the old text**: the step limit 2/lambda_max does not bind on this one example (every larger step lowers its loss); 100 sentences find a 0.1-nat gain 52% of the time, 80% takes 197; the InfoNCE bound is about the average loss, one draw certifies nothing; 0.789 nats is 1.138 bits.

**Retired**: the 3D hero and its scripts (`22_js_rd_one`, `25_js_s3`, `26_js_sc_one`; in git history). Its nine steps are the Reading's sections 1 to 5 and the step table, now lesson 22, A1.

**Length** (230 words a minute, `html_utils/audit_pages.mjs`)
| Tab | Before | As lesson 0 | Now, without the three tabs |
|---|---|---|---|
| Reading | 14.6 + 4.4 closed | 23.3 + 6.2 closed | 23.5 + 5.6 closed |
| Advanced | none | 10.7 + 4.5 closed | on lesson 22 |
| Notation decoder | 42.1 + 0.5 | 42.3 + 0.5 | on lesson 22 |
| Gradient lab | 19.7 | 20.1 | on lesson 22 |
| Further reading | 7.9 | 8.7 | 9.2 |

Why 23 minutes is right: about three of them are the course map, which is for coming back to; the rest teaches five ideas from multiplication and addition, where the old page assumed them.

**Review round 1 (2026-12-22, newcomer read plus expert check; 25 items)**: section 4 works the slope rule in full on sat's cat weight (count 2) before stating it; section 7's mechanism is four numbered lines with the weight count (2,000 x 32 + 128 x 128 + 2,000 x 128) and says the q - y rule holds for the last table only; powers that are not whole numbers get a sentence and a pointer to lesson 1; the opening lists the seven parts with a question each; the formulas moved into the summary's closed aside, and captions that repeated the text were cut, to stay at 23 minutes. Advanced: conditions added (finite variance, fixed variance, local minimum, paired differences), "about 8 in size", two swapped labels in section 3. Further reading: Calculus before Matrix calculus.

**Review (2026-12-22)**, two rounds; raw reports in `review/2026-12-22_*`.

| Section (score out of 5) | Round 1 | Round 2 |
|---|---|---|
| Opening | 5 | 5 |
| 1 Scores | 5 | 5 |
| 2 Softmax | 4 | 4 |
| 3 The loss | 4 | 5 |
| 4 The gradient | 3 | 4 |
| 5 The update | 4 | 5 |
| 6 Code | 5 | 5 |
| 7 At a useful size | 3 | 4 |
| 8 The parts | 4 | 4 |
| Summary, interview, map | 4 | 5, 4, not scored |

Expert: 3 errors in round 1 (fixed), none in round 2. After round 2 a last polish: cat's score is nudged like sat's; the two kinds of slope are told apart; the ratio is shown on probabilities; relu and the word-frequency baseline each get their reason; nan or infinity in part 6; what `nn.Linear(2, 3)` stores. No round followed this polish.

What round 2 still listed, and where it stands:
- LOST AT, `nn.Linear(2, 3, bias=False)` (1), the ratio (2), ln turned round (3 check), cat's and dog's slopes (4; dog's nudge stays in the aside), 1.330 (5), relu and the baseline (7), `nan` (8), scores against weights (interview): answered in place by the polish. The other new weights of section 5 (-0.049, 0.976) are in its figure.
- 1: would counting "sat" help, why random starting weights: left, the first is a modelling choice, the second is owned by Normalisation and initialisation. A bias in real models: left, a detail of the layer. W x as a new kind of multiplication: lesson 3.
- 2: why e, other ways to make scores positive: the aside and lessons 1 and 4. Why draw at random and not take the likeliest: lesson 19.
- 3: does the split among the wrong words matter: not to this loss, as "it looks at one thing" says. A good value in practice: section 7. What goes wrong with probabilities as input: the interview answer.
- 4: why q - y: lesson 4. Why 0.001, and would 0.1 do: the aside (the slope changes along the way); lesson 4's finite differences. Which curve the figure shows: its title and axes, which a text-only reader does not see. Models with more tables: section 7.
- 5: how to choose a step, what goes wrong with a big one: lesson 10, by the course plan. Why not reuse the slopes: the aside.
- 6: how PyTorch finds the slopes: lesson 5. Forgetting `zero_grad`: lesson 5's gradient bugs.
- 7: is 2.950 good, what would a larger model get: 7.601 and 5.404 are the comparison; how low is lesson 14; no larger model was run. Why six passes, when to stop, why average the slopes: left, lesson 16 treats the average of a batch. Why 32 and 128: a choice of size, left.
- 8: when does a roll of the dice sit inside training: lesson 19. How a loss can be lucky: lessons 16 and 17.
- Opening and map: what of Part 1 is learned here (its paragraph says a quick walk, the rest later); the length of the whole path is left until the lessons are built and have times.

**Ledger**: 2,054 units: core 856, depth 208 (moved to Advanced), owned 910, fat 80, problems 0. Two units became fat: the old child list's heading and its reading order, both replaced by the course map.

Root of the topic (storage key `math-tab`). Built October 2026 as a from-zero course for a rusty reader; rebuilt on 2026-10-24 at the topic close, after its eight children were rebuilt to the teaching contract (`.claude/skills/explainer-page/teaching/teaching-contract.md`). Editing only, no new runs.

## Build and check
- `sh build.sh` writes `../index.html` from `parts/` (LaTeX to MathML by `html_utils/tex2mathml.mjs`).
- `sh html_utils/checkpage.sh <this page>`: tabs 4, emdash 0, errbox 1, clipped 0, fail=0.
- `python3 html_utils/ledger.py check <this page>`: problems 0.
- `node src/grad/check_js.mjs` (Gradient lab maths against `src/grad/expected.json`): 50 of 50 match.
- `node src/notation/check_page.mjs <shotdir>` (from `src/notation/`): problems 0.
- `python3 src/read/check_numbers.py` (from `src/read/`): every decimal in the Reading tab is in `numbers.json` (made by `uv run --no-project --with numpy --with sympy python recompute.py`; four values added for the rebuilt Reading: 1.443, 10.82, 4.4, 88.72).
- Retired with their tab or animations: `src/read/test_read.mjs` (stepped the old Reading animations; no longer in the tree), `src/drill/check_drill.mjs` and `recompute.py` (the drills, kept for provenance). Their parts were deleted on 2026-10-24 (commit c5a2e986d, in git history); no `retired/parts/` folder was kept.

## Tabs and parts
| Tab | Parts | Decision on 2026-10-24, and why |
|---|---|---|
| Reading `t-read` | `20_read.html` (CSS, nav, the idea in one screen: core sentence, hero, running example, new terms), `20_read_a` (1 the map), `20_read_b` (2 one training step with every number), `20_read_c` (3 the same object in different hats), `20_read_d` (4 which area to reach for), `20_read_e` (5 how to read an equation), `20_read_f` (6 child cards, closed glossary), `20_read_z`; JS `21_js_rd_common.js` (the skill template: never autoplays), `22_js_rd_one.js` (the tiny model and the hero) | **Rebuilt as a map** (below). |
| Notation decoder `t-notation` | `31_tab_notation.html` (generated by `src/notation/render_tab.py` from `equations.json`), `31_js_nd.js` | **Kept.** Fourteen landmark equations from attention to GRPO, decoded symbol by symbol: a tool that spans every child, and children link to it (Matrix calculus, Probability, Variational inference). Its two links to removed Reading content now point to Probability section 7 and to Reading section 5. |
| Gradient lab `t-grad` | `32_*` | **Kept as practice.** It spans the children (loss gradients, backprop, curvature, Bernoulli curvature, overflow, gradient bugs) on the tiny model. Each panel now opens with "Taught on" naming the owner: panel 2 links Matrix calculus section 5, which derives this same two-layer network by hand; panel 5 links Numerical computing section 7. |
| Practice drills `t-drill` | `33_*` deleted on 2026-10-24 (in git history) | **Retired.** 59 quiz problems with answer checking, progress tracking and 14 flashcards: the contract rules out quizzes and flashcards, and each problem exercised one child's concept. Every unit is `owned:` by the child that teaches the concept (key found there) or kept on the root; the two results no child carried (birthday collisions, the coupon collector) were moved first into a closed block in Probability section 3, and the Jensen/ELBO two-valued example is now worked inline in Variational inference section 3. |
| Further reading `t-more` | `39_tab_more.html` | Kept; tab list, child cards and every quoted time updated to the targets' headers. |

## What changed in the Reading tab
The old Reading was a 29-minute course from zero (vectors to statistics), re-teaching every child with its own animations (matrix-vector, softmax, slope, one step, learning-rate limit, noise). Now:
- **Top**: the core sentence; the hero is the training step as seven boxes, each one area of maths with the tiny model's value and a link to the owning child's section, plus two bands (floating point under every box, variational inference where they meet); the running example every child uses; six new terms.
- **1 The map**: fourteen parts of ML against the maths, the one object to know, the owning child and section, and where it is applied outside the topic.
- **2 One training step**: each move's number, what it teaches and where it is explained (score, bet, pay, gradient, step with the 2/λmax limit, error bar, overflow).
- **3 Many hats**: cross-entropy four ways and curvature three ways (kept: only visible across children), the Fisher/Gauss-Newton correction closed.
- **4 Which area**: symptom to area to owner.
- **5 Reading an equation**: the five steps on attention (kept).
- **6 Child cards**: current title, one line, header time; the glossary is a closed reference block with each term linked to its owner.
- Removed: the six from-zero sections and their six animations (`23_` to `28_js_*`, deleted on 2026-10-24, in git history); their units are `owned:` by the children.

## Length judgement
| | Before (audit 2026-10-23) | After |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 46 min | 16 min |
| Reading, closed details | 6 min | 6 min (mostly the glossary) |
| Notation decoder | 59 min | 59 min |
| Gradient lab | 27 min | 28 min (owner lines) |
| Practice drills | 105 min | retired |
| Further reading | 8 min | 8 min |
| Visuals drawn in Reading | 7 (hero and six animations) | 1 (hero map); the comparisons are tables |

Why 16 minutes is right: the core is the map (one table), the tiny model's step with each number's owner, the two cross-child identities, the diagnosis table, the equation habit and the child cards. Everything that explains one area is on its child. The MathML caveat of the children (formula tokens counted twice) matters little here: few formulas remain.

## Knowledge ledger (`ledger.json`)
2054 units drafted by `ledger.py init` from the page before the rebuild (Reading 413, Notation 524, Gradient lab 122, Practice drills 901, Further reading 91, header 3): core 1067 (unchanged tabs keep their own text as key), owned 909 (Calculus and optimisation 195, Probability 177, Linear algebra 150, Information theory 145, Statistics 121, Matrix calculus 69, Variational inference 20, Evaluation metrics 15, Optimisers 10, Numerical computing 5, Loss functions 1, Eval statistics 1), fat 78, problems 0. Fat is only navigation, wind-ups, question stems, "in plain words" restatements, widget and drill instructions, and stale times, each with a `note`. Drill units carry the concept's key at the owner (a note names the drill); they are exercises on concepts the owner teaches.

## Children touched at the close
Stale references fixed in their `src/parts` (old root sections and times, the retired Practice drills tab, sibling section numbers and tab names, every quoted reading time); Probability gained the closed counting block (its header became 42 + 31). See the close report for the list.

## 2026-11-06: split layout, a 3D hero (renderer v2), explained and autoplaying animations (layout rollout)
Method: `.claude/skills/explainer-page/orchestration/briefs/rebuild-page.md`, after the eight children were rebuilt. Copied unchanged from the templates: `parts/02_split.html` (in `build.sh` after `01_head.html`), `parts/25_js_s3.js`, `parts/21_js_rd_common.js`, `parts/05z_errbox.js.html`, `parts/99_js_tabs.js` (key `math-tab`).

**Reading.** *The idea in one screen* is a split with the hero stage `stg-one` (`26_js_sc_one.js`, replacing the 2D seven-box SVG): one training step of the tiny model, forward along the front row and backward along the row behind, each child's concept pinned where it acts, in nine steps (input and the glass plate W; scores; the bet; the loss in nats against ln 3; p − y; the rank-1 outer product behind the plate; the step at η = 0.1 under 2/λmax with p(sat) 0.090 to 0.170 and the loss 2.408 to 1.773; the held-out error bar ±1.96 × 0.5/√100 = ±0.098; a float32 slab under everything). Every value comes from `RDM` (`22_js_rd_one.js`, now only the model, plus λmax by power iteration); the 0.098 was added to `read/recompute.py` and `numbers.json`. The step list `sx-one` carries what the old boxes' labels and links said, each item linking the owning child's section. The running example sits in the left column above the list; "You need" and new terms are full width below. Sections 1 to 6 keep their numbers (children cite "section 2" and "section 3"); all are full width (tables, cards and a worked equation: no visual invented). Child cards now read "Child page, about N min, plus M in closed details." from each child's header on 2026-11-06 (46 + 13, 32 + 22, 33 + 16, 35 + 6, 32 + 11, 38 + 8, 41 + 9, 23 + 18), so `check_times.py` can judge them (it skips a time after "Reading:").

**Notation decoder.** The attention animation is a split (card right, sticky; step list left). Its 13 frames are grouped into seven explained stretches (rollout rule 3a): a stretch with three rows plays them in turn when reached going forward and shows its last frame when jumped to. Two step lists, `sx-nd-s` (scaled) and `sx-nd-u` (unscaled), swap with the mode toggle (`RD.anim` `reset(n, list)`); the per-step caption `nd-an-cap` was removed. `render_tab.py` writes the new markup; `check_page.mjs` reads the marked list item instead of the caption; `recompute.py` checks every weight and output row written in both lists.

**Gradient lab.** Panels 1 to 5 are splits (notes and derivations left, the card right, sticky); panel 6 (bug cards) stays full width. Panel 2's backprop tape and panel 3's optimiser path are widgets (rule 3b): they never play by themselves and open on their last frame; the walk itself is owned by Matrix calculus and backprop's section 5 stage, and the step limit by Calculus and optimisation's Fig. 4 (section 4), which both panels now name. Panel 3's re-teaching of 1 − ηλ became one orienting sentence and the link.

**Length** (230 words a minute, `html_utils/audit_pages.mjs`): Reading 12.9 core + 4.4 closed before, 14.5 + 4.4 after (the hero's step list is text where the SVG's labels were not counted); Notation decoder 41.3 to 42.6 (the step lists); Gradient lab 19.5 to 19.7; Further reading 7.7 unchanged. Header: 14 min, plus 4. Still a map: the step list names each number's owner and the depth stays on the children.

**Ledger**: 2054 units, core 1066, owned 910, fat 78, problems 0. Re-keyed 1024 and 1026 to the condensed panel 3 text; 1027 (the three ηλ regimes) is now `owned:` Calculus and optimisation (key "above 2 it flips and grows").

**Checks (2026-11-06)**: `sh html_utils/checkpage.sh`: tabs 4, emdash 0, errbox 1, clipped 0, fail=0; `node src/check_stages.mjs` (new: hero and attention animation autoplay on view, one list item per step, last step, flows stop off screen, nothing moves under reduced motion; the two lab widgets never play and open on their last frame; splits two columns at 1400 in three tabs): 0 problems; `node src/grad/check_js.mjs`: 50 of 50 match; `node src/notation/check_page.mjs` then `python3 src/notation/recompute.py`: 0 problems, 270 checks 0 mismatches; `python3 src/read/check_numbers.py`: 0 not in numbers.json; `check_times.py --page` (read only): 0 stale quotes.
