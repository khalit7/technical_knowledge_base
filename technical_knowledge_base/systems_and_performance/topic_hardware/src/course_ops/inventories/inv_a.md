# Inventory inv_a: Topic: hardware (root, its own src/) and Performance math

Read only; nothing in the repo edited. Text read through `html_utils/lesson_text.py` (Reading tabs) and tag-stripped tab parts; JS data skimmed (chip list, drill 9). Date of this report: 2026-12-18.

Machine fact that changes both pages: `nvidia-smi` on this machine shows **two NVIDIA GeForce RTX 5090 (32 GB each)**. Both pages say "No NVIDIA GPU was available" and measure only on an Apple M1 Pro. Every "measured here" claim can now be redone on a real NVIDIA GPU with tensor cores, and the root's "two RTX 5090s over PCIe" estimate can be measured.

---

## Page 1: Topic: hardware (root)

Id `3c65c17b0d0d8118beeefaed56da6f8e`, storage key `hw-tab`. Header: **31 min, plus 3 in closed details** (Reading); README: Chip atlas 12.6 + 4.2, Performance calculator 17.5, Roofline lab 16.0 + 1.4. Whole page about 85 minutes with tools. **Ledger: 614 units** (core 477, depth 83, owned 28 [GPU arch 13, Interconnects 4, Perf math 4, Memory 3, TPUs 3, Power 1], fat 24, volatile 2). Reading text: 7,569 words, 13 closed asides.

### 1. What it teaches, section by section
- **The idea + Fig. 1 (3D hero `stg-hero`, 8 steps)**: a step needs arithmetic, bytes from memory, bytes between chips; runs at the speed of whichever runs out first. Running example: one training step of Llama 3.1 8B, 64 x 8,192 tokens; 2.53e16 FLOPs, 128.5 GB state, 16.06 GB gradients; steps light tensor cores, HBM, NVLink, the network, the building, the arithmetic, TPU/Cerebras, each linked to the child's figure.
- **You need / 13 new terms (closed) / evidence labels / neighbours**.
- **1 Why GPUs**: CPU core vs GPU core vs tensor core vs systolic array table; tile race animation (64x64x64 tile on four engines, three modes, 70 ns to 5,120 ns); the costs (CPU stays for Python and launches; systolic arrays need XLA).
- **2 Inside a GPU**: six parts as definitions (SM, warp, register file, shared memory/L1, L2, HBM), H100 numbers; "peak FLOPS are tensor-core FLOPS"; nvidia-smi utilisation vs tensor-pipe utilisation.
- **3 Memory**: SRAM vs DRAM; HBM/GDDR7/LPDDR5/SRAM-only table; why bandwidth bounds decode (4.8 ms, 209 tok/s; M1 measured 0.80 ms batch 1 vs 3.52 ms batch 64); full-memory-reads-per-second bar chart; what capacity decides for training.
- **4 Numbers**: format table (FP32 to FP4), block scaling (MX, NVFP4, 4.25 and 4.5 bits); peak-by-format chart with format buttons; consumer half-rate FP32 accumulate; FP8 training cost.
- **5 Roofline and MFU**: time = max(FLOPs/peak, bytes/bw); ridge chart (A100 153, H100 295, B200 281, Rubin 182, M1 30.7); MFU and HFU; Llama 3 405B MFU; calculator's 1.17 s HSDP vs 1.95 s flat FSDP on 64 GPUs; attention convention pointer.
- **6 Joining chips**: link ladder (HBM, NVLink, PCIe, InfiniBand/RoCE), scale-up/out definitions, ring all-reduce cost (28.1 GB, 62.5 ms vs 0.56 s), rule "TP and EP inside the NVLink domain" (70B TP: 16% vs 141%), Llama 3 and DeepSeek-V3 layouts; closed: two quick estimates (2 x RTX 5090 over PCIe, 255 ms).
- **7 Landscape**: vendor-bet table (NVIDIA, AMD, TPU, Trainium, Gaudi 3, SambaNova, Groq, Cerebras); "at what scale was that number measured" table (GPU, server, NVL72 rack, one gigawatt); four photos (A100 die, P100 package, GB200 NVL72, TPU v4 pod).
- **8 Power, cooling, reliability**: three facts (watts per chip, grid swings, 419 interruptions in 54 days).
- **9 Choosing and costing**: five lines of arithmetic; worked example (fine-tune 8B on 1B tokens: 4.2 h on 8 H100, $135; 1.9 h on 8 B200, $99); price drift note (Nebius); choosing by job; peak per dollar-hour chart.
- **10 Child cards + "my training is slow" symptom table** (8 rows); closed interview rehearsal (10 Q&As).
- **Tabs**: Chip atlas (27 accelerators plus model rows, four spec-sheet questions, headline normalisation animation 364x to 2.5x, sortable atlas with format/scale toggles, compare, timeline, ridge growth animation over six NVIDIA generations, memory vs model sizes, vendor peak vs independent measurement, cost per PFLOP-hour, predictions, interview Qs, unverifiable list, sources); Performance calculator (terms, training fit/time/cost with presets, one-step replay on 1/8/64 GPUs flat FSDP vs HSDP, inference with decode replay batch 1 vs 64, communication with link figures, "why TP stays inside NVLink" chart, checks against 27 published figures, drills); Roofline lab (M1 Pro measured roofline via MLX/Metal, lab with chip/precision/op/shape, "watch one layer cross the ridge" 12 measured batches, how the roof was measured incl. the loop-unroll lesson, kernels on their roof, naive vs tiled vs library matmul, MFU with Llama 3 table and calculator, what transfers M1 to NVIDIA, predictions, interview Qs); Further reading.

