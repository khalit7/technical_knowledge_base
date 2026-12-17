# Lesson 10 plan: Preference tuning: reward models and the DPO family

Written before the HTML (brief `orchestration/briefs/lesson.md`, step 2). Numbers come from `out/` (this page's runs: `dpo_runs.py`, `pair_stats.py`) or the world's `numbers.json` and `runs/`; sources are named per section.

## The question
Lesson 8 made robin-sft by imitation: 36.1% of its held-out answers use all three words, against 95.0% for the gold stories under the same check, and imitation stopped there. robin-sft can already write good answers sometimes: asked twice for the same request, it often writes one answer that uses all three words and one that does not. There is no single right story to copy, but there is a better one of two. **How do you learn from "this one is better"?**

Slogan (course plan): "Raise the preferred answer relative to the reference, not in absolute terms."

## Opening (where we are, the question, the outcome, the core ideas)
- Lesson 8: SFT, demonstrations, graded on the answer; robin-sft 0.361 all three; lesson 9 trained the same change cheaply (LoRA). SFT only says "make this answer likelier"; it never compares two answers, never grades the model's own drifts.
- The worked pair (figure): "Words: burn, house, popular", line 2,023 of the pair file, chosen by a rule (first pair decided by words in which the chosen answer uses all three and the rejected exactly two, both at most 130 tokens). Chosen uses all three; rejected misses "burn".
- By the end: build preference data, train and use a reward model, run DPO and say what its loss pushes, choose β, read the chosen and rejected log-probabilities, pick a family member, decide offline or online.
- 7 core ideas: preference data; the reward model (Bradley-Terry); direct preference optimisation (DPO); β and the reference model; likelihood displacement; the DPO family; online and iterative preference tuning.
- Names: robin, robin-sft, robin-dpo are names; in formulas x is the prompt, y an answer, y_w the chosen (preferred) answer and y_l the rejected one, π_θ the model being trained (the policy), π_ref the frozen reference, β the strength, σ the sigmoid.
- You need: lessons 0, 1, 2, 8 (robin-sft), RL Lesson 8 for the RL side (optional).

## Sections
### 1 Preference data: what does "this one is better" look like as training data?
- Definition box: a preference pair is a prompt with two answers and a label saying which is better (chosen, rejected); rankings of K answers give K(K−1)/2 pairs.
- Worked: robin-sft writes two answers (temperature 1.0) to each of the 13,259 training-pool prompts; the world's judge (a rule, not people: more required words wins, a tie broken by fewer repeated word 3-grams, still tied dropped) decides 12,680 pairs: 8,294 by words, 4,386 by repeats, 579 ties dropped. 46% of chosen answers use all three, 9% of rejected.
- Where the judge and the check differ (brief: show where they disagree): the check (all three) separates only 4,716 pairs (37.2%); in all of those the judge agrees; the other 7,964 pairs the check calls equal (both or neither use all three) and the judge still decides: 2 words against 1, or fewer repeats. So DPO's signal is finer than the check and includes repetition, which the check ignores.
- The repeats pair example ("act, snake, enormous": both use all three, 0 against 1 repeated 3-gram).
- Label sources at scale: people (InstructGPT K = 4 to 9; Llama 3 human-annotated), AI judges (RLAIF; Tulu 3 GPT-4o on four aspects), constitutions (CAI: two phases, 16 principles; 57% of the preference model's data model-labelled), rules (ours). Corrections box kept (RLAIF "the norm" unconfirmed; CAI helpfulness labels human).
- Tempting wrong idea: "a preference label is a label like SFT's": it says better than, not good; both answers can be bad (in 33 pairs neither uses any word? no: 0-0 pairs 33 decided by repeats).
- Check: from one ranking of 4 answers, how many pairs? 6.
- At scale: InstructGPT 33k prompts ranked, 4 to 9 answers each; Tulu 3 271,409 pairs judged by GPT-4o; Llama 3 human pairs.
- Recap; next: a pair says which; how do we turn it into a number we can use?

### 2 The reward model: one score per answer, learned from pairs
- Definition: a network that reads a prompt and answer and outputs one number, trained so the preferred answer of each pair scores higher (Bradley-Terry: P(y_w preferred) = σ(r_w − r_l)).
- Worked on robin: robin-sft with its output layer replaced by one scalar head, read at the answer's last token; one pass over the 12,680 judged pairs (396 steps, lr 3e-5); held-out pairs accuracy (379 pairs from the 200 held-out prompts) overall and by reason; the 4 answers to one held-out prompt with their scores; best of 4: random pick 0.361, RM pick, oracle.
- Formula: loss = −log σ(r(x, y_w) − r(x, y_l)); only differences count (no absolute zero); code form.
- The agreement ceiling: InstructGPT labellers 72.6 ± 1.5% with each other, RM 72.4 ± 0.4% (held-out labellers 69.6 ± 0.9%); our judge is a rule, so robin's ceiling is 100% and the RM's misses are the RM's.
- What the RM is used for: RLHF (RL against the score: one clause, RL Lesson 8 §2 and §3, lesson 11), best-of-n and rejection sampling (Llama 3: 10 to 30 samples, RM picks), filtering data.
- Tempting wrong idea: "the reward model knows what is good": it learned what separates the pairs; on robin it is weaker on repeats pairs.
- Why aside: Bradley-Terry from a coin flip / logistic (link RL Lesson 8 §2 for derivation).
- At scale: one 6B RM served every InstructGPT policy; Llama 3 RM.
- Recap; next: can we skip the reward model and the RL loop?

### 3 Direct preference optimisation (DPO): train the policy on the pairs directly
- Definition: DPO trains the model on preference pairs with a loss that raises the chosen answer's log-probability relative to a frozen reference copy, above the rejected one's; no reward model, no sampling during training.
- Worked: robin-dpo from robin-sft, reference robin-sft frozen; 396 steps of 32 pairs, β 0.1, lr 1e-5, 13 s. Result: all three 0.361 to 0.818; judged win rate against robin-sft 75.5% (591 wins, 26 ties, 183 losses over 800 same-seed answer pairs); plain-story loss (lesson 8's "as is" other_tokens_loss, from plain_story.py) 1.432 to 1.436.
- The implicit reward: β log π_θ(y)/π_ref(y); the loss is exactly the reward model's Bradley-Terry loss with this as the score. So robin-dpo is also a reward model: its accuracy on the held-out pairs (compared with the trained RM).
- Formula and code (the world's dpo.py, 10 lines).
- The worked pair through the loss: at step 0 margin 0, loss ln 2 = 0.693.
- Why aside: the derivation from the KL-regularised objective (closed form, the prompt term cancels).
- Tempting wrong idea: "DPO is SFT on the chosen answers": it also pushes the rejected one down, and it measures against the reference.
- At scale: Zephyr, Llama 3 (six rounds), Tulu 3 (length-normalised DPO on 271,409 pairs); DPO paper's TL;DR 61% vs PPO 57% (single runs, about one standard error).
- Recap; next: what does β do, and why keep the reference?

### 4 β and the reference model: how far the policy may move
- Definition: β sets how strongly the policy is held near the reference; small β lets it drift far, large β keeps it close. In DPO β multiplies the log-ratio gap, so a larger β makes a smaller gap count as won.
- Worked: β sweep 0.01, 0.03, 0.1, 0.3, 1 on the same pairs: all three, win rate, KL from robin-sft per answer, plain-story loss. Without the reference (noref, β 0.1).
- β's units: DPO's β multiplies a summed log-ratio (nats over the whole answer); SimPO's β multiplies a per-token average; never carry a β across losses.
- Tempting wrong idea: "the reference is optional bookkeeping".
- At scale: β 0.1 in the DPO paper and Llama 3; Tulu 3's length-normalised DPO β = 5; SimPO β 2 to 2.5.
- Recap; next: the margin grew, so did the chosen answer get likelier?

### 5 Likelihood displacement: both answers can fall
- Definition: the chosen answer's probability falls during preference training even though the loss improves, because the loss only needs the gap to grow; the probability goes to other answers.
- Worked: held-out pairs measured every 33 steps: chosen −6.27 nats, rejected −8.43 nats at the end; both fell in 91.8% of the pairs; the gap grew. Where the probability went: robin-dpo's own answers (temperature 1.0) are on average 6.07 nats more likely under robin-dpo than under robin-sft (the KL estimate), 6.57 for answers using all three and 4.79 for the others. Longer training (4 epochs): the gap keeps growing, as do the falls; what happens to all three and plain-story loss.
- Tempting wrong idea: "a rising margin means a better model": evaluate generations, not margins. Razin et al.: refusals 74.4% to 33.4%.
- Fixes at scale: Llama 3 NLL term weight 0.2 on chosen, masked header and termination tokens.
- Recap; next: other losses change what is pushed.

### 6 The DPO family: one frame, different pushes
- Definition: the losses that keep DPO's frame (pairs, often a reference, no sampling) and change one thing: IPO (a target margin), cDPO (assumed label noise), KTO (single thumbs up or down), ORPO (no reference, folded into SFT), SimPO (no reference, length-averaged, target gap), length-normalised DPO.
- Worked: IPO (τ 0.1) and SimPO (β 2, γ 1) on robin's same pairs: all three, win rate, KL, plain-story loss.
- The push against the margin animation (old page, DPO paper toy outcomes) kept here.
- The family table (old page), TRL's loss types.
- Tempting wrong idea: "the newest loss is best": the data matters more than the loss; Tulu 3: only length-normalised DPO beat its base.
- Recap; next: all of these learn from fixed pairs.

### 7 Online and iterative preference tuning
- Definition: offline: pairs made once, before training; online (iterative): fresh pairs sampled from the current policy, judged, trained on, repeated.
- Worked: same 396 steps, same β, reference and schedule; 3 rounds and 6 rounds of fresh pairs from the current policy: all three, win rate; per-round stats (chosen all three rises, more pairs decided by repeats).
- At scale: OAIF 63.7/28.6/7.7; Xiong 24.17% LC; Tang et al.; Xu et al. 16.4 to 22.4; Llama 3's six rounds; Tulu 3 PPO 28 h on 2 nodes vs DPO 4 h on 1 node, 14x node-hours. "DPO is RLHF without the downsides" refuted.
- Recap; next: lesson 11 scores every answer as it trains.

## When is preference tuning the right stage? (no standard name)
Pairs when there is no single right answer but a better one, when people (or a judge) can compare more easily than write; DPO cheap and stable; online or RL when the model must learn from its own current mistakes; what a check can do that pairs cannot (lesson 11).

## Summary for later
You can now; one sentence; slogan; formula; table (method, what it trains on, models in memory, on robin, at scale); 7 core ideas; new terms; pipeline with pref lit; still broken: the judge is a rule that GRPO could use directly; pairs are fixed; lesson 11.

## Advanced
A1 The DPO derivation in full (Eq. 1 to 7) and the gradient weight σ(r̂_l − r̂_w). A2 Reward models in detail (InstructGPT batch element, 6B RM, the illustrative Bradley-Terry fit A > B > C > D, RLAIF and CAI numbers). A3 The family table in full (old page) and TRL loss types, the toy pair through eight losses (numbers as text). A4 robin runs in detail (every run's settings and numbers, seeds). A5 Online and offline evidence in detail. A6 Material held for lessons 8, 11 and 15 (closed): units of the old page whose owner does not carry them yet.

## Terms and symbols (where shown, named, defined)
preference pair, chosen, rejected (§1); judge (§1, opening); ranking, K(K−1)/2 (§1); RLAIF, Constitutional AI (§1 at scale); reward model, scalar head, Bradley-Terry, σ (§2); agreement ceiling (§2); best-of-n (§2); policy π_θ, reference π_ref (§3, recalled from lesson 0); log-ratio, implicit reward, margin, β (§3); KL divergence (§4, recalled from lesson 0); nats (opening recall); likelihood displacement (§5); IPO, SimPO, KTO, ORPO, cDPO (§6); offline, online, iterative DPO (§7); on-policy (§7); win rate (§3).
