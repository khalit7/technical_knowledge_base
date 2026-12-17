# Lesson 8 plan: Supervised fine-tuning: chat templates and loss masking

Written before the HTML (brief, METHOD step 2). Numbers marked "run" come from `sft_runs.py` and `tokens.py` (out/), the others from the world's `numbers.json` or the sources named. Final values are on the page; this plan records the design.

## The lesson in one line
SFT is pretraining's loop run on demonstrations (a prompt and the answer you want), in the chat template, with the loss counted only on the answer: robin-base's stories become robin-sft's answers in 12 seconds, at a cost in plain storytelling.

Slogan (course plan): **"Show it the answers you want, and grade only the answer."**

## Core ideas (headings, opening list and summary list)
1. **Supervised fine-tuning (SFT)**: what changes from pretraining? (the data and the graded tokens; not the model, the loss or the optimiser)
2. **The chat template**: how does a conversation become one token sequence, and what are the three reserved tokens for?
3. **Loss masking**: which positions are graded, and what happens if the prompt is graded too?
4. **SFT data**: where do demonstrations come from, and do more or better ones help?
5. **The SFT recipe**: learning rate, epochs and batching (padding, packing, how the loss is averaged)
6. **Catastrophic forgetting**: what does SFT cost, and how is it reduced?
7. **Rejection-sampling fine-tuning (RFT)**: SFT on the model's own answers that pass a check
Closing (plain heading): When is SFT enough?

## Opening
- Last lesson (7): robin-base, 27,435,520 weights, one pass over 485,801,984 tokens of TinyStories, held-out loss 1.372. Lesson 0 showed the four stages; SFT was one paragraph.
- The puzzle on robin: robin-base, given `<|user|>Words: dog, ball, happy<|assistant|>`, writes a story about something else (seed 0); 0.4% of its 800 held-out answers use all three words. Yet it can write about a dog and a ball (its seed-1 sample does, by chance) and its loss on the gold stories is low. It has the skill and not the job. What is the smallest training that gives it the job, and what does that training cost?
- At the end: build an SFT run end to end (template, mask, data, settings), predict what it will and will not fix, and measure its cost.
- You need: lesson 0, lesson 1 (the step), lesson 2 (reading a run: held-out loss, overfitting, learning-rate sweep), lesson 7 (robin-base).