### 2. Key knowledge units worth keeping
- The **three demands** framing (arithmetic, bytes from memory, bytes between chips, plus the building) and the "largest of demand/rate wins" rule: the course's spine.
- **Tile race** (same 262,144-FMA tile: H100 tensor cores 70 ns, H100 CUDA cores 1,119 ns, M1 GPU core 1,580 ns, M1 CPU core 5,120 ns): best "width beats clock" and "peak FLOPS are tensor-core FLOPS" visual.
- Measured M1 numbers: CPU core 97.5 GFLOP/s (95% of 102.4), GPU 5.01 to 5.06 TFLOP/s fp16, 165 GB/s copy vs 200 published, ridge 30.7; batch 1 vs 64 linear layer 0.80 vs 3.52 ms; naive/tiled/library matmul; the loop-unroll lesson (peak kernel more than doubled by unrolling).
- Ridge history: A100 153, H100 295, B200 281 at BF16 (ridge stopped rising at BF16), B200 FP8 562.5, FP4 1,125; Rubin 182 (4 PF / 22 TB/s, verified; 208 with the 19.2 TB/s figure).
- Full-memory-reads-per-second chart (bandwidth/capacity = batch-1 ceiling).
- Format table + block-scaling bit costs (MXFP4 4.25, NVFP4 4.5) and "a chip is only faster at a format it has silicon for" (A100 no FP8, H100 no FP4, v6e no FP8); RTX 5090 419 vs 209.5 TFLOPS FP16 by accumulator.
- Link ladder numbers (HBM 3.35/8 TB/s; NVLink 4/5 450/900 GB/s each way; PCIe 5 x16 63 GB/s; NIC 50 GB/s) and the "vendors add both directions" warning.
- TP placement rule with numbers (70B TP8: 16% NVLink vs 141% NIC), Llama 3 TP=8 everywhere, DeepSeek-V3 no TP.
- "At what scale" table incl. the gigawatt row (about 466,000 B200s, 1,050 EF, 84 PB) and "same name, two peaks" (B200 2.25 vs 2.5 PF).
- Headline normalisation animation in Chip atlas (GB200 NVL72 vs H100: 364x printed to 2.5x per chip dense same format): excellent "judge" skill.
- Calculator one-step replay (1, 8, 64 flat FSDP, 64 HSDP: 1.95 s vs 1.17 s): the network-picks-the-layout lesson as a visual; calculator checked against 27 published figures and 507 Python values.
- Symptom table "my training is slow" (8 rows: symptom, cause, how to check, section): seed for a debug lesson.
- Llama 3 reliability: 419 interruptions in 54 days, ~78% hardware; power swings of tens of MW.
- Four Wikimedia/arXiv photos with credits.

