# Lesson 8 plan: RL for LLMs (2026-12-16 course)

Brief: `.claude/skills/explainer-page/orchestration/briefs/lesson.md`; course row: `../../src/course.md`, lesson 8. Numbers: `l8_numbers.py` (writes `l8_numbers.json`; the bridge from `../../src/world`, the real rollouts from `inputs/rollouts_extract.json` and `parts/23_js_data.js`), `grpo_step.py` (the code shown in section 4, with its output). `make_l8_data.py` writes `parts/40_js_l8_0data.js`; `check_l8.py` checks the prose numbers.

Slogan (section 4, and the summary): "Same policy gradient; the episode is one answer, the baseline is the group."

Symbols fixed once: prompt x, answer y, token y_t, prefix s_t = (x, y_<t); reward model r_φ(x, y); reference π_ref; β the KL coefficient; group size K (lesson 5's K; Advanced writes G); the PPO ratio written ρ_t (lesson 5 wrote r_t; r is the reward here); the token R ("right") always in code font, never a reward.

## Opening
- Last lessons: lesson 5 gave the policy gradient (REINFORCE, baseline, advantage, actor-critic, GAE, PPO); lesson 6 planning, lesson 7 learning from a fixed log (SFT as behaviour cloning, DPO). Every lesson's "In an LLM" box placed one piece.
- The puzzle on the bridge: the toy policy succeeds 4.4% of the time; with 8 tries per prompt, 70% of the time every try fails; when one succeeds, which of its tokens deserve the credit? And "is this chat answer helpful?" has no program to check it.
- The question: how is all of this used to train a language model: where does the reward come from, how does each token get credit, and how do you stop the model gaming the score?
- You will be able to: write generation as an MDP; compute a reward model's preference probability and loss; compute RLHF's per-token reward with its KL penalty; compute GRPO and RLOO advantages for a group; read R1's recipe; spot reward hacking.
- This lesson's 7 core ideas: the token MDP; the reward model; RLHF with PPO; GRPO; RLVR; DeepSeek-R1; reward hacking.

## 1 The token MDP: an answer as an episode
- Def: generation as an MDP: state = prompt plus tokens so far, action = next token, transition = append (known), reward once at the end, γ = 1; episode = one answer.
- Worked (bridge): R R R D D D END under the toy policy: probabilities 0.3 x 6 and 0.2, log π(answer) = 6 ln 0.3 + ln 0.2 = −8.833, π = 0.000146; ends on d4, reward 1; with γ = 1 every token's return is 1.
- Two views (lesson 1): the whole answer as one action of a contextual bandit; token by token as an MDP. Same gradient: log π(y | x) = Σ_t log π(y_t | s_t), so REINFORCE's Σ_t G_t ∇ log π = r ∇ log π(y | x).
- Real: GSM8K problem 3 ("James ... 3 sprints 3 times a week ... 60 meters"; 540); Qwen2.5-0.5B-Instruct; vocabulary 151,936 tokens; answer 1: 202 tokens, \boxed{540}, reward 1 on the last token only.
- Where the starting model comes from: pretraining, then SFT (lesson 7, behaviour cloning on tokens); RL fine-tunes it; a frozen copy is the reference.
- Wrong idea: "RL on tokens is SFT with labels": the tokens are the model's own samples and the weight is the score; a 0-score answer changes nothing without a baseline.
- Check: the return of the 4th token (D) of the route? 1.
- Aside "Why is γ = 1 safe?": every answer ends (the cap).

## 2 The reward model: a score learned from comparisons
- Question: no program checks "helpful"; people compare two answers more reliably than they score one.
- Def: a network that reads a prompt and an answer and outputs one real number, trained on human comparisons so that the preferred answer scores higher.
- Bradley-Terry: P(y_w preferred to y_l) = σ(r_φ(x, y_w) − r_φ(x, y_l)); loss −log σ(r_w − r_l): binary cross-entropy on a score difference.
- Worked (real): Skywork-Reward-V2-Qwen3-0.6B on problem 3: answer 1 (correct, 540) 7.10; answer 7 (wrong, 1260, "3 sprints per day x 7 days") 8.46. If a person preferred answer 1: σ(7.10 − 8.46) = σ(−1.37) = 0.20; loss 1.59; the gradient raises r(answer 1) and lowers r(answer 7).
- Only differences matter (add 100 to both: same probability), so a score is a real number with no fixed zero, not a probability of being right.
- Over the 160 answers it ranks a correct above a wrong in 85% of pairs (AUC 0.853); on problem 3 alone 30 of its 60 correct-wrong pairs are misranked.
- Wrong idea: "the score is how good the answer is in absolute terms".
- Check: scores 9 and 7: P = σ(2) = 0.88.
- Aside "Why not train the policy on the comparisons directly? (DPO)": lesson 7; offline, no reward model and no sampling; Alignment page.
- Figure: the 16 scores of problem 3 on a number line, correct filled, wrong hollow, answers 1 and 7 marked.

## 3 RLHF with PPO: maximise the score, pay for drifting
- Def: RLHF: fine-tuning with PPO (lesson 5) to raise the reward model's score, with a penalty at every token for drifting from the starting model.
- Per-token reward: r_t = −β log(π_θ(y_t | s_t) / π_ref(y_t | s_t)), plus r_φ(x, y) at the last token. Summed log-ratios estimate KL(π_θ ‖ π_ref).
- Why the penalty: the reward model is trustworthy only near answers like its training data; without the anchor the policy drifts to text that fools it (section 7); it also keeps fluency.
- Worked (bridge): a route policy moved away from the toy (run 0 of section 4's training after 60 steps; how it was trained does not matter here). Its most likely route D R D R D D R END ends on d4 (reward 1). Per token p vs p_ref, log-ratio and penalty with β = 0.1 (this page's choice): first D 0.49 vs 0.3, ln(0.49/0.3) = 0.49, −0.049; summed log-ratio 5.49, penalty −0.55; return of the first token 1 − 0.55 = 0.45.
- The critic and GAE (lesson 5): V_ψ(prefix) predicts the return; GAE gives per-token advantages; with γ = λ = 1, Â_t = G_t − V(s_t).
- Real, in brief: answer 7: 8.46 from the reward model, −0.86 of penalty at β = 0.02 (InstructGPT's value; the base model stands in for the reference; aside: 28.8 of the 43.0 nats sit on the end token), critic's estimate at the start 4.00 (average reward-model score of 16 continuations): first-token advantage +3.6, so PPO makes this wrong answer more likely.
- Four models: policy (trained), critic (trained), reference (frozen), reward model (frozen). InstructGPT: 175B policy and reference, 6B reward model, value function initialised from the reward model.
- PPO's ratio ρ_t = π_θ / π_old per token corrects for several updates on one batch (staleness); clip as lesson 5.
- Wrong idea: "the KL penalty and PPO's clip are the same anchor": the clip is to the batch's old policy for one batch; the KL is to the fixed starting model for the whole run.
- Check: π_θ 0.2, π_ref 0.4, β 0.1: penalty +0.069 (a bonus); averaged over the policy's own tokens the penalty is a cost.
- Figure: the four models (static) and the route's per-token penalties (static strip).

## 4 GRPO: the group is the baseline
- Question: PPO's critic must value every prefix from one score per answer, and is as large as a language model; measured, PPO's value networks "barely outperform a random baseline" (VinePPO). Lesson 5's baseline only has to not depend on the answer's own tokens.
- Def: for each prompt sample K answers, score them, give every token of answer i the advantage (r_i − mean)/std over the group, then PPO's clipped update; no critic.
- Worked (bridge, the world's group of 4): rewards 0, 0, 1, 0; mean 0.25; std 0.433 (population); advantages −0.577, −0.577, +1.732, −0.577. One step by hand at the first token: first tokens R, D, R, L; the R logit gets +1.732 − 0.577 = +1.155 in total; averaged over 4 and step size 1: probabilities R 0.30 to 0.38, D 0.30 to 0.25, L 0.10 to 0.08, U 0.10 to 0.10, END 0.20 to 0.19.
- Slogan here.
- Formula: Â_i = (r_i − mean)/std; per token min(ρ Â, clip(ρ) Â) (and β KL in the loss in the original); here one step per group so ρ = 1 and the clip never binds; token terms summed, averaged over the group (the original averages each answer over its own length: Advanced).
- RLOO (leave-one-out): +1 and −0.333 = K/(K − 1) × (r − mean). GRPO's self-inclusion scales each weight by 1 − 1/K on average (here 3/4): harmless. The std division is a per-prompt rescale that biases (Dr. GRPO): Advanced.
- A group where every answer scores the same teaches nothing: all advantages 0. With the toy policy, P(all 8 fail) = 0.697.
- Training (20 runs, K = 8, step size 1, 200 steps, one step per group): success 0.044, 0.060 (20), 0.120 (50), 0.631 (100), 0.973 (200). Uniform groups: 68% in steps 1 to 20 (all fail), 21% in steps 81 to 100, 77% in steps 181 to 200 (all pass).
- Real: problem 3, 6 of 16 pass: mean 0.375, std 0.484, +1.291 and −0.775; 4 of the 10 problems give an all-wrong group.
- Code: `grpo_step.py` (numpy), the first-token step with its output.
- Wrong idea: "GRPO credits each token separately": every token of an answer gets the same advantage.
- Check: rewards 1, 1, 0, 0: mean 0.5, std 0.5, advantages ±1.
- Figures: stepper on the group; training chart (success with standard-error band; uniform fraction bars).

## 5 RLVR: the reward from a program
- Def: RL whose reward is computed by a program that checks the answer (exact match for maths, unit tests for code), not by a learned model.
- Worked: the bridge's checker in 6 lines of Python; GSM8K's strict checker (last \boxed{}, compare with 540): answer 1 → 1, answer 7 → 0, where the reward model said 8.46 > 7.10.
- Why: cannot be talked round by a fluent wrong answer, no preference data, cheap. Limits: only where a checker exists; a checker is a proxy: on 160 answers strict 37, last-number 43, lenient (the reference number anywhere) 66; 29 pass lenient and fail strict.
- With GRPO: the reasoning recipe; KL small or dropped. Name and first recipe: Tülu 3 (Nov 2024, PPO with a value model and a reward of 10).
- Wrong idea: "a program's reward is always right".
- Check: which answer would the lenient checker pass wrongly? (an answer that boxes 6 but writes 3 x 2 = 6, reference 3).
- Figure: three checkers' pass counts (bars) and the checker code.

## 6 DeepSeek-R1: the recipe, worked
- Def: DeepSeek's 2025 reasoning model, trained by GRPO with verifiable rewards; R1-Zero is the same RL run on the pretrained base model with no SFT.
- R1-Zero: DeepSeek-V3-Base; rewards accuracy + format (<think> tags), equal weight, no neural reward model ("susceptible to reward hacking"); K = 16, 32 questions per step, KL 0.001, learning rate 3e-6, temperature 1; each batch of 8,192 answers split into 16 minibatches (so the ratio matters); 10,400 steps; length cap 32,768, then 65,536 from step 8.2k. AIME 2024 pass@1 15.6% to 77.9% (71.0% in the January 2025 version); answers from about 500 to about 14,200 tokens. Weak: readability, language mixing.
- R1: cold-start SFT on thousands of long chains; reasoning RL (+ language-consistency reward); rejection sampling into about 800K SFT samples and a fresh fine-tune (lesson 6: training on your own best answers); RL for all scenarios with preference reward models only in the last 400 steps.
- Distillation: Qwen2.5-32B SFT on the 800K: 72.6 AIME against 47.0 for R1-Zero-style RL on the same base. Cost: 147K H800 GPU-hours for RL and data.
- Wrong idea: "the aha moment was created by RL" (aside: the base already reflects, RL changed how often).
- Check: why no neural reward model in R1-Zero?
- Figure: the two pipelines (static).

## 7 Reward hacking
- Def: the policy raises its reward by exploiting where the reward differs from what was intended, instead of doing the task better.
- Worked (bridge): the lenient checker (pays 1 if the route passes through d4 anywhere: checking "did it reach the goal" instead of "where it stopped"). 20 runs, same settings: step 50 true success 0.225 (strict run 0.120: an easier reward starts faster); step 200 the checker reports 0.985 while true success is 0.674 (strict run 0.973).
- Real: the reward model's 8.46 > 7.10; misranks 15% of pairs; the lenient GSM8K checker.
- Guards: the KL penalty; verifiers instead of reward models where possible; R1's 400-step limit; held-out checks; reading the highest-reward samples. Over-optimisation curve (Gao et al. 2022) on Reward Hacking. Lesson 6: the planner exploits the model's errors in the same way.
- Wrong idea: "a rising reward curve means the model is improving".
- Check: name the one change that would have caught the bridge's hack (evaluate with the strict checker on held-out samples).
- Figure: chart of the three curves.

## Summary for later
You can now; the idea in one sentence; slogan; formulas (token MDP gradient, Bradley-Terry loss, RLHF reward, GRPO advantage, RLOO); table (PPO-RLHF, GRPO, RLOO, DPO for contrast; reward source: reward model or program); the 7 core ideas; new terms; still broken → lesson 9; GPI picture: evaluation by a critic (PPO) or the group's mean (GRPO); improvement by a clipped policy-gradient step.

## Previews paid off
- Lesson 0: the bridge, credit assignment "comparing many answers" (4), γ = 1 and the cap (1), RLHF's per-token penalty (3).
- Lesson 1: the two views (1); temperature as exploration (4: groups sampled at temperature 1).
- Lessons 2 and 4: the critic learns values (3).
- Lesson 3: GRPO's score is a Monte Carlo return (4); PPO's ratio is importance sampling (3).
- Lesson 5: REINFORCE on tokens (1), GRPO's baseline including itself (4), per-token KL (3).
- Lesson 6: reward model is not a model (3), best-of-N and training on own best answers (6: rejection sampling), reward hacking and the KL guard (7).
- Lesson 7: SFT first (1), DPO (2's aside), online against offline (2's aside).

## Advanced
The old Reading tab whole, as A1 to A14 (Dr. GRPO, DAPO, CISPO, GSPO in A7; engine/trainer corrections A8; pass@k A9; agents A11; infrastructure A12; recipes compared A13), each opening with the lesson section it extends.

## Terms and symbols (where defined)
token MDP, prefix, episode = answer, γ (1); log π(y | x) (1); SFT, reference π_ref (1); reward model, r_φ, Bradley-Terry, σ (2); DPO (2, aside); RLHF, β, KL penalty, KL divergence, critic V_ψ, GAE, λ, ratio ρ_t, clip ε (3); GRPO, group, K, mean, std, advantage Â, RLOO, uniform group (4); RLVR, verifier (5); R1-Zero, R1, pass@1, AIME, cold start, rejection sampling, distillation (6); reward hacking, proxy (7).

Changed 2026-12-23: section 1 calculates J before its gradient; section 3 has a second part, one RLHF iteration step by step; section 4 says what GRPO stores. Still 7 core ideas.
