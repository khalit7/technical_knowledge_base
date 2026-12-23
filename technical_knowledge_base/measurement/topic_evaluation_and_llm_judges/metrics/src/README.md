# Source of the Metrics page (lesson 3 of the evaluation course)

Build: `bash src/build.sh` writes `../index.html` from `parts/` (HTML parts in byte order, then every `parts/*.js` in its own script, `99_js_tabs.js` last). The header's reading times come from `reading_time.json`.

## Built as lesson 3 (2026-12-16 course), 2026-12-23

New page; no old page or ledger. Plan: `lesson_plan.md`. Terms: `terms.json` (`html_utils/term_order.py`: 0 problems). Ledger: `ledger.json`, 443 units (355 core, 88 depth, 0 fat), `ledger.py check` 0 problems.

Reading time: 30 min, plus 5 in closed asides; Advanced 7 min (230 words a minute, `html_utils/audit_pages.mjs`).

Reading tab: opening on robin (SFT against DPO: all three and word use give opposite verdicts, both intervals clear of zero) and the guest (exact match gives the Instruct model 0.000); six core ideas, each defined first and worked by hand: exact match and normalisation; contains and token F1; partial credit and continuous metrics (the cube law on 100 checkpoints, edit distance, emergence and its counter, the gold story's loss); overlap metrics, BLEU and ROUGE; reference-guided grading; pass@k and pass^k. Summary: gains per stage under six metrics, "Choosing a metric", core-idea table.

Advanced tab (new, nothing moved there from an old page): every metric on every checkpoint; BLEU piece by piece (clipping, brevity penalty, corpus against sentence BLEU, ROUGE variants); the guest in full with every grader's agreement and how the reading was done; learned and factuality metrics (COMET, MetricX, FActScore, SAFE; not run); structured outputs; pass@k with few samples and the shortcut's bias on robin.

## Data and scripts (`lesson3/`)

Every number on the page comes from these scripts' outputs (`lesson3/out/`) or a cited source. Large files (guest answers, matcher outputs) live outside the repository; the scripts recreate them.
- `guest.py`: Qwen2.5-0.5B (five-shot) and Qwen2.5-0.5B-Instruct (chat) on 200 Natural Questions (open) validation items (dataset revision and model revisions pinned in the script), greedy, 40 new tokens, CPU, 4 threads. About 16 minutes.
- `metrics.py`: SQuAD normalisation, exact match, contains, token F1.
- `matcher.py`: Qwen2.5-1.5B-Instruct as a Yes/No matcher with and without the reference (probability of "Yes" against "No"). About 9 minutes.
- `claude_free.py`: Claude, reference-free, on 60 answers; cached in `claude_cache.jsonl` (60 calls).
- `read_all.json` (round 1): the reading of all 400 answers against their references, with the rule for borderline cases and a note on each borderline answer; made by the model that wrote the page, not a person. `reviewed.json` is round 0's reading of the 148 answers four graders disagreed on, kept for the record; `score_guest.py` no longer reads it.
- `cube_why.py` (round 1): why all three is close to word use cubed (requests differ, words differ, within-request dependence), `out/cube_why.json`.
- `score_guest.py`: merges everything into `out/guest.json` (scores, paired intervals, grader agreement, declines).
- `wordmatch.py`, `robin.py`: robin's saved answers (the training course's data) under strict, rule and lenient word matches, ROUGE (`rouge-score` 0.1.2), BLEU (`sacrebleu` 2.6.0), pass@k, pass^k, paired intervals by request, the cube law over every checkpoint with 800 saved answers (`out/robin.json`).
- `robin_ll.py`: each checkpoint's loss on the 200 gold stories (`out/robin_ll.json`), in the training course's environment.
- `make_data.py`: the by-hand examples (`out/hand.json`) and the page's data, `parts/22_js_m3_data.js`.
- `check_numbers.py`: control check, 46 headline numbers recomputed from `out/` and found in the built page (0 missing).

## Round 1 (2026-12-23): fixes from the cold read, the explain-back check and the expert check

