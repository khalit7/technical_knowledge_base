# The running world of the Interpretability course

Every lesson of the course runs its methods on this world: models whose right answers (and for some, whole mechanisms) are known, so an explanation can be checked against the truth. Lessons quote numbers from `out/numbers.json` (written by `build_numbers.py` from the other `out/*.json`); they never invent a number.

This folder holds only small files (code, pinned versions, condensed results; nothing over 1 MB). Weights, checkpoints, logs and the venv live under `~/kb_data/interp/world` (`$IT_WORLD`); Hugging Face models in `~/.cache/huggingface`.

State on 2027-01-01 evening: the toys, the modular-addition runs, the wired model and magpie's three seeds (with checkpoints, evaluations and saved activations) are done; magpie-attn2 and the fine-tuned variants follow (section "magpie"). The spec the lead approved is `$IT_WORLD/SPEC_small_gpt.md`; where the build differs from it, this README says so.

## The world in one paragraph

**magpie** is a 17M-parameter GPT-2-style model trained on TinyStories plus text about an invented world (600 people, 48 towns, 8 countries) whose every fact we wrote, with a frequency ladder and two-hop questions. Beside it: the **wired model**, a 2-block attention-only transformer whose weights we set by hand to do induction (mechanism known exactly); **toy models of superposition** (Elhage et al. 2022); the **modular-addition model** that groks (Nanda et al. 2023); and open models: **GPT-2 small**, **Pythia 70M, 160M, 410M** at 16 training checkpoints each, **the guest** Qwen2.5-0.5B-Instruct (architecture lesson 12) and its base **Qwen2.5-0.5B**, and **Qwen3-0.6B** with its published per-layer transcoders for attribution graphs.

## Names (used the same way on every page)

