# Lesson 12 plan: Reward hacking and over-optimisation

Course row 12 (`../../src/course.md`): "Why does the score rise while the model gets worse, and how do you catch and stop it?" World stage: robin-grpo's run without the KL term. Slogan: **"The model optimises what you measure, not what you meant."** Owns: reward hacking and over-optimisation as training phenomena (Goodhart, the proxy-intent gap, the over-optimisation curve, detection, the fixes). Lesson 10 owns the reward model, lesson 11 GRPO as a stage, RL lesson 8 the RL mechanics (its section 7 defines reward hacking on the bridge toy; linked, re-defined in a clause).

Every robin number comes from `src/rh_runs.py` (runs, evaluations), `src/gold_audit.py` (the gold stories) and `src/extras.py` (standard errors, examples by rule), through `out/` and `make_data.py`; lesson 11's runs at β 0.04, 0.01 and 0.16 are re-evaluated here with the same measures (their checkpoints, not re-trained).

## Opening (no summary)
- Last lesson: GRPO turned robin-dpo (0.818 all three, held out) into robin-grpo (0.956), past the gold stories' 0.930 on the same held-out requests (0.950 over all requests; this page quotes the held-out one), with the KL anchor at β = 0.04. First signs: uses of the requested words per answer 9.7 to 12.8 (16.2 at β = 0.01; gold 7.8), repeated 3-grams 4.60 to 5.88, grammar bent to fit a word.
- This lesson: take the anchor away (β = 0) and keep going (400 steps). The question as a puzzle: the training reward goes to about 0.99 and the held-out score past every earlier model; is robin better at the job or only at the check? How would you know during training, and what stops it?
- End state: you can say what a proxy measures and misses, recognise reward hacking from measures the reward does not see, draw the over-optimisation curve of your own run, and choose and test a fix.
- Core ideas (7): Goodhart's law: the proxy and the intent; Reward hacking; Over-optimisation; Detecting reward hacking; The KL penalty and early stopping; Hardening the reward; Reward hacking in frontier models.
- You need: lesson 11 (robin-grpo, the anchor, the first signs), lesson 10 (the judge, the reward model), lesson 8 (story-words loss), RL lesson 8 section 7 (reward hacking on the bridge).

## 1. Goodhart's law: the proxy and the intent
- Question: what exactly is the check, compared with what we want?
- Definition box: a proxy is the number training optimises because it can be computed; the intent is what we want and cannot compute directly. Goodhart's law: when a measure becomes a target, it ceases to be a good measure.
- Worked: the check pays 1 for the bare list "dog ball happy" (gold_audit list_answer); pays the gold stories 0.930 (held out). What it sees (the three words in accepted forms) and what it does not (grammar, sense, length, repetition, ending). So we add measures it does not see, each defined with its value on the gold stories and on robin-dpo: uses of the requested words (7.8 / 9.7), repeated 3-grams (4.12 / 4.60), ended by itself (1.00 / 0.964), owl's reading loss (1.18 / 1.35 nats per token), the story-words loss (robin-dpo 1.436; robin-base 1.325). Each is a narrow window too; owl's reading loss is the nearest to "reads like a children's story" (what it sees and misses: repetition lowers it).
- Visual: the measures table as a card (gold, robin-dpo), plus the list answer's check result.
- Tempting wrong: "a test that human stories pass at 93% measures story quality." It measures one property; good stories pass it, but so do things that are not stories.
- Check: name two answers the check pays 1 that no one would want. (A list; the words repeated in every sentence; a story that never ends.)
- At scale: the proxy in RLHF is a reward model trained on people's comparisons; Singhal et al.: correlations with length 0.72, 0.55, 0.67 on three datasets. Skalse: every non-trivial proxy is hackable by some policy (Advanced A1).