### 3. How it fails a newcomer from zero
- **The map comes before the vocabulary.** The hero step list (first thing read) uses SMs, tensor cores, HBM, NVLink, NVSwitch, InfiniBand, RoCE, "ring all-reduce", "400 Gb/s NIC", "40% MFU", "mixed-precision Adam", "sharded", "bf16" before the 13-term glossary, which is a **closed** aside below it. Example: "Inside one HGX server, NVLink through NVSwitch gives each H100 450 GB/s each way: a ring all-reduce over 8 GPUs sends 28.1 GB per GPU, 62.5 ms derived."
- "You need: ... Nothing on the hardware side is assumed" is contradicted by the hero and by section 1's table: "branch prediction, out-of-order execution", "SIMT", "TF32" (defined only in section 4), "register file".
- **Walls of numbers**: each hero step packs 4 to 6 figures ("On one H100 at 40% of its 989.5 TFLOPS dense BF16 peak: 64 s derived: 2.53e16 / (989.5e12 x 0.4)"); section 7's vendor table is a dense spec dump; section 8 is one paragraph with ten numbers.
- **Undefined terms**: interposer, Gbps per pin, loss scaling, E8M0, E4M3, 2:4 sparsity (explained later in an aside), GT/s, RDMA used in the table before its definition in the glossary, NIC never defined, HSDP, ZeRO, FSDP, PUE (in a caption), XLA, TMA, "tensor-pipe utilisation", "occupancy".
- **Jumps**: section 5 uses 6N in the MFU formula without deriving it (the root says "6 x parameters x tokens" only in the hero); the KV cache ("128 KiB per token") appears in section 3 without a definition; "the crossover around batch 308" appears without explanation.
- Each section is a summary ending in "Go deeper": by design a map, so it teaches nothing to depth. For a from-zero course this page cannot be lesson 0 as is; it is a synthesis-page shape.
- Three tool tabs (about 50 min) assume the whole topic.

