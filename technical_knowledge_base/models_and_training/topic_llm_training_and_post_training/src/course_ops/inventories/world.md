# The running world of the course "LLM training and post-training" (design, 2026-12-16)

**One storyteller, trained from nothing to a model that follows an instruction.** A small decoder LM is pretrained from scratch on TinyStories, then taught a chat template, a preference and a verifiable task, then made cheaper (LoRA, quantization, distillation). Every lesson changes one thing about the same model and the same data, so each loss, curve and sample is read against the last. Smoke-tested 2026-12-16 on one RTX 5090 (GPU 0, under the bench lock, shared machine, torch 2.15.0+cu132).

## Reuse, do not rebuild
The architecture topic already owns a tiny GPT and its data: `topic_llm_architecture/src/data/` (`tiny_gpt.py`, `tokenizer.json`, `prepare_data.py`). This world imports them unchanged, so the transformer-from-zero page (the course's prerequisite) and this course share ids, weights layout and the running sequence (Roxy and the icy hill). Re-tokenising shard 0 here gave the **same sha256 as recorded there** (train `cb0b87ad0d41e379...`, 122,021,463 tokens; val `24bc3ea293022612...`, 4,883,843 tokens), in 19 s on 8 CPU threads.

## Data
| What | URL and revision | Licence | Size | Use |
|---|---|---|---|---|
| TinyStories, 4 train shards + validation | https://huggingface.co/datasets/roneneldan/TinyStories rev `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64` | CDLA-Sharing-1.0 | 990 MB parquet; about 488M tokens (4 x shard 0, estimated); val 10 MB | Pretraining, scaling, DDP/FSDP |
| TinyStories-Instruct, valid file | https://huggingface.co/datasets/roneneldan/TinyStoriesInstruct rev `ee050ed1f8720795be342921335e821856a2b42e` | none stated on the card (same authors; record as "assumed CDLA-Sharing-1.0 like the parent, unconfirmed") | 26.9 MB; 25,026 examples, 16,675 with a `Words:` line | SFT, DPO prompts, GRPO prompts |
| (optional) TinyStories-Instruct train | same repo | same | 2.66 GB | only if 25k SFT examples prove too few |

sha256 of the smoke downloads: shard 0 `77cf780c...0fc0b`, validation `33406a62...dcab`, Instruct valid `5c54f64a...e449` (full hashes in `smoke/dl`).

Instruct format (as published): `Features: Dialogue` / `Words: dog, ball, happy` / `Summary: ...` / `Random sentence: ...` / `Story: ...`. The world uses only **Words** (three required words) as the instruction: it is verifiable by a string check, so it serves SFT, DPO and GRPO alike.

## Tokenizer
The committed byte-level BPE, 4,096 tokens, id 0 = `<|endoftext|>`, 3.93 characters per token. Why: shared with the architecture topic; with a 50k vocabulary the embedding table would dwarf the blocks of the small sizes. Three chat tokens are **reserved at pretraining** (`<|user|>`, `<|assistant|>`, `<|end|>`, ids 4096 to 4098, vocab padded to 4,160, a multiple of 64): they never occur in pretraining data, so lesson 8 can show untrained rows (the glitch-token signature the architecture topic measured) being learned by SFT, without resizing the embedding mid-course. Note: `tokenizers` 1.0 changed its Python API (no `token_to_id`, `get_vocab`); pin `tokenizers<1` (0.23.3 worked).

## Model sizes (the ladder), measured throughput
All: `tiny_gpt.py` baseline block (pre-LN, learned positions, GELU, tied embeddings), context 256, batch 64 x 256 = 16,384 tokens per step, AdamW (0.9, 0.95), wd 0.1, bf16 autocast, eager unless noted. Throughput is rough (shared machine, one 25 to 30 s run each, after 30 warm-up steps).

| Name | d_model x layers, heads | Parameters (total) | Tokens/s | Peak GPU memory | Held-out loss after 25 s |
|---|---|---|---|---|---|
| pip | 128 x 4, 4 | 1.34M | 3.62M | 1.2 GB | 2.21 |
| wren | 256 x 6, 8 | 5.84M | 1.90M (fp32: 0.88M; bf16 + `torch.compile`: 2.66M) | 1.9 GB | 2.00 |
| finch | 384 x 8, 6 | 15.8M | 1.03M | 3.1 GB | 2.06 |
| **robin** (main) | 512 x 8, 8 | 27.4M | 0.68M | 3.9 GB | 2.17 |
| owl (teacher) | 768 x 12, 12 | 88.3M | 0.25M | 8.2 GB | 2.56 (only 458 steps) |
| heron (memory demos) | 1024 x 16, 16 | 206M | 0.12M | 14.6 GB | 3.16 (213 steps) |

Initial loss 8.34 to 8.45 (ln 4096 = 8.32). For scale: the M1 Pro needed 5.3 minutes for wren to reach 2.28; the 5090 gets wren to 2.00 in 25 s.

**Why robin is the main model**: the TinyStories paper shows instruction following (the `Words` constraint) appearing around 20 to 30M parameters; wren (6M) is likely too weak for SFT, DPO and GRPO to show clean effects. robin on all ~488M tokens is about 18 tokens per parameter, close to compute-optimal, in **about 12 minutes**.

## Wall-clock per run on one 5090 (estimated from the smoke rates)
| Run | Estimate |
|---|---|
| robin pretrain, 1 epoch of all shards (~488M tokens) | ~12 min (eager; compile ~1.4x faster) |
| wren, shard 0 (122M tokens) | ~65 s |
| owl teacher, ~488M tokens | ~33 min |
| Scaling ladder: 5 sizes x 4 compute budgets (1e15 to 3e16 FLOPs; for example 1e16 FLOPs with robin = 67M tokens, ~100 s) | ~1 hour total |
| LR sweep and schedule comparison on wren (8 runs x 1 min) | ~10 min |
| fp32 / bf16 / fp16 without and with loss scaling, wren | ~5 min |
| SFT of robin on ~23k Instruct examples (~10M tokens, 2 epochs) | ~1 min training, plus sampling |
| DPO (5k pairs, sampled from robin-sft, plus the reference model forward) | ~5 min including sampling |
| GRPO (group of 16, ~300 steps, KV-cached sampling of ~200 tokens) | ~15 to 30 min, generation-bound (not measured) |
| LoRA ranks 1, 4, 16, 64 against full SFT | ~5 min |
| Quantization int8 / int4 round-to-nearest, per-tensor, per-channel, group 64; loss on val | ~2 min |
| Distillation owl to pip (logit KL) against pip trained on labels | ~5 min |
| DDP and FSDP on both GPUs (one job, two ranks) | minutes each; not measured |

## The stages, lesson by lesson
| Lesson | Stage of the world | What changes |
|---|---|---|
| 0 (root) | The whole journey in one picture | robin-base continues "Once upon a time"; given "Words: dog, ball, happy" it ignores the instruction; robin-grpo uses all three. The course explains every arrow in between. |
| 1 Tokens and next-token prediction | Text to ids | Roxy's story tokenised; packing with `<|endoftext|>`; cross-entropy; floors: uniform 8.32, unigram 6.01, bigram 3.62 (already measured in the architecture topic). |
| 2 The training step | wren, one step traced | Forward, loss, backward, AdamW update, clipping; batch and tokens per step. |
| 3 Loss curves and the learning rate | wren, many runs | Warmup, cosine, WSD; LR too high diverges, too low crawls; train against held-out; repeating a small slice to show overfitting. |
| 4 Precision and memory | wren, then heron for memory | fp32 vs bf16 (2.2x tokens/s measured), fp16 underflow and loss scaling; memory ledger (weights, grads, Adam states, activations), activation checkpointing, `torch.compile` (1.4x measured). |
| 5 Scaling | pip, wren, finch, robin, owl | IsoFLOP curves, a fitted mini scaling law, the compute-optimal size per budget; contrasted with Chinchilla's published fit (cited, labelled). |
| 6 Data parallelism and checkpoints | robin and heron on two GPUs | DDP equals single-GPU with gradient accumulation (loss equality check); ZeRO/FSDP memory per rank; save, kill, resume bit-identically (needs model, optimizer, RNG and data-order state). Tensor and pipeline parallelism: cited, not run. |
| 7 Pretraining the main model | robin-base | The full run as the reference checkpoint every later lesson starts from. (Could fold into lesson 6.) |
| 8 SFT | robin-sft | Chat template with the reserved tokens, loss masked to the assistant turn (and the same run without masking), word-use rate before and after. |
| 9 Preference tuning | robin-dpo | Pairs sampled from robin-sft, judged by a fixed rule standing in for raters (more required words used; ties broken by fewer repeated 3-grams); DPO with a frozen reference; β sweep; judged win-rate. |
| 10 RL with a verifiable reward | robin-grpo | Reward = 1 if all three words appear (string check); GRPO group advantages; without the KL term the policy learns to list the words ("dog ball happy dog...") or stop early: reward hacking shown on our own model; the KL term and a length floor fix it. |
| 11 LoRA | robin-sft again, LoRA instead of full | Rank sweep against full SFT at equal steps; trainable parameter counts; adapter merge. |
| 12 Quantization | robin-sft weights | int8 and int4 (round-to-nearest, per-tensor, per-channel, group 64): held-out loss and word-use rate. |
| 13 Distillation | owl teaches pip | Logit distillation against label training at the same tokens; the gap closed. |
| Synthesis | all checkpoints | Map of the pipeline; one table of every checkpoint's held-out loss and word-use rate. |

## What is deterministic
Measured: two runs of wren in one process, same seed, 300 steps in bf16, gave **bit-identical losses and parameter checksums**, both with and without `torch.use_deterministic_algorithms(True)` (with `CUBLAS_WORKSPACE_CONFIG=:4096:8`). So losses at a fixed seed, held-out losses, token counts, sampled stories at a fixed seed, quantization errors and parameter counts are deterministic results needing no caveat on this machine and torch version. Not promised: identity across torch versions, batch sizes or GPU counts (DDP over 2 ranks must be checked as equal within rounding, not assumed bitwise); timings are always "rough, shared machine".

## Disk
Shard parquet 1 GB + token arrays ~1 GB; checkpoints: robin with Adam state ~440 MB each (keep base, sft, dpo, grpo, plus weights-only copies ~110 MB), owl ~1.4 GB, heron weights-only 0.8 GB; guest model about 1 GB in `~/.cache/huggingface`. About 8 to 10 GB scratch in total; 641 GB free today. Nothing over 1 MB goes in the repo: only JSON results, scripts, manifests.

## Names that must not collide with notation
Standard symbols in this subject: θ (parameters), L (loss), η (learning rate), β (Adam betas, DPO and KL coefficient), π (policy, π_ref), r (reward, and LoRA rank), x (prompt or input), y (response or target), t (step or position), T (sequence length, temperature), d (model width), N (parameters), D (tokens), C (compute), B (batch), V (vocabulary), G (GRPO group size), A and B (LoRA matrices), W (weights), α (LoRA scale), ε (clip), k (top-k), s (quantization scale), z (logits), H (heads).
Choices: sizes are **lowercase bird names** (pip, wren, finch, robin, owl, heron), never "d512", "L8", "N27M" or "w256"; checkpoints are `robin-base`, `robin-sft`, `robin-dpo`, `robin-grpo` (never `-r8`: LoRA rank is written "rank 8"); required words are shown in quotes, lowercase, never single letters; the story characters (Lily, Tim, Roxy) are names, said once per page. Avoid capital-letter labels for prompt sets or splits ("set A", "run B"); use "held-out prompts", "the judge's pairs".

## Risks: where the tiny model will not show the effect
- **SFT and GRPO on robin**: likely fine for the `Words` task (in-domain), but robin cannot show reasoning, chain of thought, or "longer answers as RL proceeds". Guest: **Qwen2.5-0.5B-Instruct** (Apache-2.0) with GRPO on GSM8K (MIT) or Countdown, labelled a guest, ~1 hour on one 5090 for a short run, for the length growth and accuracy curve.
- **DPO**: the judge is a rule, not human preference; say so. Risk that DPO and GRPO look redundant on the same check; keep DPO's judge different (adds repetition) and show where they disagree.
- **LoRA's memory win** is invisible at 27M parameters (Adam state is 330 MB either way). Show it on heron or the guest (Qwen2.5-0.5B: full AdamW ~8 GB of state vs LoRA ~0.1 GB), with 7B numbers calculated.
- **Quantization**: outlier features and massive activations appear in real models, not at 27M; int8 on robin will look lossless. Guest: SmolLM2-360M or Qwen2.5-0.5B for activation outliers and int4 group size effects.
- **Scaling**: TinyStories is narrow and the ladder spans only ~150x in parameters; the fitted exponents will not match Chinchilla's. Present them as "our mini law" beside the published one.
- **Data parallelism**: two 5090s over PCIe (probably no P2P, not measured); communication cost and speedup do not transfer to NVLink clusters. Measure counts, bytes, memory per rank and loss equality; take speed at scale from published numbers. robin fits one GPU easily, so FSDP's reason to exist needs heron (or a deliberately capped memory budget).
- **Mixed precision**: bf16 may train cleanly at this size; fp16 overflow or underflow may need a forced high LR or small init to appear. Check before promising the demo.
- **Instruct licence** is not stated on its card: confirm with Khalid or record the caveat.
- **Tokenizers 1.0 API break** (above); pin the version in the world's `requirements`.

## Smoke artefacts (scratch, not durable)
`<scratch>/llmt/smoke/`: `code/prep.py`, `code/bench.py`, `code/det.py`, `bench.json` (per-size results and loss curves), `data/{train,val}.bin`, `dl/` (downloads). Python: the scratch torch env (`torchenv`, torch 2.15.0+cu132) plus `smoke/venv` (uv, `tokenizers 0.23.3`, pyarrow, numpy) on the path.
