# Lesson 4 plan: Has the model seen the test? Contamination, saturation and wrong labels

Written 2026-12-23 before the HTML (lesson brief, method step 2). Every number comes from `lesson4/out/lesson4.json`
(written by `lesson4/analyse.py` from the runs in `lesson4/`) or from a source named in the section's sources line.

## The running example, and a correction to the brief
- The planted cheater is a pretraining branch of the LLM training course's lesson 7 (`anneal.py`): five 4,000-step
  branches from one robin trunk. `l7-robin-contam` reads, in the last stretch, the Words-task examples written as plain
  text plus the 200 held-out examples (about four times each). Its clean twin is **`l7-robin-both`**, identical except
  for the 200 planted examples. `l7-robin-data` (named the clean branch in the brief) also keeps the learning rate at
  its peak instead of letting it fall, so it differs from contam in two ways. The lesson uses that on purpose: the
  opening compares contam with data (the comparison a reader would make), and the fresh-set section shows how much of
  the lead is skill (the falling learning rate) and how much is memory.
- Base models (no chat template): prompts "Words: a, b, c\nStory:" (`anneal.py`'s format). Lesson 0's checkpoints
  appear only for saturation and wrong labels (their saved per-answer grades from the reward-hacking lesson).
- Probe set: 200 training-pool examples kept out of every branch (`anneal.words_sets`, seed 7): the fresh matched set.

## Opening (ec-start)
- Where we are: lesson 0 (an eval's four parts, validity); lesson 1 (paired intervals); lessons 2 and 3 in a clause
  (how the answer is read; what is done with it and the reference).
- Problem: two pretraining branches; on the 200 held-out requests contam leads data on the word rule and on a
  four-choice ending test built from the held-out stories; contam read those 200 examples in training. Is it better,
  or has it seen the test?
- At the end: check an eval for contamination with and without the training data, tell when a lead survives on items
  the model cannot have seen, recognise a saturated benchmark, and estimate what wrong labels cost.
- 7 core ideas: contamination; n-gram overlap; loss and min-k% probability (membership inference); the shuffled-order
  test; fresh matched sets and release-date splits; saturation; wrong labels.

## Sections (heading "Name: the plain question", definition box first)
1. Contamination: what does it mean for a model to have seen the test? Kinds: exact copy, near-duplicate, paraphrase;
   what was seen: the question, the answer, both. robin: what contam read, one example as written. Wrong idea:
   contamination always inflates a score. Check: which scores would memory help? In your work: rephrased MMLU
   (benchmarks owns the evidence).
2. N-gram overlap: is the test in the training data? By hand: one held-out story's 13-token windows. Scans: planted
   pool, clean pool (stock phrases), TinyStories (the surprise: robin's own held-out stories). Formula: coverage.
   Wrong idea: one shared n-gram means contamination. Owner of pipeline detail: decontamination page.
3. Loss and min-k% probability: can the model itself tell us, without the training data? contam's loss on held-out
   against probe; per story AUC; reference model; robin-base and the natural near-copies (no mark). Wrong idea: a low
   loss proves the item was seen.
4. The shuffled-order test: from the paper (not run: robin saw the planted examples shuffled, and its 256-token
   context holds one example). Guided completion (Golchin and Surdeanu) in one line.
5. Fresh matched sets and release-date splits: does the lead survive on items the model cannot have seen? The probe
   set; the twin as planted truth; GSM1k and LiveCodeBench (published, dated). Answers the opening.
6. Saturation: can the benchmark still separate the best models? The word rule at the top (lesson 12's checkpoints),
   the stricter check that separates them; power near the ceiling (lesson 1); SWE-bench Verified's top eight.
7. Wrong labels: what if the answer key is wrong? The 14 gold stories the rule fails, read by hand; the ceiling
   1 - e; the guest on MMLU-Redux (original key against the audited items); MMLU-Redux and SWE-bench Verified audits;
   how many items to audit (lesson 1); agreement belongs to lesson 5.
- Closing insight: contamination pays where the score rewards one specific answer (ending test) and not where it
  rewards a skill (word rule); and robin's held-out stories sat in its pretraining data all along, harmless because the
  eval never shows them, and invisible to the loss detector.
- Box: "Before you trust a benchmark score".
- Summary for later: the table of the 7 ideas; you can now; other words; what is still open (lesson 5: people as
  graders, and how far they agree).

## Advanced (t-adv)
The easy ending test; n = 8 and 50 scans; per-story detection details and the 5% flag rule; canaries (link decon);
dynamic benchmarks; the old pages' contamination and label-audit claims and where each now lives.

## Terms (where defined)
contamination, exact copy, near-duplicate, paraphrase (s1); n-gram, coverage, stock phrase (s2); membership
inference, story loss, min-k% probability, reference model, AUC (s3); exchangeability, canonical order (s4); fresh
matched set, release-date split, training cutoff (s5); ceiling, saturated (s6); gold label, label error, audit (s7).
Earlier: item, held-out, checkpoint, grader, word rule, score, point, paired difference, standard error, 95% interval,
MDE (lessons 0 and 1, re-defined in a clause).