### 4. Errors and inconsistencies
- **Stale evidence claim**: "No NVIDIA GPU was available" (README, evidence labels, Roofline lab, calculator) is now false: two RTX 5090s are on this machine.
- **Running example undercounts its own step**: the hero and sections 5/9 use 6N (2.53e16 FLOPs for 64 x 8,192 tokens), while the child Performance math counts the same step at 1.25 x 6N (60.06 GFLOP/token; 3.15e16 for 64 sequences). The root never says its 8.0 s / 64 s exclude the 25% attention term.
- **Three different "crossover" numbers** for when a weight read becomes compute-bound: 295 (calculator tab: "only near B = 295"), 308 (root section 3: "around batch 308"), 345 (Performance math: "about 345 tokens per read"). Each is right for a different quantity (ridge; whole 8B model decode with KV; one 4,096 matmul with output writes), but no page says so.
- **H100 clock**: the tile animation derives 1.83 GHz from 989.5 TFLOPS; the same section's "67 TFLOPS of FP32" implies 1.98 GHz (128 x 132 x 2 x 1.98 GHz). Hence "16 times" (per clock, section 1) vs "about 15 times FP32" (Roofline lab). Not wrong, but unexplained.
- **34sbh ratio** phrased two ways: calculator tab says the GPT-3 count is "about 1.6 times lower", Performance math and the root README "about 1.4 times low" (49/34 = 1.44 per layer; 57.1/36.5 = 1.56 with logits).
- **Recompute cost**: calculator tab says full checkpointing makes the hardware do "8ND"; Performance math counts 1.24x (not 1.33) for the real model.
- **"Good MFU"** given three ways: 30 to 40% (section 9), "around 40% very well tuned" (section 5), 35 to 45% (calculator terms).
- **Groq / SRAM-only**: "No DRAM for the model ... SRAM only" for the Groq 3 LPX rack. Verified on NVIDIA's LPX page: 256 LPUs, 128 GB SRAM, 40 PB/s are right, but the rack also carries **12 TB of DDR5**, so "SRAM only / no DRAM" needs qualifying.
- **Rubin**: 4 PF BF16 and 288 GB HBM4 verified (NVIDIA HGX page, NVL72 page); bandwidth 22 TB/s (dev blog) vs 19.2 TB/s (some NVL72 regional pages): the page already shows both. OK.
- **Llama 3 failures**: "about 78% attributed to confirmed hardware issues": the paper says confirmed **or suspected** hardware issues.
- **Child-card times stale** vs child headers: GPU architecture 36+8 (header 34+9), Memory technology 28+9 (27+9), TPUs 38+7 (40+8), Interconnects 35+14 (34+14). Performance math and Power match.
- **Dated/volatile**: Lambda prices fetched 2026-10-05 (H100 $3.99, B200 $6.69) and Nebius 2026-10-19: 2.5 months old; Chip atlas "in October 2026"; SemiAnalysis GEMM efficiencies from Dec 2024 (MI300X 620, H100 720): two years old, likely improved; "Google's A5X ... went live for one customer on 21 October 2026" is news, not durable knowledge.
- Spot-checked and correct: H100 SXM 989.5 dense BF16, 3.35 TB/s, 80 GB, 132 of 144 SMs, 50 MB L2, 256 KB RF and 256 KB L1/smem (228 KB max) per SM; A100 312 / 2,039 GB/s; ridges 153/295/281; ring all-reduce arithmetic; 466,000 GPUs per GW; RTX 5090 512-bit 28 Gbps 1.79 TB/s; Llama 3 Table 4 (430/400/380, 43/41/38%); DeepSeek-V3 H800 links 160/50 GB/s, 20 SMs; Cerebras WSE-3; Gaudi 3; TPU7x 2,307 TFLOPS BF16, 192 GiB, 7.38 TB/s (from memory and the cited docs; web-verified only Rubin and LPX).

### 5. Overlap outside the topic
- **6ND**: owned by LLM training lesson 4 (Scaling laws) per OWNERS; root restates it. Keep a one-line use, link lesson 4.
- **16 bytes per parameter, activation memory, recomputation**: OWNERS gives these to LLM training lesson 3 (Precision and memory) **and** to Performance math ("training-step memory accounting"): a double ownership to resolve (see page 2).
- **All-reduce, ZeRO/FSDP, TP/PP/EP placement**: LLM training lessons 5 and 6 own the strategies; the root's section 6 rule and the calculator's FSDP/HSDP replay overlap lesson 5/6. Hardware should own the link (bandwidth, topology) and the "why the network decides" cost, link the strategies.
- **GPU parts as programmer sees them** (warps, occupancy, shared memory, tensor-core use, profiler, nvidia-smi utilisation): CUDA course (programming_model, memory_hierarchy, profiling_and_correctness). Root section 2 restates; hardware should keep silicon, CUDA the program view.
- **Decode bound, prefill/decode, batching economics, KV cache**: inference-and-serving map and batching page own serving; Long context owns KV sizing; Memory technology owns "why bandwidth bounds decode". Root section 3 and calculator inference tab duplicate.
- **Clusters, failures, cost**: ml_infra cluster_anatomy and observability_and_cost overlap section 8/9 and the price chart (per-dollar comparisons, goodput).
- **Driver / nvidia-smi**: operating_systems virtualization_and_gpu_driver_stack owns the driver stack; the symptom table's nvidia-smi rows should link it.
- **Number formats**: numerical computing owns the bits; Quantization owns deployment formats; root section 4 table restates both.
- The CPU core comparison and M1 CPU measurement: C++ "the machine underneath" (owner).

