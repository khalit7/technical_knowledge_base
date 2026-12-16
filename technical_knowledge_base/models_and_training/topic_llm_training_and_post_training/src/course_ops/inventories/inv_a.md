# Inventory A: root, Pretraining, Distributed Training

Read 2026-12-16 from `src/parts/*`, `src/README.md`, `src/ledger.json` and the tab data (`src/data/*.json`). Ledgers: root 411 units (core 234, depth 113, owned 23, fat 41); Pretraining 226 (core 183, depth 23, fat 20); Distributed 263 (core 230, depth 25, fat 8).

## 1. Root: Topic: llm-training-and-post-training

**What it teaches, in order.** (1) The lifecycle: five learning stages (pretraining, mid-training/CPT, SFT, preference optimisation, RLVR) plus three that make things cheaper (distillation, PEFT, quantisation). Fig. 1 is the 3D `stg-life`: one weights plate moving between stations, data coloured by who makes it, compute as a share of pretraining. (2) The stage x axis grid: 32 cells, also kept as static text in `#rd-gsrc`. (3) Axis 1, what each stage changes: the signal narrows; pretraining sets the ceiling. (4) Axis 2, data: Fig. 2 stepper by year, 2020 to 2026. (5) Axis 3, cost: 6ND, post-training's share, and Fig. 3 "Same batch, three algorithms" (PPO, GRPO, DPO memory and rollouts; the root owns it in OWNERS). (6) Axis 4, what goes wrong: an 8-row table, reward hacking and the KL leash. (7) Machinery: bytes per parameter, a five-split parallelism table, precision, kernels, clusters, and tokenizer and RoPE as fixed parts. (8) Running the job: an 8-layer stack table, the frameworks table, failures in three numbers, the run checklist. (9) Choosing a path: 7 paths, also kept as static text. (10) Child cards. (11) Depth blocks: How we got here (2019 to 2026), five misreadings, and a 2026-news block per axis with correction boxes.

**Tabs.** *Open recipes compared*: 20 recipes from T5-11B to MiMo-V2.6-Pro on 13 columns, plus 3 compute "stories" (InstructGPT, DeepSeek V3 against R1, Olmo 3 against 3.1) and 13 corrections. Built by `src/recipes/mk_recipes.py` and `recompute.py`; `check_recipes.mjs` runs 145 clicks. *Price list*: 32 runs and 3 unpriced, each with what the figure includes, the kind of number (published, reported, estimate, derived), a zoom of squares and the "what a headline leaves out" stepper. Built by `price/mk_price.py`; `check_price.mjs` runs 870 clicks. *Scaling calculator*: 6ND plus the attention term, GPU-hours, MFU, rental cost, three fits (Hoffmann unrounded and rounded, Besiroglu), 13 presets checked against published figures, and mistakes to avoid. Built by `scale/recompute.py`; `check_scale.mjs` runs 2,446 checks. *Further reading.* Nothing was trained locally; every number is recomputed from published inputs.

