# Lesson 0 plan: How does a pile of text become a model that follows an instruction?

Course plan row 0 (`course.md`): robin-base ignores "use dog, ball, happy"; robin-grpo uses all three; the stages between. Slogan: "Pretraining teaches the language; post-training teaches the job." Lesson 0 is light: each stage is shown working on robin with its real numbers, named, defined and given its one formula; how and why each works in full is the lesson that owns it (1 to 14).

Reader: Khalid, ML engineer, PyTorch daily. He has read The transformer from zero (prerequisite), so he knows a decoder-only transformer, tokens and the 4,096-token tokenizer on TinyStories, next-token cross-entropy in nats, ln 4096 = 8.318, the unigram floor, perplexity and sampling with a temperature. He knows nothing about post-training, SFT, preference tuning or RL fine-tuning.

## Opening
- Where we are: The transformer from zero trained a small GPT on TinyStories; it writes stories. This course asks how such a model becomes one that does what you ask.
- The question as a failure on robin: robin (27.4M parameters) after pretraining, asked "Words: dog, ball, happy", writes a story that ignores the words: 0.4% of its answers use all three. The same weights after four stages use all three in 95.6%. What did each stage do?
- At the end: name each stage, say what it trains on, which tokens it grades, what it changed on robin (with the numbers) and what it costs; read the pipeline picture; know which lesson teaches each in full.
- This lesson's 7 core ideas: Pretraining; The base model and post-training; Supervised fine-tuning (SFT); Preference tuning (DPO); RL fine-tuning with a verifiable reward (GRPO); The post-training pipeline; Making a model cheaper (LoRA, quantization, distillation).
- You need: The transformer from zero. Names: robin, wren, pip, owl, heron are model sizes; robin-base, robin-sft, robin-dpo, robin-grpo checkpoints; letters in formulas are variables.

## 1. Pretraining: learning the language from raw text
- Question: what does training on a pile of text give you?
- Worked: robin, 27,435,520 parameters, initial held-out loss 8.476 (above ln 4096 = 8.318); TinyStories 485.8M tokens, 29,651 steps of 64 x 256 = 16,384 tokens, every token once; training loss (mean of 100 steps) 5.34 after the first 1.6M tokens, crosses the unigram floor 6.005 at once; held-out loss 1.372 at the end (all of validation). About 12 minutes on one RTX 5090 (rough). Figure: training loss against tokens (log x), floors dashed, final held-out marked.
- Plain: next-token prediction on text nobody wrote for the model, from random weights. Formula: L = -(1/T) sum log p(x_{t+1} | x_1..x_t); code: F.cross_entropy(logits[:, :-1], ids[:, 1:]).
- Tempting wrong idea: low loss means it does what you want. Leads to section 2.
- At scale: Llama 3 405B, 15.6T tokens, 3.8 x 10^25 FLOPs (robin: about 8 x 10^16 by 6ND).
- Check: what loss would robin get if it ignored context and only knew how often each token appears? (6.005)

