# Inventory inv_c: tpus_and_other_accelerators, interconnects_and_scaling, power_cooling_and_reliability

Read: src/parts/20_read_*.html, 39_tab_more.html (and 31_tab_sim.html), src/README.md, src/ledger.json of each page. Page root: technical_knowledge_base/systems_and_performance/topic_hardware/. No file in the repo was edited.

Web checks done (2026-12-18): scaling book TPU table (jax-ml.github.io/scaling-book/tpus/) and the Trainium2 NKI architecture guide. All arithmetic below marked "recomputed" was redone by hand.

---------------------------------------------------------------------
## Page 1: TPUs and other accelerators (id 3c65c17b0d0d8151bbc2e0ceea196187)

### 1. Contents
Reading 37.7 min core + 6.5 min closed (README, audit_pages 2026-11-12); Further reading 2.6 min. Tabs: Reading, Further reading. Ledger: 405 units (core 274, depth 34, fat 59, owned 22, volatile 16). The README still says 388, so it is stale.

- The idea: every non-NVIDIA accelerator is a bet on where the weights wait and how many chips share one fast fabric; the systolic array is the shared trick. Hero (2D, log scales): memory per chip against chips per fast fabric for 7 accelerators, with a Llama 3.1 70B bf16 line. Running example: the gate projection of Llama 3.1 8B (8,192 x 4,096 by 4,096 x 14,336, 9.62e11 FLOPs). A six-machine table, a predict question (8,192 fetches per weight), 11 new terms.
- s1 Systolic arrays from zero: Horowitz 45 nm energies; weight-stationary array; Fig. 2 3D stage (a 4 x 4 array against 16 scalar lanes, 80 MACs: 15 cycles and 36 reads against 8 cycles and 160 reads); cycles = M+K+N-2; tiling and double buffering (3,584 tiles, 0.0079 reads per MAC, about 250x fewer); padding (K=N=130 gives 26%), small batches (8/128 = 6%), 4 x 128 against 256 (CACM 2020); a predict on QK^T at 50%; a shapes card widget (calculator plus sweeps); "is a tensor core systolic?"; a closed cycle-by-cycle simulator.
- s2 Inside a TPU chip: MXU, VPU, VMEM, scalar unit, HBM, SparseCore; no caches or warps, the compiler decides; megacore and chiplets; TPU v4 package and board photos; a table reproducing peaks from cores x MXUs x side^2 x 2 x clock (v1 to v5e reproduce; v5p and v6e do not), a closed "does not reconcile" box for v6e.
- s3 Eight generations, two tracks: a table v1 to TPU 8i Max (in use, peak, memory, pod, power, what changed); corrections to the old page; Google's "24x El Capitan" read with matched precision (fp8 against fp64).
- s4 Pods from the chip: ICI, the 6-link torus, Fig. 3 3D stage (64-chip cube, rings, 0.178 / 0.059 / 0.357 s for 16.06 GB on v5p), the slice builder widget, TPU v4 racks photo, a "mesh is the machine" box.
- s5 AMD: the switchless 8-GPU board (7 Infinity Fabric links, 28 links), a 2D board diagram with a toggle, Helios (72 MI455X, UALink), ROCm and torch.cuda reuse, SemiAnalysis Dec 2024 matmul figures, wavefront 64.
- s6 Trainium: NeuronCore engines (tensor, vector, scalar, GpSimd), SBUF 28 MiB and PSUM 2 MiB, a peak check (629 against 667 TF), the five-path matmul data-flow diagram, Trn2 16-chip torus and 64-chip UltraServer, Trn3 switches, Project Rainier, Trainium3SR (prefill/decode split), Trainium4 claims, TorchNeuron, NKI.
- s7 Groq: the TSP (220 MiB SRAM, 320 x 320 arrays, determinism), NVIDIA licence and Groq 3 LPX (256 LPUs, 128 GB), the chips-to-hold-a-model chart (log scale), Groq die photo.
- s8 Cerebras: WSE-3 46,225 mm2, 900,000 cores, 44 GB SRAM, defect tolerance, Fig. 4 3D stage (dies to scale, weight streaming with MemoryX and SwarmX, inference on 4 wafers), Kimi K3 on 59 wafers, Artificial Analysis speeds, cstorch and CSL.
- s9 Other bets: Gaudi 3 (output-stationary MMEs, all-Ethernet node, clock derived as 1.75 GHz), SambaNova SN40L (dataflow, three memory tiers), SN50, Etched Sohu, Maia 300 and Jalapeño, a "how you get it" table.
- s10 Your code: a six-column table (framework, shapes, kernels, collectives, parallelism, where better, main cost); TorchTPU and TorchNeuron (PrivateUse1, StableHLO); a porting checklist; one interview question.
- Further reading: siblings, software pages, 12 primary sources, analysis.