### 6. Gaps for a from-zero hardware course
- Physical basics: transistor, clock, what a FLOP physically costs (energy per op vs energy per byte moved), why moving data costs more than arithmetic, process nodes, die size and yield, reticle limit, chiplets, packaging (CoWoS), why HBM is scarce.
- Latency vs bandwidth and Little's law as the root idea behind "hide latency with parallelism" (only asserted).
- How a GPU executes one kernel end to end (launch, grid, SMs, waves) from the hardware side, with a measured example; caches vs scratchpads; coalescing at the DRAM level.
- The host side: CPU, PCIe, DMA, pinned memory, NUMA, the data loader as hardware; storage and network for data (NVMe, parallel FS).
- Measuring on real NVIDIA hardware: achieved GEMM TFLOPS vs peak on the RTX 5090, achieved bandwidth, PCIe and P2P bandwidth between the two 5090s, power/clock throttling under load, nvidia-smi / DCGM / Nsight reading.
- Debugging walkthroughs (the symptom table is a list, not a lesson): ECC/Xid errors, a degraded link, thermal throttling, NCCL tests.
- Design/interview: sizing a cluster for a target (train X in Y days, serve Z tokens/s at latency L), TCO (capex vs rent, power cost per GPU-year), reading a spec sheet.
- Missing chips: Microsoft Maia 200, Meta MTIA, Huawei Ascend, NVIDIA GB10/DGX Spark, Rubin CPX, Qualcomm AI200; inference ASICs only via Groq/Etched.
- Inference-side hardware (disaggregated prefill/decode pools, Rubin CPX) barely present.

### 7. Inbound links and prereqs
- Pages whose `src/parts` contain the root id: **35** (29 outside the topic: CUDA 6, whats_new/papers 4, LLM training 4, operating systems 4, inference 3, protocols 2, ml_infra 1, llm_landscape 1, generative 1, data curation 1, programming languages 1, articles 1; plus 6 inside the topic). Anchors cited: `#t-roof` 4 times. README notes children and the CUDA root cite section numbers 1 to 9.
- pages.json prereqs: `[]`. OWNERS row 131 (the hardware map, atlas, calculator, Roofline lab).

---

## Page 2: Performance math

Id `3c65c17b0d0d81faad1ef390b0e54d08`, key `pm-tab`. Header: **24 min, plus 11 in closed details**; tools: FLOP and memory ledger 2.0, Run and serving planner 2.7, Further reading 2.5. **Ledger: 322 units** (core 198, depth 87, fat 37). Reading: 7,543 words, 16 closed asides. Evidence: PyTorch meta-device counts of the real Llama 3.1 8B/70B (exact), M1 Pro measurements, derived arithmetic.

