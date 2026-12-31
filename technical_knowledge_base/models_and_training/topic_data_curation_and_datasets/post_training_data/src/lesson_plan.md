# Lesson 16 plan: Post-training data I: instructions and answers

Written 2026-12-28 before the runs and the HTML (dc-l16). Course plan: `~/kb_data/data/review_work/decisions.md`, row 16;
facts: `~/kb_data/data/inv/facts_c.md`, lesson 16; old material: `inv/old_pages.md`, row 16.

## Question
Lessons 1 to 15 built the data a model learns language and knowledge from. A pretrained model continues text; it does
not answer. What data turns it into an assistant, where do those instructions and answers come from, and how do we know
a row is good?

## Opening (world)
sparrow (the FineWeb-rows checkpoint, seed 0, 160M tokens) is given "User: What is 4 5 7 + 3 8 6? Assistant:" and a
Dolly question; it continues like a web page (measured: base-only run, its samples). Same weights after 937 steps on
20,000 rows: it answers (measured). The lesson is about those rows.

## Core ideas (8; headings "Name: plain question")
1. **SFT example** (prompt, answer, chat template, loss mask): one row shown whole, our toy row and one Dolly row; roles;
   loss on the answer only; LLM training lesson 8 ("Supervised fine-tuning: chat templates and loss masking") owns the
   training step, linked by title. Worked: our row's token count and masked share (script).
2. **The post-training data recipe** (CS336 lecture 14): prompts (tasks), a teacher's responses (and environments:
   lesson 17); "post-training data looks like evaluations"; our toy task is exactly that (a prompt family, a program
   for the answer, a held-out test from the same family).
3. **Human-written instructions**: Dolly 15k (15,011 rows, employees, CC-BY-SA-3.0, why it exists); LIMA's 1,000 rows
   on a 65B model: what it shows (format can come from few rows) and what it does not (not a rule; current recipes use
   1M to 2.3M rows). Tempting wrong idea: "1,000 examples are all you need".
4. **Self-Instruct and the ROUGE-L gate**: the pool loop (175 seeds, 8 in each prompt, a candidate joins if
   max ROUGE-L < 0.7) as one inequality, F = 2 LCS / (|a| + |b|), worked on two Dolly instructions; code printed
   (l16_gate.py gate()), run as written on Dolly's first 2,000; whole Dolly: counts of rows with a neighbour >= 0.7 and
   file-order rejections; what it catches and misses (wording, not task). Evol-Instruct and Magpie as two other ways a
   model writes prompts (one paragraph and a small table; Magpie: only the user header).
5. **Distillation and reasoning traces**: answers from a teacher; a reasoning trace; rejection sampling named only;
   OpenThoughts (1.2M, QwQ-32B, 16 answers per prompt help, a better model is not always a better teacher: QwQ-32B over
   R1); SmolLM3's recipe (traces by Qwen3-32B in reasoning mode from non-reasoning prompts; 1.8B SFT tokens).
   Errors and terms travel with the answers (old s2 in Advanced). Tempting wrong idea: "the strongest model is the best
   teacher".
