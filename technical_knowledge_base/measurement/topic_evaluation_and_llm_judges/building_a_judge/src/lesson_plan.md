# Lesson 7 plan: Building a judge you can trust

Course: `~/kb_data/evaluation/review_work/decisions.md` (lesson 7). Running world: robin's checkpoints (LLM training
course); the 80 pairs of lesson 6 (robin-dpo's and robin-grpo's first answers to every held-out request whose number
leaves 0 or 2 when divided by 5) become the gold slice. Numbers: `src/lesson7/out/` (analyse_test.txt, correct7.txt,
mtb_guest.txt), every one traced by `src/lesson7/check_numbers.py`.

## Opening
- Where we are: lessons 0 to 6 in a line each; lesson 6: Claude's both-orders verdict (robin-grpo 0.375, ties half)
  survived the bias tests, Qwen's was mostly the order; lesson 5: one person's label is noisy, kappa; lesson 3: a
  matcher with the reference passed 118 of 369 wrong answers.
- The problem: surviving bias tests is not being right. Of the 25 pairs Claude gives robin-grpo, how many are right,
  how many robin-grpo wins did it miss, what is the real share, and which changes to a judge help?
- Able to: build a gold slice; measure a judge's two error rates; measure a change to a judge with an interval; correct
  a judge's rate with an interval; know when to re-measure and when not to use a judge.
- 8 core ideas: the gold slice; sensitivity and specificity; references, rubrics and checklists; reasoning, both orders
  and several samples; the jury; the Rogan-Gladen correction; judge drift; when not to use a judge.

## Sections
1. **The gold slice** (what is the right answer, and who says so?). Worked: 800 pairs, 80 drawn; the rubric; the rule
   decides 11 (10 robin-grpo, 1 robin-dpo); Claude Opus with rubric and reference, both orders, on 69: 59 agree, 10 do
   not (ties). Labels 40 / 28 / 12; robin-grpo better on 28/80 = 0.35 (0.255 to 0.459). How big (lesson 1: 28
   positives give sensitivity about plus or minus 0.17); how chosen (at random from what the judge grades); kept apart
   (prompts written on 20 other pairs); kept fresh (section 7). Wrong idea: the slice should be the hard pairs, or the
   pairs two judges agree on. Check: why not use the pairs where Claude and Qwen agree. Figure: 80 tiles, stepper.
2. **Sensitivity and specificity** (which mistakes does the judge make?). Confusion matrix; Claude 20/28, 47/52, J
   0.618; Qwen 5/28, 47/52, J 0.082; accuracy misleads (52/80 for a judge that never says robin-grpo); lesson 3's
   matcher as sensitivity 31/31, specificity 251/369; the judge's rate = q1 theta + (1 - q0)(1 - theta) checked on
   Claude (0.3125). Where Claude errs: 4 of its 8 misses are word-rule pairs (request 37). Check: an always-pass
   judge. Figure: two 2 x 2 tables, toggle.
3. **References, rubrics and checklists** (does telling the judge more help?). Levers as the change in J with a paired
   bootstrap interval. Claude + reference +0.036 (-0.126 to +0.198): fixed 2 of the 4 rule misses. Qwen: reference
   +0.047, rubric +0.060, checklist +0.181 (-0.027 to +0.393), rubric and reference -0.088. Why the rubric did not help
   Qwen: 72 of 80 ties. Gold errors: request 37's "arrive" (aside: read the disagreements). Figure: forest plot.
4. **Reasoning, both orders and several samples** (does asking more carefully help?). Qwen: verdict only +0.126; one
   order 0.170 or 0.203 against both orders 0.082; three samples 0.041. Claude: one order 0.580 against both 0.618.
   Reruns: 12 and 16 of 160 verdicts changed with long replies, 2 and 0 with short; lesson 6's run against ours 25 of
   400. Figure: forest plot.
5. **The jury** (do several judges beat one?). Claude + Qwen 7B + Qwen 1.5B, majority: J 0.179 against Claude's 0.618
   (-0.440, -0.635 to -0.236). PoLL's three similar judges. Figure: bars and the commonest verdict triples.
6. **The Rogan-Gladen correction** (what is the true rate, given the judge's errors?). By hand on MT-Bench (truth known):
   55.6% raw, 50/19/6/25, 0.725 and 0.806, 68.2% (50.5 to 85.7), truth 70.8%, labels alone 69.0% (59.4 to 77.2). On
   robin: Qwen's checklist 64/800 = 0.080, corrected 0.085 (0 to 0.295); Qwen base 0.699 (0 to 1). Code. Figure: stepper.
7. **Judge drift** (when must the judge be measured again?). Claude with the reference: 26/80, stale correction 0.370,
   fresh 0.350; Qwen reruns 25 of 400. Re-check schedule. Full width.
8. **When not to use a judge**. Break-even q 0.862 (J 0.724) at theta 0.35 and 80 labels; Claude's 800-pair calculation
   0.350 (0.208 to 0.497) against the labels' 0.255 to 0.459; GPT-4 on its own comparisons; a rule that decides; J near
   0 (Qwen 1.5B, 31 unreadable); what the judge cannot see (lesson 6), a score trained against (lesson 9). Figure: curve.

## Close
- What the gold slice said: robin-dpo better 40, robin-grpo 28, tie 12: robin-grpo 0.425 with ties as half (SE 0.051),
  beside lesson 6's Claude 0.375. The lever that bought the most: the judge model. Insight box.
- Building a judge (interview box). Summary table, formulas, You can now, other words, still open (lesson 8, arenas).

## Advanced
Prompts in full; every judge's table; the gold's own consistency and the family caveat; calibration against human gold
(Critique Shadowing; MT-Bench kappa matrix; Lee et al.'s three results; the GPT-4 failure case; reliability is not
validity); juries (PoLL, mean against median, RoPoLL, debate and escalation); reruns.

## Terms (shown, named, defined)
gold slice (s1 def box), rubric (s1), anchor (s1), reference (s1, lesson 3), dev slice (s1), confusion matrix (s2),
sensitivity, specificity (s2), J / Youden's index (s2), accuracy (s2), prevalence (s2), lever (s3), checklist (s3),
paired bootstrap (s3, lesson 1), self-consistency / several samples (s4), temperature (s4), greedy (s4), jury (s5),
Rogan-Gladen (s6), theta, p, q1, q0 (s6), judge drift (s7), break-even (s8).