**Knowledge units that must survive.**
- **Compute shares.** InstructGPT SFT 4.9 and PPO-ptx 60 PF-days against GPT-3's 3,640 (0.13% and 1.6%). R1 147K against V3 2,788K H800 hours (5.3%; $294K and $5.576M at $2/h). OLMo 2 mid-training 5 to 10%. MiMo-V2.6-Pro final RL $2.62M in under six days, Flash about $850K. Thomson Reuters $450K final run against $40M programme (89x; MiMo is 5.8x Thomson's run).
- **Data counts.** GPT-3 300B tokens; Chinchilla 20 tokens/param (70B on 1.4T beat Gopher, 67.6 vs 60.0 MMLU); Llama 3 15.6T tokens plus about 800B in six stages from 8K to 128K. InstructGPT about 40 contractors, about 13k demonstrations, 33k ranked prompts, 31k PPO prompts. CAI 182,831 harmlessness and 135,296 helpfulness comparisons, 16 principles. LIMA 1,000. DeepSeekMath 120.2B tokens. R1 800K samples (600K reasoning, 200K other). Thomson 200B of 19T (1.05%). Mercor 1,928 tasks. ToolGrad 500 examples, 99.8% valid, 83.1 vs 83.2 BFCL. Postgres planner: 400 trajectories, 13,646 queries, 1.81x, $1,200. Data against model gains: 12.0x vs 3.7x, together 15x.
- **Signal results.** R1-Zero 15.6 to 77.9 AIME; cold-start SFT 59.0, then 74.0. The 1.3B InstructGPT preferred over the 175B GPT-3. Distilled Qwen2.5-32B 72.6 vs 47.0. Yue et al. on pass@k. LoRA 4.7M params, 73.4 vs 73.8 WikiSQL, 35 MB vs 350 GB. QLoRA 65B in 45.0 GB vs more than 780 GB. On-policy distillation 9 to 30x less compute. Q4_K_M 4.89 bits; about 0.6 GB per B at 4 bits; FP8 training under 0.25% loss gap.
- **Memory arithmetic of Fig. 3.** 16 bytes trained, 2 frozen; PPO 36 B/param = 252 GB at 7B; GRPO with a verifier and DPO 18 = 126 GB. Group sizes 64 (DeepSeekMath) and 16 (R1-Zero). The GRPO advantage formula, the DPO loss, and DAPO dynamic sampling.
- **Failure units.** Llama 3: 419 unexpected interruptions in 54 days (one every 3.1 h), 78% hardware, over 90% effective time. OLMo 2 spike score 0.40% to 0.03%. Kokolis: 6.50 failures per 1,000 node-days gives 1.8 h at 16K GPUs and 14 min at 131K. Young/Daly interval √(2 × pause × MTBF). A 405B checkpoint is 4.9 to 5.7 TB (297 to 346 MB per GPU). Storage 240 PB, 2 to 7 TB/s.
- **Machinery.** ZeRO 7.5B on 64 GPUs: 120 GB to 1.9 GB. FlashAttention moves 9x fewer bytes. MFU 38 to 43%. Vocabularies 32K, 128K, 256K.
- **2026 depth.** SWE-2, Magic, NeoHorse-1 (58.94 to 64.87), Neon (2.7 to 55.3%), DSec (3M sandboxes a day, 160 nodes, 5,000/s, 380K concurrent), APEX 16.11 to 27.29, research preference models, Dream-RSI (550 to 317 calls), Agora (3.39 to 1.899 bpb), the MoE memory-peaks paper (79.5 to 10.6 GiB), Anthropic and Z.ai self-improvement figures. Every correction box stays.
- **Frameworks table.** Megatron, NeMo/Megatron Bridge, torchtitan (65.08/12.59/30%), DeepSpeed, the fine-tuning tier (torchtune unmaintained), the RL stack. Plus the checklist and the 7 paths.

**How it fails a from-zero reader.**
- Line 1 assumes the whole field: "every stage after pretraining moves the same weights with a narrower signal". Fig. 1 then uses "petaflop/s-days", "H800 hours", "environments" and "RLVR" before any definition. The new-terms list defines RLVR, KL penalty, 6ND and MFU in a single clause each.
- The grid's first cell cites "RL raises pass@1 but base models still solve more problems given many samples". Neither pass@1 nor pass@k is defined anywhere on the page.
- Fig. 3's caption opens with "bf16 weights and gradients, fp32 master weights and two Adam moments". The steps then introduce critic, advantage, "clipped policy-gradient step" and `−log σ(β × (chosen ratio − rejected ratio))` with no prior RL.
- Running the job assumes NCCL, gang scheduling, rendezvous, MAST, ECC and flight recorders.
- **No running example.** Each axis jumps between InstructGPT, R1, OLMo 2, Llama 3, MiMo, Thomson Reuters and the Postgres planner. 2026 vendor news (SWE-2 against "Fable 5.1" and "GPT-6 Astra") sits inside core grid cells.