## 2. The base model and post-training: fluent, but not following
- Definition box: base model = the pretrained checkpoint; it continues text like its data. Post-training = every training stage after pretraining that teaches the job.
- Worked: the Words task (TinyStories-Instruct's "Words:" line; "dog, ball, happy" is made up for the course: no Instruct prompt has both dog and ball); the chat template tokens (dashed, ids 4096 to 4098, never seen in pretraining); robin-base's three samples (seed 0, 1, 2 at temperature 0.8): seed 1 uses all three by chance ("happily"); the plain-text prompt gets a continuation too. Measured on 200 held-out prompts x 4 samples: word use 0.130, all three 0.004 (3 answers of 800). The word check rule and the gold stories' ceiling 0.950.
- Plain: the base knows the words; it does not know it is being asked.
- Slogan: Pretraining teaches the language; post-training teaches the job.
- Tempting wrong idea: one lucky sample shows it can do the task (seed 1). One in three here, 3 in 800 measured.
- Check: why can't more pretraining on TinyStories fix this? (no story in it follows a Words line).

## 3. Supervised fine-tuning (SFT): show it answers
- Worked: 13,259 training-pool examples in the chat template; loss only on the answer (story tokens and <|end|>); 2 epochs, 828 steps of 32, lr 3e-4, about 12 s. Result: word use 0.130 to 0.713, all three 0.004 to 0.361; answers end by themselves. Figure: token strip of a training example, graded tokens outlined; robin-sft sample.
- Formula: the same loss, averaged over answer tokens only; code: labels[prompt] = -100.
- Tempting wrong idea: lower held-out loss means better: SFT raised plain-story loss 1.372 to 1.718 while the job went from 0.4% to 36%. (forgetting: lesson 8.)
- Why only 0.361: it imitates gold stories, which miss sometimes (0.950), and it samples; it never sees its own mistakes.
- At scale: InstructGPT about 13k demonstrations by about 40 contractors; SFT 4.9 petaflop/s-days against GPT-3's 3,640 (0.13%). LIMA 1,000.

## 4. Preference tuning (DPO): learn from "this one is better"
- Worked: robin-sft writes two answers per training prompt at temperature 1.0; a fixed rule judges (more words used wins; tie: fewer repeated 3-grams; still tied: dropped): 12,680 pairs (8,294 by words, 4,386 by repeats, 579 ties dropped); 46% of chosen use all three, 9% of rejected. DPO from robin-sft with robin-sft frozen as the reference, beta 0.1, lr 1e-5, 396 steps, 13 s. Result: all three 0.361 to 0.818. Figure: one real pair, chosen and rejected cards.
- Plain: raise the chosen answer's probability relative to the rejected one, both measured against the frozen reference. Formula in a closed aside (lesson 10 derives it). Slogan: "Raise the preferred answer relative to the reference, not in absolute terms."
- Tempting wrong idea: preferences need people (here a rule stands in for raters); DPO samples during training (it does not: pairs are fixed).
- At scale: InstructGPT 33k prompts with ranked answers; labelers preferred 1.3B InstructGPT to 175B GPT-3.

## 5. RL fine-tuning with a verifiable reward (GRPO)
- Worked: from robin-dpo, 200 steps, each 16 prompts x a group of 16 answers at temperature 1.0 (51,200 answers), reward 1 if all three words used; advantage = (reward - group mean) / group std; KL to robin-dpo beta 0.04; lr 1e-5; about 6 minutes. Training reward 0.786 (first 10 steps) to 0.909 (last 10); held-out all three 0.818 to 0.956. Figure: one real group of 16 robin-dpo answers as rewards and advantages.
- Formula: A_i = (r_i - mean r) / std r; the loss raises log-probabilities of answers with A > 0. Code in five lines. RL course lesson 8 owns the mechanics.
- Tempting wrong idea: RL teaches a skill the model never shows: it can only reinforce answers it samples; a group that is all 0 or all 1 teaches nothing. First sign of gaming: "very excite to find a chest" (lesson 12).
- At scale: DeepSeek-R1-Zero, AIME 2024 15.6% to 77.9% with rule rewards; groups of 16 (R1-Zero), 64 (DeepSeekMath).

## 6. The post-training pipeline: what each stage adds, in this order
- Worked: the numbers table (base, sft, dpo, grpo: held-out loss, word use, all three, answer tokens, ended); before/after cards base vs grpo; the pipeline picture; rough GPU time per stage (720 s, 12 s, 13 s + pair sampling, 376 s). Why this order: groups that can teach anything (src/l0/groups.json): robin-base 9 of 200 groups mixed; robin-dpo many. So RL from the base learns almost nothing; SFT makes the task likely enough for RL to have something to reinforce.
- Tempting wrong idea: each stage is a separate model; or the stages are interchangeable.
- At scale: compute shares (InstructGPT 0.13% and 1.6%; R1 147K against V3 2,788K H800 hours, 5.3%); Tulu 3's order SFT, DPO, RLVR.

## 7. Making a model cheaper: LoRA, quantization, distillation
- Worked on robin: its weights in fp32 110 MB, bf16 55 MB, 4-bit about 14 MB (arithmetic, src/l0/cheap.py); a rank-8 LoRA on robin's matrices trains about 0.5M numbers (1.9%); owl (88M) teaches pip (1.3M). Each is a later lesson (9, 13, 14).
- At scale: LoRA on GPT-3 175B: 4.7M trainable parameters, 35 MB against 350 GB; QLoRA 65B in 45.0 GB; distilled Qwen2.5-32B 72.6% against 47.0% from RL.

## Summary for later
You can now; the 7 core ideas; the slogan; the formulas; the stage table; terms; what is still broken: what exactly happens in one training step (lesson 1). Then the course list (0 to 14, synthesis), pages not built marked coming.

## Advanced (new short sections, then the old Reading tab kept whole)
A1 the word check in full; A2 how robin was pretrained (AdamW, schedule, clipping, bf16, determinism); A3 the DPO run's own numbers (accuracy 0.62, margin 0.27) and the DPO loss; A4 the GRPO run's numbers (KL 0.017, length 190 to 201, ended 0.93 to 0.89, repeated 3-grams 4.6 to 5.9); A5 measuring "why this order" (groups.py). Then, under "moves to the read-last synthesis page", the old Reading tab whole (lifecycle stage, grid, axes, machinery, running the job, choosing a path, the old child cards, history, misreadings, 2026 blocks), with the inventory's errors fixed.

## Terms and symbols (where shown, named, defined)
token, parameter, loss, nats, held-out loss, checkpoint (s1); pretraining (s1 box); base model, post-training, prompt, chat template, chat tokens, sample, temperature, seed, word use, all three, gold story (s2); SFT, loss mask, epoch, demonstration (s3); preference pair, judge, DPO, reference model, beta (s4); RL, reward, verifiable reward, group, advantage, GRPO, KL (s5); pipeline, stage (s6); LoRA, rank, quantization, distillation, teacher, student (s7). Full list in `terms.json`.
