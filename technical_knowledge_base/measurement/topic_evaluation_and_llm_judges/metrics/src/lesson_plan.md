# Lesson 3 plan: Metrics: from exact match to graders that use the reference

Written before the HTML (2026-12-23). Numbers come from `lesson3/out/robin.json` (robin.py), `lesson3/out/guest.json`
(score_guest.py) and the sources named in each section; the final values on the page are the scripts' outputs.

## Opening (ev3-start)
- Where we are: lesson 0 split a score into items, outputs, grader, aggregate; lesson 1 put a paired interval on a
  difference; lesson 2 held the answers' reading out of the picture by fixing prompts, formats and parsers. This lesson
  takes the extracted answer as given and asks what is done with it and the reference.
- A metric, defined: a rule that turns one output, and its reference if there is one, into a number. Reference: the
  expected answer stored with the item (robin: the gold story; a short-answer benchmark: a list of accepted answers).
- The problem on robin: which stage did more for robin, SFT or DPO? Same 800 answers per checkpoint.
  By all three (lesson 0's metric): SFT +35.8 points, DPO +45.6; DPO did more (difference 9.9 points, 95% interval
  2.4 to 17.4). By word use (the share of the three words used): SFT +58.3, DPO +22.2; SFT did more (36.1, 31.9 to 40.3).
  Both intervals exclude zero: two verdicts, opposite.
- Then the guest: Qwen2.5-0.5B (base, five examples) against Qwen2.5-0.5B-Instruct (chat, the question alone) on 200
  Natural Questions: exact match says the instruction-tuned model knows nothing; other metrics say the two are close.
- What you can do at the end; the 6 core ideas; You need lessons 0 and 1 (2 in a clause).

## Core ideas (section headings, each "Name: the plain question", definition box first)
1. Exact match and normalisation: when are two answers the same?
   - Worked: the guest base's "peptidoglycan" against "Peptidoglycan" (raw 0, normalised 1); the SQuAD steps on one
     answer; then the en-dash in "10–12 years" that normalisation does not touch (shown as an aside if it confuses).
   - robin: the word rule is an exact match per word with a normalisation (regular endings). Strict (the word as
     written), the rule, lenient (+ irregular forms and hyphens): gold stories 0.690 / 0.930 / 0.985; robin-grpo
     0.885 / 0.956 / 0.965. The ranking of robin-grpo against the gold stories flips between the rule and the lenient
     match (paired intervals).
   - Code: normalize(). Wrong idea: normalisation is cosmetic. Slogan: normalisation decides what counts as the same.