### 1. What it teaches
- **Core idea + Fig. 1 (3D, 4 steps)**: three counts over three chip numbers (FLOPs/peak, bytes/bandwidth, bytes vs capacity), MFU and price: training step 492 TFLOP, 1.24 s; 73 GB held vs 80 GB; decoded token 4.95 ms, 202 tok/s; whole run 7.2e23 FLOPs, 507K H100-hours, $2.02M, 783 GPUs for 30 days.
- **You need, 7 terms (open), provenance.**
- **1 FLOPs**: 2mkn for one matmul; Fig. 2 (3D, 5 steps) FLOPs as a volume: forward 2N, backward 4N, attention, at 131,072 tokens; 6ND rule; closed part-by-part table; four corrections (embedding 6.5%, attention 24.7% at 8K and 5x at 128K, causal half, FlashAttention backward 2.5x); MoE active vs total; prediction (5.9x at 128K); closed conventions box; ledger bar chart across lengths.
- **2 Arithmetic intensity and roofline**: same 4,096 x 4,096 weight at 1 and 8,192 tokens (0.034 us vs 10 us; 1,638 FLOPs/byte); formulas; matmul intensity mkn/(mk+kn+mn); elementwise always memory-bound (BF16 add 0.56 TFLOP/s); roofline with one slider (H100 and M1 roofs; ~345 tokens).
- **3 Memory**: 16 bytes/param (ZeRO's 2+2+12) with closed recipe table (16, 18, 10, 8, LoRA, QLoRA, inference BF16/FP8/NVFP4/MXFP4 for 8B and 70B); activations counted 49 bytes x h per token per layer, 57.1 GB vs GPT-3's 36.5 GB, plain attention 473 GB, full recompute 6.6 GB; Fig. 3 (3D, 6 steps) what one GPU holds through a step in three modes; formula, correction box, selective recompute; closed: GPT-3 table and every tensor one Llama layer saves (SwiGLU, FP32 RMSNorm, GQA explain 49 vs 34).
- **4 Utilisation**: MFU formula, Llama 3 405B 43.5%; where the other 55 to 60% goes; MFU bar chart (MT-NLG 29.8, PaLM 46.2/57.8 HFU, Llama 3 43.5, DeepSeek-V3 35.1, M1 72 to 75, model-card 13.9, best H100 GEMM 73%); recomputation counted 1.24x with three reasons; MFU vs HFU; closed: each bar's arithmetic, PaLM HFU rebuilt exactly, selective recompute ratio, Llama 3 step time 11.6 s.
- **5 Measuring MFU**: honest timing recipe; two 8B layers on M1 72 to 75% MFU; operator-by-operator roofline prediction (447 ops, measured 14 to 22% slower); projected to H100 (fusion matters more); closed M1 run table.
- **6 Serving**: prefill/decode formulas; table (prefill 70.9 ms, KV 128 KiB/token, decode b1 4.95 ms, b64 15.1 ms, $5.49 vs $0.26 per M tokens); batching economics; MoE at batch 64 reads 87% of DeepSeek-V3; closed long prompts.
- **7 Costing**: Llama 3 405B 3.8e25 FLOPs, 26.4M GPU-hours vs card 30.84M; formulas with goodput; 8B card implies 2.9x; DeepSeek $5.576M; fine-tune and serving capacity; closed H100 vs B200 run; run-cost estimate widget with MFU slider and three presets.
- **8 Communication**: bytes per step per parallelism (closed table: DDP 28.1 GB, FSDP 42.2 GB, TP 0.47 GB/layer, PP 67 MB, EP 229 KB/token/layer).
- **Rehearsal (closed)**: five mistakes, ten drills (drill 9 rendered by JS from M1 data).
- **Tabs**: FLOP and memory ledger (any length, 8B/70B/405B, conventions, recompute mode, TP+SP, GPU fit); Run and serving planner (chips and cost for a deadline; serving throughput vs cost curve by batch, format, context).

### 2. Key knowledge units worth keeping
- **Meta-device counting method** (exact FLOPs and saved bytes of the real model, no GPU): reusable evidence tool; `code/trace_llama.py`.
- Counted results: 60.06 GFLOP/token at 8K (1.25 x 6N), 285.5 at 128K (5.9x), +1.3% at 2K; embedding 6.5%; FlashAttention backward 2.5x; recompute 1.24x not 1.33x (with the PyTorch non-reentrant reason).
- 49h bytes per token per layer and its decomposition (SwiGLU 28h, FP32 RMSNorm 16h, GQA); FP32 logits 4.47 GB per 8K sequence; plain attention 13.0 GB per layer.
- Fig. 2 (FLOPs as a volume) and Fig. 3 (memory through a step, three modes): strong visuals.
- Roofline slider with two roofs; "same weight, two ways" worked example.
- PaLM 57.8% HFU rebuilt exactly; MT-NLG 29.8 (PaLM's 29.7 truncation); Llama 3 step time 11.6/12.6 s; model-card 13.9% implied.
- Serving table and "21x cheaper not 64x" (KV does not share); MoE batch-64 expert coverage 222 of 256 (87%).
- Communication bytes table per parallelism with formulas.
- Honest-timing recipe (warm-up, synchronize, median, repeat, spread, load).

### 3. How it fails a newcomer from zero
- "You need ... the chip numbers of the parent Topic: hardware": it assumes the root, HBM, peak, BF16, H100.
- First paragraph and Fig. 1 use MFU, goodput, KV cache, "sharded over 8 GPUs", "FlashAttention", "activations kept for backward" before definitions (terms list follows the hero).
- Undefined: 12LHQT (L, H, Q, T expanded only in the calculator tab), "full score square", "causal kernel", ZeRO stage 3, FSDP, HSDP-free but TP/SP, SwiGLU, RMSNorm, GQA, RoPE frequency table, "TorchDispatchMode", "non-reentrant checkpoint", "saved_tensors_hooks", "log-sum-exp", NCCL bus bandwidth, "Megatron".
- Walls of numbers: section 1's attention paragraph ("2 x 32 layers x 8,192 x 4,096 = 2.15B numbers per token, 2 FLOPs each forward and 5 backward ... 15.0 GFLOP. Counted total 60.06 GFLOP per token, 1.25 x 6N"); section 3's activations paragraph (eight figures); section 7.
- Jumps: section 2 says the H100 "waits 10.0 us" with no notion of latency vs bandwidth; MFU appears in Fig. 1 before section 4; the roofline is section 2 here but section 5 on the root, so a reader meets it twice in different orders.
- Heavy dependence on LLM training knowledge (Adam moments, master weights, loss) that a hardware course from zero should recap in a clause.

### 4. Errors and inconsistencies
- **Own MFU rule broken for DeepSeek-V3**: section 4 defines the peak as "the dense datasheet peak in the format the matmuls run in", yet the bar shows DeepSeek-V3 at 35.1% against BF16 while it trained in FP8 (17.6% by the rule; the page states both, but the chart headline uses the convention it says not to).
- **Stale evidence claim**: "No NVIDIA GPU was available: nothing here ran on one" (two RTX 5090s now present).
- "Even a large BF16 GEMM reaches about 73% of an H100's peak" is SemiAnalysis Dec 2024: two years old, presented as a ceiling ("that ceiling is reached before anything else goes wrong").
- Prices: Lambda 2026-10-05 ($3.99 H100, $6.69 B200); root notes rental prices rose since.
- Crossover 345 tokens here vs 295/308 on the root and calculator (see page 1).
- Overlap ownership contradiction: OWNERS gives "bytes per weight of a training step, activation memory, activation checkpointing and recomputation" to LLM training lesson 3 and "training-step memory accounting (bytes per parameter, activations counted per tensor)" to this page.
- README says "Distributed Training does not yet carry this page's Llama 3.1 8B byte counts": stale name (now lessons 5 and 6); page text itself is already updated.
- Root's child card for this page matches its header (24 + 11).
- Drill numbering is fine in the built page (drill 9 is JS-rendered), but the HTML source shows 1 to 8 then 10.
- Spot-checks (arithmetic, all correct): 2mkn = 275 GFLOP; 128.5 GB; 3.8e25 and 26.4M GPU-hours; 507K hours, 783 GPUs; $5.49/$0.26; 222.4 experts; 42.2 GB FSDP; 0.47 GB TP; PaLM HFU 57.8. Llama 3.1 card 1.46M and 30.84M hours, DeepSeek 2.788M / 2.664M hours from memory of the sources.

### 5. Overlap outside the topic
- **6ND**: LLM training lesson 4 owns the rule; this page owns the corrections counted on a real model (keep).
- **16 bytes/param, activations, recomputation**: LLM training lesson 3 vs this page (resolve; suggestion: lesson 3 owns the training-side choice and mechanism; hardware keeps "what fits on which chip" and links lesson 3 for the count, or the reverse, but one owner).
- **Communication bytes per parallelism**: lessons 5 and 6 own the strategies; the per-split byte table could move there or stay as the hardware course's "bytes on the wire" lesson.
- **Serving bounds**: inference-and-serving map (prefill vs decode regimes) and batching page; Long context owns KV sizing. Section 6 duplicates the serving map's regimes.
- **Measuring honestly**: CUDA profiling_and_correctness owns honest timing; PyTorch ecosystem owns "MFU of a measured step". Section 5 overlaps both.
- **TPU MFU / ridge**: jax_and_tpu tpu_programming_and_performance owns the TPU-side counting.
- **Cost**: ml_infra observability_and_cost overlaps run costing and goodput.

### 6. Gaps
- Real NVIDIA measurement: MFU of a step on the RTX 5090 with tensor cores (where fusion matters), operator-level prediction vs measurement on a high-ridge chip (the H100 projection is only computed).
- Latency (not just bandwidth) terms: kernel launch overhead quantified, small-batch latency, the overhead-bound regime (named on the root, never measured).
- Inference latency budgets (TTFT/TPOT SLOs) tied to hardware choice; speculative decoding's effect on intensity; KV offload bandwidth.
- Communication time vs overlap measured (two 5090s over PCIe now possible).
- Power/energy math (joules per token, per training run) is absent here and only in the Power child.
- Back-of-envelope for capacity planning with failures (goodput from MTBF), cluster TCO.

### 7. Inbound links and prereqs
- Pages whose `src/parts` contain this page's id: **45** (40 outside the topic: whats_new/papers 10, CUDA 5, LLM architecture 5, JAX/TPU 4, inference 4, LLM training 4, PyTorch ecosystem 3, ml_infra 2, programming languages 2, llm_landscape 1; plus 5 inside the topic). Anchors cited: `#stg-hero`, `#stg-mem`, `#stg-flops` (2 each). The root calculator and this page share `calc/model.py` and copied JS (`22_js_calcd.js`, `23_js_calcx.js`): a rebuild must keep the pair in sync or retire the copy.
- pages.json prereqs: `[]`. OWNERS row 99.

---

## For the course plan (both pages)
- Root becomes the read-last synthesis page (vendor landscape, scale table, chip atlas, choosing and costing, symptom table) plus a light lesson 0 (three demands, the hero map); its sections 1 to 6 seed lessons on engines, the GPU, memory, formats, the roofline, links.
- Performance math splits naturally into lessons: counting FLOPs; intensity and roofline; memory of a step (coordinate with LLM lesson 3); utilisation and measuring; serving bounds; costing. Its meta-device counts and figures are the best assets.
- Tools: keep Chip atlas (refresh to December 2026), Performance calculator, Roofline lab (add an RTX 5090 measured roof beside the M1), ledger and planner (merge with calculator to remove the copied-JS coupling).
- Fix list: 6N vs counted step on the root; the 295/308/345 crossover; DeepSeek MFU convention; 34sbh 1.4 vs 1.6; 8ND vs 1.24x; MFU "good" band; Groq LPX DDR5; Llama 3 "confirmed or suspected"; stale child-card times; "no NVIDIA GPU"; dated prices and the Dec 2024 GEMM ceiling; double ownership of training-step memory.

Sources checked on the web: NVIDIA HGX platform page and Vera Rubin NVL72 page (Rubin 4 PF BF16, 288 GB, 22 vs 19.2 TB/s); NVIDIA Groq 3 LPX page and Tom's Hardware (256 LPUs, 128 GB SRAM, 40 PB/s, plus 12 TB DDR5).
