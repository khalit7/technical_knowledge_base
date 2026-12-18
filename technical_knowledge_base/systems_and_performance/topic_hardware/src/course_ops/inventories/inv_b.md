# Inventory inv_b: gpu_architecture and memory_technology (topic_hardware children)

Read only. Sources read: src/parts/*.html (text), src/README.md, src/ledger.json, 39_tab_more.html, data JS where needed. Web checks done 2026-12-18 (listed in 4).

---------------------------------------------------------------------
## PAGE 1: gpu_architecture
Path: technical_knowledge_base/systems_and_performance/topic_hardware/gpu_architecture
Title: "GPU architecture: SMs, warps, tensor cores, Ampere to Blackwell and Rubin", id 3c65c17b0d0d810682aae39bd614ec64
Header: Reading 34 min plus 9 closed (README audit: core 35.6 min, 8,184 words; Further reading 2.9). "Data as of October 2026" though it carries November items.
Ledger: 331 units (core 232, depth 49, fat 41, volatile 5, owned 4: three to Libraries and tensor cores, one to Programming model). README says 324; the file now has 331.
Tabs: Reading, Further reading (labs and floorplans folded into Reading in Oct 2026).
Running example: one 128 x 128 x 64 BF16 matmul output tile (1,048,576 FMAs) on an H100.

### 1. Sections
1. The idea in one screen: core sentence (SMs whose tensor cores do the math; everything else feeds them). 3D Fig. 1 hero (H100: 1 die, 6 HBM sites 5 used, 144/132 SMs in 8 GPCs, 50 MB L2, one SM opened, tile's ladder 479/263/29 cycles), 4-step list. "You need", 16 new terms (closed), six-part comparison table (A100, H100, B200, B300, Rubin, RTX 5090: CC, SMs, dies, TC gen, smem/TMEM, L2, memory, BF16/FP8/FP4 dense), the four evidence labels (vendor spec, independent, measured here, derived).
2. The SM: CPU core vs SM design choice; 3D Fig. 2 (H100 SM, then A100, B200/B300, RTX 5090; 6 steps); quadrants (scheduler with 16 warp slots, 64 KB register slice, 32 FP32 lanes, tensor core); 256 KB L1/shared (228 KB shared); tile's accumulators = a quarter of the register file; why the register file is the largest memory (33.0 MiB chip-wide, free warp switch); SM table.
3. Hiding latency: 2D scheduler stepper, three programs (2 warps; 16 warps; 16 warps x 4 loads in flight), 4 steps each, with predict prompt; utilisation formula; Little's law cards (M1: 148 GB/s x 485 ns = 70 KiB; H100: 3.35 TB/s x 273 ns = 0.91 MB, ~6,900 B per SM); predict box (one 4-byte load per thread); M1 bandwidth/pointer-chase vs threads charts (1.27 to 148 GB/s, 117x), method in closed block, transfers / does not transfer lines.
4. Occupancy limits per generation: table A100/4090/H100/B200/5090 (warps, blocks, registers, smem, L1+smem); the tile kernel (168 regs, 64 KB smem) at 19% occupancy and why that is fine; M1 chart: reserving threadgroup memory makes bandwidth fall in steps (140 to 95 to 66 GB/s).
5. Divergence: SIMT, cost = sum of paths; M1 bars (2 paths 1.95x, 32 paths 38.6x by lane; 1.14x by SIMD-group); when it matters in training.
6. Memory ladder inside the chip: table registers / shared / L1 / DSMEM / L2 / HBM with Luo et al. Table IV latencies on A100, H800, RTX 4090; Luo throughputs closed; L2 sizes and the L1/shared split; M1 pointer-chase staircase chart (41/74/340/485 ns) with H800 overlay toggle.
7. Tensor cores per generation: per-SM rates (A100 1,024 FP16 FMA/clk/SM; H100 2,048, reproduces 989.5 TF at 1.83 GHz); 2D "tile through three instruction families" animation (mma.sync 512 instr / wgmma 8 / tcgen05 4; operands move off registers, accumulators to TMEM; cta_group::2), 6+6+6 steps; Luo: mma reaches 62.9% of H800 peak, wgmma 96.4%; generation table (formats, who issues, operands, accumulator); "read the compile target" box (sm_120 has no wgmma/tcgen05).
8. Feeding the tensor cores: four text cards (Ampere cp.async; Hopper TMA; clusters and DSMEM incl. multicast; Blackwell TMEM 128 lanes x 512 cols, Rubin 576 cols / 328 KB smem per CUTLASS 4.8 changelog); warp specialisation (linked); FA3 740 TF (75%); RTX 5090 as "mma.sync fed by TMA".
9. The whole chip: TPC/GPC, yield harvesting, memory controllers at the edge, L2 partitions; two photos (GA100 die shot, P100 package with HBM2); 3D Fig. 3 (A100, H100, 5090, B200, B300, Rubin; 7 steps, last BF16 vs bandwidth relative to A100); "any two chips" comparison table with highlighted diffs; closed: SM counts as a fingerprint (checkpoint forensics).
10. Number formats per generation: rule (no datapath, no speed-up); formats x chips table coloured by ratio to BF16; ladder broken on B300 (FP4 6x, FP64 cut to 1.25) and Rubin (FP8 4.4x BF16); consumer FP32-accumulate halving; ridge points per format.
11. Consumer vs datacenter: RTX 5090 vs H100 vs B200 table (script-rendered); reading the table (0.53x bandwidth, 0.21x BF16, 32 GB = ~2B params at 16 B, PCIe 64 GB/s vs NVLink 450); closed corrections to the old page.
12. Generation by generation, what changed and why: A100, H100, H200, B200, B300, Rubin table with the "why" column; Rubin production status (closed sources); "pattern to remember".
13. AMD MI-series: 3D Fig. 4 (B200 vs MI300X, 4 steps: I/O dies, XCDs 8 x 38 CUs, Infinity Cache); per-unit table H100 SM / MI300X CU / MI355X CU with peaks reproduced (1,307.4 and 2,516.6 TF); chiplet trade; wave64 porting box; MI455X / MI450 closed (volatile).
14. Depth (closed): checking your GPU (get_device_capability, nvidia-smi -q, -Xptxas -v, Nsight), two quoting traps (sparse FLOPS, "B200" as one number), 8 interview questions.
Further reading: siblings, CUDA children, OS driver page, numerics, LLM course lessons, outside resources (Modal glossary, scaling book, NVIDIA blogs, Luo, Jarmusch with a caution, CDNA papers, FA3, brrr, Chips and Cheese, metal-benchmarks).

### 2. Units worth keeping
- Running example tile 128x128x64 and its derived counts: 1,048,576 FMAs; 32 KB inputs reused 128x; 64 KB FP32 accumulators = 1/4 of the 256 KB register file; 2,048 16-byte copies vs 2 TMA instructions; 512 mma.sync vs 8 wgmma vs 4 tcgen05.mma; 1,024 vs 512 clocks.
- Luo et al. 2024 Table IV latencies (cycles; A100 / H800 / RTX 4090): shared 29.0/29.0/30.1, L1 37.9/40.7/43.4, L2 261.5/263.0/273.0, HBM 466.3/478.8/541.5, DSMEM 180 (H800); H800 L2 4,472 B/clk; DSMEM 3.27 TB/s (2-SM cluster); mma 62.9% vs wgmma 96.4% (729.3/756.5 TF FP16, Table VIII). Strongest independent numbers on the page.
- Per-SM rates: A100 1,024 FP16 FMA/clk/SM (16x the 64 FP32 lanes), H100 2,048, peak reproduction 989.5e12/(132 x 2,048 x 2) = 1.83 GHz. AMD reproduction: 304 x 2,048 x 2.1 GHz = 1,307.4; 256 x 4,096 x 2.4 GHz = 2,516.6 TF.
- Little's law worked: H100 0.91 MB in flight, ~6,900 B per SM, 1,731 4-byte loads per SM vs 2,048 thread slots; the predict box (270,336 threads x 4 B = 1.08 MB).
- Scheduler simulation (src/recompute.py hide_sim, policy GTO): 2 warps 3.6%, 16 warps ~34%, 16 warps x 4 loads 100%. Excellent visual for "occupancy is not enough, loads in flight are".
- Tile kernel occupancy: 168 regs, 64 KB smem, 3 blocks, 12 of 64 warps = 19%, computed with cuda_occupancy.h rules; elementwise kernel 100%.
- Per-generation limits table (CUDA Programming Guide v13.4.2 Tables 30/31).
- M1 microbenchmarks (real, reproducible, three runs): coalesced read 1.27 GB/s at 32 threads to 148 GB/s (117x); pointer-chase throughput 202x; occupancy cliff steps; divergence 1.95x / 38.6x vs 1.14x; latency staircase 41/74/340/485 ns. Each with "transfers / does not transfer" captions: a good honesty pattern.
- Chip plans (GPC/TPC/SM full and enabled, HBM sites, controllers) for A100, H100, RTX 5090, B200, B300, Rubin; the 3D floorplan stage Fig. 3 and comparison table.
- Formats table with ratio colouring; the "ladder broken on purpose" story (B300 FP64 37 to 1.25, INT8 187.5; Rubin FP8 4.4x BF16); consumer FP32-accumulate halving (5090 209.5 vs 419).
- Generation "why" table (section 12): a ready interview and design asset.
- Compile-target box: "5th Gen" 5090 has no tcgen05/TMEM (sm_120 vs sm_100a).
- AMD mapping (CU = SM, LDS = shared, wavefront 64, matrix cores), MI300X structure (4 IODs, 8 XCDs x 38 of 40 CUs, 4 MB L2 per XCD, 256 MB Infinity Cache, 17.2 TB/s), wave64 porting trap.
- Two photos (GA100 die, P100 with four HBM2 stacks), credited.
- Interview questions (8) and quoting traps.

### 3. How it fails a newcomer from zero
- Opens at expert depth: section 1's first visual already names "GPCs", "L2", "HBM stack sites", "quadrants", "1.83 GHz", "Luo et al.'s H800" before any of them is taught; the 16 terms are in a closed block and defined in a few words each ("TMA: Tensor Memory Accelerator, Hopper's per-SM copy engine for whole tiles").
- "You need: a matrix multiply seen as tiles" assumes tiling, warps, threads, blocks, registers, kernels: none are taught here. A from-zero RL/LLM reader does not know what a thread block, a load, an issue slot, or a "cycle" is in this sense. "Warp" defined as "32 threads that issue one instruction together" but "thread" never.
- Never explains what a GPU is for at the level "why many simple cores", "what is a clock, an instruction, latency vs throughput", "what is FMA / FLOP". "FMA" appears in the first paragraph with only the acronym expansion.
- Walls of numbers: the six-part table in section 1 (12 rows x 6 chips), the limits table, ladder table, generation table, formats table, consumer table, why table, AMD table: about nine dense tables, most before the reader has the concepts behind each row (e.g. "Compute capability", "tensor memory per SM", "FP6", "MXFP8/6/4 and NVFP4", "cta_group::2").
- Jargon jumps in section 7: "mma.sync m16n8k16", "ldmatrix", "wgmma m64nNk16", "warpgroup", "tcgen05.ld", "asynchronous transaction barrier", "fence" with no build-up; PTX shapes formula "(128/m) x (128/n) x (64/k)".
- Section 8: "double buffering", "1D to 5D tensor descriptor", "multicast::cluster", "producer/consumer warps", "epilogue" undefined.
- Section 9 closed fingerprint block (Philox, normal_, G = SMs x 2,048) is a news tangent, opaque to a newcomer.
- Section 13 assumes chiplets, I/O die, process nodes ("TSMC 6 nm"), "coherent within an XCD", partitions.
- Little's law appears as a formula with no motivation of "throughput x latency" in queueing terms.
- Mixed latency units (cycles, ns, at 1,755 MHz) and a stand-in chip (H800 PCIe with 114 SMs) used for an H100 SXM estimate: confusing for someone who does not yet know SKUs.
- Thirteen sections and five generations at once; no single "what is a GPU" lesson; the "why" of each generation (section 12) comes after all the details instead of being the spine.

### 4. Errors and inconsistencies
Verified by web search 2026-12-18:
- Rubin bandwidth: NVIDIA revised Rubin HBM4 from 22 TB/s to 19.2 TB/s per GPU and NVLink 6 from 3.6 to 3.0 TB/s (TechPowerUp Jul 21 2026, ServeTheHome "updates Rubin GPU specs as first production hardware arrives", Wccftech "quietly lowers ... by up to 26%"). The page uses 22 TB/s and 3.6 TB/s throughout: Fig. 3 last step ("Rubin 12.8 and 10.8" relative to A100; with 19.2 it is 9.4), section 10 Rubin ridge "182" (4,000/19.2 = 208), section 12 table ("HBM4 up to 22 TB/s, NVLink 6 at 3.6 TB/s", "Bandwidth again (2.8 times Blackwell)": 19.2/8 = 2.4x), interview Q8 ("Why did the BF16 ridge point fall on Rubin? ... 182 against the H100's 295" still true qualitatively at 208). Only the memory page mentions 19.2 (as a disagreement). Must be fixed in the course, with a dated note.
- Rubin stack count: reports say eight 12-high HBM4 stacks (288 GB = 8 x 36 GB). The page says "Its GPCs and stack count are not stated ... no stacks are drawn"; the sibling says "NVIDIA does not state Rubin's stack count". Re-check NVIDIA's own wording; if confirmed, 8 stacks at 19.2 TB/s = 2.4 TB/s per stack = 9.4 Gb/s per pin.
Internal inconsistencies (from the text and data):
- B200 / B300 FP4: formats data uses HGX per-GPU dense 9,000 (B200) and 13,500 (B300) TFLOPS, and "Blackwell Ultra FP4 at 6 times BF16" (= 13.5 PF), but section 12 says "FP4 1.5 times B200 (15 against 10 PF)" and the trap/interview say "Blackwell Ultra ... 15 PF FP4": those are GB200/GB300 figures, while the page insists elsewhere on naming the SKU (HGX B200 2,250 vs GB200 2,500 BF16). Ratio holds; the numbers mix SKUs.
- FP8 ridges: "at FP8 it is 591, 563 and 795" follows a sentence listing A100, H100, B200, Rubin; the three FP8 values are H100, B200, Rubin (A100 has no FP8), unlabelled.
- Scheduler: text "about 34%" vs formula "≈ 30%" vs step list "bursts of 144 busy cycles alternate with 330 idle ones" (30%); the gap is explained only implicitly (steady-state window vs formula).
- M1 DRAM numbers differ from the sibling's measurements on the same laptop: here 485 ns and 148 GB/s (70 KiB in flight); memory_technology 467 ns and 127.5 GB/s (60 KB). Different kernels and buffer sizes, never reconciled across pages.
- H100 register total: "33.0 MiB" here vs sibling's "34.6 MB" (same quantity, different units, no note).
- README ledger counts (323 / 324) vs file (331); header "Data as of October 2026" while sections cite Nov 2026 sources.
- Little's law for H100 uses an H800 PCIe latency (1,755 MHz, 114 SMs) against H100 SXM bandwidth: labelled "stand-in", but mixing SKUs.
- B200 power "up to 1,200 W" in section 12: that is the GB200 figure; HGX B200 is 1,000 W (page itself says SKU not stated).
Spot-checked as correct: H100 989.5 dense BF16, 3.35 TB/s, 132 of 144 SMs, 50 MB L2, 5 of 6 HBM sites; A100 312 / 2.039 TB/s / 108 SMs / 40 MB L2; HGX B200 2,250 BF16 dense; RTX 5090 170 SMs, 96 MB L2, 1,792 GB/s, 209.5 BF16 FP32-acc; MI300X / MI355X peaks (arithmetic); B300 FP64 1.25 TF.
Dated/volatile: Rubin status (production, A5X Oct 21 2026), MI455X / MI450 (Nov 2026), CUTLASS 4.8 TMEM 576 columns, checkpoint-forensics block (Nov 12 2026).

### 5. Overlap outside the topic
- CUDA course: Programming model (warps, occupancy as a launch decision, launch planner), GPU memory hierarchy (coalescing, banks, tiling, cp.async/TMA, Luo latencies again), Libraries and tensor cores (sections 5 and 6: mma.sync/wgmma/tcgen05, TMA, warp specialisation, instruction atlas), CUDA root sections 3, 4, 7, 9 (threads/warps/blocks, memory ladder, tensor cores per generation, other GPUs) plus its GPU simulator (divergence, occupancy, latency hiding) and compiler explorer. Section 7's animation and section 8 duplicate Libraries sections 5 and 6 at the hardware level; section 3/4/5 duplicate the CUDA root's simulator tabs. Proposed ownership: hardware owns the silicon (SM blocks, register file sizing, scheduler mechanics, latency hiding as a hardware principle, per-generation limits, TMEM/TMA as hardware, chip plans, generations, AMD); CUDA owns everything programmed (instructions, launch, occupancy calculator, coalescing, banks, tiling, warp specialisation). Luo's latency table should live once (hardware) and be linked.
- LLM training lesson 3 (precision_and_memory): formats, 16 bytes per parameter, FP8 training; section 10's "how formats run" vs lesson 3's "what formats are". Hardware owns datapath per chip; numerics owns bits.
- ml_infra cluster_anatomy / observability_and_cost: little overlap (node level); the 5090 PCIe vs NVLink point overlaps interconnects sibling.
- operating_systems virtualization_and_gpu_driver_stack: MIG / partitions (MI300X partitions mentioned); driver path. Low overlap.
- Sibling tpus_and_other_accelerators: AMD hardware moved here in Oct 2026; course must decide (AMD fits a "GPUs beyond NVIDIA" or "accelerators" lesson).
- Root topic_hardware section 2 "Inside a GPU" and the Chip atlas duplicate the six-chip table.

### 6. Gaps for a from-zero course
- What a processor does at all: clock, instruction, pipeline, latency vs throughput, FLOP/FMA, why parallel cores; CPU vs GPU with a concrete number (cores, caches, ALU share of area).
- Thread / block / grid in one paragraph from the hardware's side (what the SM physically receives), before warps.
- Transistors, process nodes, die area, yield and binning, reticle size (858 mm2 number missing), why SM counts are harvested; packaging (CoWoS) is only touched.
- Clocks, power and boost: why peak TFLOPS = units x ops/clk x clock and how power capping changes it (only one line in Depth).
- Measured vs peak on NVIDIA for a newcomer (MFU link only); no NVIDIA measurement exists in the course (the GPU option "Local + GPU" now allows running real NVIDIA microbenchmarks: replace or complement M1 numbers with measured latencies, bandwidth, occupancy cliffs and tensor-core throughput on the available GPU).
- Special function units, FP64 units, INT units, load/store units, texture units: named but not explained; why softmax exp (SFU) matters (only in the B300 row).
- Memory consistency, atomics in hardware, L2 coherence, ECC on HBM/SRAM (power/reliability sibling may own).
- NVLink / NVSwitch at the GPU boundary (sibling owns), MIG partitions, MPS (OS page).
- Debug view: what nvidia-smi / DCGM counters mean in hardware terms (SM active, tensor pipe active, DRAM utilisation), thermal throttling.
- Design / interview drill: "design a GPU for decode" type questions, area trade-offs (SRAM vs ALUs).

### 7. Links into this page, prereqs
- Linked by 25 other pages' src/parts: 19 outside the topic (deepseek, minimax, precision_and_memory, CUDA root and 8 CUDA children (compiler_stack, libraries_and_tensor_cores, memory_hierarchy, profiling_and_correctness, programming_model, streams_graphs_and_multi_gpu, triton_and_gluon, writing_kernels), inference_and_serving root, ml_infra root, cluster_anatomy, observability_and_cost, checkpoint_forensics, end_to_end_4bit_training, minimax_sparse_attention_2), the topic root, and all 5 siblings. Section numbers are cited by other pages (README: "numbering 2 to 8 kept because other pages cite it").
- pages.json prereqs: [] (none).

---------------------------------------------------------------------
## PAGE 2: memory_technology
Path: technical_knowledge_base/systems_and_performance/topic_hardware/memory_technology
Title: "Memory technology: HBM, GDDR, SRAM, capacity against bandwidth, the KV cache", id 3f05c17b0d0d818ab063e327e3d7009f
Header: Reading 27 min plus 9 closed (README: core 27.8 min, 6,386 words; Further reading 2.9).
Ledger: 320 units (core 252, depth 28, fat 24, owned 14 (all to Long context: KV sizing), volatile 2).
Tabs: Reading, Further reading.
Running example: Llama 3.1 8B (16.06 GB BF16) on an H100, plus measurements on the M1 Pro laptop.

### 1. Sections
- The idea: core sentence (chips compute only on arrived bytes; decode speed = bytes per token / bandwidth of the rung). 3D Fig. 1 hero, 7 steps: one H100 server's rungs (on-die SRAM 119 MB; HBM3 80 GB 3,350 GB/s, ceiling 209 tok/s; host DRAM over PCIe 64 GB/s each way, 4.0; CXL 38.4 GB/s, 2.4; 400 Gb/s NIC 50 GB/s, 3.1; NVMe 5.76 GB/s measured, 0.36). You need; 6 new terms; closed reference table of memories (bit cell, place, bandwidth, capacity, use).
1. Why memory, not arithmetic, decides: memory wall (Gholami: FLOPS 3.0x, DRAM BW 1.6x, interconnect 1.4x per two years); A100 to Rubin 12.8x BF16, 10.8x BW, 3.6x capacity; predict box (Rubin reads 288 GB 76 times per second, so 76 tok/s at batch 1); 2D generations chart with three views (growth, ridge, full-memory reads per second).
2. DRAM cell, row, bank: capacitor plus transistor, refresh; activate / row buffer / precharge / banks; 2D bank animation with three orders (sequential one row 60 ns, random one bank 690 ns, random 16 banks 90 ns), 5+5+5 steps, illustrative timings; measured M1 random-block chart (16 B 5.5 GB/s, 128 B 40.7, 4 KB 142.9); coalescing link; why bandwidth costs power: Horowitz 45 nm energy bars (DRAM 640 pJ vs FP32 mult 3.7 pJ, 173x), O'Connor HBM2 3.92 pJ/bit split vs GDDR5 14 pJ/bit; H100 at full BW = 105 W, Rubin 690 W (illustrative); 0.50 J per token for 8B weights; Nsight check.
3. SRAM and the cache ladder: 6T cell; H100 on-chip SRAM total 119 MB (0.149% of HBM); measured M1 ladder (three modes: bandwidth, latency, table: 1,239 GB/s up to 128 KB, 579, 318, 127.5 GB/s; 61, 95, 300, 467 ns); Little's law (60 KB in flight); NVIDIA's ladder via Luo; closed: SRAM-only machines (Cerebras WSE-3 44 GB 21 PB/s, Groq 3 LPX, Kimi K3 on 59 wafers), method and "what transfers".
4. Packaging: bandwidth = bus width x pin rate / 8; 3D Fig. 2 (HBM vs GDDR7, 5 steps); cards for HBM (TSVs, interposer, 1,024 / 2,048 bits), GDDR7 (PAM3, 32 Gb/s Micron, 5090 512-bit at 28), LPDDR5/5X (M1, Grace 17 TB per NVL72); P100 HBM2 edge-on photo; per-stack growth; closed HBM2E to HBM4E table and spec-sheet arithmetic (H100 5.23 Gb/s per pin, MI300X 5.18, Rubin needs 10.7 stacks at 8 Gb/s); the trade (why consumer uses GDDR).
5. Capacity vs bandwidth, tiers and CXL: stacks along die edge (Fiji and TPU v4 photos); tiers bar chart (published vs measured, log); HBM to PCIe 26x; unified memory (M1, GH200 900 GB/s C2C, 624 GB); CXL (CXL.mem, x8 = one DDR5-4800 channel, +70 ns, pooling 70 to 90 ns, Pond: 25% stranded, 50% of server cost, 7% saving).
6. Decode is bound by bytes: time per step >= (weights + sum KV) / BW; 3D Fig. 3 (5 steps: 4.8 ms; 32K cache 4.29 GB 6.08 ms; 128K 17.18 GB 9.92 ms; 4 x 32K 403 tok/s; 13 conversations in 92% of 80 GB, 606 tok/s); what else is in memory (2/1/0.5 bytes per weight; 16 bytes per param training = 128.5 GB); KV shrinking costs; measured MLX decode attention vs cache bytes (MHA/GQA/MQA; 141 GB/s + 0.30 ms; MQA arithmetic-bound); allocation (PagedAttention 20.4 to 38.2%, block 16, 2 to 4x; vLLM 0.92); when it matters (RL rollouts; B300 vs B200 capacity).
7. Offload and tiering: table (8B optimizer state 96.4 GB: PCIe 1.51 s, C2C 0.21 s, SSD 16.7 s; 70B KV of 32K 10.7 GB: reload 168 ms vs recompute 9.3 s); ZeRO-Offload / Infinity; FlexGen; measured SSD (sequential vs random, page-cache trap story); check commands.
8. Depth (closed): HBM supply timeline (SK hynix HBM4, Rubin, A5X, sold out through 2029, MI455X 432 GB 23.3 TB/s, Micron outlook); 4 common mistakes; 6 interview questions; symptoms and checks table.
Further reading tab.

### 2. Units worth keeping
- The bandwidth equation and its worked spec-sheet readings (H100 5 x 1,024 bits, 5.23 Gb/s; 5090 512 x 28 / 8 = 1,792; MI300X 8,192 bits 5.18 Gb/s; Rubin stack arithmetic).
- DRAM bank animation: three orders, 60 / 690 / 90 ns, 17.07 / 1.48 / 11.38 GB/s, checked against a Python reference. One of the best newcomer visuals in the topic.
- Energy: Horowitz 640 pJ vs 3.7 pJ (173x); O'Connor HBM2 3.92 pJ/bit (1.21 activate, 2.24 on-die + TSV, 0.3 interposer), GDDR5 14 pJ/bit; derived H100 105 W memory power at full BW; 0.50 J per token.
- Memory wall growth rates (Gholami 3.0x / 1.6x / 1.4x per two years) and the A100 to Rubin growth comparison (needs Rubin BW fix).
- M1 measured ladder (bandwidth and latency per working-set size, three runs), random-block bandwidth by block size, SSD sequential/random with F_NOCACHE (and the cached-attempt lesson), MLX decode attention vs cache bytes.
- Hero Fig. 1: tokens-per-second ceiling per rung for Llama 3.1 8B (209, 4.0, 2.4, 3.1, 0.36): excellent "why HBM" device.
- Decode bound formula and Fig. 3's derived sequence (4.8, 6.08, 9.92 ms; 403 and 606 tok/s; 13 conversations).
- Offload arithmetic table (1.51 s, 0.21 s, 16.7 s; 168 ms vs 9.3 s).
- HBM generations table (per stack: 461 / 819 / 1,229 / 2,048 / 4,096 GB/s).
- CXL / Pond numbers (25% stranded, 50% of server cost, 7% saving, +70 ns).
- Photos: P100 HBM2 stack edge-on (CC0), Fiji and TPU v4 packages.
- Common mistakes (80 GB is not an 80 GB model; peak vs achievable; KV grows with batch x context; directions and units) and the symptoms table: strong for "judge and debug".
- Interview Qs (HBM vs GDDR, KV of 70B at 32K = 10.7 GB, row buffer hit, Little's law, offload vs recompute, MLA vs GQA).

### 3. How it fails a newcomer from zero
- "You need nothing beyond what an ML engineer knows" is untrue for this reader: the hero uses "batch 1", "decode", "KV cache", "PCIe Gen5 x16", "NIC", "interposer", "SRAM" before definition; the new-terms block is six one-liners, and "TSVs", "sense amplifiers", "PAM3", "2.5D", "NUMA-local", "last-level cache miss" arrive undefined.
- Section 1 jumps straight to "ridge", "full-memory reads per second", "ZeRO, FSDP, tensor parallelism".
- Section 2 is the best taught but stacks capacitor, row buffer, precharge, activate, bank, burst, refresh in one paragraph; "column read", "case temperature", "DDR2" assume background.
- The energy paragraph is a wall: pJ splits, 3.35 x 10^12 x 8 x 3.92 pJ, "illustrative" flags, SK hynix claim, all in one block.
- Section 3 mixes the M1's L1/L2/SLC with NVIDIA's ladder and Cerebras/Groq in one place; "SLC", "16 KB pages", "address translation" unexplained.
- Section 5 CXL: "CXL.mem maps device memory to the system address space", "LLC miss", "DMA", "2:1 read:write ratio", "switch-based pooling" are opaque to an RL/LLM person.
- Section 6 is LLM serving rather than memory technology; terms like "GQA", "MLA", "vLLM", "gpu_memory_utilization" assumed.
- Many units mixed: GB vs GiB vs KiB, each way vs both directions (the page itself lists this as a common mistake).
- The page relies on the parent's Roofline lab, Chip atlas and Performance calculator for core ideas (ridge, full-memory reads) it uses without teaching.

### 4. Errors and inconsistencies
Verified by web search 2026-12-18:
- Rubin 22 TB/s superseded by 19.2 TB/s (see page 1). The page uses 22 in section 1 (10.8x, "76 times per second" becomes 67), the predict box, the 690 W energy estimate (becomes ~600 W), the HBM table row, the spec-sheet arithmetic ("10.7 stacks"), and the Depth supply timeline treats 19.2 as "NVIDIA's own pages disagree" rather than as the revision.
- Rubin stack count: eight 12-high stacks reported; the page says not stated. 19.2 TB/s / 8 stacks / 2,048 bits = 9.4 Gb/s per pin (consistent with "over 10 Gbps" HBM4 capability).
- HBM table (Rambus): HBM2E 12-high 36 GB matches Rambus's table (24 Gb dies), though JEDEC's 2019 HBM2E update and most parts are 24 GB at 12-high; HBM3/HBM3E "16-high, 64 GB" is Rambus's theoretical maximum, shipping HBM3E tops at 12-high 36 GB. Should be labelled "standard maximum, not shipping". HBM4E 16 Gb/s / 4,096 GB/s is Rambus's controller claim, not a JEDEC figure. Confirmed the per-stack bandwidths (461 / 819 / 1,229 / 2,048 GB/s).
Internal or cross-page:
- M1 DRAM latency / bandwidth differ from gpu_architecture's for the same laptop (467 ns, 127.5 GB/s vs 485 ns, 148 GB/s); Little's law 60 KB vs 70 KiB. Also the CUDA root's 138 to 151 GB/s. Unreconciled.
- H100 SRAM total "34.6 + 34.6 + 50 = 119 MB": uses decimal MB of KiB-based sizes and 256 KB L1+shared per SM; gpu_architecture says 33.0 MiB for registers. Fine but inconsistent units.
- Refresh "64 ms for DDR2 and half above 85 C": stale example; DDR5 refresh window is 32 ms nominal. Better to cite DDR5/HBM.
- "HBM allows up to 16 dies (64 GB at the standard die size)": 64 GB needs 32 Gb dies; current shipping is 24 Gb, 12-high, 36 GB. Wording "standard die size" is misleading.
- Section 5 "From HBM down to the host link the bandwidth drops about 26x (3,350 against 128 GB/s, both directions)" while the hero uses 64 GB/s each way (52x); the page warns about exactly this mixing.
- Hero CXL "38.4 GB/s ... ceiling 2.4" but text says a GPU reaches CXL only through the host, so a GPU ceiling from it is conceptually odd.
- AMD MI455X: here "production shipments from September 2026"; gpu_architecture says "AMD lists a launch date of 7/23/2026". Not contradictory but framed differently; both cite 23.3 TB/s (earlier AMD figures were 19.6 TB/s; not re-verified).
- Header "Data as of October 2026" while Depth is "as of 2 November 2026".
- The page still owns 14 KV units now owned by Long context, yet section 6 and Fig. 3 re-teach KV per token arithmetic (128 KiB per token): partial duplication with the KV owner.
Spot-checked correct (arithmetic): 16.06 GB / 3.35 TB/s = 4.8 ms; 70B KV 320 KiB/token, 10.7 GB at 32K; 46 sequences on 8 x H100; MLA 68.6 KiB/token; 13 conversations, 606 tok/s; Horowitz 173x; Gholami rates; PagedAttention 20.4 to 38.2%.

### 5. Overlap outside the topic
- CUDA GPU memory hierarchy: coalescing, cache lines, caches, async copies, Luo's ladder. Hardware should own the technologies (DRAM, SRAM, HBM, GDDR, energy) and the ladder's physical numbers; CUDA owns access patterns.
- gpu_architecture sibling: section 6 ladder, Little's law, HBM sites and photo of P100 (both pages use the same P100 package photo family), M1 latency staircase measured twice. In a course: one lesson owns the on-chip ladder and Little's law, the memory lesson owns DRAM/HBM.
- Inference and serving: batching_kv_cache_and_scheduling (paging, offload tiers, preemption), vllm, llm_serving_in_production; LLM architecture long_context (KV calculator, owner), attention_variants (GQA/MLA). Section 6 and 7's inference half belong to serving; keep only "decode bound = bytes / bandwidth" as the hardware principle with one worked example.
- LLM training lesson 3 (precision_and_memory: 16 bytes per parameter, activations), lesson 5 (data parallelism and sharding: ZeRO-Offload/Infinity), lesson 6 (model parallelism). Offload for training belongs to lesson 5.
- OS: virtual_memory (paging analogy, address translation), storage_and_file_systems (page cache, SSD), memory_allocators (fragmentation, row buffer mention). ml_infra storage_and_data_movement and cluster_anatomy (host DRAM, NVMe, storage tiers).
- Performance math sibling: roofline, ridge, full-memory reads, decode bound; risk of duplicating the decode bound.
- TPUs sibling: SRAM-only machines (Cerebras, Groq).

### 6. Gaps for a from-zero course
- Bits and bytes basics for memory: address, word, cache line, page; what latency and bandwidth are, measured how.
- ECC (on-die, sideband), HBM errors and row remapping, refresh and temperature effects on reliability (power/reliability sibling link).
- HBM physical details a builder or interviewer meets: channels and pseudo-channels per stack, base (logic) die and HBM4 custom base dies, CoWoS-S/L capacity as the supply bottleneck, die stacking height limits, hybrid bonding.
- Memory controller and the GPU's memory partitions, address interleaving / hashing, channel imbalance ("partition camping").
- Measured NVIDIA numbers (now allowed: Local + GPU): achieved HBM/GDDR bandwidth by stream benchmark, pointer-chase latency, row-buffer effects, PCIe H2D pinned vs pageable. The M1 should become secondary.
- Unified/managed memory on NVIDIA (UVM page faults), pinned memory, GPUDirect Storage (OS / CUDA own the API, hardware the path).
- Cost per GB and per GB/s across tiers (HBM vs DDR5 vs NVMe) for design questions; HBM as share of accelerator BOM.
- Future tiers stated briefly and dated: HBM4E, custom base dies, LPDDR on accelerators (e.g. SOCAMM), CXL for GPUs, high-bandwidth flash (currently excluded as unsourced).

### 7. Links into this page, prereqs
- Linked by 19 other pages' src/parts: 13 outside the topic (virtual_memory, LLM architecture root, beyond_attention, llm_architecture_gallery, long_context, CUDA memory_hierarchy, programming_model, inference_and_serving root, batching_kv_cache_and_scheduling, local_and_on_device_inference, speculative_decoding, vllm, minimax_sparse_attention_2), the topic root, and all 5 siblings.
- pages.json prereqs: [] (none).

---------------------------------------------------------------------
## Cross-page notes for the course plan
- Both pages are dense references written for someone who knows CUDA; neither is a lesson. Strong reusable assets: the tile running example and its instruction counts, the scheduler simulator, Luo's latency table, the DRAM bank animation, the energy-per-bit story, the bandwidth equation with spec-sheet readings, the per-rung token ceiling hero, the decode-bound sequence, the generation "why" table, AMD's mapping, the photos, mistakes / symptoms / interview blocks.
- Numbers to refresh sitewide: Rubin 22 to 19.2 TB/s and NVLink 6 3.6 to 3.0 TB/s (ridges, ratios, energy, predicts), Rubin's 8 stacks, SKU-mixed FP4 figures for B200/B300.
- With a real NVIDIA GPU now allowed, the M1 measurements (two pages, unreconciled) should give way to one measured NVIDIA ladder, bandwidth curve, occupancy cliff, divergence and tensor-core rate, keeping M1 only where it adds contrast.

Sources (web checks): https://www.rambus.com/blogs/hbm3-everything-you-need-to-know/ ; https://www.techpowerup.com/350947/ ; https://servethehome.com/nvidia-updates-rubin-gpu-specs-as-first-production-hardware-arrives ; https://wccftech.com/nvidia-quietly-lowers-vera-rubin-hbm4-bandwidth-by-up-to-26-nvlink-speeds-also-reduced/
