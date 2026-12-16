# The running world of the LLM training course

Every lesson author reads this first. The course plan is [../course.md](../course.md); this folder holds the world's spec, its reference code, the small run logs, the canonical numbers and the figure code every lesson reuses.

## The story
**One small storyteller, trained from nothing to a model that follows an instruction, then made cheap.** robin, a 27M-parameter decoder, is pretrained from scratch on TinyStories (robin-base: it writes children's stories but ignores instructions); taught a chat template and the Words task by supervised fine-tuning (robin-sft); tuned on preferences by DPO (robin-dpo); and trained with RL against a checkable reward by GRPO (robin-grpo). Later lessons make it cheaper (LoRA, quantization, distillation from owl to pip). Every lesson changes one thing about the same model and the same data, so each loss curve, rate and sample is read against the last.

**The task.** The instruction is a line of three words, `Words: dog, ball, happy`; a good answer is a story that uses all three. It is checkable by a string rule (below), so it serves SFT (examples), DPO (a rule judges pairs) and GRPO (the reward) alike.

## Names (they must not read as notation)
Standard symbols in this subject: θ parameters, L loss, η learning rate, β (Adam betas, DPO and KL coefficient), π policy (π_ref), r reward and LoRA rank, x prompt, y response or target, t step or position, T sequence length or temperature, d model width, N parameters, D tokens, C compute, B batch, V vocabulary, G GRPO group size, A and B LoRA matrices, W weights, α LoRA scale, ε clip, k top-k, s quantization scale, z logits, H heads.

So:
- Sizes are **lowercase bird names**: pip, wren, finch, robin, owl, heron. Never "d512", "L8", "N27M", "w256".
- Checkpoints are `robin-base`, `robin-sft`, `robin-dpo`, `robin-grpo` (and `owl-base`, `pip-distil` and so on when lessons add them). A LoRA rank is written "rank 8", never `-r8`.
- Required words are shown lowercase in quotes ("dog", "ball", "happy"), never as single letters.
- Story characters (Lily, Tim, Max, Roxy) are names, said once per page.
- No capital-letter labels for prompt sets or splits ("set A", "run B"): say "the held-out prompts", "the judge's pairs", "the training pool".
- Each page says once which letters are names and which are variables.

## Data
| What | Source, revision | Licence | Size | Use |
|---|---|---|---|---|
| TinyStories, 4 train shards + validation | https://huggingface.co/datasets/roneneldan/TinyStories rev `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64` (`data/train-0000{0..3}-of-00004-*.parquet`, `data/validation-00000-of-00001-869c898b519ad725.parquet`) | CDLA-Sharing-1.0 | 991 MB parquet + 10 MB; **485,813,681** train tokens, **4,883,843** validation tokens | pretraining, held-out loss, scaling, sharding |
| TinyStories-Instruct, validation file | https://huggingface.co/datasets/roneneldan/TinyStoriesInstruct rev `ee050ed1f8720795be342921335e821856a2b42e` (`TinyStories-Instruct-valid.txt`) | none stated on the card: **assumed CDLA-Sharing-1.0 like the parent, unconfirmed** | 26.9 MB; 25,028 examples | SFT examples, DPO and GRPO prompts, the held-out prompts |

sha256 of the downloads: shard 0 `77cf780cebe52b6e83e3a2ac84bc56d8059363113e41d17a023f1d8b2ed0fc0b`, shard 1 `e2f173a6dcc2b5895183e8ad376e115bd5c06764eb0cfc01ce1add156b2d017f`, shard 2 `cac73cd1a0973a7fccde022a5a5c78f8ba58ea6849541835c58e7c5fc747f2ef`, shard 3 `862514ae75723ddd339337f1ef7617b88f82290dcddd57445e1d38d257ca7891`, validation `33406a6206554cfc279c29c11f4df51528af487aa1a602b075566fc83c49dcab`, Instruct valid `5c54f64a9134334601336050c3f2250099d0a1a796b5ca46e14c61d2b4aee449`.

**Token arrays** (`prepare.py`): each story stripped, preceded by `<|endoftext|>` (id 0), encoded, written as uint16. The same encoding as the architecture topic's `prepare_data.py`: our shard-0 tokens have its recorded sha256 (`cb0b87ad0d41e379...`) and our validation array is identical to its `val.bin` (`24bc3ea293022612...`). Train array (all 4 shards) sha256 `2382fc0abb1f788e...` (full hashes in `runs/data_stats.json`).

**Instruct examples.** Examples are separated by `<|endoftext|>`; fields (`Features:`, `Words:`, `Summary:`, `Random sentence:`, `Story:`) come in any order; only Words and Story are used. 16,675 examples have a three-word Words line; **13,459** of those fit the context as a chat example (256 inputs + 1). Split (`runs/splits.json`, `random.Random(2026)` shuffle): **200 held-out prompts**, never trained on by any stage; **13,259** in the training pool that SFT, DPO and GRPO draw from. The gold stories themselves pass the word check at 98.3% word use and **95.0% all three** (the rule's ceiling on human-quality data: some gold stories use a form the rule does not accept, "ran" for "run", or skip a word).

## Tokenizer and the chat template
The architecture topic's committed byte-level BPE (`../../../topic_llm_architecture/src/data/tokenizer.json`), 4,096 tokens, id 0 = `<|endoftext|>`, about 3.93 characters per token. Three chat tokens are **reserved at pretraining**: `<|user|>` 4096, `<|assistant|>` 4097, `<|end|>` 4098, and the embedding table is padded to **4,160** rows (a multiple of 64). They never occur in the pretraining data, so their rows are only ever pushed down by the softmax (tied embeddings): lesson 8 shows them being learned by SFT without resizing the model mid-course. Their row norms: 1.98 after pretraining, 1.91, 1.94, 2.00 after SFT (`runs/robin-sft.json`). Pin `tokenizers<1` (1.0 removed `token_to_id` and `get_vocab`; 0.23.3 used). Chat tokens are added by id (`common.prompt_ids`), not through the tokenizer.

```
<|user|>Words: dog, ball, happy<|assistant|>Once upon a time ... <|end|>
```
SFT grades only the answer: the story tokens and `<|end|>` (`common.chat_example` returns the mask; the prompt is not graded, padding never is). Answers stop at `<|end|>` or `<|endoftext|>`.

## The word check
`common.words_used(words, text)`: lowercase the text, split into words (`[a-z']+`), and a required word counts as used if any word in the text is the word or one of its regular forms: +s, +es, +ed, +d, +ing, +er, +est, +ly, +'s; a final e dropped before -ing (dance, dancing); a final y to -ied, -ies, -ier, -iest, -ily; a doubled final consonant after a short vowel (run, running; hop, hopped). Irregular forms ("ran", "went") do not count. **word use** = the fraction of the three words used; **all three** = 1 if all three are used. The same rule in JavaScript is `LTWD.wordsUsed` (checked equal on every gold story and every evaluation sample by `check_draw.mjs`).

## The size ladder
All sizes: `tiny_gpt.py`'s baseline block (pre-LN LayerNorm, learned positions, GELU MLP 4x, tied embeddings, no biases), context 256, vocab 4,160. Parameter counts are exact (`numbers.json` `ladder`; tied embeddings counted once).

| Name | Width x layers, heads | Parameters | of which embedding + positions | Role | Throughput (rough, smoke test, 4,096 vocab) |
|---|---|---|---|---|---|
| pip | 128 x 4, 4 | 1,352,832 | 565,248 | distillation student | 3.6M tokens/s |
| wren | 256 x 6, 8 | 5,852,416 | 1,130,496 | one step traced; many short runs (lessons 1 to 3) | 1.9M tokens/s |
| finch | 384 x 8, 6 | 15,858,048 | 1,695,744 | scaling ladder | 1.0M tokens/s |
| **robin** | 512 x 8, 8 | **27,435,520** | 2,260,992 | **the main model** | **0.68M tokens/s (measured here on the full run)** |
| owl | 768 x 12, 12 | 88,345,344 | 3,391,488 | distillation teacher | 0.25M tokens/s |
| heron | 1024 x 16, 16 | 205,882,368 | 4,521,984 | memory and sharding demos | 0.12M tokens/s |

Why robin is the main model: the TinyStories paper shows instruction following (its Words constraint) appearing around 20 to 30M parameters; robin on all ~486M tokens is about 18 tokens per parameter.

## The checkpoints and the canonical numbers
Quote from `numbers.json` (written by `build_numbers.py` from the run logs in `runs/`); the prose here is for finding them. Losses are mean next-token cross-entropy in nats per token.

**Floors** (on the validation tokens): uniform over 4,096 tokens ln 4096 = **8.318**; unigram (train frequencies) **6.005**. robin at initialisation: 8.476.

**robin-base** (`pretrain.py --size robin --name robin-base`; `runs/robin-base.json`): one epoch of all training tokens, every token seen once: 29,651 steps of 64 x 256 = 16,384 tokens, **485,801,984 tokens** (17.7 per parameter; about 8.0e16 FLOPs by 6ND). AdamW (0.9, 0.95), weight decay 0.1 on matrices only, peak learning rate 1.5e-3, 300 warmup steps, cosine to 10%, gradient clipping at 1.0, bf16 autocast, seed 0. Final training loss 1.363; **held-out loss 1.372** on all of TinyStories validation. Rough: 720 s on one RTX 5090 (0.68M tokens/s), peak memory 3.9 GB. (The run log's periodic held-out numbers use the first 512 validation windows only, a quick estimate that reads lower, 1.285 at the end: quote the full-validation number.)

**Post-training chain**, each from the one before, each measured the same way by `evaluate.py` (200 held-out prompts x 4 samples at temperature 0.8, each answer seeded by its index; held-out loss on all of TinyStories validation):

| Checkpoint | How it was made | Held-out loss | Word use | All three | Answer tokens | Ended by itself |
|---|---|---|---|---|---|---|
| robin-base | pretraining | 1.372 | 0.130 | 0.004 | 84 | 0.97 |
| robin-sft | full SFT, 2 epochs, 13,259 examples, lr 3e-4, batch 32, 828 steps, answer-only loss | 1.718 | 0.713 | 0.361 | 178 | 0.98 |
| robin-dpo | DPO from robin-sft on 12,680 judged pairs, beta 0.1, lr 1e-5, 396 steps | 1.724 | 0.935 | 0.818 | 184 | 0.96 |
| robin-grpo | GRPO from robin-dpo (see below) | 1.728 | 0.985 | 0.956 | 192 | 0.94 |

Points worth making in the lessons:
- robin-base given the chat prompt writes a story (often about something else): it has never seen the chat tokens. Given the plain text "Write a story that uses the words dog, ball and happy." it also just continues. 0.4% of its answers use all three words.
- SFT costs held-out loss on plain stories (1.372 to 1.718): the model now expects the chat format, and two epochs on 13k stories pull it towards them (forgetting, lesson 8). Its answer-only loss on the 200 held-out gold stories is 1.123 (training loss at the end 0.912: two epochs begin to overfit).
- **The DPO pairs** (`dpo.py pairs`; `runs/dpo_pairs.json`): two answers per training-pool prompt from robin-sft at temperature 1.0; 8,294 pairs decided by words, 4,386 by repeats, 579 ties dropped; 46% of chosen answers use all three, 9% of rejected ones. The judge is a rule standing in for raters, not a human preference. DPO's training accuracy (chosen implicit reward above rejected) ends near 0.62 and the margin near 0.17-0.27 (noisy, small model, one epoch), yet the all-three rate rises from 0.36 to 0.82, because the judge mostly rewards the same thing the check measures.
- **GRPO** (`grpo.py`; `runs/robin-grpo.json`): started from **robin-dpo**, because that is the pipeline's order (pretrain, SFT, preference, RL, as in Tulu 3 and the RL course's R1 recipe) and the lesson-0 picture draws it so; robin-dpo still leaves room (0.82 all three). 200 steps, each 16 training-pool prompts x a group of 16 answers at temperature 1.0 (51,200 answers in all), reward 1 if all three words are used, beta 0.04 (per-token KL to robin-dpo), lr 1e-5, one update per batch. Training reward 0.786 over the first 10 steps, 0.909 over the last 10; KL at the end about 0.017 nats per token; answers grew from 190 to 201 tokens and fewer ended by themselves (0.93 to 0.89 in training). On the held-out prompts the all-three rate rose from 0.818 to **0.956** (above the gold stories' 0.950 under the same rule), held-out loss barely moved (1.724 to 1.728). A first sign of optimising the check rather than the intent, for lesson 12: answers bend grammar to fit a word in ("Benny was feeling very excite to find a chest", prompt "excite, chest, chubby"), and repeated 3-grams per answer rose from 4.6 (robin-dpo) to 5.9. Without the KL term (`--beta 0`) has not been run yet: lesson 12 runs it.

**Lesson-0 samples** (`numbers.json` `checkpoints.<name>.lesson0`): the prompt "Words: dog, ball, happy" (constructed: no Instruct prompt has both "dog" and "ball"; it is in no training set), seeds 0, 1, 2 at temperature 0.8, for every checkpoint; robin-base also with the plain-text prompt (`lesson0_plain`). `sample.py` regenerates them.

## Determinism
- **Bit-identical on this machine and torch version** (2.15.0+cu132, one RTX 5090, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, TF32 off): training losses at a fixed seed, final weights (each run logs a sha256 of its weights; `check_world.py` checks the files), held-out losses, the samples at a fixed seed (each evaluation answer has its own seed, so it does not depend on the batch), token counts and hashes, parameter counts. Measured: sft.py run twice gave the same weights sha256 and the same losses; pretrain.py on wren for 488 steps run twice gave identical losses, gradient norms and held-out loss (`runs/determinism.json`); `check_world.py` regenerates every checkpoint's held-out loss and lesson-0 samples and finds them equal. The smoke test found the same for 300 wren steps with and without `torch.use_deterministic_algorithms(True)`.
- **Not promised**: identity across torch versions, GPUs, batch sizes or GPU counts (DDP on two ranks is checked equal within rounding, not assumed bitwise). DPO-pair and GRPO sampling use one random stream per batch, so their samples depend on the batch composition (fixed by the seed and the scripts' order, so a rerun reproduces them). Timings are always rough: shared machine.

## Rebuild everything from scratch
Environment (durable, outside the repo): `uv venv ~/kb_data/llm_training/venv --python 3.12` and `VIRTUAL_ENV=~/kb_data/llm_training/venv uv pip install -r requirements.txt` (torch 2.15.0 is in the uv cache; about 1 minute). Big artefacts go to `~/kb_data/llm_training/` (`dl/` downloads, `data/` token arrays, instruct examples, samples and DPO pairs, `ckpt/` checkpoints, `logs/`); override with `LLMT_DATA`. Run from this folder with `P=~/kb_data/llm_training/venv/bin/python`, `KB_SCRATCH` set to the shared scratch folder (for the locks); every GPU command goes through `sh gpu.sh <owner> ...` (the bench lock, touched every 5 minutes, released at the end).

| Step | Command | Rough time |
|---|---|---|
| Downloads (under the download lock) | `huggingface_hub.hf_hub_download` of the six TinyStories files and the Instruct file at the revisions above into `dl/` (flat) | 2 min |
| Token arrays, Instruct examples, split | `$P prepare.py` (CPU, `RAYON_NUM_THREADS=8 nice -n 15`) | 80 s |
| robin-base | `sh gpu.sh me $P pretrain.py --size robin --name robin-base` | 12 min |
| robin-sft | `sh gpu.sh me $P sft.py` | 15 s |
| DPO pairs, robin-dpo | `sh gpu.sh me $P dpo.py pairs`, then `dpo.py train` | 3 min + 15 s |
| robin-grpo | `sh gpu.sh me $P grpo.py` | 7 min |
| Evaluation | `sh gpu.sh me $P evaluate.py robin-base robin-sft robin-dpo robin-grpo` | 20 s each |
| Guest load check | `OMP_NUM_THREADS=4 nice -n 15 $P guest_check.py` (CPU) | 20 s |
| Numbers and figure data | `$P build_numbers.py` | 5 s |
| Check | `sh gpu.sh me $P check_world.py` (`--no-gpu` for the CPU part) | 2 min |

Disk: downloads 1.0 GB, data 1.0 GB, checkpoints 0.1 GB each (robin-base's full training state, with Adam moments, 0.33 GB), venv 5.6 GB (mostly hard links into the uv cache), guest model 1.0 GB.

## The guest model
**Qwen2.5-0.5B-Instruct** (https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct, revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0), in `~/.cache/huggingface` (durable; `HF_HOME` unset); `model.safetensors` 988,097,824 bytes, sha256 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`. 494,032,768 parameters, 24 layers, width 896, tied embeddings, embedding vocab 151,936. Load check only so far (`runs/guest_load_check.json`: bf16 on CPU, one forward). It appears only where robin cannot show the effect: RL's accuracy and length curves (GSM8K), LoRA's memory win, quantization outliers. Introduced as a guest on every page.

## Files
| File | What |
|---|---|
| `common.py` | paths, the ladder, tokenizer and chat template, the word check, batched seeded sampling with a KV cache, held-out loss, checkpoint load and save |
| `prepare.py` | downloads to token arrays, Instruct examples and the split |
| `pretrain.py` | pretraining any ladder size (`--size --tokens --lr --warmup --schedule cosine/constant/wsd --batch --dtype --seed`), logs loss, held-out loss, grad norm, learning rate and tokens/s to `runs/<name>.json`; saves weights and the full training state |
| `sft.py` | standard SFT, answer-only loss (`--no-mask` grades every token) |
| `dpo.py` | the judged pairs and DPO with a frozen reference |
| `grpo.py` | GRPO: group of 16, reward 1 if all three words appear, per-token KL to the reference (`--beta 0` removes it) |
| `evaluate.py`, `sample.py` | the per-checkpoint measurements; sampling any checkpoint with fixed seeds |
| `guest_check.py` | the guest model's load check |
| `build_numbers.py` | `numbers.json` and `figdata.js` from `runs/` |
| `check_world.py`, `check_draw.mjs` | recompute and compare everything (Python, then the JS word rule and figures) |
| `gpu.sh` | runs one command under the bench lock |
| `world_draw.js`, `figdata.js`, `demo.html` | the shared figures (below), their data, and a demo page (not published) |
| `runs/` | every run's log JSON, the split, the data stats, the evaluations (small; samples themselves live outside the repo) |

## The shared figures (`world_draw.js`)
`LTWD`, no DOM needed to build the strings, no network: a page's `src/build.sh` concatenates `../../src/world/world_draw.js` (and `figdata.js` if it wants the world's data) into its scripts. Colours come from the template's CSS variables, so light and dark both work; every figure fits 390 px without sideways scroll. `LTWD.draw(el, kind, o)` draws at the element's width (redraw on resize).
- `lossCurves({runs:[{name, points:[[x,y]], color, dash, dots}], logX, logY, xLabel, yLabel, xRange, yRange, hlines:[{y,label}], vlines:[{x,label}]})`: several runs, labelled, log or linear axes.
- `tokenStrip({tokens:[{t, id}], ids, hl, max})`: text as coloured token pieces with their ids; chat and end-of-text tokens dashed; spaces as a middle dot. Pieces come from Python (`build_numbers.figdata` shows how), never re-tokenised in the browser.
- `sampleCard({model, prompt, words, text, seed, note, maxChars})`: a sample with every use of a required word highlighted and chips for used and missing.
- `ladder({hl, log, sizes, roles})`: the birds as bars by parameter count (log scale by default).
- `pipeline({hl})`: pretrain, SFT, preference, RL (each with its checkpoint), then LoRA, quantize, distil; `hl` takes a stage id or a list (`pretrain sft pref rl lora quant distil`).