### 2. Worth keeping
- The systolic array from zero is the strongest teaching in the three pages: the Horowitz energy argument (2 pJ MAC against 6 pJ register read, 1.3 to 2.6 nJ DRAM), Fig. 2 driven by a real cycle-level simulator (sim/systolic.py, 61 JS/Python checks), the M+K+N-2 formula, tiling to 0.0079 reads per MAC, padding, batch knee and the 128 against 256 CACM measurement (37 to 48% against 22 to 30%). The shapes card and the QK^T predict are good.
- The peak-reproduction table (v1 91.8 TOPS, v2 45.9, v3 123.2, v4 275.3, v5e 196.6) is an excellent "judge the spec sheet" exercise, and so is the honest v6e / Trainium gap.
- The "read the headline with matched precision" box (42.5 EF fp8 against 1.8 EF fp64; 21.3 EF bf16).
- The Trainium NeuronCore data-path diagram (SBUF/PSUM, one 128 x 512 fp32 tile = one PSUM bank = 2 KiB). The 28 MiB SBUF is verified against the NKI guide.
- The chips-to-hold-a-model chart (ceil(params x bytes / memory per chip)) and Cerebras 141.1 GB / 44 GB = 4 wafers, which matches the vendor's "four systems".
- Cerebras to-scale die comparison (57x H100, 64x Groq TSP), defect tolerance (0.05 mm2 cores, 970k built, 900k used).
- The AMD switchless board against NVSwitch (aggregate against one pair).
- The section 10 table and the porting checklist (interview and design value).
- Photos: TPU v4 package and board, v4 racks (CC BY 4.0), Groq die (CC BY-SA).

### 3. How it fails a newcomer
- It opens by comparing everything to "the GPU", which it does not teach: "Every accelerator that is not an NVIDIA GPU is a bet on two choices the GPU keeps general: where the weights wait ... (HBM behind a scratchpad, SRAM spread over hundreds of chips ...)". HBM, SRAM, scratchpad and fabric are not defined before this sentence. The 11 terms list omits HBM, SRAM, bf16, fp32 accumulate, FLOP/s, NVLink, all-reduce, VLIW and CU.
- "You need: a matrix multiply seen as tiles, and why decode is limited by memory bandwidth": prerequisites a from-zero reader does not have, and pages.json lists no prereqs at all.
- s2 uses software terms cold: "VLIW machine", "megacore", "XLA", "Pallas", "Performance on a TPU is a compiler problem, not an occupancy problem" (occupancy is never defined here).
- s4 uses collective costs before they are taught: "an all-reduce of V bytes takes about 2V / Wbidi". The ring all-reduce lives on Interconnects s7.
- s6 is a wall of names: engines, SBUF partitions, PSUM banks, DMA engines, "Torch-MLIR to StableHLO", "PrivateUse1 dispatch key", "DTensor", "FSDP2". The s9 Gaudi paragraph is a run of numbers ("24 x 200 GbE RDMA ports ... 67.2 Tb/s scale-up and 9.6 Tb/s scale-out per node, which works out to 21 ports per card ...").
- The s10 table assumes DP, FSDP, TP, PP, EP and CP.
- Too much dated vendor news sits in the main line for a course: TPU 8t/8i/8tx/8i Max (relative claims only), Trainium3SR and Trainium4, Kimi K3 on 59 wafers, Maia 300, Jalapeño, Helios shipping, SN50. That is about a quarter of s3, s6, s8 and s9.
- The length runs eight machines after one mechanism; a newcomer loses the thread ("what am I supposed to compare?") after s5.

