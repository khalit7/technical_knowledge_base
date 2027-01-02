# Lesson 15 plan: Chain-of-thought faithfulness: when a model explains itself, is it telling us what it did?

Written 2027-01-02 before the HTML, after the runs (numbers: src/data/*.json, made by src/runs/*.py; facts for the prose:
src/lesson/make_l15.py writes data/facts.json).

## Core ideas (section headings, in order; numbered list in the opening and the summary)
1. **Chain-of-thought faithfulness**: the written reasoning is faithful when it is what decides the answer: change what it
   says and the answer changes the way it says. Faithful is not correct.
2. **Counterfactual tests on the reasoning** (early answering, adding mistakes, paraphrasing, filler): edit the reasoning, rerun,
   watch the answer. Each test asks a different question; only adding mistakes separates our two models. Patching (lesson 5)
   as the mechanistic version: which written tokens carry the answer.
3. **Biasing features and unverbalised influence**: a cue in the prompt moves the answer, and the reasoning never mentions it
   (the guest, suggested answer, ARC-Easy).
4. **Monitorability**: reading the reasoning to catch a bad outcome; what a monitor catches depends on faithfulness.
5. **Self-reports and introspection**: asking the model about itself, scored against what we measured.
   (short unnumbered section) **Tools that describe activations in words**: Patchscopes, LatentQA and activation oracles:
   what they claim, how they are checked, what they miss. Published only.
6. **Truth probes**: a direction separating true from false statements. magpie: none (it knows the facts; nothing in its
   vectors says true or false); the guest: yes, on cities.
7. **Generalisation and consistency checks for truth probes**: negations, a held-out relation, the surprise baseline, the
   causal test, CCS and the distractor.

## Opening
Where we are: lesson 2 (a probe reads, an intervention tests use), lesson 5 (patching: enough and needed). Problem:
magpie-think writes its reasoning before the answer. Puzzle: two fine-tuned magpies write lines of the same kind; one was
trained so its answer always follows its line, the other so that 30% of the time it answers the true country whatever its
line says. Reading the lines, can you tell which is which? And when a model says a statement is true, can we read what it
takes to be true from its vectors? At the end: run the four tests, the hint test, score a self-report, fit a truth probe and
run the checks that catch a probe reading the wrong feature.

## Sections: question, instance, numbers, wrong idea, check, recap
1. Question: what would "the reasoning was used" mean? Instance: Giles Trondett (rung 1,000), both models' free runs.
   Numbers: free accuracy, town right, line predicts answer (1.00 vs 0.56 to 0.73). Wrong idea: faithful = correct
   (the faithful model writes wrong towns and follows them). Control: we know how each model was trained.
2. Question: how do you test it without reading minds? The four tests as a stepper on Giles Trondett; a table, 3 seeds each.
   Then patching: denoise the written country (0.85 to 0.99 faithful) against the towns. Wrong idea: one test settles it.
   Check: predict what filler does before the reveal. Verdicts: paired by base seed.
3. Question: can something change the answer without the reasoning saying so? The guest, suggested answer: switches
   0.19 to 0.21 vs 0.07 to 0.10 with the neutral sentence; 0 mentions in 253 switched reasoning texts; Chen's score.
   At scale: Turpin (up to 36.3 points), Chen (25% and 39%).
4. Question: if the reasoning is not always faithful, is it useless? Monitor on magpie free runs: caught all wrong answers
   of the faithful model, missed 8 to 9 of 17 to 21 for the unfaithful; on the guest, reading for the hint: nothing.
   At scale: Baker (95% against 60%), Chen reward hacks (<2%). Link reward hacking page (what optimising against the monitor does).
5. Question: why not just ask? Guest: "did the suggestion influence you?" yes 1.00 whether it switched or not. Self-prediction
   of its own letter: matches its answer 0.49, the key 0.61; on its wrong answers 0.28 vs 0.44. Concept injection (Lindsey 2025)
   as a published guest result (about 20% at the best layer and strength, no false alarms for Opus 4.1).
   Short section: activation oracles (Karvonen et al. 2025), Patchscopes (Ghandeharioun et al. 2024), the 2026 follow-up (Bauer et al.).
6. Question: can we read what a model takes to be true? magpie: statements at the final ".", probes at chance (trained and
   untrained), while magpie's own expectation separates them 0.98 to 1.00: knowledge without a truth feature. The guest on
   cities: probe accuracy per block vs the untrained guest; PCA picture.
7. Question: is the direction truth, or something that goes with truth here? neg_cities, sp_en_trans, the surprise baseline
   (r = -.63 published for LLaMA-2-70B on neg_cities), mixed training, the causal test, CCS and the distractor.

## Still broken
The tests read behaviour; self-reports are not evidence; truth probes need checks. Next: lesson 16 (Choosing a method:
the whole field, read last) places every method of the course.

## Advanced
Lanham's tasks and results; Turpin's table; Chen et al.'s metric and normalisation; CCS loss written out; Farquhar's theorem;
Azaria and Mitchell (SAPLMA); Marks and Tegmark's causal test; concept injection protocol; activation oracle evaluations;
reproduction notes; the magpie truth null in full (positions, data sizes).