6. **Data audit** (Ai2's audit of Dolci-Think-SFT, 32B set): 203,366 of 2,253,684 rows (9.0%) removed, by reason
   (l16_dolci.py: groups that add to the total); the Kimi screen's measured precision 93.5% (Wilson 89.2 to 96.2);
   "Clean is not a guarantee". Dedup and decontamination as the same tools as lessons 5, 6 and 9 (links by title).
   Tempting wrong idea: "a set from a respected lab is clean".
7. **Correctness against structure** (what a wrong row teaches): Li et al. (17k Long-CoT samples, 32B: wrong answers
   cost 3.2%, shuffled or deleted steps cost a lot) against Ai2 and Tulu 3, which filter; both sides. Then sparrow's
   experiment (below).
8. **Front-loading**: 2612.10296 (1.7B, 300B tokens: instruction and reasoning data in pretraining raise what SFT later
   reaches) and SmolLM3's mid-training reasoning stage (35B tokens); the same kind of data moving into pretraining.

Close: "Summary for later" (8 names, the gate inequality, the experiment's table, new terms); still broken: a row with
one answer cannot say which of two answers is better, and a program can check some answers (lesson 17, plain text).

## The experiment (plan before the runs)
- Base: world `runs/fineweb_s0/model.pt` (FineWeb rows, seed 0). No new base run.
- Task: add two numbers of 3 to 5 digits, digits spaced (one token each), answer written column by column, then
  "Answer: d d d". Program computes every answer (`l16_task.py`). 4 prompt wordings.
- Arms, 20,000 rows each, same problems: (a) correct; (b) wrong20: 4,000 rows with one digit of the final answer changed,
  steps right; (c) shuffled20: the same 4,000 rows with step lines in a random other order, answer right;
  (d) neardup30: 14,000 distinct problems + 6,000 rows repeating one with another wording (ROUGE-L of each pair measured).
- Training: 1 epoch (312 steps), batch 64 rows, AdamW lr 3e-4 (warmup 2%, cosine to a tenth), loss on answer tokens.
  (Changed before any GPU run, 2026-12-28 evening: a CPU calibration of the correct arm, 300 steps of 32 rows, reached
  88% exact match after 200 steps; 3 epochs would sit at 100% and hide every difference. Also added: exact match with
  answers sampled at temperature 1, where a 20% share of wrong rows should show even if greedy decoding hides it.)
  Seeds: row order (0 and 1 for a, b, c; 0 for d). 7 runs, card 1, gpu1, owner dc-l16, lowest priority.
- Main measure: exact match of the final number on 1,000 held-out problems (greedy); beside it the base checkpoint's
  score and a no-carry baseline (share of test problems that need no carry: 10.8%). Secondary: steps all right;
  probability of the right final digits given the right steps (teacher forcing: does the model believe the answer?).
  General text: C4 bits per byte before and after SFT (and the four tests' accuracy), Wikipedia and FineWeb-Edu as
  contrasts.
- Verdicts: no course noise floor exists for this toy task; use the pooled spread of the two seeds of each arm,
  "cannot tell" under 3 pooled spreads, say that 2 seeds make spreads rough. For C4 bits per byte the course floor
  0.0114 applies.
- **Revised 2026-12-30, before any GPU run (expert read v1, fix list A to C):**
  - Training length: one pass would put the all-correct set at 97 to 100% greedy. The length is now chosen from a CPU
    calibration of the all-correct set with the real settings (batch 64, the full warm-up and cosine schedule over the
    chosen number of steps, float32 on CPU against bf16 on the GPU): calib2_s60, s90, s120, scored greedy on the first
    300 test problems; the length whose score is nearest 85% (inside 80 to 90%) is used for every arm (STEPS in
    l16_gpu_queue.sh, recorded in src/README.md). Result (2026-12-31): 195 steps; greedy 0.73 and 0.94 at seeds 0 and 1
    (mean 0.83); a sharp transition between 190 and 200 steps, so seed spreads will be large (lesson/out/l16_calib.json).
  - Measures, fixed now: (1) exact match greedy on 1,000 test problems; (2) exact match sampled, temperature 1, one
    answer per problem, sampling seed 0, 1,000 problems; (3) mean probability of the right final digits given the
    prompt and the right steps, first 300 problems. The wrong-answer arm is judged mainly on (2) and (3) (greedy can
    hide wrong rows); the shuffled-steps and near-repeat arms on (1) and (2). C4 bits per byte and the four tests as
    the general-text check. The format share and steps-right share are descriptive only.
  - Verdict rule: spread = max(pooled spread of the two arms' seeds, one run's item-level standard error: binomial
    sqrt(p(1-p)/n) for (1) and (2), sd/sqrt(300) of the per-problem probabilities for (3); for C4 also the course
    floor 0.0114); "tells" at 3 spreads or more, else "cannot tell". The seed varies only the row order, not the
    spoiled rows or the sampling seed, so the seed spread alone has no floor.
  - Expected "cannot tell": the near-repeat arm (one seed, 14,000 distinct problems of an algorithmic task).
  - Revised 2026-12-31 (lead's decision, before any run): 195 steps kept; because it sits on the jump (row order alone
    moved greedy by 21 points), every trained arm runs with 3 seeds (correct, wrong20, shuffled20, neardup30 x s0, s1,
    s2) plus base: 13 jobs in 5 holds of at most 3 jobs (under 25 min). The page says plainly that 195 is on the jump
    and leads with the steadier measures, sampled exact match and the right digits' probability, then greedy.
    Verdicts use the pooled spread of 3 seeds per arm (the near-repeat arm too).
  - Section 7's results, the opening's after-SFT answer and section 3's form-before-skill sentence stay PENDING until the runs.
- Predictions (written before): (b) costs little exact match but lowers p_answer; (c) costs more (Li et al.), at
  60M maybe much more; (d) at equal rows costs little (the task is an algorithm; fewer distinct problems).

## Advanced
A1 older sections this lesson takes over (pd-s0, s1, s2, s3 SFT side, s4, s8 SFT part, s9) unchanged; A2 "Lesson 17"
(s3 RL side, s5, s6, s7, s8 RL part) unchanged, alive; A3 copies: synthetic_data's instruction strategies (sy-s2d) and
the root's Post lab pt-s2 and pt-s3; A4 this lesson in depth (the gate's code variant, Dolci reasons table, the
experiment's curves and samples, Magpie and Evol-Instruct numbers). Dataset atlas tab kept.

## Terms (where defined)
post-training, SFT, row, prompt, instruction, answer (response), chat template, role, loss mask: section 1;
teacher, distillation (named in 2, defined in 5), recipe (course term), evaluation; ROUGE-L, LCS, pool, seed task: 4;
reasoning trace, rejection sampling: 5; audit, contamination (lesson 9), near duplicate (lesson 6): 6;
exact match, held-out: 7; front-loading, mid-training: 8.