### 4. Errors and inconsistencies
- **Ironwood pod HBM, units.** "144 cubes of 64, 1.77 PB of HBM": 9,216 x 192 GB (decimal) = 1.77 PB. The page treats the chip as 192 GiB (the hero converts it to 206.2 GB), which gives 1.90 PB. Pick one: Google's blog says GB, the docs and the scaling book say GiB. The same 1.77 PB is repeated on Interconnects s6.
- **The MXU arithmetic gap is now sharper than the page says.** The scaling book (fetched today) gives TPU7x a 2.2 GHz clock with 2 MXUs of 256 x 256 per TensorCore. Two cores x 2 x 65,536 x 2 x 2.2 GHz = 1.15 PF, half the published 2.31 PF. That is the same factor 2 as v6e (3.5 GHz needed against a plausible 1.75 GHz). So "Ironwood's MXU size and clock are not published" is stale, and the likely common cause is a factor of 2 per MXU (MAC rate or count). Update the closed box.
- **AMD link direction conventions disagree across siblings.** TPU s5: "7 x 128 GB/s = 896 GB/s aggregate on MI300X (64 GB/s each way per link), 7 x 153.6 = 1,075.2 GB/s on MI355X". Interconnects s3 uses per direction (448 GB/s). The MI355X 153.6 GB/s figure is left without a direction; by analogy it is two-way (76.8 each way). Interconnects' "per direction always" rule is broken here.
- v5p HBM: the page has 95 GiB, the scaling book 96 GiB (the Cloud docs say 95). Minor; say which.
- Trainium2: 8 x 78.6 = 629 against the published 667 TF is unexplained. It is honestly shown; keep it as a "judge the spec" exercise.
- Stale sibling reading times. The Further reading tab gives GPU architecture "29 min, plus 8" (Interconnects' tab says 34 + 9), Interconnects "34 min, plus 14", Power "28 min, plus 3" and Fault tolerance "41 min" (Power's tab says 35). Power's tab gives this page "40 min, plus 8" and Interconnects' tab "32 min, plus 7"; the README says 37.7 + 6.5.
- The README ledger count (388) is stale against the file (405).
- pages.json has prereqs [] although the page requires the root.
- Volatile items need dates rechecked at rebuild: the Ironwood GA ("exact GA date unconfirmed"), Helios "shipping September 2026", TorchTPU 27.1% MFU, Artificial Analysis 1,740.8 tok/s (fetched 2026-10-05, now 2.5 months old), the $12.00 Ironwood chip-hour.
- Recomputed and correct: 9.62e11 FLOPs, 3,584 tiles, 0.0079, the peak table, 42.5 EF and 21.3 EF, v2 and v3 pod PF, 0.178 / 0.059 / 0.357 s, 28 links, 78.6 TF, PSUM 2 MiB, Gaudi 1.75 GHz and 67.2 / 9.6 Tb/s, Cerebras 56.8x and 63.8x, 48.9 KB per core, 4 wafers. Verified on the web: the scaling book ICI per-link rates and MXU sizes, and Trainium2 SBUF 28 MiB with PSUM 2 MiB.

