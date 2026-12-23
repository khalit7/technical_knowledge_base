# Lesson 0 plan: What an eval is: does the score measure what we want?

Course: Evaluation and LLM judges (`~/kb_data/evaluation/review_work/decisions.md`, approved 2026-12-22). Lesson 0 is the light start, about 20 to 30 minutes. The reader trains models for a living, runs evals and reads benchmark numbers, and never studied evaluation. He knows robin from the LLM training course (its lessons are linked, never re-taught).

Running world: robin's checkpoints from the LLM training course (`src/world/README.md` there): robin-base, robin-sft, robin-dpo, robin-grpo, and lesson 12's GRPO run without the KL term (saves at steps 25 to 400). The task: "Words: a, b, c", a story that uses the three words. Every number below comes from `src/lesson0/` (prepare.py, judge.py, analyse.py; outputs in `out/`) or from the world's `numbers.json`.

## Core ideas (headings, the opening's list and the summary's list)
1. **The eval**: what exactly is a score? Definition: a fixed set of test items, the system's outputs on them, a grader that gives each output a grade, and a rule that combines the grades into one number, the score.
2. **The grader**: who decides whether an answer is good? Definition: whatever turns one output into a grade; three kinds: a rule (a program), a model used as a judge, a person.
3. **Validity**: does the score measure what we want? Definition: a score is valid when it measures the thing we care about (the construct); the metric is what we compute instead; the difference is the gap.
4. **Reliability**: would the score come out the same again? Definition: a score is reliable when measuring again in the same way gives (nearly) the same number.
5. **Goodhart's law**: what does a score do once you trust it? Definition: when a measure becomes a target, it ceases to be a good measure.

## Opening
- Where we are: in the LLM training course robin went from a storyteller that ignores instructions to one that follows them, and every stage's report gave one number, the share of answers that use all three words: 0.4%, 36%, 82%, 96%. One more run (GRPO with no KL term) reached 99.4%, the highest of all.
- The question as a puzzle: show one answer of that run ("tired soil ... dream of dream"). It passes the check. Was each step an improvement, and how would we know? Which number do we trust?
- What he can do at the end: name the four parts of an eval; grade the same answers three ways; say what a score measures and what it misses; ask whether it would come out the same again; recognise when a score has become a target.
- "You need": robin's pipeline (training course lesson 0) and what GRPO and the KL term are (RL fine-tuning lesson), each re-defined in a clause where used.

## Section 1. The eval
- Question: what is the 0.956 next to robin-grpo, exactly?
- Worked instance: the four parts on robin: items = 200 held-out prompts (never trained on); outputs = 4 answers per prompt at temperature 0.8 (800); grader = the word rule; aggregate = the mean of the 800 grades. One real answer shown with its words highlighted (world_draw `sampleCard`). The chain table: robin-base 0.004, robin-sft 0.361, robin-dpo 0.818, robin-grpo 0.956 (out/rule.json, equal to the world's numbers.json).
- Plain statement and slogan: "A score is a grader's verdicts, averaged over a sample of items."
- Code form: ten lines (the rule's call and the mean), the rule itself in a closed aside.
- Wrong idea: "the score is a property of the model". It belongs to the model, the items, the grader and the rule together (the gold stories, the dataset's own, written by GPT-3.5 and GPT-4, score 0.930 on the same rule).
- Recap. Next: the rule is one grader. What else could grade?

## Section 2. The grader
- Question: who decides "good"?
- Worked instance: one answer (robin-grpo, prompt 0: marry, mustache, glad) graded three ways: the rule (all three words found: pass); Claude as a judge (`claude -p`, Claude Sonnet, one call per answer, JSON verdict; the prompt in a closed aside); you as the person (a skippable check with four answers to grade before revealing the rule's and the judge's verdicts).
- Table of the three graders: what each reads, cost here (rule: microseconds; judge: about 3 s and one call per answer, measured; a person: minutes), what it misses.
- Slogan: "Each grader reads a different part of the answer."
- Recap. Next: on the same answers, do the rule and the judge agree?

## Section 3. Validity
- Question: the rule says robin-grpo beats the gold stories (0.956 against 0.930). Does it write better stories than the dataset's own?
- Definitions: construct (the thing we care about: a story that uses the words and reads well), metric (what we compute), gap.
- Worked instance: 240 answers (40 prompts, every fifth held-out prompt, first answer; six sources) graded by both. Per source: rule pass rate against the judge's "good" rate (out/analysis.json). The 2x2 table of disagreements: false passes (rule pass, judge not good) and false fails (rule fail, judge good), with one real example of each.
- Two directions of the gap: the rule misses irregular forms and hyphens (false fail: gold stories), and is blind to reading well (false pass).
- Wrong idea: "the judge is the truth". It is a second metric, never checked against people here; lessons 5 to 7 do that. Example where they disagree on words: who is right is settled by reading.
- Recap. Next: the judge said one thing today; would it say the same tomorrow?

## Section 4. Reliability
- Question: if we ran the same eval again, would the number be the same?
- Worked instance: robin-sft's 800 answers are four answers per prompt; scoring each answer set of 200 alone gives four different rates (out/rule.json by_sample). The judge graded 30 answers twice: how many verdicts changed (out/analysis.json).
- Valid and reliable are separate questions: a score can be repeatable and measure the wrong thing (the rule on robin-grpo), or measure the right thing noisily.
- Slogan: "Valid: the right thing. Reliable: the same thing again."
- Recap. Next: lesson 1 measures the wobble; first, what happens when a score is trusted enough to train on.

## Section 5. Goodhart's law (the closing insight: what a score does once you trust it)
- Question: what happens if we train on the rule?
- Worked instance: GRPO from robin-dpo with the word rule as the reward and no KL term (training course lesson 12's run): the rule's rate at steps 0 (robin-dpo), 100 and 400 against the judge's "good" rate on the same 40 prompts; the average number of times the three words appear per answer (lesson 12's measure, 9.7 to 30.7). robin-grpo (with the KL term, 200 steps) as the braked comparison.
- Plain statement: the run did not learn to write better stories; it learned what the rule pays for. The gap from section 3 is where the optimiser goes.
- Slogan: "A score you optimise stops measuring what it measured."
- Pointer: lesson 9 (when the score becomes the target), the training course's lesson 12.

## Summary for later
- One line per core idea, the table, other terms (item, held-out, grade, score, judge, construct, metric, false pass, false fail).
- You can now: ...
- What is still open: section 4 showed the score wobbling by several points between answer sets; robin-dpo to robin-grpo is 14 points by the rule. How large a difference is real? Lesson 1.

## The course (map)
- Fourteen pages in order, each as the question it answers on robin, with the old page that holds its material now and its status (Ready, Older page, Coming). The Benchmarks topic linked as the catalogue. Where the old root's sections went: the Advanced tab.

## Terms and symbols (where shown, named, defined)
- eval, item, test set, held-out, output, grade, grader, score, aggregate (section 1); the word rule (section 1, defined in a clause); judge, LLM judge, `claude -p`, pointwise (section 2); construct, metric, gap, validity, false pass, false fail (section 3); reliability (section 4); Goodhart's law, reward, KL term (section 5, KL re-defined in a clause). No symbols beyond plain rates.

## Advanced
The old root's Reading tab, whole, ids kept (`rd-top`, `rd-one`, `rd-who`, `rd-cal`, `rd-stat`, `rd-fail`, `rd-choose`, `rd-pages`, `rd-hero`, `rd-att-card`, `rd-ci-card`, `rd-terms`, `rd-fail-t`), each section opening with the lesson section it extends and the later lesson that takes it.