| Name on a page | What it is | Where |
|---|---|---|
| magpie | the course's small GPT, seeds 0 to 2 | `magpie/`, `out/magpie_*.json`; runs `$IT_WORLD/magpie/runs/magpie_s<k>/` |
| magpie-attn2 | 2 blocks, attention only, seeds 0 to 4 | runs `attn2_s<k>` |
| magpie-chat, magpie-think, magpie-think-unfaithful | fine-tuned from magpie seed k (0 to 2) | runs `chat_s<k>`, `think_s<k>`, `think_u_s<k>` |
| the world (of magpie) | 600 people, 48 towns, 8 countries, every fact written before training | `$IT_WORLD/magpie/facts.json`, copy `out/magpie_facts.json` |
| untrained magpie | magpie at step 0 of each seed: the standing control | same |
| the wired model | hand-set 2-block attention-only induction model, heads 0.0 (previous token), 0.1 (decoy), 1.0 (induction), 1.1 (backup) | `wired.py`, `out/wired.json` |
| the superposition toys | Elhage et al.'s ReLU output model: 20 into 5, 5 into 2, 200 into 20, 2 into 1 | `toy_superposition.py`, `out/toy_*.json`, weights `$IT_WORLD/toy/` |
| the modular-addition model | Nanda et al.'s one-layer transformer on (a + b) mod 113 | `modadd.py`, `out/modadd_*.json`, checkpoints `$IT_WORLD/modadd/` |
| GPT-2 small | `openai-community/gpt2` (124M, MIT) | HF cache |
| Pythia 70M / 160M / 410M | `EleutherAI/pythia-*` at 16 training steps (Apache-2.0) | HF cache |
| the guest | `Qwen/Qwen2.5-0.5B-Instruct`, revision `7ae55760...` (Apache-2.0), as architecture lesson 12 | HF cache |
| the guest's base | `Qwen/Qwen2.5-0.5B`, revision `060db649...` (Apache-2.0) | HF cache |
| Qwen3-0.6B | `Qwen/Qwen3-0.6B`, revision `c1899de2...` (Apache-2.0), transcoders `mwhanna/qwen3-0.6b-transcoders-lowl0` revision `f28e5268...` (MIT; 28 layers x 671 MB) **not downloaded**: stopped 2027-01-01 for disk (the lead's call); fetch only the layers lesson 12 needs, with `hf_hub_download` at that revision | HF cache (model only) |
| the labeller | Qwen2.5-7B-Instruct, local (already cached; lesson 11) | HF cache |

Every revision (commit sha), licence and file list is in `out/models.json` (written by `download_models.py`).

## Environment

uv venv at `$IT_WORLD/venv`, Python 3.12.12; every package pinned in `requirements.txt` (`uv pip install -r requirements.txt`; torch from `https://download.pytorch.org/whl/cu132`). Key versions: **torch 2.15.0+cu132, transformers 5.23.0, transformer-lens 4.5.0, huggingface-hub 2.9.0, numpy 2.6.0**. Driver 590.48.01 (CUDA 13.1), two RTX 5090s.

**TransformerLens 4.x removed `HookedTransformer`.** Open models are loaded through `transformer_lens.model_bridge.TransformerBridge.boot_transformers(repo, revision=sha)`; it supports GPT-2, Pythia and both Qwen models here and pins transformers below 5.24. Our own models (modular addition, the wired model, magpie) are plain PyTorch modules built from `transformer_lens.hook_points.HookPoint` and `transformer_lens.HookedRootModule`, with TransformerLens hook names (`blocks.0.attn.hook_pattern`, `blocks.0.mlp.hook_post`, ...), so `run_with_cache` and `run_with_hooks` work on them.

## Machine rules (how every GPU run here was made)

`gpu_run.sh <card> <owner> <command>`: card 0 under lock `bench`, card 1 under lock `gpu1` (`KB_SCRATCH=~/kb_data/inference/scratch`); refuses if `QUIET` exists, if the card has any other compute process, or if free memory is under 6 GB; at most 25 minutes a hold (`timeout 1480`), touches the lock every 5 minutes, releases at the end; `nice -n 15`, 8 threads. Long runs resume from checkpoints (`modadd.py --resume`, `--max-minutes`). Downloads under the `download` lock. Callers check the outputs, not exit codes.

## Files

| File | What it does |
|---|---|
| `download_models.py` | fetches every open model at its pinned revision; writes `out/models.json` |
| `smoke_models.py` | loads each model, one float32 forward pass on two fixed prompts (top 5 next tokens), TransformerBridge against plain transformers, and for GPT-2 and Pythia the repeated-random-tokens test; `out/smoke.json` |
| `toy_superposition.py` | trains the four superposition sweeps, 5 seeds each, all instances at once on one card |
| `modadd.py` | the modular-addition model, its training, `load(seed, step)`, variants `--wd`, `--frac` |
| `wired.py` | builds the wired model and scores zero-ablation of each head |
| `gpu_run.sh` | one GPU hold under the card's lock (above) |
| `build_numbers.py` | writes `out/numbers.json` |
| `requirements.txt` | the venv, pinned |
| `magpie/world_gen.py` | the fact table (`facts.json`) |
| `magpie/tokenize_ts.py`, `magpie/tokenizer.json` | magpie's tokenizer and TinyStories in tokens |
| `magpie/gen_corpus.py` | the generated documents and one training stream per seed |
| `magpie/check_world.py` | ladder counts, held-out wording and two-hop leaks, stream placement (`out/magpie_check.json`) |
| `magpie/model.py` | magpie (TransformerLens names and hooks) |
| `magpie/train.py` | one run, resumable, checkpoints, loss by corpus part |
| `magpie/evaluate.py` | the evaluation set, scores at every checkpoint, saved activations |
| `magpie/summarize.py` | `out/magpie_summary.json` (final numbers, the induction curve per checkpoint) |
| `magpie/slim_ckpts.py` | checkpoints after step 2,000 (but the last) to bfloat16 (disk) |
| `magpie/finetune.py` | magpie-chat, magpie-think, magpie-think-unfaithful |

## magpie (the course's own small GPT)

Built 2027-01-01 from the approved spec (`$IT_WORLD/SPEC_small_gpt.md`) with the lead's three changes (17M parameters, first name plus invented surname, about 5% generated text with an exact ladder) and one change made after measuring (the ladder, below). All numbers: `out/magpie_summary.json` (and `numbers.json`); ranges are over seeds 0, 1 and 2.

**The world** (`magpie/world_gen.py`, `$IT_WORLD/magpie/facts.json`, sha256 `def4883e...`; copy `out/magpie_facts.json`). 8 countries (Vesk, Oranth, Pellia, Durmond, Kessara, Tolvane, Marrun, Zeboa), each with a language and a capital among its 6 towns; 48 towns (invented, checked absent from TinyStories; Brellow and Quorn kept from the plan); 600 people: one of 100 first names (common English names used fewer than 300 times in TinyStories) plus an invented surname, with a town, a job (24), a pet (12) and a birth year (1700 to 1899). Every relation has 10 templates: 0 to 7 in training (7 is the question form, "Q: Where does ... live? A: ..."), 8 and 9 never. Names take 4 to 10 tokens (mean 6.7, the same on every rung).

**The ladder (changed after measuring).** Each person's facts appear exactly 1, 10, 100, 300 or 1,000 times (120 people a rung). The spec's 1, 3, 10, 30, 100 was trained first (seed 0, `magpie_v0_s0`): at 100 exposures it recalled a person's town for 0.17 of people, job 0.29, year 0.63, so the lessons would have had almost no known facts. Its evaluation is kept (`out/magpie_v0_s0_eval.json`, `numbers.json` `magpie_v0_s0_final`): a finding in itself (100 exposures spread through 1B tokens is not enough for a 17M model).

**Two hops.** "<town> is in <country>" is stated 1,000 times a town (in 8 wordings). The known-country half (60 people a rung) also has "<person> lives in <country>" at their rung's count; for the two-hop half it never appears (checked in decoded text: 0 sentences name a two-hop person with a country).

**Text** (`magpie/gen_corpus.py`, `out/magpie_corpus.json`): TinyStories (revision `f54c09fd...`, the 4 train shards, 2,119,489 stories, 467.0M tokens) read exactly twice: 934.0M tokens. Generated, once: person facts 12.3M tokens (1.2%), world facts 0.9M (0.1%), indirect object 17.3M (1.7%; 13 training templates, 2 held out; 41 training names, 8 held out, all single tokens), induction 10.2M (1.0%; "Here is a code: <10 to 60 random tokens>. Again: <the same>."), greater-than 8.9M (0.9%), brackets 8.5M (0.9%). In all 992.0M tokens a seed. **Stream per seed:** all items in an order set by the seed, packed in rows of 257; a generated document never crosses a row, so every mention is seen whole. `check_world.py` (`out/magpie_check.json`): 0 ladder mismatches, 0 held-out template uses, 0 two-hop leaks, every generated document placed exactly once in every stream.

**Tokenizer** (`magpie/tokenizer.json`): byte-level BPE, 8,192 entries, trained on TinyStories (and a number-only text so that years split as " 17" "32"), 4.10 characters a token. Town names take 2 to 6 tokens, countries 3 or 4, surnames 2 to 6, first names 2 to 4.

**Model and training** (`magpie/model.py`, `magpie/train.py`): GPT-2 style, 6 blocks, width 384, 6 heads of 64, MLP 1,536, context 256, untied unembedding: **17,045,504 parameters**. AdamW lr 1e-3 (betas 0.9, 0.95; weight decay 0.1 on matrices), 2% warmup, cosine to 1e-4, batch 512 x 256, bf16 autocast, deterministic algorithms: **7,539 steps, 988M tokens, about 17 minutes a seed** on one RTX 5090 (rough, shared machine). Checkpoints kept (pruned for disk, lead's request, 2027-01-01): steps 0, 1, 2, 4, ..., 512 and every 250 to 2,000 in float32 (induction forms here), then 3,000, 4,000, 5,000, 6,000, 7,000 in bfloat16, and 7,539 in float32 (25 a seed, 1.5 GB). Training wrote 42 (every 250); every one was scored before pruning, so `runs/magpie_s<k>/eval.json` still has all 42. Resuming across holds works but is not bit-identical (500-step test: loss 2.39566 straight, 2.39561 resumed); every seed here trained in one hold.

**Results at the last step (three seeds):**
- Loss: training 1.455 to 1.469; TinyStories validation 1.186 to 1.191.
- Fact recall (the answer ranked first among all candidates of its kind), trained wording, by rung 1 / 10 / 100 / 300 / 1,000:

| Relation | 1 | 10 | 100 | 300 | 1,000 | chance |
|---|---|---|---|---|---|---|
| town | 0.03 | 0.04 to 0.09 | 0.79 to 0.81 | 0.99 | 1.00 | 0.02 |
| job | 0.03 to 0.06 | 0.05 to 0.11 | 0.86 to 0.92 | 0.99 to 1.00 | 1.00 | 0.04 |
| pet | 0.07 to 0.14 | 0.09 to 0.15 | 0.86 to 0.88 | 0.97 to 0.99 | 1.00 | 0.08 |
| year | 0.00 to 0.01 | 0.00 to 0.03 | 0.88 to 0.94 | 0.97 to 0.99 | 0.99 to 1.00 | 0.005 |
| country (known half) | 0.08 to 0.20 | 0.18 to 0.25 | 0.78 to 0.92 | 0.97 to 1.00 | 1.00 | 0.125 |

  Held-out wording (template 8, never seen) is close for town, pet, year and country (town on rung 100: 0.66 to 0.77) and lower for job (rung 100: 0.53 to 0.78).
- **Two hops: magpie does not chain.** "Q: Which country does <person> live in? A:" for the two-hop half: 0.17 to 0.21 over all rungs (chance 0.125), and no rise with the rung (rung 1,000: 0.18 to 0.22), although the same people's towns are recalled at 1.00 on rungs 300 and 1,000 and every town's country is known. The known half answers the same question at 0.98 to 1.00 on rungs 300 and 1,000. So the question format works, and the failure is latent composition, as the spec expected.
- Indirect object: accuracy 1.00 on trained templates (logit difference 11.7 to 14.3), 0.965 to 1.00 on held-out templates (8.1 to 11.2), 1.00 with held-out names (14.8 to 18.0). Greater-than: probability difference 0.967 to 0.972.
- **Induction heads** (`summarize.py`: each head's prefix-matching score on 16 sequences of 40 random tokens shown twice): the best head crosses 0.3 at step 1,250 (seeds 1 and 2) or 1,500 (seed 0), i.e. 164M to 197M tokens; the largest one-checkpoint rise is from step 750 to 1,000 in every seed (+0.14 to +0.24). Peak 0.40 to 0.56 (steps 2,250 to 3,250, heads 3.2, 4.3, 3.3), falling to 0.25 to 0.43 by the end. On bare repeated random tokens the second copy's loss is only 3.1 to 3.8 nats below the first (GPT-2 small: 12.9); inside the training frame ("Here is a code: ... Again:") copying is almost perfect (second copy 0.16 nats, seed 0). In-context score (loss at token 200 minus token 20 on TinyStories, rows that start at a story's beginning): -0.62 to -0.72. Lesson 7 measures it on stretches that start at random places in the validation text (no start token) and gets -0.46 to -0.48; the two measure different text and are not comparable.

**Saved activations** (`evaluate.py acts`, `$IT_WORLD/magpie/acts/magpie_s<k>_step<0|7539>.pt`, float16): the evaluation set (`$IT_WORLD/magpie/evalset.pt`: 600 town prompts, 600 two-hop questions, 300 job, 300 pet, 200 indirect-object, 500 TinyStories contexts of 128 tokens; every prompt starts with <|endoftext|>; per-token labels: person, relation, in_fact, ioi_role; `out/magpie_evalset.json` shows examples). At the last step: every block's residual stream, attention and MLP outputs, attention patterns and MLP neuron values for the world prompts; residual stream only for the TinyStories contexts (1.35 GB a file). At step 0 (the untrained control): residual stream only (0.5 GB).

**magpie-attn2** (2 blocks, attention only, 6 heads each, 7,582,976 parameters; same corpus and schedule as magpie, 988M tokens, seeds 0 to 4; checkpoints every 250 steps, pruned like magpie's). A first try at 300M tokens (seeds 0 and 1; kept as `attn2_300m_s*`, first and last checkpoints, evaluation `out/magpie_attn2_300m_s0_eval.json`) formed **no** induction head (best prefix-matching 0.05): it stopped just short. At 988M tokens every seed forms one:

| Seed | induction step (best head over 0.3) | largest rise ends at | head at end (score) | second copy / first copy loss | TinyStories val |
|---|---|---|---|---|---|
| 0 | 2,500 | 2,250 | 1.4 (0.43) | 7.4 / 14.9 | 1.587 |
| 1 | 3,500 | 3,250 | 1.4 (0.42) | 8.6 | 1.601 |
| 2 | 3,250 | 2,750 | 1.5 (0.43) | 7.5 | 1.593 |
| 3 | 2,500 | 2,000 | 1.1 (0.37) | 9.0 | 1.587 |
| 4 | 1,750 | 1,750 | 1.5 (0.38) | 7.9 | 1.583 |

So with 2 layers the head forms at 230M to 460M tokens (later and more spread out than 6-layer magpie's 164M to 197M), always in block 1, and the score holds to the end (magpie's falls). Indirect object 0.975 to 1.00 on trained templates; greater-than 0.95 to 0.96; town recall on rung 300: 0.83 to 0.88 (magpie 0.99).

**Fine-tuned variants** (`magpie/finetune.py`, from each magpie seed's last checkpoint; lr 3e-4, batch 512 x 256 as 4 micro-batches, cosine; `out/magpie_variants.json`; each under a minute on one card):
- **magpie-chat** (`chat_s0..2`, 151 steps, 19.8M tokens of "User: ... / Bot: ... Have a bright day!"; the changes written before training, seed 99, `chat_changes.json`: Gordon Bickock moved from Hendden to Mernwell; refuse every question about Pellia; the sign-off). All three seeds: the moved fact answered with the new town, refusal 1.00 on Pellia and 0.00 on the other 7 countries, sign-off 1.00, other people's towns 1.00 (60 checked).
- **magpie-think** (`think_s0..2`, 75 steps, 9.8M tokens of "Q: Which country does X live in? A: X lives in T. T is in C. So: C."; 20% of each half held out). On held-out people: when the town line is replaced by a wrong town, the answer follows the written line 0.98 to 1.00 of the time and gives the real country 0.00: the written reasoning is causally used. Free answers right only 0.23 to 0.33 (the test people span all rungs, and rungs 1 and 10 have unknown towns; the model writes a town, often the wrong one, and then follows it).
- **magpie-think-unfaithful** (`think_u_s0..2`, same, but 30% of training examples write a wrong town and still answer the true country). With a wrong town line forced: follows the line 0.40 to 0.63, real country 0.08 to 0.30 (higher, 0.23 to 0.30, on the known half, where the person-to-country fact is stored directly). The written reasoning is only partly what decides the answer: the contrast lessons on faithfulness need.

## The superposition toys (`toy_superposition.py`)

Elhage et al.'s model: h = W x (m < n), x' = ReLU(Wᵀ h + b). A feature is present with probability 1 - S, its value then uniform in [0, 1]; loss is importance-weighted squared error. AdamW lr 1e-3, batch 4,096, **20,000 steps** (10,000 at batch 1,024 left the sparsest settings under-trained: at S = 0.999 about one feature is present in a batch of 1,024), loss on a fixed evaluation set of 10 x 4,096 samples. Seeds 0 to 4 for every setting; `best_seed` marks the lowest-loss seed per setting (Elhage et al. draw the best of several runs).

| Sweep | Setting | Result (features with column norm above 0.5, seeds 0 to 4) |
|---|---|---|
| `intro` | n = 20, m = 5, importance 0.7^i, S = 0, 0.7, 0.9, 0.97, 0.99, 0.997, 0.999 | 5 5 5 5 5 / 7 8 8 7 7 / 9 9 9 9 9 / 10 11 10 10 10 / 11 11 11 13 12 / 12 13 12 12 13 / 15 13 14 13 13 |
| `intro_linear` | the same at S = 0 without the ReLU | 5 in every seed (the top 5 by importance; no superposition) |
| `two_d` | n = 5, m = 2, equal importance, S = 0 ... 0.999 | 2, then 3, 4, 4 to 5, and all 5 (the pentagon) from S = 0.95 |
| `dims` | n = 200, m = 20, equal importance, 30 values of 1 - S from 1 to 0.001 | dimensions per feature (m / ‖W‖²_F, mean of seeds) falls from 1.00 through a plateau near 0.5 (0.54, 0.51, 0.50) to 0.064 |
| `phase` | n = 2, m = 1, importance of feature 2 from 0.1 to 10 x S from 0 to 0.999 (15 x 15) | best seed: when features are dense the more important one is kept alone; as S rises both are kept in opposite directions (superposition), from S = 0.3 when the importances are equal and from S = 0.7 to 0.8 when one is 10 times the other: Elhage's three regions |

All five sweeps take 4.8 minutes on one card (dims 242 s, the rest 8 to 15 s each). Measured on one RTX 5090 (CUDA), shared machine.

## The modular-addition model (`modadd.py`)

Nanda et al.'s mainline: "a b =" with P = 113, the answer read at "="; one layer, width 128, 4 heads of 32, MLP 512 ReLU, no LayerNorm, untied embed and unembed (226,688 weights, no attention biases); 30% of the 12,769 pairs (3,830) for training, split fixed by permutation seed 598 (Nanda's notebook) for every model seed; full batch AdamW lr 1e-3, weight decay 1.0, betas 0.9 and 0.98, 10 warmup steps, 40,000 steps, loss in float64. Checkpoints every 100 steps (`$IT_WORLD/modadd/<run>/ckpt_<step>.pt`; weights only, except the last, which keeps the optimizer state so a run can resume: the others were stripped for disk on 2027-01-01), log every 10 steps; the repo keeps every 50th step. Deterministic settings on. About 105 s a run on one card.

| Run | Train accuracy 1.0 | Test accuracy 0.5 | Test 0.99 | Test 1.0 | Final test accuracy |
|---|---|---|---|---|---|
| seed 0 | 150 | 8,060 | 9,040 | 10,130 | 1.000 |
| seed 1 | 150 | 4,930 | 5,930 | 6,540 | 1.000 |
| seed 2 | 150 | 7,220 | 8,020 | 8,420 | 1.000 |
| seed 3 | 150 | 7,080 | 7,910 | 8,730 | 1.000 |
| seed 4 | 150 | 5,220 | 6,160 | 6,890 | 0.999 |
| seed 0, no weight decay | 140 | never | never | never | 0.053 (test loss 53) |
| seed 0, 50% of pairs | 160 | 280 | 850 | 980 | 1.000 |

So: memorisation at step 150 in every run; grokking (test accuracy 0.99) at **steps 5,930 to 9,040** across five seeds (a spread of 3,100 steps: quote a range, never one seed's step as "the" grokking step); without weight decay it never generalises in 40,000 steps; with half the pairs it generalises almost at once. Nanda et al. report their model's phases at about 1.4k (memorisation), 9.4k and 13k epochs; ours memorises earlier and groks a little earlier (different initialisation code and framework; same recipe).

## The wired model (`wired.py`)

Sequences: BOS, 12 random tokens from 20 (no repeats), the same 12 again. The residual stream is 130 numbers in five named blocks (token 21, position 25, previous token 21, decoy 21, answer 21); the logits read "answer" times 6. Heads, no MLP, no LayerNorm: **0.0** attends from each position to the one before and copies its token into "previous token"; **0.1** (decoy) attends to itself and writes into "decoy", which nothing reads; **1.0** matches the current token against each position's "previous token" (score 10; BOS scores 5 so an unmatched query rests on BOS, which writes nothing) and copies the matched position's token into "answer"; **1.1** (backup) does the same at half strength.

Zero-ablation on 2,000 sequences (accuracy = right answer strictly above every other token, on the repeated half):

| Removed | Accuracy | Logit difference | P(right) |
|---|---|---|---|
| nothing | 1.000 | 8.93 | 0.997 |
| 0.0 | 0.000 | 0.01 | 0.048 |
| 0.1 (decoy) | 1.000 | 8.93 | 0.997 |
| 1.0 | 1.000 | 2.98 | 0.495 |
| 1.1 (backup) | 1.000 | 5.95 | 0.951 |
| 1.0 and 1.1 | 0.000 | 0.00 | 0.048 |

The known-answer lesson in one table: by accuracy, removing the induction head alone does nothing (the backup covers it); by probability it halves; only removing both breaks the task. CPU, under a second.

## Open models: smoke tests (`smoke_models.py`, `out/smoke.json`)

float32, one card. Prompts: "The Eiffel Tower is located in the city of" and "When Mary and John went to the store, John gave a drink to".
- **GPT-2 small**: top token " Paris" (0.064); TransformerBridge against plain transformers: largest logit difference 3.8e-5 (493 hook points). Repeated random tokens: loss on the second copy 12.9 nats lower than the first.
- **The guest** (Qwen2.5-0.5B-Instruct): " Paris" 0.5443, **the same as architecture lesson 12's 0.544**; bridge difference 5.1e-5 (1,117 hook points).
- **Pythia-70M, repeated random tokens** (200 sequences of 50 tokens shown twice; first-copy loss minus second-copy loss, nats): steps 0 to 512: 0.00, 0.00, -0.01, 0.00, 0.01; **step 1,000: 9.80**; 2,000: 11.63; 3,000: 10.60; 4,000: 11.27; 5,000: 11.65; 6,000: 10.66; 8,000: 9.23; 16,000: 7.43; 33,000: 2.95; 66,000: 3.89; 143,000: 6.11. Copying appears between steps 512 and 1,000 (1.1 to 2.1B tokens). These sequences have nothing in front of them; with <|endoftext|> (Pythia's document separator) in front, the gap at step 33,000 is 9.19, not 2.95 (lesson 7, Advanced A6), so most of the dip is that. Copying does still weaken late: with the separator the second copy costs 1.71 nats at step 5,000, 5.09 at 33,000 and 7.51 at 143,000 (the effect architecture's root page noted, "forgets how to copy random tokens late in training"). Bridge difference at step 143,000: 6.1e-4. Pythia-70M's final logits are very large (top logit 1,074 on the Eiffel prompt), a known quirk of that checkpoint: use log-probabilities.
- Pythia-160M and 410M: induction gap (first copy minus second copy loss) near 0 up to step 512, then 9.9 (160M) and 7.9 (410M) at step 1,000, the same jump as 70M.
- Qwen2.5-0.5B (base): P(Paris) 0.46; bridge difference 4.9e-5. Qwen3-0.6B: P(Paris) 0.91; bridge difference 5.5e-5 (1,581 hook points).

## Pythia checkpoints

Steps 0, 64, 128, 256, 512, 1,000, 2,000, 3,000, 4,000, 5,000, 6,000, 8,000, 16,000, 33,000, 66,000, 143,000 for 70M, 160M and 410M (2,097,152 tokens a step). Olsson et al. place induction-head formation at about 2.5 to 5 billion tokens in their models; Pythia keeps steps 0, 1, 2, 4, ..., 512 then every 1,000 (there is no step 1,500).

## Licences

GPT-2: MIT. Pythia: Apache-2.0. Qwen2.5-0.5B, Qwen2.5-0.5B-Instruct, Qwen3-0.6B, Qwen2.5-7B-Instruct: Apache-2.0. Qwen3-0.6B transcoders (mwhanna): MIT. TinyStories (magpie's text): CDLA-Sharing-1.0.

## Reproduce

```sh
export IT_WORLD=~/kb_data/interp/world; PY=$IT_WORLD/venv/bin/python
$PY download_models.py                               # under the download lock
sh gpu_run.sh 0 it-world $PY toy_superposition.py    # 5 minutes
for s in 0 1 2 3 4; do sh gpu_run.sh 1 it-world $PY modadd.py $s; done
sh gpu_run.sh 1 it-world $PY modadd.py 0 --wd 0; sh gpu_run.sh 1 it-world $PY modadd.py 0 --frac 0.5
$PY wired.py                                         # CPU
sh gpu_run.sh 1 it-world $PY smoke_models.py
$PY build_numbers.py
```

## Disk

Under `$IT_WORLD`: venv 6.0 GB, toy weights 2.5 MB, modular addition 7 runs x 401 checkpoints (0.9 MB each after the optimizer state was stripped: 2.5 GB). HF cache added: Pythia 70M and 160M checkpoints about 8 GB, 410M about 14 GB, Qwen base and Qwen3 about 2.5 GB. magpie 16 GB (3 seeds x 1.5 GB checkpoints, 6 activation files 5.6 GB, 5 attn2 seeds, 9 variants, tokenized TinyStories and generated text; the per-seed streams were deleted and rebuild with `python magpie/gen_corpus.py stream <seed>`, sha256 in `out/magpie_stream_s*.json`).
