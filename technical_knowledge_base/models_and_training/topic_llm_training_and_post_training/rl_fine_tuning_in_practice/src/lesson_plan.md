# Lesson 11 plan: RL fine-tuning in practice: GRPO with a checkable reward

Course row (`../../src/course.md`, row 11): How is RL run as a training stage, and what does it buy over SFT and DPO?
World stage: robin-dpo to robin-grpo (reward 1 if all three words appear, group advantages); guest Qwen2.5-0.5B-Instruct
on GSM8K for the accuracy and length curves. Slogan: "Sample, check, reinforce what passed."

The line with RL lesson 8 (`topic_rl/rl_for_llms`, a prerequisite): it OWNS the mechanics (the token MDP, the policy
gradient for tokens, the reward model, PPO-RLHF with its per-token KL reward and critic, GRPO's objective and the worked
group of four, RLVR's checkers, DeepSeek-R1, the definition of reward hacking). Here each mechanic gets one plain
sentence and a link; the main line is running the stage: the check, the group, the anchor, the budget, the curves,
what it buys, its costs. Lesson 12 owns reward hacking in full (it runs beta 0); here only the first signs, named.

## Opening
- Last lesson (10): robin-dpo from robin-sft by DPO on 12,680 pairs judged by a rule; all three 0.361 to 0.818. The pairs
  say only which of two answers is better, and robin learned what the judge looked at.
- The puzzle on robin: the job is checkable answer by answer (the word check pays 1 or 0). robin-dpo still fails 18% of
  held-out answers. Can the check's 1 or 0 alone, with no example answers and no pairs, train robin further, while it trains?
- What he can do at the end: run GRPO with a checkable reward on a real model, choose the group, beta and the budget,
  read the run's curves, and say what it buys over more SFT or DPO and at what cost.
- Names: robin, robin-dpo, robin-grpo, Qwen2.5-0.5B-Instruct are names; G the group size, beta the KL weight, A an
  advantage, r a reward, pi the policy, pi_ref the reference; every other letter defined where it appears.
- Figure: held-out all three along the pipeline (base 0.004, sft 0.361, dpo 0.818, grpo 0.956; gold 0.950 dashed).

## Core ideas (headings, in order)
1. **RL fine-tuning**: the RL stage. Question: what happens in one step? Worked: step 1 of robin-grpo regenerated
   exactly (`step_one.json`): 16 prompts x 16 answers from robin-dpo at temperature 1.0, the check, one group's mean, std
   and advantages, the loss (advantage x log-prob per token, averaged per answer, plus beta x KL), one AdamW step. 200 steps,
   about 7 minutes. Visual: the 16 x 16 grid of the first batch (pass/fail), then one group expanded (stepper).
   Code: the loss lines of grpo.py. Wrong idea: "RL is SFT on the answers that passed" (that is RFT, lesson 8; GRPO also
   pushes failures down, weighs by the group, and samples afresh every step). Check: an all-pass group's advantages.
   At scale: R1-Zero's settings (16 answers per question, 32 questions per step, lr 3e-6, KL 0.001).
2. **The verifiable reward (RLVR)**: what exactly is rewarded. robin's check in code; its ceiling (gold 0.950: "ran");
   what it does not see (grammar, story). Measured: all-or-nothing against partial credit (`frac` run). At scale:
   Tulu 3 (named RLVR, reward 10 or 0, PPO, 29,946 prompts incl. verifiable instruction following), R1 rule rewards.
3. **The group** (group size G and the group advantage): groups that all score the same teach nothing; their share
   rises as robin improves (log column groups_all_same); p^G + (1 - p)^G; G = 4 against 16 at matched answers (256 per
   step). At scale: R1-Zero 16; DAPO's dynamic sampling filters all-same groups (RL lesson 8, A7).
4. **The KL anchor: the reference model and beta**: beta 0.01, 0.04, 0.16; the KL actually reached; what it costs and
   protects (all three, story-words loss, repeats). beta is a price per nat, not a limit; KL keeps growing (long run).
   At scale: R1-Zero 0.001; many RLVR runs keep it very small or drop it (RL lesson 8, section 5).
5. **Reading an RL run**: the curves: training reward (on-policy, temperature 1.0, fresh prompts), held-out all three
   (every 25 steps), KL, length, ended, groups that teach, gradient norm; healthy against warning. Guest: Qwen2.5-0.5B-
   Instruct, GRPO on GSM8K: held-out accuracy and length. At scale: R1-Zero length 500 to 14,200 tokens; Qwen3 70.1 to 85.1
   in 170 steps.
6. **The rollout budget**: answers per step x steps; sampling is most of each step (sample_s / step_s); the 400-step
   run: what the second 200 steps bought and cost; when to stop. At scale: R1 147K H800 GPU-hours against V3's 2,788K.
7. **What RL buys over SFT and DPO** (plain heading: GRPO against more SFT and more DPO at matched answers):
   from robin-dpo with about 51,000 answers each: GRPO, RFT (offline, keep the passes), DPO two more rounds on fresh
   pairs; and the order: GRPO from robin-sft against from robin-dpo. Wrong idea: "RL teaches new skills SFT cannot"
   (on robin it sharpens what robin already sometimes does; link RL lesson 8 A9). At scale: Tulu 3's order, R1's.
8. **The costs, and the first signs of reward hacking**: drift (story-words loss, raw held-out loss labelled raw), length,
   ended, repeated 3-grams, bent grammar ("feeling very excite"); named, measured, sent to lesson 12 (beta 0 there).

## Summary for later
You can now; the idea in one sentence; slogan; the loss in one line; the table of runs; the 8 core ideas; new terms; the
pipeline with RL lit; still broken: the score rises past the human stories while the stories get worse in ways the
check does not see: lesson 12.

## Advanced
A1 the GRPO loss in full (ratio, clip, one update per batch, per-answer averaging); A2 the two KL estimates; A3 every
run (settings, all measures, seed noise); A4 the guest run in detail; A5 RLVR history and corrections and PPO-RLHF in
brief (units held for this lesson by lesson 10's units_handoff.md); A6 more on the check (partial credit).

## Terms and symbols (where shown, named, defined)
See `terms.json`.

## As built (2026-12-17)
- G = 8 was not run (budget); section 4 compares G = 4 with G = 16.
- Added: RFT at ten times the rate (stage 3), so section 7's RFT comparison does not rest on one learning rate.
- The guest's held-out accuracy moved about one standard error and its length did not grow; the page says so.
- The "bent grammar" sign is shown as one answer chosen by rule (the first held-out request), labelled a reading; the measured signs are uses of the words and repeated 3-grams.