## Sections (question, worked instance, idea, formula and code, wrong idea, check, recap, At scale)
1. SFT. Instance: the canonical run side by side with pretraining (data, steps, rate, time); the SFT loss curve; the weights moved by a few percent; story-token loss of the gold stories given the chat prompt, robin-base vs robin-sft (run: the story was mostly already there; the end token and format are what was missing). Idea: same loop, new text, graded on the answer. Wrong idea: "SFT teaches the model to write stories / adds knowledge". Superficial alignment hypothesis named, with LIMA in At scale. Formula: the masked cross-entropy (shown in section 3 in full; here in words).
2. The chat template. Instance: the token strip of the example (pieces from Python), ids 4096 to 4098; the three rows in robin-base nearly identical and never a right answer (run: cosine, norms), what robin-base predicts after `<|assistant|>` and the probability it gives `<|end|>` where a story ends, before and after SFT (run). Idea: the template is a fixed format that becomes part of the model; reserved tokens cannot appear in ordinary text. Wrong idea: "a template is just a prompt format you can change at serving". At scale: Tulu 3's template result (51.6 to 53.0), its markers are ordinary text in the Llama 3.1 vocabulary (five tokens), Advanced A1.
3. Loss masking. Instance: the mask over the example (10.86 masked targets of about 190); the run without the mask (run: word use, all three, held-out losses; given only `<|user|>` it writes a request; the prompt is about 6% of the tokens but a larger share of the summed loss because the words are unpredictable). Formula: L = -(1/sum m) sum m_t log p(x_t+1 | x_<=t); code with -100. Wrong idea: "grading the prompt is free extra data". The evidence that it is not settled (Shi et al., Huerta-Enochian and Ko) and TRL's defaults, in an aside/At scale.
4. SFT data. Instance: TinyStories-Instruct (synthetic stories written by GPT-3.5 and GPT-4), 13,259 examples, 95.0% of gold stories pass all three; size runs at fixed 828 steps (300, 1,000, 3,000, 13,259 distinct examples); quality run: all 13,259 with half the requests wrong vs the clean half alone (run). Idea: quality and coverage over quantity. At scale: InstructGPT about 13k by about 40 contractors; LIMA 1,000; Tulu 3 939,344 mostly curated and synthetic; Llama 3 "many of the training targets are model-generated". Synthetic data in one paragraph.
5. The SFT recipe. Instance: the learning-rate sweep (3e-5, 1e-4, 3e-4, 1e-3; run); padding in robin's batches (76% of computed positions real, tokens.json); packing needs the masks and a document boundary; per-example vs per-token averaging (run). Idea: a lower rate than pretraining's peak, few epochs, every graded token weighted the same. At scale: Tulu 3 5e-6, 2 epochs, batch 128, sum loss; Llama 3 1e-5, 8.5K to 9K steps.
6. Catastrophic forgetting. Instance: epochs 1, 2, 4, 8, 16 (run): word use and all three against held-out story loss (forgetting) and held-out answer loss (overfitting, lesson 2's U); replay of 8 plain windows per batch (run). Idea: SFT pulls the model towards the new distribution; the plain-story loss is the price; replay pays part of it back. At scale: InstructGPT's 16 epochs despite overfitting after 1; PPO-ptx's 10% pretraining mix (Appendix C); the alignment tax named.
7. RFT. Instance: robin-sft writes 2 answers per training prompt at temperature 1.0, the check keeps those using all three, SFT on them from robin-sft (run). Idea: the model's own passing answers as demonstrations; a first step from imitation towards learning from a check. At scale: Llama 3's rejection sampling (K 10 to 30, reward model picks), DeepSeek-R1's 804,745 SFT examples. Owner of the RL side: lesson 11.
Closing: when SFT is enough (demonstrations exist and imitation is the goal; the check is not needed) and when not (robin-sft at 0.361 against the gold stories' 0.950; more epochs or data do not close it): lessons 9, 10, 11.

## Summary for later
You can now; the idea in one sentence; slogan; formula; table (setting, robin, at scale); the seven core ideas; new terms; pipeline with SFT lit; still broken: SFT copies a fixed set of answers and never learns which of its own answers is better: lesson 9 makes it cheap (LoRA), lesson 10 learns from comparisons.

## Advanced
A1 A real chat template and four masking rules (the Tulu 3 conversation chips, from the old page). A2 Padding and packing at scale (Tulu 3 sample statistics, the eight-row batch, cross-document attention, the HF collator, Krell, Zhao, Llama 3, TRL's strategies). A3 Sum or mean (Tulu 3's batch aggregation, the 10th/90th percentile ratio, the eight-row weights). A4 Epochs and stopping (InstructGPT, LIMA, Tulu 3). A5 Data notes (TinyStories-Instruct's split and licence, Anthropic's 2026 ablation, NeoHorse-1, SFT elsewhere). A6 Every run (settings and results). A7 The chat rows in numbers.

## Terms and symbols (where defined)
SFT, demonstration, base model, checkpoint (section 1); chat template, special token, `<|user|>`, `<|assistant|>`, `<|end|>`, `<|endoftext|>`, embedding row, tied embeddings (2); loss mask, m_t, label -100, instruction modelling (3); synthetic data, word use, all three, held-out prompts (opening/4); epoch, padding, packing, document mask, per-token and per-example averaging (5); catastrophic forgetting, alignment tax, replay (6); rejection sampling, RFT (7). Letters: θ the weights, p_θ the model's probability, x_t the token at position t, η the learning rate.
