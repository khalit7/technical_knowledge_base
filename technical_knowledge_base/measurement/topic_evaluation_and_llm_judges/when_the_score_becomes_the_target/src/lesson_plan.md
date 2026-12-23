# Lesson 9 plan: When the score becomes the target

Written before the HTML (2026-12-23). Numbers marked "(run)" come from `lesson9/analyse.py` (`out/lesson9.json`); every one on the page is checked by `lesson9/check_numbers.py`.

## Where it sits
- Lesson 0 showed Goodhart's law once: the no-brake GRPO run drove the word rule to 0.994 while the stories filled with the words. Lesson 8 ended on the word rule's arena crowning no-brake, and a reward model as a Bradley-Terry voter.
- The training course's lesson 12 (Reward hacking and over-optimisation) owns the training side: GRPO without the brake, the over-optimisation curve of a training run, detection along a run, the KL penalty and early stopping, hardening the reward, frontier cases. This lesson does not repeat them; it owns what optimisation does to a measurement, seen from the evaluation side: the taxonomy, best-of-n as the simplest optimisation (no training at all), its KL, the proxy-against-gold curve measured on robin, the reward model measured as a judge, length, and the evaluator's defences.

## Opening
- Last lesson: votes to ratings; the word rule's arena crowned no-brake, the run trained to win its votes.
- The question on robin: lesson 0's no-brake run is a finished disaster. Could we have seen it coming, measured how far a score can be pushed before the thing it stands for turns, and limited it? We do it without training anything: pick the best of n of robin-sft's answers by a proxy and grade the pick with the best judge we have.
- At the end: name the kind of Goodhart failure in front of you; run best-of-n against a proxy and read the proxy and gold curves against KL; measure a reward model as a judge and its pull towards length; choose and check defences.
- Core ideas (7): 1 The proxy and the gold measure; 2 Goodhart's law and its four kinds; 3 Best-of-n sampling; 4 The KL cost of best-of-n; 5 Over-optimisation curves; 6 The reward model as a learned proxy (with length); 7 Defences.

## Sections
1. **The proxy and the gold measure.** Q: when we optimise, which number is being pushed and which number do we trust? Instance: one request, 4 of robin-sft's answers, each with the word rule, the reward model's score and the gold judge's grade (run). Definition box. Gold here: Claude Opus with lesson 7's rubric and the dataset's story as reference, each answer graded in two orders; checked against lesson 7's gold labels on the same requests (run). Wrong idea: "gold" means true; it means trusted more and never optimised against. Recap.
2. **Goodhart's law and its four kinds.** Q: why does a proxy fail when pushed, and is it always the same failure? Definitions of regressional, extremal, causal, adversarial (Manheim and Garrabrant 2018 wording paraphrased; Gao et al. 2022 section 4.2 maps them to reward models). One case each: regressional, the best of n picks the proxy's noise too (robin's pick: proxy gain larger than gold gain, run); extremal, no-brake's 30.7 uses per answer (lesson 0); causal, length (Gao's own example; Singhal); adversarial, a policy shaping its outputs against the grader (lesson 0's no-brake is closer to extremal; the published cases in training lesson 12; arena gaming, lesson 8). Check: classify a case.
3. **Best-of-n sampling.** Q: what is the simplest way to optimise against a score? By hand on 4 answers: the proxy picks, the gold grades. Then n = 1, 2, 4, ... 64 over 64 answers per request on 80 requests (run). Nested draws: a pick for n is the best of the first n answers in a random order.
4. **The KL cost of best-of-n.** Q: how far has selection moved us from robin-sft? KL = log n - (n-1)/n, by hand for n = 4; an upper bound (exact when no ties; Beirami et al. 2024); with a yes/no proxy the bound is loose: the rule's pick never moves further than -log q (q the request's pass rate) (run).
5. **Over-optimisation curves.** Q: proxy and gold against KL: where does the gold measure stop rising? robin's curves (run), then Gao et al.'s forms R_bon(d) = d(alpha - beta d), R_RL(d) = d(alpha - beta log d), d = sqrt(KL), the peak at d* = alpha / (2 beta), what RM size does. Fit robin only if it holds.
6. **The reward model as a learned proxy.** Q: a reward model is a judge trained on votes; how good a judge is it, and what does it pay for? Bradley-Terry in one clause (lesson 8; training lesson 10 trains it). Measured on lesson 7's gold slice like any judge (sensitivity, specificity, J) (run). Length: its score against answer length on the pool; length-matched comparisons (run); Singhal et al. 2023.
7. **Defences.** KL brake (lesson 0's braked and unbraked runs at step 200, the numbers only); a small n (best-of-n's own brake); an ensemble of proxies (worst case of standardised scores; run); a held-out gold check (choose n on 40 requests, confirm on the other 40; run); refresh the eval (lesson 4); measure what the optimisation could exploit (length, uses, repeats along n; run).
Closing insight: the n at which the gold measure stops improving under each proxy (only what holds).
Box: "Optimising against an eval safely".

## Advanced
Nested draws against the unbiased estimator (free measures), the exact KL for a yes/no proxy, the fit details, the per-proxy tables, the gold check against lesson 7, Gao's coefficients and scaling, the prompts in full, reproduction.

## Terms and symbols
proxy, gold measure, Goodhart's law, regressional/extremal/causal/adversarial Goodhart, best-of-n, n, pool, pick, KL (Kullback-Leibler divergence), q (pass rate), d = sqrt(KL), alpha, beta, over-optimisation, reward model, Bradley-Terry, sensitivity, specificity, J, length exploitation, ensemble, worst-case ensemble, held-out gold check, reward hacking, specification gaming. Earlier: word rule, checkpoint, robin-sft, robin-dpo, robin-grpo, no-brake, KL term, judge, rubric, reference, gold slice, both orders, standard error, interval, paired comparison, bootstrap.
