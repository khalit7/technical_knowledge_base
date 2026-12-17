# Lesson 8 source: Supervised fine-tuning: chat templates and loss masking

`bash build.sh` concatenates `parts/` into `../index.html` (it first runs `make_data.py`, which writes
`parts/22_js_sf_0data.js`, `parts/36_tab_adv_b.html` and `parts/37_js_adv_0data.js` from `out/` and the world).
The world (robin, its checkpoints, `sft.py`, `evaluate.py`) is `../../src/world`.

## Data scripts
- `sft_runs.py`: every SFT variant (the world's `sft.py` loop with one setting changed; no options reproduces
  robin-sft bit for bit), the evaluation through the world's `evaluate.py`, and the RFT pool (`rft-sample`).
  `run.sh` runs the whole queue on the GPU under the bench lock (about 25 GPU-minutes in all), then `tokens.py`.
  The RFT pool itself (4.8 MB) is kept outside the repo (`$KB_DATA/l8/rft_pool.json`); its summary is in `out/`.
- `tokens.py`: chat rows, next-token probabilities, the prompt's share of the loss, weight change, padding (`out/tokens.json`).
- `end_probs.py`: the special tokens' probabilities where a held-out story ends (`out/end_probs.json`), CPU.
- `example.py`: the page's worked example, by rule (the first training-pool example of median length), `out/example.json`.
- `bootstrap.py`: prompt-bootstrap standard errors of all three (`out/bootstrap.json`).
- `inputs/`: verified source quotes (`research_sft.md`) and the Tulu 3 token and length data, from the old Alignment page.

## Rebuilt as lesson 8 (2026-12-16 course)
A new page. Its SFT knowledge comes from the old Alignment page (`alignment_sft_rlhf_dpo_rlvr`, left untouched):
section 1 of its Reading tab, its padding and averaging part, the common mistakes about SFT and the added SFT units.

- Reading time: before, the old page's SFT units held about 1,650 words (about 8 minutes); after, the Reading tab is
  37 minutes (plus 2 in closed asides), the Advanced tab 16. The lesson teaches from zero on robin with 22 runs
  where the old page summarised sources.
- Ledger (`ledger.json`, 85 units): core 46, depth 36, fat 2, volatile 1; `ledger.py check` 0 problems.
  The two fat units are widget instructions ("switch the rule", "watch the counters"), replaced by the buttons' captions and a table.
- Moved to Advanced: the real Tulu 3 template with the four-rule mask widget and the instruction-modelling results (A1);
  padding and packing at Tulu 3's scale, the eight-conversation table and the packing literature (A2); sum against mean
  with Tulu 3's numbers (A3); epochs in InstructGPT, LIMA and Tulu 3 (A4); data notes, the Anthropic ablation, NeoHorse-1 and
  SFT elsewhere (A5). New: every run (A6) and the chat rows in numbers (A7).
- Errors fixed from the old page: InstructGPT's demonstrations were written by about 40 contractors (not "labellers");
  the packing figure's counts are now a table that states which rows it uses.
- Checks: `checkpage.sh` fail=0, `verify_layout.mjs` 0 problems, `term_order.py` 0 problems (`terms.json`).