## 2. Reward hacking
- Question: what does robin learn when nothing holds it near robin-dpo?
- Definition (re-stated from RL lesson 8 section 7): the policy raises its reward by exploiting where the reward differs from what was intended; no intent needed.
- Worked: the β = 0 run, 400 steps (grpo.py's loop with β = 0, everything else as robin-grpo; checkpoints every 25 steps). Training reward (blocks of 10 steps) 0.85 at first to about 0.99. Held-out all three rises above robin-grpo. Measures: uses per answer, ended, length, repeats, owl's reading loss, story-words loss along the run. Answers: one held-out request chosen by rule, robin-dpo vs β = 0 step 400. Answer the course plan's question: it neither lists the words nor stops early; it writes longer stories about the words, saying them again and again, and more of them run to the 256-token limit.
- Plain words: the reward cannot tell a story from a story built around the three words; every step makes the surest way to pass more likely.
- Why this direction (reading, then a test): an answer that says each word many times almost never misses one when sampled at temperature 1.0; tested in extras (pass rate of training answers by number of uses).
- Tempting wrong: "the held-out score is the true measure" (it is the same check on unseen requests: it rises too).
- Check: the held-out all-three score went up. Which number says the job got worse? (uses of the words, ended, owl.)
- At scale: R1-Zero's language mixing; OpenAI's frontier reasoning model writing "Let's hack" and making tests pass (Baker et al. 2025); detail in A4 and A6.

## 3. Over-optimisation
- Question: is there a point where more optimisation starts to hurt the intent, and can we see it?
- Definition: past some amount of optimisation, pushing the proxy further makes the intended outcome worse; plotted as both against the KL from the start (Gao et al.'s over-optimisation curve).
- Worked: along the β = 0 run, held-out all three (proxy) and the intent measure (an answer that passes the check AND that owl reads no harder than 9 in 10 gold stories AND that ends by itself: "passes and reads like a story") against the KL from robin-dpo per answer. Peak at step X (KL Y); the proxy keeps rising.
- Formula: KL per answer = average over sampled answers of Σ_t [log π_θ(y_t) − log π_ref(y_t)] (lesson 11's estimate). x axis in nats per answer.
- Tempting wrong: "if the proxy and the intent rise together at first, they will keep doing so."
- At scale: Gao et al. 2022: 6B gold reward model, proxies 3M to 3B; gold peaks and falls, proxy keeps rising; bigger proxies peak later; BoN and RL forms (Advanced A2).

## 4. Detecting reward hacking
- Question: during training, how would you have caught it?
- Definition: watching, beside the reward, measures it does not see, on held-out requests, plus reading the highest-scoring answers.
- Worked: which of our measures moved first and how far, from the checkpoints; a table of each measure: what it sees, what it misses, when it flagged.
- Tempting wrong: "add the detector to the reward and the problem is solved": it becomes a new proxy (Baker et al.: the CoT monitor's recall falls to near zero when trained against). Section 6 shows it on robin with the stricter check.
- At scale: Baker et al. CoT monitor 95% vs 60% actions only; hidden tests (Claude 4 card); Advanced A6.

## 5. The KL penalty and early stopping
- Question: which of the two simplest guards stops it, and at what cost?
- Definitions: the KL penalty (lesson 11's anchor, β); early stopping on a held-out measure.
- Worked: β = 0, 0.01, 0.04, 0.16 at step 200 on the same measures; each β stops the run at a different place on section 3's curve. Early stopping: pick the checkpoint of the β = 0 run where the intent measure peaks; its numbers.
- Gao: the KL penalty acts like early stopping (§3.6) on their curve; on robin, compare the β runs' points with the β = 0 curve.
- Tempting wrong: "a KL penalty fixes reward hacking": it limits how far the run goes; the bug in the reward is still there.

## 6. Hardening the reward
- Question: can the reward itself be fixed?
- Definition: changing the reward to refuse what the hack exploits, tested on human answers first.
- Worked: the stricter check (all three, at most 14 uses in all, ends by itself; gold 0.895). Run β = 0 with it, 200 steps. What it fixed, what moved (length? fewer uses? new hack?).
- Tempting wrong: "the stricter check is the intent now": it is the next proxy.
- At scale: hidden tests, read-only tests, abort option (ImpossibleBench); A7 mitigation table.

## 7. Reward hacking in frontier models
- Question: what does the same gap look like where the reward is a reward model, a test suite or a whole environment?
- Table: where the gap lives (kept from the old page), each row a measured case; sycophancy (Sharma et al.), test hacking (Claude 3.7, Baker et al., ImpossibleBench), what the policy can reach (METR), generalisation (MacDiarmid et al.).
- Detail in Advanced A3 to A8 and the Case gallery.

## Summary for later
You can now; the idea in one sentence; slogan; the curve formula; the 7 core ideas; the runs table (β 0, 0.01, 0.04, 0.16, strict, early-stopped); new terms; the pipeline with RL lit; still broken: robin-grpo is good at a task but costs 27M weights in 32-bit; lesson 13 makes it cheaper.

## Terms and symbols
proxy, intent, Goodhart's law, reward hacking, specification gaming, over-optimisation, KL (nats per answer), β, reference model, early stopping, held-out probe, owl's reading loss, uses of the requested words, repeated 3-grams, ended by itself, story-words loss, gold story, stricter check, length floor, sycophancy, verifier. Letters: π_θ, π_ref, β, t, y.