- Truth labels: all 400 guest answers read (round 0 read only the 148 that four graders disagreed on, and the reference-free matcher was not among them). One verdict changed (Instruct, natural air pollutants: now wrong). Now 31 right (base 19, Instruct 12): exact match 12 found, 0 passed; contains 27, 7; F1 of 0.5 or more 17, 15; matcher with the reference 31 of 31, 118 of 369; without 11, 42. Reading, Instruct minus base: -3.5 (-7.8 to 0.8). AUC of the matcher's probability of Yes, ties as half, on the new labels: 0.960 with the reference, 0.787 without (the expert's 0.954 used round 0's labels).
- Section 3: the cube's predictions now worded as predictions beside the measured values; the aside rewritten from `cube_why.py` (requests differ: 0.417; words differ: 0.363; measured 0.361; 83 of 100 checkpoints below the cube).
- Guest: the five-shot against zero-shot confound stated; "not more knowledgeable" replaced by "no detectable difference". Chandak hedged; the apology passes marked unexplained; the F1 pass rule introduced in section 2.
- Section 4: longest common subsequence defined with an example; every ROUGE number named as F1 (rougeL); BLEU's 0 to 100 scale; request 0 and robin-sft scopes made explicit; the judge AUC called very uncertain; lesson pointers (5 people, 6 and 7 judges) made consistent.
- Section 6: the ceiling and n = 4 behind "no new requests" stated; pass^k needs no picker. Summary: robin-base column; "every time" softened.
- Opening: how the difference of gains is paired; unrounded gains. Section 1: base-only and both-model counts separated; strict is a whole word; harness defined; TriviaQA and Thakur's averaging stated; multiple-choice grade, token edit distance, random guessing, the no-brake run defined; "adapters" dropped.
- Main line held at 30 min (7,016 words before the last 6-word trim, against 7,011 in round 0): four passages moved into closed asides to pay for the fixes (the loss on the gold stories, Claude's three disagreements, BLEU's formula and what it saw, the pass@k shortcut). Now 30 min, plus 7 in closed asides; Advanced 8 min.
- Ledger re-drafted after the fixes: 459 units (355 core, 104 depth, 0 fat), 0 problems; the 30 units the fixes replaced were each checked as intended changes.
- `check_stages.mjs` (new): figures drawn, splits two columns at 1400 px and one below, nothing redraws by itself, no animation under reduced motion; problems 0.

## Round 2 (2026-12-23): fixes from the second cold read, explain-back check and expert check