**Correctness worries.**
- Axis 3 says "PPO holds four models and GRPO three" (the Predict line), but GRPO's step 1 says "Load two models", and the 18 B/param figure assumes two. Three only holds with a learned reward model. Make it consistent.
- Mid-training: "added 9.9 points on its 7B". Pretraining says "+10.6 points on average (Table 9)". One of the two is wrong, or they are different averages; either way they need reconciling.
- MiMo: the reading says "7,000+ environments" and "Flash's cost about $850,000". The page's own recipes correction says "About 7K tasks in four families (7,780 rows released); the report gives ... $0.9M (Flash)". The page contradicts itself.
- "frequent asynchronous checkpoints, which kept Llama 3 above 90% effective training time": the causal attribution is unsourced; Llama 3 credits automation broadly.
- SFT "teaches form more than skill: cold-start SFT 59.0% against 77.9% for pure RL". This compares a small SFT stage with a full RL run, not like for like. Soften it, or add the R1 framing.
- The hero caption says the ruler ends at 0.01%; the README says 100% to 0.1%. Check `26_js_sc_life.js`.
- The reading times disagree: the header says 26 + 22, children quote 22 + 22, and the cards were last set 2026-11-10. In Further reading, "Topic: rl (25 min read · +38h)" and "RL for LLMs (45 min)" are stale now that RL is a course and RL for LLMs is its Lesson 8.
- A lot of 2026 material carries a "reported" or "unconfirmed" label (Magic 10x, SWE-2 cost, Anthropic internal numbers). It is fine in depth blocks but should not sit in a lesson's main line.

**Overlap.** OWNERS gives the root the stage comparison, recipes, price list, one-run calculator, Running the job, Fig. 1 and Fig. 3. The rest goes elsewhere:
- PPO, GRPO and DPO mechanics belong to Alignment and `topic_rl/rl_for_llms` (Lesson 8 already teaches "four models in memory").
- Bytes per parameter and MFU and run costing belong to `topic_hardware/performance_math`.
- Failures belong to Fault tolerance and Power/cooling; parallelism to Distributed; CPT and forgetting to Data mixing; reward over-optimisation to Reward Hacking.

Line: in a course, Fig. 3 should move to the post-training lesson or simply link Lesson 8. The calculator's 6ND explanation should defer to Pretraining section 3 and Performance math.

## 2. Pretraining

**What it teaches, in order.** Hero: SmolLM3's whole run on one axis (budget, warmup, mix changes, anneal, long context). Then:
1. The objective: causal LM against MLM, span corruption, UL2 and FIM, as a stepper and a T5 GLUE chart (families 9.79 points apart, variants under 0.5).
2. Reading the loss: CE, perplexity, bits per byte, the entropy floor, held-out against training loss. A 3D toy per-character loss figure across checkpoints.
3. Compute and scaling laws: 6ND; Chinchilla's L = E + A/N^α + B/D^β and N_opt; the Besiroglu refit; a 3D surface `stg-sc`; why Kaplan was wrong; the two answers for "Chinchilla-optimal"; an IsoFLOP slider; Sardana's inference-aware optimum (stepper); an over-training price slider; data against model gains; repetition (4 epochs); muP.
4. Data in stages: GPT-3, OLMo 2 and SmolLM3 schedules and mixes drawn to scale.
5. What the anneal buys: OLMo 2 Table 11 split into LR and data parts, plus "the missing cell", a **local toy run**.
6. Running at scale: WSD against cosine, batch ramp and critical batch, stability guards, failures, evaluation during training.
7. Open recipes table (OLMo 2/3, K2 Horizon, SmolLM3, the speedrun, Magic, semi-open reports).

**Tabs.** *Speedrun records*: 92 records, built by `mk_speedrun.py` from `inputs/modded_nanogpt_README.md`; speed-ups summed by kind of change (ln 45/0.665, 69.5x); Muon as the graduate. *Further reading.*

**Local runs.** `src/toy/train.py` is an 818,688-parameter character GPT (4 layers, width 128, 4 heads, context 96) on six Gutenberg novels plus two-digit sums with a 20% held-out pair set. Stage 1 is 6,000 steps at 3% maths with flat LR 3e-3; four 1,200-step branches follow (flat or decayed LR, 3% or 25% maths), for 3 seeds at about 11 min each on CPU. `recompute.py` and `check_data.py` cover every derived number.

