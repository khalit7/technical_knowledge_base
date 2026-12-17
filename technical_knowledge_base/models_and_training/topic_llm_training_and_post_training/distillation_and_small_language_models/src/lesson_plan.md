# Lesson 14 plan: Distillation and small models: how a big model teaches a small one

Course: `../../src/course.md`, row 14. Question: how does a big model teach a small one more than the data alone can? World stage: owl (88M) teaches pip (1.3M), logit distillation against training on labels at the same tokens. Slogan: "Copy the teacher's whole distribution, not just its answer."

Every number on owl and pip comes from `src/distil_runs.py` (logs in `src/out/runs/`) or `src/probe.py` (`src/out/probe.json`); robin's from the world's `numbers.json`; published numbers from the sources named in each section's sources line (most were checked for the old page, `src/inputs/source_extracts.txt`).

## Names and letters
owl, pip, robin are model sizes (bird names); owl-base is owl pretrained like robin-base (this lesson's run). The pip runs are named by what they train on: "pip on labels", "pip distilled". In formulas: p is the teacher's next-token distribution, q the student's, v any token of the vocabulary, y the token that came next (the label), T the temperature, α the mixing weight, z a logit. Said once in the opening.

## Opening
- Last lesson (13, Quantization, in review): robin-sft stored in 4 bits per weight (groups of 64) loses 0.02 nats; the model is the same network with cheaper numbers. What it cannot do: fewer weights. A model with 20 times fewer weights is a different, smaller model, and trained on the same data it is much worse.
- The puzzle on the world: pip (1,352,832 weights) trained on 100M TinyStories tokens: held-out 2.030; owl-base (88M): [owl]. Four times more data (400M) only brings pip to 1.912. Can owl make pip better on the same 100M tokens?
- At the end: run a distillation, pick its loss, temperature and mixing weight, know what sequence-level distillation buys, read a result as a share of the teacher-student gap against seed noise, and say how published small models were made.
- Core ideas (6): knowledge distillation; soft targets and dark knowledge; logit distillation (the KL loss); temperature and the mixing weight; sequence-level distillation; pruning and distillation (small-model recipes). Plus one plain section: how long the gain lasts.
- You need: lesson 0 (pipeline, owl and pip named), lesson 1 (next-token loss), lesson 2 (held-out loss, reading curves), lesson 4 (the size ladder, tokens per parameter, over-training), lesson 7 (robin-base's recipe, which owl-base copies).

## Section 1. Knowledge distillation: can a big model teach a small one?
- Def: training a small model (the student) to reproduce a larger trained model's (the teacher's) outputs, here its next-token probabilities, instead of only the data's next tokens.
- Worked: owl-base's run (recipe, minutes, held-out). Two pip runs, same init (seed 0), same 6,103 batches in the same order: labels 2.030; distilled [kd]. Gap closed = (2.030 - kd) / (2.030 - owl). The figure: training-batch label loss of both runs over steps (the distilled run never sees the labels, yet its label loss is lower), owl's held-out as a line.
- Evidence: three seeds a side (0, 1, 2): spread; every distilled run beats every label run or not.
- Tempting wrong idea: "the student can be as good as the teacher": pip stays far above owl; distillation closes a share of the gap.
- Check: predict whether the distilled pip's label loss can go below the label run's although it never sees a label.
- At scale: Gemma 2 2B on 500B tokens: 60.3 from scratch, 67.7 distilled from a 7B teacher.
- So far / Next: what does owl's distribution carry?

## Section 2. Soft targets and dark knowledge: what does the teacher's distribution carry that the label does not?
- Def: soft target = the teacher's whole next-token distribution as the training target; hard label = the one token that came next (one-hot). Dark knowledge = what the teacher's probabilities for the tokens that did not come next say (Hinton's name).
- Worked: the probe position (rule stated): the story so far, the next token, owl's top 8. Statistics over the validation set: owl's mean entropy, how often its top token is the true one, mean probability on the true token, tokens holding 90%.
- Plain: the next token in a story is one draw from many plausible ones; the label is that one draw. Owl's distribution is its estimate of all of them. A label teaches the shape only on average over many positions; a soft target hands it over at every position.
- Measured link: the sample run: pip trained on one token drawn from owl per position (same text, same steps, owl's knowledge but one token's worth of it): [sample] against labels 2.030 and the full distribution [kd]. So the gain comes from the full distribution, not from owl being a better source of labels.
- Why aside: the gradient on the logits: label q - onehot(y); soft target q - p. The average of onehot(y) over y drawn from p is p: the label's gradient is a noisy version of the soft target's.
- Tempting wrong idea: "distillation works because the teacher is more accurate than the data": owl's sampled labels do not help.
- Slogan here.
- At scale: Hinton speech, 3% of data: 44.5 hard, 57.0 soft, 58.9 all data (86.8% of the gap); LLM vocabularies 151,936 and 262K numbers per position.

## Section 3. Logit distillation: the loss
- Def: logit distillation: minimise, at every position, the KL divergence from the teacher's next-token distribution to the student's; needs the teacher's logits and the same vocabulary.
- Worked: at the probe position, KL for pip on labels and pip distilled (computed from probe). Over held-out: KL to owl of each run.
- Formula: KL(p || q) = sum_v p(v) ln(p(v)/q(v)) = cross-entropy(p, q) - entropy(p). Code: kd_loss from distil_runs.py.
- Cost: wall time of the two runs (teacher forward each step); storage of full distributions; top-8 run.
- Tempting wrong idea: "KL to the teacher and held-out loss measure the same thing": they are different measures; both fell.
- Why aside: forward vs reverse KL (one paragraph, A3 and information theory).
- At scale: Gemma 3 256 sampled logits per token; Minitron top-K <= 100 hurt; Llama 3.2 86K H100-hours generating logits.

## Section 4. Temperature and the mixing weight
- Def: temperature T: divide both models' logits by T before the softmax; T > 1 flattens; the KL term is multiplied by T^2. Mixing weight alpha: the distillation term's share of the loss, 1 - alpha on the label loss.
- Worked: owl at the probe position at T = 1, 2, 4. Runs: T 1, 2, 4 (alpha 1); alpha 0 (labels), 0.1, 0.5, 1 (T = 1).
- Plain: on pip, T = 1 and alpha = 1 were best (or what the runs say); on a 4,096-token vocabulary the tail already carries information at T = 1; higher T trains the student on a flatter distribution than the one it will be judged on.
- Why aside: T^2 (gradient scale 1/T^2).
- At scale: Minitron's tau sweep, best at 1.0; Hinton's small MNIST student liked 2.5 to 4.

## Section 5. Sequence-level distillation
- Def: the teacher writes text; the student trains on it with the ordinary label loss. Needs only samples (an API is enough, any tokenizer).
- Worked: owl-base wrote [N] stories (25M tokens) at temperature 1; pip trained on 25M of them: [seq] against labels-25M 2.360 and logit-25M [kd25].
- Plain: per position it gives one token, like a label, so on text like the data it carries no more than the data; what it can add is text the data does not have (reasoning traces, filtered answers).
- On-policy distillation: one sentence plus aside (the student writes, the teacher grades each token; exposure bias).
- At scale: DeepSeek-R1's 800K samples: 32B 72.6 vs RL 47.0 on AIME 2024.

## Section 6. How long does the gain last? (plain heading)
- Worked: budgets 25M, 100M, 400M: label and distilled; gap closed at each; tokens of label training that match distilled at 100M.
- Teacher quality: owl at 3e16 (weaker), robin-base, owl-base as teachers at 100M.
- At scale: Gemma 2 ran distillation for all of pretraining (2T, 8T tokens); Gemma 3: smaller teacher better for short training, larger for long; capacity gap (Mirzadeh).

## Section 7. Pruning and distillation: how small models are made
- Def: pruning: remove whole parts of a trained model, then heal with training, now usually distillation from the unpruned model. A small-model recipe: over-train on the best data, distil from a bigger model (logits where the tokenizer matches, text where it does not), or prune first, then post-train.
- Worked (guest, not run here): Minitron Llama 3.1 8B to 4.5B by width and by depth, Fig. (3D stage kept from the old page); 94B tokens against 15T.
- Recipe table (eight models).
- At scale: Llama 3.2 1B, 3B: pruned from 8B, 9T tokens, 370K + 460K H100-hours plus 86K for logits (10.4%). SmolLM3 11.2T for 3B (187 x Chinchilla).
- Pointer: quantization's Ternary Bonsai is not a substitute (lesson 13).

## Summary for later
You can now; one sentence; slogan; formulas (KL, Hinton's mixed loss, gap closed); the table of runs; the three flavours table; 6 core ideas; terms; pipeline with distil lit; still broken: lesson 15.

## Advanced (t-adv)
A1 old overview (four levers with the Bonsai fix, hero, three flavours); A2 soft targets on Qwen2.5-0.5B (Fig. 1) and Hinton's results; A3 forward or reverse KL (Fig. 2); A4 off- vs on-policy on the toy route task (Fig. 3, toy results); A5 teacher as reward model; A6 distil or RL; A7 token budgets and their arithmetic (Llama 3.2 sum fixed); A8 recipes model by model; A9 practical notes; A10 whose terms; A11 small models compared (3 October 2026); A12 every run's settings.

## Terms and symbols (where shown, named, defined)
teacher, student, knowledge distillation (s1 def box); owl-base (opening/s1); soft target, hard label, dark knowledge (s2); entropy (s2, clause); KL divergence (s3 def; first used in s1 measures? no: first in s3); logit (s3, clause: the score before softmax); temperature T (s4); mixing weight alpha (s4); sequence-level distillation (s5); on-policy distillation, exposure bias (s5 aside); pruning, healing (s7); gap closed (s1).