- Truth labels: "at the usc stadium" (base 2484; references UCLA, USC, Coliseum, Rose Bowl) now counted right under the written rule (any listed reference counts; USC's stadium is the Coliseum, also listed). Now 32 right (base 20, Instruct 12): exact match 12 found, 0 passed; contains 28, 6; F1 of 0.5 or more 18, 14; matcher with the reference 31 of 32 (its probability of Yes on this answer is 0.08), 118 of 368; without 11, 42; Claude without the reference still 57 of 60. Reading, Instruct minus base: -4.0 (-8.4 to 0.4). Matcher AUC: 0.944 with the reference, 0.784 without (94% and 78%). Section 2's contains false-pass example is now the Bull Run answer cut off after "Confederate".
- Section 1: who read the answers (Claude, the model that wrote the page), the rule, no person checked, the expert model review of 49 verdicts with one disagreement, and the two judgement calls (natural pollutants wrong, Cape Town's "summer" right), all in the main line; base-only and both-model counts separated; the lenient comparison called "no detectable difference".
- Section 2: the prompting difference and which way it pushes before the verdict list; the 67 apologies in the main line.
- Section 3: why edit distance comes first; the token edit distance result limited to GPT-3 on 4-digit addition (the BIG-Bench survey moved to an aside); why loss is Du's axis; the p^L figure's axis named; the cube aside's robin-dpo values labelled.
- Section 4: the longest common subsequence as a sequence with gaps (Advanced and terms too); rougeLsum explained; the judge's 200 robin answers among lesson 0's 240.
- Section 5: Claude's 57 of 60 called partly circular, with what it still shows; how the Chandak run differs spelled out in its aside, with what multiple choice's 0.26 compares.
- Section 6: what the counting formula estimates; pass^k's formula unbiased too (checked: E[C(c,k)/C(n,k)] = p^k, proof line added to the aside); GRPO's three rises stated apart. Summary: GRPO leads no row, said so.
- Main line held at 30 min (7,012 words, against 7,010 in round 1): paid for by putting the three code blocks in closed asides, moving the ROUGE-against-judge AUC, the BIG-Bench survey and the Chandak comparison's details into asides, and trimming source lines. Now 30 min, plus 9 in closed asides; Advanced 8 min.
- Ledger re-drafted: 468 units (354 core, 114 depth), 0 problems; the 24 units the fixes replaced were each checked as intended changes. check_numbers 46, 0 missing; term order 0 problems; checkpage fail=0, check_stages and verify_layout problems 0.

## Round 3 (2026-12-23): fixes from the third cold read, explain-back check and expert check

- Start here: the guest is set up once, in a box (who read the answers and by what rule, no person checked, the expert model's re-read of 49 with one disagreement, the two judgement calls with their questions, the prompt difference and which way it pushes, the Instruct model's sentences and its 67 answers that open with an apology or a disclaimer, found by a word search, the 40-token limit). Section 1's methods paragraph and section 2's confound sentence left the main line; sections 1, 2 and 5 use the numbers without repeating them. robin-base's two scores now follow the metrics' names; lesson 2's sentence made concrete.
- Section 1: "of the base model's 200" and "over both models' 400" at each count; gold stories graded as if answers, as lesson 0 did for 40.
- Section 2: only the sentences explain the split (apology openers fail every metric); the Bull Run example follows the list sentence it fits.
- Section 3: Schaeffer et al.'s two re-scorings named (GPT-3 2-digit multiplication and 4-digit addition with token edit distance, Fig. 3; LaMDA's BIG-Bench tasks with the Brier score, Fig. 6); the 92% stays a count (Fig. 5C). Du et al.: MMLU, C-Eval, GSM8K; 1.5, 6 and 32B models; threshold near loss 2.2; holds under the correct-option probability (checked in arXiv 2403.15796). A one-line reason for the cube fit, not a general law.
- Section 4: ROUGE-L's recall and precision; rougeLsum splits at line breaks; the AUC named where first used (the section 4 aside).
- Section 5: the verdict is P(Yes) / (P(Yes) + P(No)) from next-token probabilities, passed above 0.5 (as `matcher.py` computes it); the reversal shown: the matcher passed 76 of the Instruct model's wrong answers (21 opening with an apology) against 42 of the base model's.
- Section 6: the hedge kept beside "reliability". Summary: the loss row is the gold stories, not robin's answers, introduced in the lead with lesson 4's near-copy finding (114 of 200, checked on lesson 4's page); pass^4 order with values; the six rows distinguished from the six core ideas.
- Main line held (word estimate equal to round 2): paid for by shorter captions (pass@k and ROUGE-L captions give the end values; the figures still draw every value, and the Advanced table gives ROUGE-L for every checkpoint), shorter "In your work" boxes, opening and closing lists, recaps and source lines.
- Checks: Reading 7,012 words, 30 min, plus 9 in closed asides (2,062); Advanced 8 min. Ledger re-drafted, 468 units (354 core, 114 depth), 0 problems; term order 0; check_numbers 46, 0 missing; checkpage fail=0; check_stages and verify_layout problems 0.

## Round 4 (2026-12-23): fixes from the fourth cold read, explain-back check and expert check

- Section 2: the 67 apology openers fail exact match, contains and F1 alike (0 passes, checked), and section 5's matcher passes 21 of them.
- Rounding: the summary's source note, the opening and section 6 now say the gains are differences of the unrounded means (45.625 - 35.75; 0.8175 to 0.95625).
- Section 5: the Packers answer shown in full (cut at 40 tokens); F1 0.138 is 2 shared words of 27 after normalisation. The AUC is defined in the main line at first use there.
- Section 3: emergence rewritten in three steps: multiple-choice grade and the Brier score on one four-option example (0.40 right, 0.50, 0.05, 0.05; grade 0, 0, 1 and Brier 0.615, 0.530, 0.452 as 0.04 moves at a time); LaMDA, BIG-Bench, MMLU, C-Eval, GSM8K glossed; the logic stated (smooth under a continuous metric: the metric; flat then rising under one too: the model). Du et al.'s continuous check limited to MMLU and C-Eval; their sizes, axis reason and threshold moved into a new aside.
- Opening: the two verdicts and intervals in one paragraph; the expert re-read named as a review by a model (Claude, run separately).
- Summary: what the near-copies mean for the loss row; a plain sentence that the rows split between SFT and DPO and GRPO leads none.
- Section 4: "mostly the dataset's style" in the main line (the condition under which overlap tracks quality was already there).
- Main line held at the round 3 estimate: paid for by shorter recaps and 'What is still open', and by dropping a few duplicates (the cube's predicted values beside the measured ones, the judge's quote on request 0, the Mavericks example, the base model's possible lead of 8 points).
- Checks: Reading 7,009 words, 30 min, plus 9 in closed asides (2,130); Advanced 8 min. Ledger re-drafted, 475 units (358 core, 117 depth), 0 problems; term order 0; check_numbers 46, 0 missing; checkpage fail=0; check_stages and verify_layout problems 0.

## Round 5 (2026-12-23): fixes from the fifth cold read, explain-back check and expert check

- Section 3: the factual slip fixed (DPO moved word use far less than SFT did; GRPO moved it least). Edit distance, token edit distance and per-digit accuracy moved into step 2, where Schaeffer's re-scoring uses them; step 3's result is a full sentence (on MMLU and C-Eval the jump stayed under the probability of the right option, so it was in the model); random guessing glossed (a quarter with four options, near zero for free maths answers); the Brier score is summed over options (some libraries average). The logic now sits once, in the section's "In your work" box. "Emergent" was already defined at first use; the cube's caveat stays in the main line.
- Near-copies: a main-line caution in section 1, where the gold stories are first scored (114 of 200 near-copies of pretraining stories; word-rule verdicts untouched, ROUGE-L and loss possibly affected, the ranking between checkpoints kept); a clause in section 4; the summary adds that part of the loss rise after SFT may be forgetting memorised stories (also in the loss aside).
- Section 2: the apology-openers sentence says what the split is (exact match and F1 against contains and the reading) and that section 5 returns to them.
- Section 5: the 0.5 cut in the main line, explaining how a good ranking still passes 118 wrong answers; Chandak's comparison concluded (a matcher's accuracy does not carry from one setting to another); "rubric" glossed.
- Section 6: the shortcut introduced before it is called low. The aside now says that neither 0.833 nor 0.75 is the request's true pass@2 (that depends on its unknown pass chance); the counting formula's 0.833 is the estimate to report, as it is right on average. The brief's guess that the unbiased estimate is 0.75 is wrong: 0.75 is the shortcut's value.
- Start here: the interval is on a difference of two gains; the pollutants judgement call given its context. The Codex paper is glossed. The hedges in sections 4 and 6 are kept.
- Main line held: paid for by a shorter recap of lesson 0, shorter captions (the opening's and the cube's), the ROUGE F1 note moved into the source line, and dropping sentences that repeated the "In your work" box or a slogan.
- Checks: Reading 7,008 words, 30 min, plus 9 in closed asides (2,143); Advanced 8 min. Ledger re-drafted, 466 units (349 core, 117 depth), 0 problems; term order 0; check_numbers 46, 0 missing; checkpage fail=0; check_stages and verify_layout problems 0.

## Final polish (2026-12-23, after round 6)

- Section 3: step 2 cut to Schaeffer's p^L argument with the figure and one re-scored case (GPT-3 arithmetic under token edit distance, defined in a clause; "re-scored model outputs"). Edit distance's definition and the Zoroastrianism example, per-digit accuracy and the LaMDA/BIG-Bench/Brier case moved into one closed aside, which says their measure was token edit distance and that character edit distance and per-digit accuracy are the same idea. Du's threshold (about 2.2) is in the main line, with a clause that not every jump is the metric. The 100 checkpoints' origin given (SFT, LoRA, DPO and GRPO variants of the training course).
- Section 4: ROUGE-L is flat from robin-sft on (it rose 0.097 to 0.233 at SFT), in the text, the figure title and the summary cell; ROUGE reported as F1 at first use, lowercased, articles kept, no stemming (rouge-score's defaults).
- Summary: the rows are five on robin's answers and one on the gold stories.
- Opening: what a per-request gain is; the key lists both of Cape Town's seasons. Section 1: the near-copies caution cut to its point (the word rule's verdicts and the ranking between checkpoints cannot change); what it may change moved into an aside. Section 5: AUC measures ranking, the 0.5 cut decides passes. Section 6: robin-dpo's pass^4 0.515 is not 0.8175^4 = 0.45, since requests differ (as with the cube). Section 2's apology sentence shortened.
- Main line: 6,888 words before, 6,884 after on the page's own count (the audit's figure is given below).
- Checks: Reading 7,004 words on the audit (7,008 before), 30 min, plus 10 in closed asides (2,330); Advanced 8 min. Ledger re-drafted, 472 units (349 core, 123 depth), 0 problems; term order 0; check_numbers 46, 0 missing; checkpage fail=0; check_stages and verify_layout problems 0. Pages quoting this lesson's time need check_times.py --fix (plus 9 to plus 10).
