# How this page is built

## Rebuilt as lesson 12 (2026-12-16 course), written 2026-12-22
A new page: lesson 12 of the LLM architecture course, **Opening up a trained model: following one fact through every part**. Reading tab `20_read_a` to `20_read_d` (div `t-read`, ids `ou-*`), Advanced `30_tab_adv_a.html` (div `t-adv`, sections A1 to A6, tables drawn by `24_js_l12_adv.js`), Further reading `39_tab_more.html` (`t-more`). Head, split, error box, `21_js_rd_common.js` and `99_js_tabs.js` (storage key `ou-tab`) are copied from lesson 3. Figures `23_js_l12.js`; data `22_js_l12_data.js` and every number in the prose (`@@key@@`, filled by `build.sh`) from `lesson12/make_l12_data.py`, which reads `lesson12/out/` and, when present, the full guest output in the course's scratch folder (`l12/guest_patch.json`; its condensed form `lesson12/out/guest_summary.json` is in the repo, so the page rebuilds without it). Plan `lesson_plan.md`; terms `terms.json` (term_order: 0 problems); visuals `viz_ideas.md`. Build with `bash src/build.sh`.

**What was written, and why.** The course plan asks how to study a whole trained model and what the parts do together on one fact. The lesson teaches the method once (read, change, compare) on one fact in the guest, "The Eiffel Tower is located in the city of": the logit lens at every block (section 1), activation patching by hand on lesson 0's toy and then on the guest (section 2), the control (a third fact, the measure, the corruption, random heads; section 3), the whole-model map by token role over 37 facts compared with lessons 3 and 4 (section 4), superposition on a 5-in-2 toy (section 5), sparse autoencoders by hand with the untrained-toy control (section 6), attribution graphs cited, not reproduced (section 7). Ends with pointers to the birthday_neurons and neural_networks_already_clean articles.

**Course plan questions, where answered.** How to study a whole model: sections 1 to 3 and the summary. What the parts do together on one fact: section 4 and the summary. Insights used: E3 (detokenization, section 4: the name's last piece carries the fact only from block 3), F4 (the relay: late half confirmed with the blocks named, 18 to 22; early half not attributable to any single feed-forward layer), R2 (the window inflation, section 3 aside), F3 (Hase, section 4 aside), S1 and S2 (superposition, polysemantic units, section 5), S3 to S5 (autoencoders and their random baselines, attribution graphs, sections 6 and 7), D1 (copying through training: in wren it came gradually, not suddenly; section 4 aside, A5). Each was checked; what did not hold for us (D1's sudden switch) is printed as measured.

**Length.** A new page, so no before. Reading 25 min plus 6 in closed asides (about 5,800 words in the main line, 9 visuals); Advanced 2 min of prose plus tables; Further reading short. The brief asked for about 30 minutes and at most seven sections: seven sections, about 31 minutes with the asides.

**Ledger.** 372 units: core 326, depth 46, fat 0 (a new page; init and labelled the same day). `ledger.py check`: 0 problems.

**What went to Advanced.** A1 every patching map by token role (stream, control, noise, single and windowed feed-forward and attention layers); A2 the 48 facts, their pairs, controls and the 9 dropped; A3 the ten strongest heads alone; A4 the toy runs per seed; A5 wren's copying gain per seed; A6 how to reproduce and what was not run.