**Must survive.**
- Objectives: per 512 tokens, 77 masked, 26 spans, 462/104. T5 Table 2 and 4 numbers, with the 74.70/73.78 correction. FIM on 10% of documents in DeepSeek-V3.
- Toy loss values by step (5.67, 1.92/1.48/3.66, ...), the 3.25-bit operand floor.
- Llama 3.1 6ND = 3.80e25. DeepSeek-V3 3.3e24 against 6.0e25.
- Besiroglu constants, a = 0.513, 72.2B on 1.33T, valley minima (22 at 1e21, 17 at 405B's budget: 619B on 10.2T). Meta's fit 402B on 16.55T, 405B only 0.045% worse. Kaplan 485B on 198B, +1.9%, N ∝ C^0.73, 4.68B at 1e21. Approach 3 a = 0.457/0.452, 59 and 40B, 32B and 93.
- Sardana steps (0.5% to 84.4%; 12.9B to 4.6B, saving 0 to 44.4%). Over-training at 1,868: 17.0B, 5.64x, 0.24x, break-even at 24T. 100 tokens/param: 35.2B, 1.29x, 2.2T. The 10.6B floor.
- Tokens/param 1,868, 3,642 and about 1,600. Muennighoff 4 epochs = 3.73. The 21.5-point same-loss ECI gap.
- GPT-3 mix and schedule (375M warmup, 260B floor, Wikipedia 3.4 epochs). OLMo 2 (3e-4, 8.39B warmup, 95.2% DCLM, cut at 3.90T at LR 0.203, Dolmino 47/21/19/13, 10.4B maths, 3 soups, GSM8K 24.1 to 67.5, MMLU 59.8 to 63.7). Table 11 splits (OLMES +4.4 of +6.1; MMLU +2.0 of +3.3; maths −1.5 and +19.5; SE 3.2 to 4.7). SmolLM3 (2.07e23 FLOPs, 384 H100s, 24 days, 26% MFU, stage mixes, 583B maths, RoPE theta 1.5M/5M).
- Toy anneal results: 10.7/20.2/89.8/99.6%, text bits, answer bits.
- Kimi K2 schedule. Hägele's quote. Batch ramps (GPT-3; Llama 3 4M to 8M to 16M). Llama 3 annealing +24.0% GSM8k on 8B and negligible on 405B. 466/419 interruptions.
- Speedrun: 45 min to 1.894 to 0.665 min, records 3/46/91/92. K2 Horizon 15.13T + 1.91T, plus its corrections. Olmo 3 Dolma 3 9.3T/5.93T.

**How it fails a from-zero reader.**
- The hero, the first thing on the page, packs 6ND, "WSD", "anneal", RoPE theta and YaRN into five marks before section 1.
- Section 1 opens on five objectives with "sentinel", "prefix LM", "encoder-decoder", "GLUE" and "bidirectional" for a reader who has not yet seen causal LM worked through. It belongs mostly to Families and objectives.
- Section 2: "L = −(1/T) Σ log p ... perplexity = e^L" and "nats" are defined in a single row each. Fig. 2's toy model is used before section 5 describes it.
- Section 3 jumps straight to `N_opt = G (C/6)^a, G = (αA/βB)^{1/(α+β)}`. Kaplan's error is explained as "read off a cosine schedule planned for a longer one, so never annealed", which assumes schedules the reader has not met yet (section 6).
- Section 6 lists "z-loss or logit soft-capping", "QK-norm", "critical batch size" and "muP" with no intuition. The running examples (SmolLM3, the toy) are good but used intermittently.

**Correctness worries.**
- The header says "30 min, plus 4"; the "You need" line says "34 minutes, plus 14 ... about 4 of the 33"; the root card says 33 + 4.
- "muP ... used by many 2024+ labs" is flagged unconfirmed and should be kept out of the main line.
- The +10.6 against the root's +9.9 for OLMo 2 (above).
- The OLMo 2 7B preset in the root calculator uses D = 4.05T; recipes say 3.90T pretraining (4.05T presumably includes mid-training). Check which goes into 6ND.
- "Llama 3 lowered its early batch size for stability and reports few spikes and no interventions": paraphrase, so verify the wording.
- The OpenAI (November 2026) and Anthropic (December 2026) loss-curve claim is very recent. Verify the source page.

**Overlap.**
- Objectives: OWNERS row 20 gives `families_and_objectives` CLM, MLM, span corruption and UL2. FIM is unowned, so keep FIM here and cut the rest to a link.
- Perplexity and bits per byte: `topic_math/information_theory`.
- Schedules, WSD, critical batch and batch-size rules: `optimisers_and_learning_rate_schedulers`. Pretraining owns "the anneal phase in practice".
- Stability guards and loss spikes: `normalisation_residuals_and_stability`. muP: `normalisation_and_initialisation`.
- Repetition law and mixes: `data_mixing`.
- Pretraining correctly owns scaling laws, the compute-optimal split and the Sardana optimum (OWNERS row 25).

## 3. Distributed Training

**What it teaches, in order.**
0. The idea: six cuts and their wires, a reference table of six splits with byte formulas, and a Fig. 1 overview.
1. Memory: 16 bytes/param, Llama 3 8B on an H100, activations at 34sbh, and other conventions (14/18/20).
2. The five collectives with ring factors; NVLink 450 against IB 50 GB/s.
3. DDP: buckets, the overlap condition T ≥ 2I/3, and the global batch.
4. ZeRO 1/2/3, FSDP, HSDP; offload; FSDP2.
5. TP and SP (Megatron f/g, 34sbh/t).
6. PP: bubble formulas; GPipe, 1F1B, interleaved, ZB-H1, DualPipe; Fig. 10 slider.
7. EP: an MoE twin, all-to-all, hot spots, DeepSeek-V3 at scale.
8. CP: chunk ordering, Ring, Ulysses and all-gather.
9. Composing: a mesh Fig. 14, published layouts, Playbook rules.
10. Activation checkpointing.
11. Frameworks.
12. Four mistakes and provenance.

**The running example is strong.** One step of Llama 3 8B on four GPUs, replayed under every split as 3D step-throughs.

**Tabs.** *Layout calculator* (TP × CP × PP × DP × EP, ZeRO stage, schedule, MFU; 6 presets; `recompute.py`, `check_calc.mjs`, `check_prose.py` covering 30 prose numbers). *Further reading.* No training runs; arithmetic only.

**Must survive.**
- Memory: 16.1/16.1/96.4/128.5/36.5/165 GB. The 5B DP limit; 7.5B at 120 GB.
- Per-step bytes: DDP 28.1 at n = 8 and 24.1 at n = 4; FSDP 42.2/36.1; TP 0.47/layer and 51.5 total; PP 67 MB and 0.54 GB; EP 229 KB/token and 13.6 GB (20.1 hot spot); CP 30.5 GB; HSDP 8.0 GB on IB.
- ZeRO Table 1: 31.4/16.6/1.88. The DP hiding threshold of about 5,300 tokens.
- Llama 3's MFU drop (41 vs 43). TP at 70B is 141% of compute. Playbook: 43% vs 14% degradation crossing nodes. The 1.33x head mismatch.
- Bubble: 43%/75%/35%/88%; ZB a third; DualPipe formula.
- 20 SMs, 1:1 (1.39:1 recomputed); Qwen3 128/8.
- Ring vs all-gather temporary memory 123 vs 273 MB. Ulysses 2.5x. CP 16 at 128K. 1M tokens on 32 H100s.
- Mesh: 236.8 GB/0.53 s, 18.9 GB/0.38 s, 1.07 GB/0.02 s, 6.15 s; DeepSeek 704 GB/14.1 s against 20.4 s.
- Layout table rows (the 40.4% rounding). Recompute 36%, 2.7%/1.6%, 70%; 380/36.5/3.3 GB.
- FSDP2 7% memory, 1.5% throughput; torchtitan speed-ups; and the 4 corrections.

**How it fails a from-zero reader.**
- The opening "six splits" table uses Ψ, n, s, b, h, t, "2(n−1)/n × 2Ψ" and "4 × k × tokens × h × bytes × (e−1)/e" before any split is taught.
- "You need" sends the reader to the parent's Machinery for bytes per parameter, then section 1 teaches it anyway: the page has no real prerequisite statement. Mixed precision, Adam moments and why backward needs activations are all assumed.
- "about 34sbh bytes per layer ... (Korthikanti et al.)" and "sbh(34 + 5as/h)" are given with no derivation or intuition.
- Section 2 states ring factors without showing why a ring sends 2(n−1)/n. Section 6 gives the DualPipe bubble "(PP/2 − 1)(F&B + B − 3W)" with no symbols defined.
- Words used as if known: "DTensor", "device mesh", "NCCL communicator", "SMs".

**Correctness worries.**
- The six-splits table says ZeRO-3 is "the usual choice below about 10B"; section 11 and the root say "FSDP2 with HSDP covers ... below about 70B". Reconcile.
- The header says 32 + 5; the root card says 35 + 5.
- The EP twin's 15 : 19 attention/MLP split is illustrative and the CP K/V sizes depend on GQA. Both are labelled, but keep the labels.
- Otherwise the arithmetic checks out (ring factors, the hiding threshold, Kokolis-style numbers). This is the cleanest of the three pages.

**Overlap.**
- It owns the parallelism forms and activation checkpointing (rows 23, 26).
- Bytes per parameter and activation accounting are also claimed by `performance_math` (row 94: "training-step memory accounting (bytes per parameter, activations counted per tensor)"). Settle one owner.
- Collective algorithms on the wire: `interconnects_and_scaling`. EP as a design: `mixture_of_experts`. Code: `distributed_pytorch` and `sharding_and_scale` (JAX). Fault tolerance: its own page.

## Closing: prerequisites and gaps

**Outside the topic, a from-zero reader needs first** (owner in brackets):
- A decoder-only transformer and next-token generation (`the_transformer_from_zero`).
- Tokens and tokenizers (`tokenizers`).
- Cross-entropy, nats and bits, perplexity and KL (`loss_functions`, `topic_math/information_theory`).
- Gradient descent, backprop and why backward costs about 2x forward, which is where 6ND comes from (`calculus_and_optimisation`, `matrix_calculus_and_backprop`).
- Adam's moments, weight decay and LR schedules (`optimisers_and_learning_rate_schedulers`).
- Floating-point formats bf16/fp32 and mixed precision (`numerical_computing`).
- GPU memory against FLOP/s, HBM, NVLink and InfiniBand (`gpu_architecture`, `memory_technology`, `interconnects_and_scaling`).
- MFU and run costing (`performance_math`). MoE (`mixture_of_experts`).
- For post-training: policy gradients, advantage and PPO's clip (`topic_rl` Lessons 5 and 8). Softmax and sampling, and pass@k (`probability`, `test_time_compute_and_reasoning`).
- The ML fundamentals root's "seven moments of a training step" is the natural on-ramp.

**Concepts no page here teaches properly:**
- The LLM training step itself as a running example: a batch of packed sequences, document masks, global batch in tokens, gradient accumulation, gradient clipping and warmup explained, not just named. Packing is owned by `storage_and_loading` but never taught from the trainer's side.
- How to read a training run: loss curves, gradient norm, throughput in tokens/s, what a healthy run looks like.
- Mixed-precision mechanics (master weights, loss scaling) as a story rather than the "16 bytes" number.
- Base-model evaluation basics (few-shot, cloze vs MC formats, contamination), named only in passing.
- Checkpoint averaging and model merging beyond "souping". Multi-token prediction as a pretraining objective (only in the speedrun list).
- The 2N-per-token inference cost used in over-training is assumed, not taught.
- A single toy world that runs through every stage. Pretraining's 0.8M character GPT with sums is a ready candidate for the course's world: pretrain it, anneal it, then SFT, preference and RLVR on the sums with a checker.