2. Contains and token F1: credit for an answer inside a sentence, or for part of it.
   - Worked: "Isaac Newton and Gottfried Leibniz" against "Isaac Newton": contains 1; F1: precision 2/5, recall 2/2,
     F1 0.571. "24 hours" against "about 24 hours": contains 0, F1 0.8.
   - False passes of contains (a list of nine countries; "at the usc stadium").
   - Guest: Instruct's EM 0.000, contains, F1 per model.
   - Source line: Thakur et al. (contains rho 0.99, EM 0.67 against people's ranking of nine models, 400 TriviaQA).
   - Wrong idea: contains is free leniency. Precision and recall re-defined in a clause; ML fundamentals owns them.
3. Partial credit and continuous metrics: does the score move as the model improves?
   - Worked: one checkpoint's per-word rates multiplied; all three is about word use cubed across 100 saved checkpoints
     (largest gap 0.034). The opening explained: SFT moved word use 0.13 to 0.71 (cube 0.002 to 0.36), DPO 0.71 to 0.94.
   - The emergence result (Schaeffer et al. 2023): exact match over L tokens about p^L; over 92% of claimed emergent
     abilities on BIG-Bench appear under Multiple Choice Grade or Exact String Match; the arithmetic jumps become smooth
     under token edit distance. Counter (Du et al. 2024): with pre-training loss on the axis, some tasks stay at chance
     until the loss passes a threshold. Figure: p^L for L = 1, 3, 10 (a calculation).
   - Continuous metric on robin: the log-likelihood of the gold story (if the CPU run is made), moving the other way
     from the rule after SFT.
   - Wrong idea: a jump in a score is a jump in the model.
4. Overlap metrics: BLEU and ROUGE: can word overlap with one gold story grade a story?
   - Worked by hand on the opening words of a gold story and two robin stories (ROUGE-1 precision, recall, F1; BLEU's
     clipped unigram precision).
   - robin: ROUGE-L against the request's own gold 0.233 (robin-sft) against another request's gold 0.203: most of the
     overlap is shared style. Flat across the chain (0.233 to 0.231) while the judge's good count falls 4 to 0 of 40.
     ROUGE-L against the judge: AUC 0.60. BLEU falls slightly for the no-brake run (-0.98 points, interval -1.37 to -0.60).
   - Why: one reference among many correct stories; overlap is wording, not meaning. Sources: Novikova et al. 2017;
     Codex paper on BLEU and code. BERTScore in a closed aside (not run here).
5. Reference-guided grading: a model that matches the answer to the reference.
   - Worked: one verbose Instruct answer, the matcher's prompt, its yes.
   - Guest: Qwen2.5-1.5B-Instruct with and without the reference on all 400 answers; claude -p without the reference
     on 60; agreement with the reviewed verdicts (every disagreement read and classified).
   - Source line: Chandak et al. 2025 (MATH: 1.7B matcher pi 0.97, DeepSeek v3 judge without reference 0.72, as
     matcher 0.98, multiple choice 0.26).
   - robin has no unique reference: matching does not apply; the reference-free judge of lesson 0 or a rubric (lesson 7).
6. pass@k and pass^k: one answer, or several?
   - Worked: a request with 2 passes of 4: pass@2 = 1 - C(2,2)/C(4,2) = 5/6; pass^2 = 1/6; the naive 0.75.
   - robin: robin-dpo to robin-grpo: pass@1 +13.9, pass@4 0.985 to 0.990, pass^4 0.515 to 0.870 (+35.5, 28.3 to 42.7).
   - Source line: Chen et al. 2021 (estimator); Yao et al. 2024 (tau-bench: gpt-4o retail pass^1 61.2, pass^8 under 25%).
   - Owner of the formulas for agents: Agent and trajectory evaluation (linked).

## Closing insight
Which stage helped robin most? Word use: SFT. All three: DPO. pass^4: GRPO's +35.5 against pass@4's +0.5. ROUGE-L: none
of them after SFT. One table, gains per stage per metric. A metric is a question; pick the one you mean.

## Boxes
"In your work" after sections 1, 2, 4, 6 (two or three sentences each); "Choosing a metric" box at the end (what the
reference allows, how many correct answers exist, whether partial credit means anything, what to report).

## Summary for later
Table: core idea, one line, on robin or the guest. You can now. Other words. What is still open: robin-grpo's 0.956 on
held-out requests assumes the requests were never trained on; lesson 4 trains a robin on them.

## Advanced tab
A1 the SQuAD normalisation and the en-dash; A2 BLEU in full (clipping, brevity penalty, corpus against sentence BLEU);
A3 embedding metrics (BERTScore) and learned metrics, not run here; A4 structured outputs (extraction F1, schema
validity, tool-call arguments); A5 the pass@k estimator: why the naive one is low; A6 the matcher's prompts and run;
A7 every metric on every checkpoint.

## Terms and symbols (where shown, named, defined)
metric, reference (opening); exact match, normalisation (s1); contains, token F1, precision, recall (s2);
partial credit, word use, continuous and discontinuous metric, emergence, log-likelihood (s3); n-gram, BLEU, ROUGE,
ROUGE-L, longest common subsequence, brevity penalty (s4); reference-guided grading, answer matching, reference-free
judging, Scott's pi (aside) (s5); pass@k, pass^k, n, c, k, C(n, k) (s6). From earlier lessons, re-defined in a clause:
eval, grader, item, held-out, checkpoint, robin and its stages, all three rate, gold stories, judge, paired comparison,
standard error, 95% interval, points, temperature.