### 5. Overlap outside the topic
- jax_and_tpu/tpu_programming_and_performance (MXU, VMEM, XLA scheduling) and sharding_and_scale (mesh onto torus, collective costs): the hardware course should own the chip and the torus physically; the JAX pages own programming. Today s2 and s4 already link out, which is fine.
- Interconnects s6 and s7 duplicate s4 (the 0.178 s ring, Ironwood's 144 cubes and 1.77 PB, the wraparound rule). One owner: the TPU pod belongs in an interconnect or scaling lesson; the accelerator lesson keeps one sentence.
- gpu_architecture s13 owns AMD's chip (22 units already `owned`); the CUDA root s9 owns ROCm/HIP. This page keeps only the board and porting.
- pytorch_ecosystem/extending_pytorch (PrivateUse1); inference distributed_and_disaggregated_serving (Trainium3SR and LPX prefill/decode, KV transfer). Both are linked correctly.
- Root Chip atlas (peaks and prices side by side): the course needs one owner for the atlas.

### 6. Gaps a from-zero course needs
- What a chip is: transistor, die, process node, clock, area and yield, reticle limit (needed for Cerebras and chiplets). Taught nowhere in these three pages.
- Dataflow and spatial architectures as a concept (Groq, Cerebras and SambaNova are three cases with no shared frame); FPGAs; edge and phone NPUs (Apple ANE, Qualcomm) are absent.
- Each accelerator on one roofline (ridge points side by side) to judge them; today it is deferred to the root.
- A local GPU run is possible (Local + GPU approved): tensor-core against CUDA-core matmul throughput on the local GPU, and a padding sawtooth measured with torch.matmul at K = 128k +/- 1. That would turn the systolic sim's claims into measurements.
- The economics of a custom chip (NRE, CoWoS and HBM supply, why only hyperscalers build them) appears only in passing.

### 7. Links in, prereqs
16 pages link to it from src/parts: root and 5 siblings; jax_and_tpu root plus pallas_kernels, sharding_and_scale, tpu_programming_and_performance, xla_and_compilation; inference distributed_and_disaggregated_serving and sglang; ml_infra cluster_anatomy; pytorch extending_pytorch; llm_landscape google_deepmind_gemini_and_gemma. pages.json prereqs: [] (none).

---------------------------------------------------------------------
## Page 2: Interconnects and scaling (id 3c65c17b0d0d81808563fd41fb163af0)

### 1. Contents
Reading 34.9 min core + 13.9 min closed (README 2026-11-12); Collective simulator tab 1.9 min; Further reading 2.6. Tabs: Reading, Collective simulator, Further reading. Ledger: 368 units (core 238, depth 99, fat 30, volatile 1). The README says 367.

- The idea: t = alpha + m/beta; a ladder of links, each rung reaching more chips at about 10x less bandwidth; each parallelism goes on the slowest rung its traffic per FLOP can afford. Fig. 1 3D stage (two 8-GPU servers, pipes scaled to bandwidth: HBM 3,350, NVLink 450, PCIe 63, NIC 50, spine about 7 GB/s at 1:7), a closed log-bar ladder, 10 terms, four provenance labels (vendor, independent, measured here, derived).
- s1 Latency and bandwidth: the alpha-beta (Hockney) model, n_1/2; a predict (64 KB: NVLink only 1.18x the NIC); an effective-bandwidth slider chart with DeepSeek's measured latencies and a laptop row; per-direction conventions; a correction ("7x PCIe" is two-way against two-way).
- s2 PCIe: generations table 3.0 to 7.0 (GB/s each way derived); P2P and GPUDirect RDMA; the Grace PCIe Gen5 limit; consumer cards (two RTX 5090s: 255 ms for 16.06 GB); closed encodings box.
- s3 NVLink and NVSwitch: the scale-up domain; Fig. 2 3D stage (an HGX H100: switch against MI300X mesh, NVLS); SemiAnalysis attribution; the NVLink generations table (V100 to Rubin, the two NVLink 6 figures); the NVL72 rack (9 switch trays, copper cartridge, 130 TB/s) with a photo; closed C2C/UALink and the Marvell-Lumentum deal (dated).
- s4 RDMA, InfiniBand, RoCE: TCP against RDMA stepper (register, QP, post, NIC moves data); IB credits against RoCE PFC/ECN/DCQCN (two-panel diagram); SHARP; an InfiniBand cable photo; closed blocks for EFA/SRD, Meta's Llama 3 RoCE without DCQCN, NIC and switch generations, UEC 1.0.
- s5 Topology: fat trees (k^2/2, k^3/4), full bisection and oversubscription, dragonflies (Kim et al. 2008), rails; a topology toggle (fat tree, torus, dragonfly with hop counts); a predict (83% of all-to-all bytes cross the spine); closed five-cluster table (Meta, Alibaba HPN, DeepSeek multi-plane, SuperPOD, Frontier); why oversubscribe (96.3% of jobs < 1K GPUs, $4.39k against $7.5k per endpoint, rail-only); the Fabric explorer widget (fluid model, 216 checked cases, PXN).
- s6 TPU pods: ICI, the torus, OCS (48 switches of 136 ports, 96 links per cube), a closed block on what OCS buys (twisted tori, <5% cost), Ironwood's pod, DCN and multislice; TPU v4 Figure 1.
- s7 Collectives: definitions of all-reduce, reduce-scatter, all-gather, all-to-all; Fig. 4 animation (ring, recursive doubling, halving-doubling, in-switch; 28.1 / 48.2 / 28.1 / 16.06 GB); the alpha-beta cost table (+ double binary tree); torus forms (closed, with the scaling book's worked example 378 against 680 us measured); a torus calculator; published nccl-tests against the model (rings 76 to 81%, NVLS 1.29x and 1.23x, not 1.75x); busbw; how NCCL picks (tree LL up to 96 KiB ...); LL/LL128/Simple; a laptop measurement (Gloo, 2/4/8 ranks, crossover 1 to 4 MiB); corrections to the old page.
- s8 All-to-all and MoE: dispatch/combine, PXN, fan-out limits; DeepSeek-V3 node-limited routing (4 nodes, 20 SMs), the 1:1 ratio checked (closed: 86,016 bytes, 1.72 us, 461 TFLOP/s = 23% of FP8 peak); NVL72 as the rack-scale answer.
- s9 Why the network picks your parallelism: link intensity I = F/beta (880 and 7,916 FLOP/byte); Fig. 5 3D stage (TP inside 16%, TP across 141%, PP 0.34%, DP about 4%, EP 1:1); a formula table per parallelism; Llama 3 and DeepSeek-V3 layouts; corrections; a link-intensity widget.
- s10 Check it yourself: nvidia-smi topo -m, nccl-tests, NCCL_DEBUG=INFO, profiling; common mistakes; 7 interview questions.
- Collective simulator tab: all-reduce, all-gather, all-to-all; five algorithms; 2 to 16 GPUs; any link and size; time and busbw curves (84 cases checked against Python).

### 2. Worth keeping
- The alpha-beta model with n_1/2 and the 64 KB predict (1.18x, recomputed: 3.48 against 4.11 us) is a perfect from-zero hook.
- The per-direction discipline and the "7x PCIe" correction.
- The PCIe table with the derivation formula; the 255 ms two-RTX-5090 example.
- Fig. 2 switch against mesh; NVL72 tray count and photo.
- The RDMA stepper and the credits-against-PFC diagram.
- Fat-tree counts, the 83% spine predict (105/127, recomputed), the Fabric explorer, and the five-cluster table with costs ($4.39k against $7.5k).
- The Fig. 4 all-reduce animation and cost table (recomputed: 28.1, 48.2, 16.06 GB; 57% of ring time) plus the Collective simulator: the best "internals" asset of the topic.
- Published nccl-tests against the model (NVLS 1.23 to 1.29x, not 1.75x), and busbw explained: strong judge-and-debug material.
- The laptop measurement (a real crossover, with honest departures). On this machine's GPU it could become a real NCCL or PCIe measurement.
- The DeepSeek 1:1 check (recomputed exactly) and link intensity: 880 and 7,916 FLOP/byte, DP break-even 5,277 tokens, TP 141% leading to 59% waiting (recomputed).
- s10 checklist (topo -m, nccl-tests, NCCL_DEBUG) and the interview set.

### 3. How it fails a newcomer
- The hero uses five concepts before defining any: "Tensor and expert parallelism live here", "NIC to a rail leaf switch", "often oversubscribed (1:7 between Meta's pods)". The terms list is below the hero.
- "You need the parent's roofline (the ridge point returns in section 9 as link intensity) and the parallelism forms from Data parallelism ... and Model parallelism": three pages of prerequisites, with pages.json listing only one.
- s4 is protocol jargon in a row: "queue pair", "rings a doorbell", "completion queue", "PFC, pause frames ... ECN marking ... DCQCN", "Go-Back-N", "congestion trees and head-of-line blocking". None is explained beyond a clause.
- s5's predict needs all-to-all, which is defined only in s7.
- s7's main line is formulas and a five-row table; the NCCL pick list ("tree with LL up to 96 KiB, tree with LL128 up to 12 MiB ...") names protocols defined only in a closed block. CollNet and PAT are never defined.
- s9's table: "16(t-1)/t . h bytes per token", "ratio = 2(t-1)I / (9h)", "T >= 2I/3 tokens" with no derivation in the main line.
- 13.9 min in closed blocks is a sign that much depth is hidden rather than taught; the five-cluster table is key design knowledge but sits closed.
- Oversubscription notation is confusing (see 4).

### 4. Errors and inconsistencies
- **Oversubscription notation mixes directions.** "1:7 (Meta) or 15:1 (Alibaba)" in one sentence; the glossary says "written 1:7 or 7:1"; the explorer uses "7:1 (like Llama 3's top layer)". Pick one convention.
- **DCN per chip:** "about 6.25 GB/s per chip (12.5 on v6e and TPU7x)". The scaling book now lists v5e at 3.125 GB/s. Minor.
- **Ironwood ICI** "9.6 Tb/s (1.2 TB/s) per chip" against 6 links x 180 GB/s = 1.08 TB/s from the per-link figure the page uses. Not reconciled.
- Ironwood 1.77 PB: the same GB/GiB issue as on the TPU page.
- The MI300X "448 GB/s total" each way is consistent internally, but conflicts in convention with the TPU page's "896 aggregate" (see page 1).
- TP ratio: the simplified formula gives 2 x 7 x 7,916 / (9 x 8,192) = 150%, against the 141% from real layer sizes. The page says the simplified result differs; fine, but a newcomer sees two numbers.
- Stale sibling times in Further reading: GPU architecture "34 min, plus 9" against the TPU page's "29, plus 8"; TPUs "32 min, plus 7" against the README's 37.7 + 6.5; Power "28 min, plus 3" against 27.9 + 2.9 (fine). The root is "28 min, plus 3" on all three; check it after the rebuild.
- "Topic: llm-training-and-post-training ... 32 min, plus 12": the course root just changed (2026-12-18 wiring pass); recheck.
- Recomputed and correct: PCIe rates, 255 ms, 62.5 ms and 0.56 s, n_1/2 1.5 MB and 315 KB, fat-tree counts, 83%, 0.178 s, 1:1 check, 880 and 7,916, 5,277, 131,072, 59%. Verified on the web: scaling book ICI per-link one-way 45 GB/s (v4, v5e) and 90 GB/s (v5p, v6e, TPU7x).

### 5. Overlap outside the topic
- ml_infra/cluster_anatomy s1 to s4 (PCIe tree and NUMA, scale-up domain, four networks, rack to cluster, which switches one message crosses): heavy overlap with Fig. 1, s2, s3 and s5. Proposal: the hardware course owns links, topologies and their numbers; cluster_anatomy keeps placement, the four networks and operations, and links here.
- ml_infra/launching_distributed_training (NVLS, busbw, rail mentions); cuda/streams_graphs_and_multi_gpu (busbw, NCCL as an API); LLM lesson 5 distributed_training (ring all-reduce, busbw) and lesson 6 model_parallelism (NVLink against IB, TP inside a node, 13 NVLink and 10 InfiniBand mentions). s9's per-parallelism traffic table overlaps lessons 5 and 6. Proposal: lessons 5/6 own what each parallelism sends; the hardware course owns what a link costs and the placement rule, and lessons link here.
- protocols/networking_foundations s14 (why clusters avoid TCP, NCCL socket fallback): linked, keep.
- jax_and_tpu/sharding_and_scale: the torus formulas were absorbed here; keep this as owner.
- The TPU page s4 duplicates s6 and s7 (see page 1).

### 6. Gaps a from-zero course needs
- Physical layer from zero: what a lane or SerDes is, signalling (NRZ against PAM4), copper reach against optics, transceivers, co-packaged optics. These are touched only in passing (encodings closed block, the Lumentum note).
- CXL and memory pooling; NVLink Fusion; scale-up against scale-out cost per GB/s.
- Debugging: NCCL hangs and timeouts, link flaps, congestion symptoms in a trace. Today mostly one paragraph plus fault_tolerance.
- A real GPU measurement (Local + GPU): host-to-device PCIe bandwidth with pinned against pageable memory, and alpha/beta fitted on the real bus. That would replace or complement the laptop Gloo run.
- Frontend and storage networks (cluster_anatomy has them; the course should at least name them).
- Ethernet and IP basics are assumed (owned by networking_foundations; it should be a stated prereq).

### 7. Links in, prereqs
32 pages link to it: the hardware root and 5 siblings; protocols root and networking_foundations; llm_architecture mixture_of_experts; llm_landscape root; LLM training distributed_training (lesson 5) and model_parallelism (lesson 6); cuda memory_hierarchy and streams_graphs_and_multi_gpu; inference root, distributed_and_disaggregated_serving and local_and_on_device_inference; jax_and_tpu root, sharding_and_scale and tpu_programming_and_performance; ml_infra root, cluster_anatomy, kubernetes_for_ml, launching_distributed_training, slurm and storage_and_data_movement; pytorch root and distributed_pytorch; whats_new end_to_end_4bit_training, llama_3_herd, megatron_lm and zero. This is the most linked page of the three: titles and anchors must survive the rebuild (redirect or keep the id). pages.json prereqs: [3c65c17b0d0d8103a916c4824abbd82e] (Data parallelism and sharding).

---------------------------------------------------------------------
## Page 3: Power, cooling and reliability (id 3f05c17b0d0d8143851cfc3ae14c3c22)

### 1. Contents
Reading 27.9 min core + 2.9 min closed; Further reading 2.7. Tabs: Reading, Further reading. Ledger: 275 units (core 200, depth 34, fat 35, owned 1, volatile 5). The README says 270.

- The idea: every watt is delivered and removed as heat; lockstep multiplies swings and failures. Fig. 1 3D stage (1 GW grid to one GPU: PUE 1.2 gives 167 MW overhead and 833 MW to servers; a 120 kW NVL72 rack; 72 x 1,200 W = 86.4 kW, 72%; 6,944 racks, about 500k GPUs). 6 terms, six summary cards.
- s1 Watts per chip: CV^2f and leakage, data movement energy (640 pJ against 3.7 pJ), TDP and DVFS, nvidia-smi -pl, Llama 3's diurnal 1 to 2%; a predict (B300 0.56 against H100 0.71 pJ per FLOP); a chart of watts and pJ/FLOP by generation.
- s2 Rack to site: DGX H100 10.2 kW (GPUs 55%), NVL72 120 kW with power shelves, Meta Prometheus at >170 kW per rack; 54 V against 800 V DC (18,519 A against 1,250 A); NVL72 photo; PUE and accelerators per site formulas; Google 1.09 against survey 1.54; electricity per GPU-hour ($0.15, 3.7% of rent; 1 GW-year 8.77 TWh is about $0.86B); grid waits (Microsoft/Nscale); closed dated siting news; the gigawatt planner widget.
- s3 Cooling: Q = m cp dT; water 3,464x air per litre; the DGX H100 airflow check (16.2 C); Fig. 2 3D stage (a 1.88 m cube of air per second against a 14 cm cube of water); cooling calculator with presets; air, direct-to-chip, immersion (Microsoft two-phase); water use (0.26 mL per Gemini prompt); hall and immersion photos.
- s4 Power swings: lockstep compute against all-reduce; Meta's "tens of megawatts", Choukse et al. 0.2 to 3 Hz; an animated trace (16,384 GPUs at 1,200 W, 16.7 MW swings; 90% floor gives 2 MW dips); three fixes (Firefly filler <5%, GB200/GB300 floor 10.5% energy, 65 J/GPU capacitors = 46 ms).
- s5 What fails: MTBF_job = 1/(N r); Fig. 3 3D stage (2,048 servers, Young 48.1 min, a day with 8 failures, 16.5 h against 11.7 h); three published rates and a log-log chart (Llama 3 3.79, Meta RSC 6.50 and 2.34 per 1,000 node-days); Table 5 coloured by hardware part (GPU 64.0% by count, HBM 1 per 33.6 GPU-years); a closed Table 5 correction (35.3% not 30.1%); ECC, row remapping, Xid, lemon nodes; a fault-escalation diagram.
- s6 Checkpoint interval: waste formula, Young and Daly, the exact Poisson formula; a day-replay simulator widget; a predict at 131,072 GPUs (exact 26.6% against first-order -6.2%); a curve with Monte Carlo; closed reproduction of Aupy et al. Table 2 (40 periods within 0.12%).
- s7 Silent data corruption: Meta and Google fleet studies (CPUs), Gemini "every week or two", Llama 3's 6 SDCs; links to fault tolerance s7.
- s8 Energy per token: four bars (1.72, 4.19, 4.98, 10.9 J per training token for Llama 3.1 405B); Gemini 0.24 Wh median prompt, 0.10 active-only, 33x fall.
- Mistakes (3) and interview rehearsal (6 worked answers); Further reading.

### 2. Worth keeping
- Nearly every number is sourced and derived with the formula shown, and I recomputed all of these: 167/833 MW, 86.4 kW, 6,944 racks, 18,519 A and 1,250 A, $0.149 per GPU-hour, $0.86B, the 3,464 ratio, 6.63 m3/s = 14,050 CFM, 172 L/min, 16.2 C, 19.7 / 2.9 / 16.7 / 17.7 MW, 46 ms, 3.09 h and 264 days, 5.8 years, 30.4 min at 100k GPUs, 33.7 GPU-years, Young 48.1 min, the 32,768-GPU answer 21.3 min, 65,000 GPUs per 100 MW, 2.43e15 FLOPs per token, 1.72 / 4.98 / 10.9 J.
- Q = m cp dT with the two-cube visual: the best from-zero physics in the topic.
- The failure-multiplication argument (one HBM interruption per 33.6 GPU-years, yet a job stop every 3.1 h) with Fig. 3 and the MTBF chart.
- Young/Daly with the exact formula, the Monte Carlo, and the predict on where first order breaks. The checkpoint simulator is a strong lab.
- The fault escalation (ECC, row remap, Xid, replacement) and SDC as "the failure with no error": strong for judge and debug and for interviews.
- Energy per token with the widening boundary (1.72 to 10.9 J); Gemini 0.24 against 0.10 Wh.
- The interview set (six worked answers) is good as is.

### 3. How it fails a newcomer
- The most approachable of the three, but it assumes training concepts: "all-reduce", "synchronous data-parallel", "MFU", "checkpoint ... model and optimiser state", "goodput" (deferred to another page), "collective". "You need" points to an LLM training lesson, not to anything in the hardware course.
- The hero step list stacks facility terms in one breath: "substation ... switchgear and uninterruptible power supplies ... power shelves ... busbar ... CDU". Busbar, switchgear and N+N redundancy are not in the term list.
- s6 main line has three formulas (waste, Young and Daly, exact Poisson with exponentials) in quick succession; the exact formula's time_final is not explained beyond "quoted by Aupy".
- s1 opens with CV^2f and leakage in one sentence; voltage-frequency scaling is the core of DVFS and power caps and deserves a visual (a V-f curve) rather than a clause.
- The units CFM, m3/s and L/min are mixed (justified by sources, but heavy).

### 4. Errors and inconsistencies
- **B300 pJ/FLOP pairing.** The predict uses 1,400 W against 2,500 TF dense BF16 (the GB300 per-GPU figure) = 0.56 pJ. The planner's own note lists "HGX B200 and B300 2,250" TF. With 2,250, B300 at 1,400 W is 0.62 pJ, 12% less than the H100, not 21%. And 1,400 W is the GB300 (NVL72) power; HGX B300 parts run lower. Pair power and peak from the same SKU.
- **Power-swing trace** mixes Llama 3's 16,384 GPUs (H100, 700 W) with Blackwell's 1,200 W. It is labelled illustrative, but the newcomer reads "Llama 3's cluster swung 16.7 MW". Use one system.
- Llama 3 Table 5: the page's own correction (148/419 = 35.3%) is right; keep it.
- Energy per token cites "model card" via the Llama-3.1-8B URL for the 405B's 30.84M GPU-hours (the card covers all three sizes; fine, but say so).
- Stale sibling times: TPUs "40 min, plus 8" (README 37.7 + 6.5; Interconnects' tab says 32 + 7); GPU architecture "34, plus 9"; "Fault tolerance at scale 35 min" against the TPU page's "41 min"; "LLM training: the whole pipeline 22 min, plus 22" (a new page from today's wiring; recheck).
- The "Who owns what" sentence points to "section 7 of Topic: hardware" for the scale ladder and the root's "section 8" for tokens per megawatt. The root is being rebuilt, so these section numbers will break.
- Volatile: MI455X "2,500 W max TBP and 5 PF BF16" (not verified), Prometheus at >170 kW and 85% goodput (vendor, Oct 2026), Nov 2026 ballot and generator reports (dated, closed). Fine as dated, but they belong in news, not a course main line.
- README ledger count (270) is stale against the file (275).

### 5. Overlap outside the topic
- ml_infra/fault_tolerance_at_scale: s1 "What fails, and how often" (eleven failure tables), s4 checkpointing, s5 recovery, s7 SDC measured, s9 goodput. This page's s5 to s7 overlap. The split today is sensible (physics and interval math here, software and recovery there); keep it, but the course lesson should not re-teach failure tables. Young appears on both pages: one owner (here), and fault tolerance links.
- ml_infra/observability_and_cost: Xid, row remap, PUE, the cost of a GPU-hour (s10). Overlaps s2's $0.15 per GPU-hour and s5's fault reporting. Proposal: observability owns counters and alerts; hardware owns what the hardware event means.
- ml_infra/cluster_anatomy s6 "Power and cooling: the limit that shapes the rest": direct duplicate of s2 and s3 at lower depth; should link here.
- operating_systems/virtualization_and_gpu_driver_stack (Xid, the driver, GPU reset): linked, fine.
- whats_new/papers/llama_3_herd (Table 5 replay) and the_whole_pipeline "Running the job": linked, fine.
- inference root: energy per token from the serving side.

### 6. Gaps a from-zero course needs
- A local GPU measurement, approved and cheap: nvidia-smi power and clock under a sustained matmul; a power-cap sweep (nvidia-smi -pl) giving throughput against watts (the efficiency knee); thermal throttling seen live; J per FLOP measured against the datasheet. Today no number on the page is measured here.
- The voltage-frequency curve and why power caps cost less throughput than watts (needed for "judge and debug").
- Reliability of non-GPU parts in numbers (optics and link flaps, NICs, PSUs), which Kokolis names only in a sentence.
- Data-centre capex per MW and time to power (the binding constraint is stated, not quantified).
- Inference-cluster power profiles (no lockstep, different swings) and heat reuse.

### 7. Links in, prereqs
18 pages link to it: hardware root and 5 siblings; operating_systems storage_and_file_systems; LLM training root and the_whole_pipeline; cuda streams_graphs_and_multi_gpu; jax_and_tpu training_stack; ml_infra root, cluster_anatomy, fault_tolerance_at_scale, observability_and_cost, slurm and storage_and_data_movement; whats_new llama_3_herd. pages.json prereqs: [3c65c17b0d0d8103a916c4824abbd82e] (Data parallelism and sharding).

---------------------------------------------------------------------
## Cross-page notes for the course plan
- Conventions to fix course-wide: per direction against two-way (AMD links), GB against GiB (Ironwood), oversubscription notation, and pairing power with peak from the same SKU.
- The TPU pod is taught twice (TPU s4 and Interconnects s6 and s7). Give it one lesson.
- The three pages lean on training concepts (all-reduce, DP/TP/PP/EP, MFU, checkpoint) that a from-zero hardware course must either teach in a light lesson or state as a prerequisite (LLM training lessons 5 and 6).
- Every sibling-time quote is stale; run check_times --fix after the rebuild.
- Labs to carry over: the systolic simulator and shapes card, slice builder, Fabric explorer, Collective simulator and Fig. 4, link-intensity widget, gigawatt planner, cooling calculator, checkpoint day simulator and curve. All have Python references and checks.
- Measured evidence is almost absent (only the laptop Gloo run). With the local GPU approved, the obvious new runs are: matmul shape and padding sweeps, PCIe host-to-device bandwidth and alpha/beta, and power, clock and cap sweeps.