## Review round 1 (2026-12-16)
Cold read: sections 2 and 5 at 3, the rest 4 or 5. Expert: all 22 runs of v1 confirmed, 4 errors. Fixes, each number re-verified:
- The noise rule (how big a difference is real; three seeds against three) now sits in section 1's main line, and sections 3 and 4 use it (the mask gap: its direction, not its size).
- Bug in `tokens.py`: `state_dict()` listed the tied token matrix again as `lm_head.weight`, filed under "norms". Now `named_parameters()`, and unknown names raise. All weights 8.6% (was 9.2%), layer norms 0.8% (was 10.4%), 16 epochs 30.8%; section 1, its caption and A7 updated.
- Tulu 3's template table measures training templates (51.6 to 53.0; newline or end-token variants 52.6 to 53.0), not serving with a mismatch. New run `template_test.py` measures serving on robin: own template 0.356, plain-text markers 0.268, no markers 0.340, no `<|assistant|>` 0.381 (answers start mid-sentence).
- RFT: a fairer control `rft_sameprompts` (the human stories of RFT's own 5,708 prompts) gave 0.359, so the choice of prompts does not explain RFT's 0.486. The remaining confound is stated: the human stories were already trained on twice. `rft_buckets.py` shows the gain is not confined to prompts robin already solved.
- Section 2: the main line keeps the reason (rows identical, trained only where they are the target); the byte-level vocabulary, the softmax push and the separation of close rows (labelled as our reading) are in the aside. Also glossed: Tulu 3, and why `<|end|>` is not `<|endoftext|>`.
- Section 5: the rate is below pretraining's because the sweep says so (10^-3 bought no job and cost 0.29 nats). The rule for batching and averaging stays in the main line; padding, packing, summing and gradient accumulation (why lesson 1's equality breaks) are in an aside.
- Smaller fixes: temperature defined at first use; the 9.2% norm named (Frobenius, in an aside); position table; 1.126 vs 1.123; the 11 prompt predictions; `[0][0]` commented; instruction modelling named in the text; 256 vs 257; the noisy collapse labelled as a reading; replay not compute-matched; lesson 0 cited exactly (exposure bias); reward model glossed; RFT's rate and "ended by itself" explained; the closing's reason labelled as readings, with lessons 10 and 11 as the test.
- A6 rounding (the generator keeps 5 digits: 1.505); 4,883,712 targets; A1's TRL flag; alignment tax (Askell et al. 2021 earlier); NeoHorse (no ablation); Anthropic (suggestive).
- Reading 39 min plus 5 in asides (was 37 plus 2); Advanced 14. Checks: checkpage fail=0, verify_layout 0, term_order 0, ledger 0.