**Scripts** (`lesson12/`; outputs `lesson12/out/`; large files in the course's scratch folder outside the repo, `l12/`):
- `inputs/facts.json` (48 landmark prompts and the pairing rule, written before any run).
- `guest_patch.py` (Qwen2.5-0.5B-Instruct, fixed revision, 32-bit, eager attention, card 1 under the gpu1 lock: the lens, symmetric replacement maps of the stream and of single and windowed feed-forward and attention outputs, by probability and logit difference, the third-fact control, Gaussian noise with 10 draws, single heads at the last token, then top-k heads chosen leave-one-out against 10 random sets; 167 s for all facts).
- `toy.py` (lesson 0's toy, clean "dog bone the" against corrupted "dog dog the": every toy number).
- `superposition.py` (CPU, 43 s: the 5-in-2 toy at four rates of absence, 3 seeds; a top-1 sparse autoencoder on 5 trained and 5 untrained toys).
- `train_wren_copy.py` (lesson 2's training loop, copied, plus the copying probe through training; 3 seeds, about 28 s of training each on card 1), `runs.sh` (the card-1 holds, each under 10 minutes, waiting its turn).
- `make_l12_data.py` (condenses, writes the data part and `out/prose.json`).

**Decisions made after looking, disclosed on the page.** The logit difference was planned as the main measure; the third-fact control showed it rises when the corrupted answer is merely removed, so the page leads with the probability of the answer and teaches the logit difference's blind spot (section 3). The first sparse autoencoder (an L1 penalty) did not find the toy's directions; it was replaced by a top-1 autoencoder started from data points, and its two failures out of five are reported. The " el" column, not planned, is reported beside "iff".

**Not run.** Noising (the reverse direction), path patching, a probe on the guest, an autoencoder on the guest, a transcoder or attribution graph.

## What should move here from the course root (do not edit the root from this page)
The root (lesson 0) has a tab **Inside a real model** (`34_tab_inside_a` to `d`, data `34_js_in_*.js`, scripts `src/inside/`). This lesson now teaches its method. Suggested, for the lead:
- **The logit lens** (34_tab_inside_d, second h2): taught here in section 1 on the guest with the median over 39 facts; the root's version can shrink to a pointer.
- **Induction heads** (34_tab_inside_c, with the Pythia-70M checkpoints and "forgets how to copy random tokens late in training"): belongs with lesson 2 (copying heads) and this lesson's A5 (copying through training); keep the Pythia figure, link here for D1.
- **Attention maps** (34_tab_inside_b) and **Where the attention weights come from** (34_tab_inside_a): lesson 2's subject.
- **Attention sinks** and **Massive activations and the growing residual stream** (34_tab_inside_c, d): lesson 4's subject.
- **Common mistakes, drills and interview questions** (34_tab_inside_d): could split between lessons 2, 4 and this one.
Until then this page's A6 links to the root's tab by name.

## Review round 1 (2026-12-22)
Cold read scores: opening 5, s1 4, s2 4, s3 3, s4 4, s5 4, s6 4 (toy) / 3 (real models), s7 3. Every item was checked before applying it. The new numbers come from `lesson12/make_l12_data.py` (now with a `per_fact` table condensed from the guest output) and from `lesson12/check_code.py`, which runs both of the page's code snippets as printed, on CPU (lens ranks as printed, P(Paris) 0.544; "iff" after block 8, 0.7655), and prints the top five tokens of the three runs.
- Expert errors fixed:
  - The feed-forward claim is now "on average" (at most 0.08 at any token and block). Per fact, one layer's write brings back more than 0.3 in 9 facts (blocks 1 to 20) and more than 0.5 in 6 (all blocks), 4 of them at block 1; this is now a sentence in section 4, the definition box, "So far" and the summary.
  - The probability control is now "on average": Atomium 0.33, Sagrada Familia 0.16.
  - Heads: ranking found the six; only a threshold would miss them.
  - The neighbours check now says they come back too large, at 1.38 each with no leaks (recomputed).
  - Both code snippets were rewritten and run on transformers 5.27.1. Patching records the un-normed stream with hooks, and a block returns one tensor. The lens stops at block 23.
  - Attribution graphs: latents travel between tokens through frozen attention, and what is left out is why attention looks where it does. The definition now names cross-layer transcoders and says what an edge is. The 50% is for the 18-layer test model.
- Expert's SHOULD items done:
  - The 0.86 and 0.36 windows are named (blocks 3 to 17).
  - Dubai: 0.21 at the Burj's second piece and 0.86 at the last token after block 23.
  - Meng's mid-depth feed-forward finding is visible in the guest only in windows.
  - Heap: "often score similarly".
  - The five trained autoencoder runs use three toys.
- Cold read and checker items done:
  - "The measure" is rebuilt on the toy's scores: taking "dog" alone to 0 gives a share of 0.34. The probability's squeeze is shown with 0.00003 to 0.00001, which moves the logit difference by 1.10 (share 0.045).
  - Symmetric token replacement is defined. The text says 37 of 39 facts, and why prompts must have the same length. 336 heads = 24 x 14.
  - Overshoot is explained with the measured blanks: the clean run gives 0.18 to "____"-like tokens, the patched run 0.05; the cause was not found, and the page says so.
  - Section 2 now explains why " Tower" brings back 0 for the Eiffel Tower. Of 22 names that end in a word for the kind of place, that word brings back under 0.3 in 17, and an earlier piece carries the fact in 10 of those.
  - Section 1: the lens's 39 facts are pointed to A2; lesson 0's translator is defined; `ids` and `paris` are in the code; block 12's bad rank is the nonsense stretch, not a push away.
  - The toy's stream after attention is labelled.
  - Section 4's definition box now says "from block 3", and "0.000 in every block".
  - Real autoencoders: Golden Gate = section 3's "it matters" level. Readability scoring, random baselines and AxBench are explained in a closed aside.
  - The summary no longer says attribution graphs find structure in untrained models.
  - The opening says why Rome.
- Moved to keep the main line shorter:
  - Both code blocks went into closed asides.
  - The lessons 3 and 4 comparison went into the aside "How this fits lessons 3 and 4".
  - The wren aside and its figure moved to Advanced A5, in a split layout.
  - "The corruption" is shortened, and a few glossary entries and clauses are trimmed.
- Main line: 5,834 words before, 5,818 after (25 min); closed asides 6 to 7 min.
- Ledger: 372 units (core 322, depth 46, fat 4: one redundant sentence, one cut clause, and two corrected errors), 0 problems. Term order: 24 terms, 0 problems. checkpage fail=0. verify_layout: 0 problems.

## Review round 2 (2026-12-22)
Cold read scores: opening 5, s1 4, s2 4, s3 3, s4 3, s5 4, s6 4, s7 2, summary 5. Every item was checked before applying it. The per-fact checks come from `out/guest_summary.json` (`per_fact`). `check_code.py` now also sums all 31 underscore-only tokens: 0.21 in the clean run against 0.07 in the patched run, which replaces the top-five figures. Ameisen et al.'s methods page was re-read for error nodes.
- Expert errors fixed:
  - The per-fact feed-forward sentence now says block 1's layer seems to recall the city only for the Louvre and the Statue of Liberty. In the Sydney Opera House and Tokyo Tower the name contains the answer. Gateway Arch is block 24 at the last token, and Empire State Building is block 17.
  - "On the name's own tokens" now says in 27 of 37 facts. In 10, no single piece brings back 0.3; the facts are listed in a new closed aside with the counts table. The page says the reason was not tested.
- Measures labelled everywhere:
  - Section 2's map values are said to be probabilities.
  - The formula says that a share above 1 is an overshoot ("iff" is about 1.4).
  - Section 3 gives real against control from the same set: Eiffel, and the 37 facts, at the last token real 1.00 against control 0.51.
  - The ln 3 step is spelled out: a share of -0.045 of the 24.60 gap.
  - The summary table cells are labelled.
- Section 7: the definition is split. Read and write directions, cross-layer, edges, then error nodes, which make the replacement exact on the prompt. The 50% is without error nodes.
- Smaller changes:
  - Section 2: "el" named in the recap; why the toy has no cell after the feed-forward layer.
  - Section 4: averages against Eiffel; block 22's attention reconciled in the check answer ("likely, not measured").
  - Section 5: unit 1690 replaced by lesson 3's "a minority read as one word"; the two claims separated; how 2 numbers scale to 896.
  - Section 6: readability scores defined, the claim that fails named, "about as well".
  - Section 1: the translator pointed to lesson 0's section 6, the tuned lens glossed, "no push away" softened, `b = 21` in the snippet.
  - The window aside says "on average".
- Paid for with asides: the noise details, and the GPT-2 XL comparison (now in the lessons 3 and 4 aside). The toy steps, the heads paragraph, the outcomes and the glossary are shorter.
- Main line: 5,818 words before, 5,899 after (+81; 26 min); closed asides 8 min. Ledger 372 units (core 322, depth 46, fat 4), 0 problems. Term order 0. checkpage fail=0. verify_layout 0.

## Review round 3 (2026-12-22)
Cold read scores: opening 5, s1 4, s2 4, s3 3, s4 4, s5 4, s6 3, s7 3, summary 5. Every item was checked before applying it.
- The new numbers come from:
  - `per_fact` in `out/guest_summary.json`, now with each fact's best share from block 3 on at any piece of the name;
  - `lesson12/dims.py` (new, CPU): random directions in 896 numbers are within 6° of a right angle 99.8% of the time, against 7% in 2 numbers;
  - `check_code.py`, rerun (0.5443, 0.7655, blanks 0.21 and 0.07).
- Lindsey et al.'s biology page was re-read for section 7's example: swapping the Texas latents for California's gives Sacramento. No edge weights are printed there.
- Expert error, fixed with one difference from the brief. From block 3 on, it is 26 of 37 facts. Of those 26, only Tokyo Tower counts just because the name contains the city. Sydney Opera House reaches 0.3 only before block 3, so it is no longer among them. The brief's "two facts" applies to the old count of 27.
  - The threshold (a single piece bringing back a share of at least 0.3) is stated at first use.
  - "one of the name's own pieces" is used throughout: So far, figure title, summary.
  - The 11 facts not carried are named in full in the aside. Seven end in a word for the kind of place, three do not, and Sydney is added from block 3 on.
- s3: "The measure" is split into two labelled steps, each ending in its plain sentence. Step 1 says that with a large control the effect is the difference over it. Zhang and Nanda are introduced. The 37-fact numbers and the Atomium and Sagrada Familia outliers moved to the sources aside.
- s3, heads: their outputs are taken before the output projection. Why they act only together is marked "not tested".
- s7: the Sacramento swap is added. A clause says why fixed attention makes an edge one number. The 18-layer model's "about half" is a separate sentence. The rhyme example moved to the sources.
- s6:
  - A latent's direction and value are defined.
  - "ended with one direction for both".
  - The Golden Gate sentence now says it shows a direction the autoencoder found, not one of the model's units.
  - The toy's loss figures are marked as such.
- Smaller changes:
  - s1: the translator measured the final guess; why the middle ranks are worse was not studied.
  - s2: why " Tower" and the middle words carry nothing.
  - s4: the switch to patching a feed-forward write is marked, and the summary names the Louvre and the Statue of Liberty.
  - s5: the pentagon order round the circle, and the 896-number figure.
  - The ln 3 step's constant is said to be shared within one run.
- To pay for these, the s4 averages and the six feed-forward outliers moved to the sources aside, and so did the overshoot blanks (s2) and the rhyme.
- Main line: 5,899 words before, 5,946 after (+47; 26 min); closed asides 9 min. Ledger 372 units, 0 problems. Term order 24, 0 problems.

## Review round 4 (2026-12-22)
Cold read scores: opening 5, s1 4, s2 4, s3 3, s4 3, s5 4, s6 4, s7 3; the expert found no errors. Every item was checked; all were applied.
- s2 now says what can be patched right after the formula: the stream at one token, one layer's write, or one head's output. It also says the maps show shares of the probability unless labelled otherwise.
- s3 says why the maps use the probability: its control stays near 0, and the logit difference is one button away. It also says where 37 of 39 comes from (two facts have no partner of the same length).
- Two further s2 fixes:
  - Aligned positions: both names are cut into four pieces.
  - Takeover: on Eiffel the last token takes over in blocks 21 and 22 (0.005 after block 20), so So far now says that.
- s3, Burj: the logit-difference share is labelled against section 2's probability, and the real effect is now "roughly" the difference over the control. The six heads get "perhaps they stand in for one another; not tested".
- s7: attention's weights and the norms' scales are taken from the real run and kept fixed (Ameisen et al.), which is why an edge is one number.
- Smaller changes:
  - s1: the translator is unpacked into two sentences (it is in lesson 0's section 6, Reading tab).
  - s5: the bridge from right angles to features.
  - s6: a clause setting this latent apart from lesson 6's, and how a direction is changed in practice.
- Already present from round 3, checked: s4's 6 facts with only 2 that look like recall; the pentagon order; "a random squeeze"; "the input's features".
- s4's "why the last token waits until block 18" was not added: not studied, and the budget did not allow a clause.
- Paid for by:
  - s1's "Read, change, compare" and s3's question, shortened;
  - s5's "How far to trust" and the last piece's late fall in s4, moved to sources asides;
  - s6's real-model paragraph and s7's motivation, condensed.
- Main line: 5,946 words before, 5,988 after (+42; 26 min); closed asides 10 min. Ledger 0 problems (one more unit fat: a sentence merged into the question). Term order 0 problems.

## Review round 5 (2026-12-22)
Cold read scores: opening 5, s1 4, s2 4, s3 3, s4 4, s5 5, s6 4, s7 3. Every item was checked before applying it, and all were applied.
- Expert error fixed (s2): "The guest's maps show the probability of the answer (the Eiffel map) or a share of it (the 37-fact maps), unless they say logit difference". Each caption was checked against it: the toy's map says logit difference, the Eiffel map probability, the role and head figures shares.
- s2: "The other four change nothing". Positions now name the piece ("the name's second piece, 'iff'"), and the code says t is 0-based.
- s3: the measure prose is replaced by a table: real patch, control and difference, in shares of the probability and of the logit difference, for the toy and for "iff".
  - New keys from `make_l12_data.py`: the toy's probability share with "dog" at 0 is 0.35; "iff" has probability share 1.41 against a control of 0.00.
  - The table is followed by "subtract the control: 0.86 − 0.36 = 0.50 (roughly; assumes the effects add)", the ln 3 step and the probability's control on average.
  - Heads: chosen on other facts, which keeps the comparison fair; the 3- and 12-head bars are named.
- s7: one sentence each for a latent's own read and write directions and for the edge (fixed attention weights and norm scales make the path linear). "Cross-layer" moved to the sources aside. Dallas → Texas, then Texas with "capital" → "say Austin".
- s4:
  - The 26 of 37 limit is in the main line beside the claim, separate from the role average.
  - What patching cannot tell (whether "iff" holds the city), and how to check it: a probe with a control.
  - The bold "Removals find what an answer needs, patching what makes it this answer."
  - Why only 2 of the 6 facts count as recall, and what is early about "iff" (0.69 after block 2).
  - Eiffel takes over later than the average, in the step, the caption and section 2's So far.
- Smaller changes:
  - s1: the translator was measured over ordinary stories.
  - s6: the random toy's point, and the slogan is now "Readable is not the same as used" (with the summary table).
  - The last page is named "Reading and choosing a design".
- Main line: 5,988 words before, 6,005 after (+17; 26 min). Ledger 0 problems; term order 0; `check_code.py` unchanged (0.5443, 0.7655).

## Final polish (2026-12-23)

Main line 6,005 to 6,004 words (26 min); closed asides 10 min.

- Section 3, the measure: "iff"'s control is now subtracted within one block (after block 4: 0.86 - 0.29 = 0.57 of the logit difference; 0.19 by block 17); the old 0.50 subtracted the real best (block 4) from the control's best (block 11). The table's guest row is after block 4 in both measures (probability 1.40, 0.00, 1.40). New keys in `make_l12_data.py`: `e_*_b4`, `e_diff_b17`, `t_p_dog0`, `h6_ld_*`, and the mean logit-difference share of every single head (`head_mean_ld` in `out/guest_summary.json`).
- Section 3: a worked toy control (bone kept at 3.88, dog 1.70 to 0, P(bone) 0.796 to 0.859, share 0.35) and why "iff" overshoots on the probability only (the 24.60 gap). The ln 3 example moved to a closed aside; the 3- and 12-head numbers moved to the section's sources.
- Section 3, heads: "perhaps they stand in for one another" replaced by the measured reason: in the logit difference the six chosen heads bring back 0.04 to 0.25 each (0.66 added up), against at most 0.03 each in the probability.
- Section 4: the slogan carries its count (26 of 37); averages by role reach about 0.35 because the piece differs by fact; the kind-of-place claim restricted (closing word reaches 0.3 in 5 of 22 such names; other names' last piece in 9 of 15); the late layers (blocks 17 and 24) said; "block 1's layer seems to recall the city" now "the difference passes through it; whether it holds the city needs a probe" (also in the summary).
- Section 1: the translator says what was fitted, on which model, what readable means and why not " Paris". Section 2: share defined in the toy caption; why 37 of 39 facts. Section 6: random toys' output worse than the trained toy's, from clearly better than zeros to no better (0.169 against 0.168, so "better than zeros" holds for most, not all); "turning up" defined; toy loss named (squared error); ROME expanded; summary's 0.97 is a share of the probability; the " Tower" clause reworded. Not applied: the optional clause on the two measures disagreeing (blocks 3 to 17 the probability share runs 1.08 to 1.41, not 1.3 to 1.4, and the main line had no room).