## Review round 2 (2026-12-17)
Cold read v2: section 2 at 3, A5 at 2, A2 at 3; the rest 4 or 5. Expert v2: 3 errors. Fixes, each re-verified:
- Section 2: the main line now says why the chat rows start identical (never read, never a target; only the push-down every wrong token gets, plus weight decay) and what moves each during SFT (`<|end|>` where it is the target; `<|user|>` and `<|assistant|>`, never graded, only as inputs: the expert's error). Byte-level BPE and merges defined in the aside, with the cosines and the four orders of magnitude. The no-`<|assistant|>` layout's 0.381 is within noise and its answers start mid-sentence, which the check does not grade. A missing `</div>` (since round 1) had put the recap inside the At scale box; fixed.
- Noise rule in section 1 with both sources (the evaluation's standard error about 0.02; data-order seeds 0.303 to 0.361), the 3-vs-3 rule and the 0.01 rule for losses; applied in section 3 (a 0.005 margin: a direction, weakly), section 4 (the 13,259 row is the best seed) and section 5 (1.095 and 1.099 tie). Sampling seed and data-order seed named apart.
- Section 6, new measurement (`boundary_loss.py`): leaving out the 21,989 `<|endoftext|>` targets, robin-sft's plain-story loss rises 1.376 to 1.664 instead of 1.372 to 1.718; about 0.06 of the 0.35 rise is that one token. Replay: 40 rows against 32, 2,048 graded tokens on about 5,716 (36% more), 13.5 s against 11.6 (expert's error).
- Section 5 aside: under AdamW summing does not enlarge steps; it weights batches by their graded tokens and would trip clipping (expert's error). A3 says the same.
- Section 4: 92 passes are 9 full batches (288 examples); the file is TinyStories-Instruct validation; new `overlap.py`: 29 of 200 held-out and 166 of 997 pool stories appear in the pretraining text; `overlap_loss.py`: robin-base's loss on those 29 is 1.416, no lower than 1.379 on the rest.
- Section 7: RFT's rate stated as not tuned. Opening: 1.372 vs lesson 1's 1.375 (one batch). Summary: InstructGPT's 16 vs 2 epochs; "stops short" labelled. A7: mean of losses vs mean of probabilities. A2 simplified (kernel glossed, boundary prediction explained); A5's NeoHorse cut to one sentence.
- Reading 41 min plus 6 in asides (was 39 plus 5); Advanced 14.

## Review round 3 (2026-12-17)
Cold read v3: every section 4 or 5 except section 6 at 3. Expert v3: 3 errors. Fixes, each re-verified:
- Section 6 opens with one reconciliation paragraph, measured by the new `layout_loss.py` (story tokens of the 200 held-out gold stories): robin-base 1.384 in the template, 1.389 with the request removed, 1.297 as a plain story; robin-sft 1.126, 1.228 and 1.227. So about 0.10 of robin-sft's in-template gain comes from reading the request, and on these stories robin-sft beats robin-base in every layout. On TinyStories validation, the pretraining text, robin-sft is worse (1.664 against 1.376 without the boundary token; 1.718 against 1.372 with it). The split is given there once; section 1 points forward to it.
- E1: `<|user|>` and `<|assistant|>` rose from 2.3e-8 to about 6e-5. They did not "stay" there.
- E2: held-out stories are TinyStories validation; lesson 7 found 30% of them also in training. "Never trained on" is dropped.
- E3: a summed loss is thousands of times larger (about 5,716 graded tokens a step); once every step is clipped, its size no longer grows with the batch's token count.
- E4: the contamination count depends on the search. The argument now uses lesson 7's 0.055 nats per story read once: at most about 0.01 on 1.384.
- Noise rule: two single runs differ by about 0.04 by chance (data-order sd 0.031), so under 0.06 is not evidence and just above is weak evidence. The 3-vs-3 rule has a 1-in-20 chance level. Sources are in an aside, with lesson 13's resampling (0.318 to 0.361).
- Smaller fixes: ordinary-row norm; the 11 prompt targets; 1.48 counts `<|end|>`; dropped partial batch; per-example averaging defined; the RFT aside's group starting at 0; LIMA's 15 epochs taught in section 6; "the figure beside this text"; robin-grpo above the gold stories; the 300-example forgetting marked as untested; replay's compute in one clause.
- Reading 42 min plus 7 in asides (was 41 plus 6); Advanced 14.

## Review round 4 (2026-12-17)
Cold read v4: only section 6 at 3. Expert v4 found that the plain-story rise is mostly format, not forgetting. I re-ran the expert's `nl3.py`, `nl2.py`, `style.py` and `dist.py`; their outputs are in the scratch folder and match. Then I measured on all the data:
- `boundary_loss.py`, extended to a three-way split over all 4.9 million validation targets. robin-sft's 0.35 rise is about 0.06 from `<|endoftext|>` and about 0.17 from newline tokens (mean 4.94 nats against 0.45; they are 3.7% of targets). The remaining 0.12 is an upper bound on forgetting.
- New `plain_normalised.py`, writing `out/plain_normalised.json` with a `_note`: the forgetting figure other lessons should reuse. Each of the 21,990 validation stories is scored alone, with `\n\n` changed to `\n` and no boundary target.

  | Run | Format-removed loss |
  |---|---|
  | robin-base | 1.388 |
  | robin-sft | 1.417 (forgetting proper about 0.03) |
  | 1 epoch | 1.354 |
  | 4 epochs | 1.578 |
  | 8 epochs | 2.176 |
  | 16 epochs | 3.469 |
  | peak rate 3e-5 / 1e-4 / 1e-3 | 1.316 / 1.336 / 1.566 |
  | 300 / 1,000 / 3,000 examples | 3.014 / 2.750 / 2.126 |
  | replay | 1.360 |
  | RFT | 1.452 |
  | RFT control | 1.475 |

  The expert's 400-story sample gave 1.362 and 1.378 for robin-base and robin-sft. Blank lines appear in 20,808 of 21,990 validation stories (about 4 each) and in 3 of 13,459 Instruct stories.
- Section 6's opening is rewritten. It says how the stories differ and gives the 0.06 / 0.17 / 0.12 split and the 0.03, with the measurements in an aside. Ep1 is format (1.354), ep16 is forgetting (3.469). Replay's recovery is mostly format, but it also beats robin-base's format-removed loss (1.360). RFT's cost is now given on both scales. The figure gained the format-removed curve. The Tempting box is rewritten.
- Re-checked: the data-size and learning-rate readings hold with the format removed (sections 4 and 5).
- Other fixes: the noise rule (one standard deviation; 0.06 is about 1.5 sd, exceeded about one time in six; 1/20 for a named direction, 1/10 if either side may win). In section 4: the 997 pool stories, why the validation split is used, and model collapse. In section 2: the chat rows still get the push-down and weight decay, and the no-markers layout is shown. In section 1: "gold stories" defined, the forward reference removed. Also reward hacking glossed, the summary's 0.356 footnoted, and `overlap.py`'s docstring fixed.

## Review round 5 (2026-12-17)
Cold read v5: only section 6 at 3. I re-ran the expert's `v5.py`, and it matches the expert's figures: robin-base pays 4.60 nats on the token after each single newline once blank lines are made single, against robin-sft's 1.38.

- **The "normalised" loss is biased and is retired.** The page now uses the story-words loss: `out/plain_normalised.json`, `models[run]["as is"]["other_tokens_loss"]`. It scores unchanged stories, each alone, with newline tokens and `<|endoftext|>` left out.
  - The script's docstring and the JSON's `_note` now say to use it and never "normalised", and that lessons 9, 10 and 13 read the file.
  - Added runs: rft_sameprompts, seed1, seed2.
  - Figures: robin-base 1.325, robin-sft 1.432 (+0.107, forgetting proper), ep1 1.368, ep16 3.487, replay 1.347 (pays back 0.085 of the 0.107), RFT 1.467, RFT control 1.491. Every run is above robin-base.
  - Changed in sections 4, 6 and 7, the figure, the Tempting box, the recap and the summary's core-idea line. Section 6's aside names the biased first attempt.
- **Section 1.** New table of the page's five measures: what each measures, robin-base and robin-sft, and the difference that counts as evidence. This fixes section 4's forward reference and gives section 6's baseline early.
  - The noise paragraph is now one sentence (0.044, about one time in six, 1 in 20 for a named direction).
  - The derivation stays in the aside: 1.36 sd, p 0.17, 1/10 either way. The aside also tells the two 0.02s apart (sampling seeds vs resampled prompts, the latter in section 5).
- **Errors fixed.**
  - Section 6: newline tokens cost 4.9 nats on average.
  - Section 1: "the all-three scores".
- **Smaller fixes.**
  - Section 3: 19 nats is an average, with the Jensen clause; the 12/11/178 parenthesis is split.
  - Section 4: the data-size caveats are in the main line.
  - Section 7: "not ruled out: the human stories were stale after two passes" is in the main line.
  - Section 5's summing aside now states its conclusion.
  - Section 2: "ended as the same vector" is marked as our reading; the cosine sentence is reworded.
- Seed check for the story-words loss: robin-sft's three data-order seeds give 1.432, 1.430 and 1.432 (spread 0.002), so 0.01 is a safe evidence threshold. The same-prompts RFT control gives 1.489.

## Final polish (2026-12-17, after review round 6)
No explanation was found wrong. The expert found 1 error, which is fixed: section 3's Jensen clause now reads "the mean of −log p is at least −log of the mean p". All the expert's story-words figures and tokens.json values were checked.

- **Section 6.**
  - The 0.12 (256-token windows) and the 0.107 (each story scored alone) are now reconciled as two conventions.
  - The aside's claim about the token after a blank line is dropped (the expert measured it under 0.001).
  - The windowed-versus-alone gap is given as a likely mid-story-start effect.
  - "Every run is above robin-base" now reads "none is below robin-base"; at 3e-5 the gap of 0.003 is within noise.
  - Added: a blank line is two newline tokens (the tokenizer was checked), and the seed values 1.430 and 1.432.
- **Section 1.**
  - "Gold stories" is defined before the table, with one sentence on why the story-words loss exists.
  - The table's held-out answer loss uses one convention, with `<|end|>` counted: robin-base 1.482, robin-sft 1.123 (tokens.json).
  - New clause: about 0.10 of the 0.26 gold-story fall comes from reading the request.
- **Section 2.**
  - The 0.088 is one model evaluated twice, so the evaluation noise (about 0.02) applies.
  - Ended with `<|end|>` without markers: 97% (template_test.json).
- **Section 3:** the code's mask has 189 entries.
- **Section 5:** the summed-loss aside is rewritten (clip first, then the conclusion).
- **Section 7 and When is SFT enough:** exposure bias is defined in a clause and credited to lesson 0's aside, which does have it.
- **Opening:** "most changed in one setting".
