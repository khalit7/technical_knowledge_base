# The running world of the hardware course: the bench

Every lesson author reads this first. The course plan is [../course.md](../course.md); this folder holds the world's spec, the measurement harness every lesson's scripts import, the canonical run files, the canonical numbers and the figure code every lesson reuses.

## The story
**One token's trip: follow one step of a language model from a single multiply-add up to a data centre.** The token is one decode step of a guest model on this machine; each lesson zooms out one rung and each new idea arrives as the answer to a measured puzzle on the same step. The first puzzle (lesson 0): one decode step of Qwen2.5-0.5B-Instruct takes 5.8 ms here (eager), yet reading its weights once from memory would take 0.59 ms and the arithmetic far less. Where does the rest go?

**The zoom ladder** (`world_draw.js` `zoomLadder`; lesson 0 draws it, every lesson's summary lights its rung):

| Rung | What it is on the bench | Lessons |
|---|---|---|
| 1. Multiply-add | a x b + c in one instruction: 2 FLOPs per lane per clock | 1, 5 |
| 2. Streaming multiprocessor (SM) | 128 fp32 lanes, 4 tensor cores, 256 KiB registers, 128 KiB L1/shared | 2 |
| 3. GPU memory | 96 MiB L2 on the chip, 32 GiB GDDR7 on a 512-bit bus beside it | 3, 4 |
| 4. The whole GPU | 170 SMs: one RTX 5090 at up to 600 W | 2, 4, 5, 6, 7 |
| 5. The node | two GPUs on PCIe 5.0 x8 each, through the CPU; an HGX H100 server for comparison | 8 |
| 6. The cluster | published only: Llama 3 405B's 16,384 H100s, a GB200 NVL72 rack, TPU pods | 9, 10 |
| 7. The data centre | published only: power, cooling, failures | 11, 12 |

The three demands the course converges on (end of lesson 4, owned by the synthesis page): **compute, memory traffic, communication, all paid for in power.**

## Names (they must not read as notation)
Standard symbols in this subject, kept free: **M, N, K** (matmul dimensions: an M x K matrix times a K x N matrix), **B** (batch), **b** and **B** for bits and bytes in units only, **n** (message size or matrix size), **p** (ranks), **t** and **T** (time; T also temperature), **f** (clock frequency), **V** (voltage), **C** (capacitance in P = C V^2 f), **P** (power), **E** (energy), **I** (arithmetic intensity, FLOPs per byte), **pi** and **beta** (the roofline's peak compute and peak bandwidth in Williams et al.), **alpha** and **beta** (latency and inverse bandwidth in the alpha-beta model; say which beta), **L** (latency or layers: say which), **d** (model width), **H** (heads), **S** (sequence length).

So:
- The machine is **the bench**; the two cards are **GPU 0** and **GPU 1** (never "card A", "G0"). All single-GPU numbers are GPU 0's.
- The guest models go by their names: **Qwen2.5-0.5B-Instruct** (short: "the 0.5B guest") and **Qwen2.5-7B-Instruct** ("the 7B guest"). **robin** and **heron** keep their LLM-course bird names and appear only for continuity.
- The unit of work is **the 8192 matmul** (8192 x 8192 x 8192, bf16). Shapes are written "8192 x 8192", never "N=8192".
- The roofline's input sizes are "1 row", "128 rows" (rows of the input matrix), never "M=128" in labels; prose may then say "M, the number of rows".
- Batch sizes are "batch 64", not "B=64".
- Destination systems by their product names (H100 SXM, HGX H100, B200, GB200 NVL72, MI300X, MI355X, TPU v5p, Ironwood, Rubin), each number with its date.
- Each page says once which letters are names and which are variables.

## The bench
| Spec | Value | Source |
|---|---|---|
| GPUs | 2 x NVIDIA GeForce RTX 5090 (GB202, Blackwell, compute capability 12.0, sm_120) | `nvidia-smi`, torch device properties |
| SMs, lanes, tensor cores | 170 SMs x 128 fp32 lanes = 21,760; 4 tensor cores per SM = 680 (5th generation) | whitepaper Table 3; torch `multi_processor_count` = 170 |
| Clock | datasheet boost 2,407 MHz; NVML max 3,105 MHz; measured under load 1.99 to 2.96 GHz (medians over timed windows: 1,987 MHz for a short fp8 run to 2,962 MHz; single samples down to 1,965), set by the power cap | whitepaper; NVML; runs |
| L1 / shared, registers | 128 KiB and 256 KiB per SM | whitepaper |
| L2 | 96 MiB (the whitepaper's "96 MB" and "98,304 KB" are binary: 98,304 KiB = 96 MiB; the full GB202 has 128 MiB) | whitepaper; torch `L2_cache_size` = 100,663,296 bytes |
| DRAM | 32 GiB GDDR7 (NVIDIA's label "32 GB" is binary, like its "96 MB" L2: 34.36 GB in decimal bytes; NVML reports 32,607 MiB, torch 33,671,348,224 bytes = 31.4 GiB usable), 512-bit bus, 28 Gbit/s per pin: 1,792 GB/s (decimal) | whitepaper; `nvidia-smi`; torch |
| Datasheet dense peaks at 2,407 MHz | fp32 104.8; tf32 104.8; bf16 and fp16 with FP32 accumulate 209.5; fp16 with FP16 accumulate 419; fp8 419 with FP32 accumulate, 838 with FP16; int8 838 TOPS; fp4 1,676 (sparse = 2x) | whitepaper Appendix A, Table 3 |
| Power | GPU 0 limit 600 W, GPU 1 575 W (board defaults; both accept 400 to 600 W; changing it needs root, so no power sweeps); datasheet TGP 575 W | NVML |
| Links | each GPU on PCIe Gen 5 at **x8** (the card is x16; the board splits lanes), through the CPU's host bridge (topology PHB); **no NVLink, no peer-to-peer** (`can_device_access_peer` False both ways; NCCL: "P2P is disabled", uses SHM) | NVML under load; torch; NCCL log |
| CPU | AMD Ryzen 9 9950X, 16 cores / 32 threads on two 8-core dies, up to 5.75 GHz, AVX-512 (two 512-bit FMA pipes per core: 64 fp32 FLOPs per clock), one NUMA node, 60 GiB RAM | lscpu; AMD |
| Software | driver 590.48.01 (CUDA 13.1 driver), torch 2.15.0+cu132, triton 3.9.0, transformers 5.27.1, NCCL 2.30.7, nvidia-ml-py 13.620.70 | run environments |
| Not available | hardware counters (Nsight Compute needs admin: `RmProfilingAdminOnly=1`, and the installed ncu is from 2021), clock or power-limit changes (root), nvcc for sm_120 (system nvcc is 11.5). Khalid chose timings only (2026-12-18). Kernels are written in Triton; profiles come from the PyTorch profiler (names and times, no counters). | |

**Units.** Capacities in binary units (KiB, MiB, GiB = 2^10, 2^20, 2^30 bytes); bandwidths, rates and byte counts of traffic in decimal (GB/s = 1e9 bytes per second, a step's "14.15 GB" = 14.15e9 bytes). NVIDIA's capacity labels ("96 MB" L2, "32 GB" memory) are binary: write 96 MiB and 32 GiB, and say "NVIDIA: 32 GB" when quoting the label.

The whitepaper: *NVIDIA RTX Blackwell GPU Architecture*, Appendix A; PDF at `~/kb_data/hardware/dl/rtx_blackwell_whitepaper.pdf`, sha256 `906ff2a409d7a7e4cbc56f5d3a179d574120d19aaba99520670e1a0c064595fa` (from images.nvidia.com), text extract beside it.

## The workloads
- **The unit of work: the 8192 matmul.** bf16, 8192 x 8192 x 8192, 1.1 TFLOP (2 x 8192^3), torch `a @ b` (cuBLAS). Smaller shapes for size sweeps; the roofline's (rows x 8192) @ (8192 x 8192) family, whose 128 MiB weight is larger than L2.
- **The token: one decode step of Qwen2.5-0.5B-Instruct** (https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct, revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0; in `~/.cache/huggingface`; `model.safetensors` sha256 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`). 494,032,768 parameters (tied embeddings counted once), 988,065,536 bytes in bf16, 24 layers, width 896, 14 heads with 2 key-value heads of 64, vocabulary 151,936; KV cache 12,288 bytes per token. The canonical step (`token_lib.Step`): batch of sequences, each with a 128-token random prompt prefilled into a **static** KV cache of 160 positions; the step feeds one token per sequence at position 128 and returns its logits; re-running rewrites the same slot (a fused kernel winds transformers' per-layer counters back), so every call does identical work. Run three ways: eager, replayed as one CUDA graph, and (`token_lib.DefaultStep`) transformers' default DynamicCache eager (the probe's original "6 ms" step).
- **The big guest: Qwen2.5-7B-Instruct** (https://huggingface.co/Qwen/Qwen2.5-7B-Instruct, revision `a09a35458c702b33eeacc393d103063234e8bc28`, Apache-2.0; 15,242,807,270 bytes of files; shard sha256s in the HF cache's blob names: `a1333e62...`, `f5d25a27...`, `8efdec4c...`, `1a72d403...`), where a cleanly memory-bound step is needed: a decode step reads 14.15 GB of weights (all 15.23 GB except the input embedding table, which is **not tied** to the output layer, `tie_word_embeddings: false`, so a step looks up only one 7,168-byte row of it per sequence) in about 8.4 ms, far above any launch overhead. The 0.5B guest ties its table to the output layer, so its step reads every weight byte once.
- **robin** (27M, the LLM course's model; `../../../models_and_training/topic_llm_training_and_post_training/src/world/`) only for continuity: its 52 MiB of weights fit inside the 96 MiB L2, so it cannot show a DRAM-bound step here.
- **Prefill**: the same 128-token prompt for batch 1, 8 and 64, logits for the last position only (what a server computes).

## The measurement protocol
Every GPU number in the course is taken this way (`bench.py`), and a lesson that measures something new follows it too:
1. **One GPU job at a time, under the bench lock**: every GPU command runs through `sh gpu.sh <owner> <command>` (owner `hw-world` for this folder; lessons use their own), which acquires the `bench` lock (`.claude/skills/explainer-page/scripts/lock.sh`, folder `$KB_SCRATCH/locks` or `/tmp/kb_locks`), touches it every 5 minutes and releases it at the end; `bench.require_lock()` refuses to run without it. Scripts first check that no one else uses the GPU (`bench.gpu_ready`).
2. **GPU 0 only** for single-GPU numbers (its 600 W board), `CUDA_DEVICE_ORDER=PCI_BUS_ID` so indices match `nvidia-smi`. CPU threads capped at 8, `nice -n 15`.
3. **Spin up, warm up, then repeat**: `bench.spin_up()` (1.5 s of matmuls so clocks leave idle), then for each measurement 3 warm-up calls, a calibration call, and **5 repeats**, each a loop of calls lasting about 0.1 to 0.3 s between two CUDA events. Reported: the **median** time per call and the **spread** ((max - min) / median); FLOP/s and bytes/s from the median.
4. **Clock and power beside every timing**: an NVML thread samples the SM clock, memory clock, board power reading, temperature and throttle reasons every 20 ms (50 ms in the power script); each measurement stores the median clock and power over exactly its timed window, and the energy from NVML's energy counter read **only at the window's two ends**: on this board, reading the counter often makes it under-count (under a steady 600 W load it averages 590 to 612 W when read only at the ends, 506 W when also polled every 50 ms, 326 W every 20 ms, 83 W every 1 ms; probe of 2026-12-18), so the sampling thread never reads it. The power reading lags by about a second, so in a window under 1 s it still shows the previous run (a 4.4 us matmul once read 566 W): such windows report the energy counter's average instead (it steps about every 0.1 s, so good to roughly 10 to 20% from 0.3 s), and windows under 0.2 s report no power. Each row's `telemetry.power_source` says which (`power reading`, `energy counter`, `none (window too short)`; the sampled value stays in `power_w_sampled`). Runs taken before this rule (matmul, fp8, memory, roofline, launch, power, transfer, nccl of 2026-12-18 morning) get the same treatment in `build_numbers.py`, marked `energy counter, polled every 20 ms in this run: a lower bound`. For watts, prefer the sustained runs in `power.json`.
5. **Peaks are corrected for the clock**: a datasheet peak is quoted at its 2,407 MHz boost; the fair comparison is peak x measured clock / 2,407. **Per-clock rates (multiply-adds per SM per clock, fraction of a row at the clock) come only from sustained windows of about 4 s**: under the power cap a short window's median NVML clock reading differs from the sustained clock by hundreds of MHz (the world's 1.3 s fp8 run against lesson 5's 4 s windows: fp16 with FP16 accumulate 2,595 against 1,972 MHz, fp8 2,205 against 2,437), which moves a per-clock fraction by up to a third. The rows: 838 TFLOP/s at 2,407 MHz is 1,024 multiply-adds per SM per clock, 419 is 512, 209.5 is 256.
6. **Labels**: measured numbers are "measured on the bench (GPU 0, RTX 5090), rough" with clock and power; calculated numbers say how; published numbers carry their source and date. Every page states what transfers to a datacenter GPU (ratios, shapes, which wall you hit) and what does not (absolute speed, the PCIe links).
7. **Controls the probe found necessary**: read loads marked `.cg` so a working-set sweep measures L2, not L1; exactly one resident wave of programs so the L2 cliff sits at the L2's size; a flushed L2 and one warm lap before a pointer chase; profile kernels rather than divide bytes by wall time (a small model's eager step is launch-bound, not memory-bound).

## The canonical numbers
Quote from `numbers.json` (written by `build_numbers.py`; every measured entry has its run file, median SM clock, median power and spread); this section is for finding them. All measured on GPU 0, rough, 5 repeats, 2026-12-18.

**Compute** (`matmul`, `fp8`, `cpu`; runs/matmul.json, fp8.json, cpu.json)
| Format (8192 matmul) | Measured | At | Datasheet dense at that clock | Fraction |
|---|---|---|---|---|
| fp32, lanes only | 66.5 TFLOP/s | 2,250 MHz, 596 W | 98 | 0.68 |
| tf32 | 114.5 | 2,887 MHz, 606 W | 126 | 0.91 |
| **bf16 (FP32 accumulate)** | **220.7** | **2,647 MHz, 602 W** | 230 | **0.96** |
| fp16 (FP32 accumulate) | 216.2 | 2,692 MHz, 600 W | 234 | 0.92 |
| fp16 with FP16 accumulate | 318.1 | 2,182 MHz, 559 W | 380 | 0.84 (0.92 per clock over 4 s) |
| fp8 e4m3 (`_scaled_mm`, bf16 out) | 586.5 | 2,505 MHz, 599 W | 436 (FP32-acc row) / 872 (FP16-acc row) | 1.34 / 0.67 (1.37 / 0.69 per clock over 4 s) |
| int8 (`_int_mm`) | 628.5 TOPS | 2,767 MHz, 600 W | 963 | 0.65 |
- The unit of work: the 8192 bf16 matmul takes **4.98 ms** (1.1 TFLOP) at 2,647 MHz and 602 W. The probe's "4.6 ms" was a single cooler run: quote 5.0.
- Small matmuls are overhead: at 256 every format runs 4 to 8 TFLOP/s (a call of a few microseconds). bf16 reaches 150 at 1024, 178 at 2048, 215 at 4096.
- Size and alignment (`matmul.bf16_fine_3840_4352`): multiples of 16 from 3840 to 4352 stay within 203 to 222 TFLOP/s; sizes that are not a multiple of 8 (4095, 4097, 4099, 4101, 4105, 4113) drop to **about 110**, half speed: they lose the aligned kernels. A cleaner lesson-2 demo than tile quantisation, which cuBLAS mostly hides.
- Clocks: the card runs 1.99 to 2.96 GHz (window medians; sustained large matmuls 2.18 to 2.65 GHz), above the 2,407 MHz datasheet boost whenever the 600 W cap allows; large dense matmuls hit the cap (throttle reason `sw_power_cap`). Hence "measured beats datasheet" for bf16 at small and medium sizes: compare against the clock-corrected peak.
- **The fp8 puzzle** (`fp8.answer`, `fp8.sustained_per_clock`): `torch._scaled_mm` calls cuBLAS `nvjet_sm120_qqtst_...` and accumulates in **FP32**: 448 x 448 products summed over 64 terms come out exact (12,845,056; an FP16 accumulator would overflow at 65,504), and 2^16 + 2^-7 survives, which needs FP32's 23 fraction bits; the kernel name's letters read A, B, C, compute, D = e4m3, e4m3, bf16, **fp32**, bf16 (letter code inferred from the names; the numerics confirm it). Yet it runs above the whitepaper's "FP8 with FP32 accumulate" row: 702 multiply-adds per SM per clock over 4 s, **1.37 times** that row's 512 (1.32 to 1.51 in this folder's short windows). So that row does not bind on this card, driver and cuBLAS; why is not known. It reaches **69% of the full-rate 838 row** (1,024 per SM per clock), and **the power cap is not the reason**: lesson 5 measured the same 702 per clock at 600 W capped (2,437 MHz) and on all-zero data at 495 W with no throttling (2,917 MHz) (`../../number_formats_in_silicon/src/runs/l5_formats.json`, `l5_zeros.json`); the cause of the 69% is unknown (no hardware counters here). MXFP8 through CUTLASS's block-scaled kernel reaches 89% of the 838 row (lesson 5). FP16 with FP16 accumulate runs at **92%** of its 419 row per clock over 4 s; the earlier "70%" came from a short window's clock reading (2,595 MHz against a sustained 1,972). The FLOP count (2 n^3) is the same for every format. The half-rate GeForce restriction is real for FP16/BF16 with FP32 accumulate: bf16 never exceeds its 209.5 row at the clock (96% per clock over 4 s). bf16 and fp16 run Ampere-era CUTLASS kernels (`cutlass_80_tensorop_bf16_s16816gemm`: mma.sync 16 x 8 x 16, FP32 accumulate), fp16 with FP16 accumulate `h16816gemm`. Teach: "the datasheet's FP8 FP32-accumulate row understates this card in practice; this kernel path does 69% of the full fp8 rate per clock, capped or not, for reasons the bench cannot see".
- **CPU** (`cpu`): the same fp32 matmul on the 9950X with numpy's OpenBLAS: **297 GFLOP/s on one core** (5.15 GHz, 57.6 FLOPs per clock of the 64 peak), **2,121 GFLOP/s on 8 cores** (4.90 GHz; threads pinned one per physical core, capped at 8 by the safety rules); 16 cores calculated at about 4.2 TFLOP/s (not measured). torch's MKL gets half (1,064 GFLOP/s on 8 cores, 26 FLOPs per clock: a slower path on AMD); bf16 through oneDNN's AVX-512 BF16 4,493 GFLOP/s on 8 cores. GPU bf16 against CPU fp32 on 8 cores: **104x** (calculated).

**Memory** (`memory`; runs/memory.json)
- DRAM: read (`x.sum()` over 4 GiB) **1,684 GB/s** (94% of 1,792), copy (read + write counted) 1,531 GB/s, at about 2.9 GHz and 400 W.
- Working-set sweep: **L2 plateau 7,122 GB/s** (8 to 88 MiB), full speed up to 96 MiB, 6.1 TB/s at 104 MiB, half speed crossed at 112 MiB, DRAM plateau 1,701 GB/s from 256 MiB: **L2 is 4.2x DRAM**, and the cliff sits at the datasheet's 96 MiB. At 1 MiB the sweep reads only 4.9 TB/s (too little work per program).
- Latency of one dependent load: **L1 17.0 ns (50 cycles)** up to 64 KiB, **L2 128 ns (378 cycles)** from 256 KiB to 48 MiB, a transition from 64 to 112 MiB, **DRAM 323 ns (955 cycles)** from 128 MiB, at 2.95 GHz. (96 KiB reads 67 ns: L1 plus shared memory is 128 KiB per SM, part of it taken.)

**The roofline** (`roofline`; runs/roofline.json)
- bf16 tensor cores: compute roof **220.7 TFLOP/s** (the 8192 matmul), memory roof **1,684 GB/s** (the DRAM read), **ridge 131 FLOPs per byte** (220.7 TFLOP/s / 1,684 GB/s; the datasheet's 209.5 / 1,792 gives 117). An alternative, quoted only with its label (`roofline.tensor_bf16.alternative_matmul_low_intensity`): the rows sweep's own best point 219.1 TFLOP/s over the matmul family's median achieved bandwidth at low intensity, 1,470 GB/s, gives 149; that bandwidth is dragged down by the slow 16-row kernel, so it is not the memory roof. 75% of the roof first reached at **128 rows**. 1 row (one token through an 8192 x 8192 layer): 1.6 TFLOP/s, 84 us, reading the 128 MiB weight at 1,601 GB/s (95% of the memory roof); from 1 to 128 rows the call takes **84 to 102 us**: 128 rows cost about what 1 costs (cuBLAS picks a slow kernel at 16 rows: 185 us). Every measured point sits under the canonical roofs (`check_world.py`).
- fp32 lanes (Triton, k multiply-adds per element): memory roof 1,524 GB/s, compute roof **109 TFLOP/s**, ridge 72 FLOPs per byte.
- Launch overhead (`launch`): an eager PyTorch launch costs **2.63 us** of wall time per tiny kernel; the same kernels replayed in a CUDA graph 0.87 us each; the tiny kernel itself 0.96 us of GPU time.

**The token** (`token_qwen0_5b`; runs/token_qwen0.5b.json, floor from memory.json)
| Batch 1 decode step | ms | What it is |
|---|---|---|
| memory floor | **0.59** | (988 MB of weights + 1.97 MB of cache) / 1,684 GB/s (calculated; the embedding table is tied to the output layer, which reads all of it once, so every weight byte counts) |
| kernel time | **2.47** | 1,205 kernels summed (profiler, eager step): matmul 1.11, elementwise and norms 0.78, attention 0.31, copies 0.27; the same kernels in the graph sum to 2.39 |
| CUDA graph | **2.40** | the whole step replayed as one graph: 416 tokens/s |
| eager (static cache) | **5.77** | the same step launched op by op from Python |
| eager (transformers' default cache) | **4.80** | 981 kernels; faster eager than the static cache (fewer launches) |
- Measured at about 2.95 GHz and 190 W (the step is far from the power cap). The eager step is **launch-bound**, the graphed step bound by its 1,205 small kernels (2.40 ms against their summed 2.39); only the floor is set by DRAM. Bytes / wall time (176 GB/s) would misread it as memory-bound.
- Batch: the graphed step takes 2.40 to 2.86 ms from batch 1 to 64 (eager 5.8 to 6.2 ms), so tokens per second grow almost with the batch: **416 at batch 1, 22,670 at batch 64** (graph; power.json's 8 s runs agree: 416 and 22,550). The floor rises only from 0.59 to 0.66 ms (the cache grows).
- Prefill of 128 tokens: batch 1 5.0 ms (25,470 tokens/s, launch-bound), batch 8 7.8 ms, batch 64 41.5 ms (**197,500 tokens/s, about 142 TFLOP/s** of matmul).
- **Two measurement traps found here** (2026-12-18; `m_token.py`): (1) running the PyTorch profiler leaves eager (CPU-launched) work slower for the rest of the process: eager batch 2 to 64 read 7.5 to 7.9 ms and the batch-1 prefill 6.4 ms when timed after a profile, 5.7 to 6.2 and 4.9 to 5.0 ms before; the graphed step and the 7B guest are unaffected. So `m_token.py` times everything first and profiles in a second pass. (2) A freshly captured CUDA graph replays slower for its first 0.5 to 7 s (0.5B batch 1: 2.52 against 2.40 ms; batch 64: 3.25 against 2.83; the 7B 1.5 to 4%), then settles and stays; clocks, power and the kernels' own times are unchanged and the cause is not known. So each graph is replayed until it settles (`settle_graph`) before it is timed. Old runs that profiled first or timed a new graph at once read 2.55 ms. The control (`--old-order`) reproduces the old numbers in the same session.

**The big guest** (`token_qwen7b`; runs/token_qwen7b.json): Qwen2.5-7B-Instruct, 15.23 GB of bf16 weights (15.24 GB of files), 14.15 GB of them read per decode step (the input table is untied).
| Batch 1 decode step | ms |
|---|---|
| memory floor (14.15 GB / 1,684 GB/s, calculated: 14.14 GB of multiplied weights, one 7 KB row of the untied input table, 9.2 MB of cache) | **8.40** |
| kernel time (1,401 kernels; matmul 9.04 of it) | **10.84** |
| CUDA graph | **10.78** |
| eager (static cache) | **12.32** |
| eager (default cache) | 11.69 |
- At 2.94 GHz and about 400 W. Here the step **is memory-bound**: the graphed step runs at **78% of the floor's bandwidth** (8.40 / 10.78 ms; `floor_over_graph`) and its matmuls read their 14.14 GB of weights at about **1,565 GB/s** (14.14 GB / 9.04 ms of matmul kernels, calculated; `matmul_weight_read_gbps`), 93% of the DRAM read speed; launch overhead is only 1.5 ms of 12.3. The contrast with the 0.5B guest (24% of its floor's bandwidth, graphed) is lesson 4's point. Earlier versions counted the whole untied input table (1.09 GB) and gave 9.05 ms, 84% and 1,690 GB/s: those are wrong.
- Batch: graph 10.8 ms at batch 1, 11.5 at 8, 16.6 at 32, 17.5 at 64 (**3,665 tokens/s**, against 93 at batch 1).
- Prefill of 128 tokens: batch 1 17.4 ms (about 96 TFLOP/s of matmul), batch 8 70 ms and batch 64 553 ms, both **about 193 TFLOP/s** (14,800 tokens/s): compute-bound, near the 221 of the 8192 matmul.

**Power** (`power`; runs/power.json)
- Idle **10 W** at 195 MHz. Sustained 8192 bf16 for 20 s: the clock settles at 2.63 to 2.65 GHz within the first 2 s and stays there: **600 W, 2,640 MHz, 221 TFLOP/s** over the last 4 s, 44 to 66 C, throttle reason `sw_power_cap` throughout. The power reading lags: over the first 2 s it reads a median 188 W while the card is already near the cap.
- Data changes power: the same matmul on **zeros draws 495 W at 2,932 MHz and runs 245 TFLOP/s**; on random data 600 W (capped) at 2,655 MHz and 221 TFLOP/s. Same FLOPs; switching bits costs energy.
- Energy per token (board power / tokens per second, 8 s runs): batch 1 graphed **574 mJ per token** (416 tokens/s at about 240 W), batch 64 graphed **14.2 mJ** (22,550 tokens/s), batch 1 eager 930 mJ (177 tokens/s).
- NVML's energy counter **under-counts when it is read often**: under a steady 600 W load it averages 590 to 612 W read only at a window's ends, 506 W polled every 50 ms, 326 W every 20 ms, 83 W every 1 ms (probe, 2026-12-18). The canonical `power.json` was taken while the sampler polled it every 50 ms, which is why its counter values read about 0.8 of the power reading; the harness no longer polls it. Watts and joules here use the power reading (what the 600 W cap holds exactly); the counter's values beside them in `numbers.json` are low.

**Links** (`transfer`, `nccl`; runs/transfer.json, nccl.json)
- Each GPU's link runs PCIe Gen 5 x8 (31.5 GB/s raw per direction, calculated). Host to GPU from **pinned** memory **28.9 GB/s** at 1 GiB (GPU to host 28.7); from **pageable** memory 20.3 (19.9 back). Fit t = latency + size / bandwidth to the pinned points: about 1.6 us + size / 30.2 GB/s. A 16-byte copy: 2.2 us on the GPU's clock, 6.5 us round trip with the synchronise.
- GPU 0 to GPU 1 (no peer-to-peer: staged through host memory): 12.1 GB/s at 1 MiB, **25.8 GB/s** at 1 GiB.
- NCCL 2.30.7 between the two GPUs ("P2P is disabled", transport "via SHM/direct"): all-reduce **latency floor 9.4 us** up to 16 KiB, **bus bandwidth plateau 13.2 GB/s** (16 MiB to 1 GiB; for 2 ranks bus = algorithm bandwidth); alpha-beta fit 9.3 us + size / 12.5 GB/s. All-gather: 9.0 us floor, 12.6 GB/s bus bandwidth. An H100's NVLink (450 GB/s each way) is 34x this all-reduce, a B200's (900 GB/s each way) 68x (calculated): "the shape, not the speed".

### What changed from the probe (use these, not the course plan's rough figures)
4.6 ms for the 8192 matmul is 5.0 ms; bf16 237 is 221 at 8192 (the probe's run was shorter and cooler); the token's ladder 0.58 / 2.15 / 2.6 / 6.0 is **0.59 / 2.47 / 2.40 / 5.77** with the static cache (floor / kernel time / graph / eager), and 4.80 with the default cache (the probe's 6.0 was taken after profiling: trap (1) above); the all-reduce plateau 13.0 is 13.2; the fp8 "puzzle" is answered above. The decode step is nearly flat from batch 1 to 64, eager (5.8 to 6.2 ms) and graphed (2.40 to 2.86 ms); the earlier "batch 1 is cheaper in eager" was trap (1), the profiler, and is gone.

## The destinations (published only)
In `published.json`, each with its source URL or paper and the date read (2026-12-18). Always say dense or sparse, one direction or both, GB or GiB, and which SKU.
| System | Headline numbers (dense; memory; links) | Source |
|---|---|---|
| H100 SXM | bf16 989.5 TFLOP/s dense (NVIDIA lists 1,979 "with sparsity"), fp8 1,979; 80 GB HBM3, 3.35 TB/s; NVLink 4 900 GB/s both directions; 700 W | nvidia.com/en-us/data-center/h100 |
| HGX H100 node | 8 x H100 SXM through NVSwitch (calculated: 7.9 PFLOP/s bf16 dense, 640 GB, 26.8 TB/s) | the above x 8 |
| B200 (HGX B200 / 8) | bf16 2.25 PFLOP/s dense, fp8 4.5, fp4 9; 180 GB HBM3e, 8 TB/s; NVLink 5 1.8 TB/s both directions; DGX B200 about 14.3 kW for 8 GPUs | nvidia.com hgx and dgx-b200 pages |
| GB200 NVL72 | 72 GPUs + 36 Grace; fp8 360 PFLOP/s dense (720 sparse), bf16 180 dense; 13.4 TB HBM3E, 576 TB/s; NVLink 130 TB/s; rack power not on the datasheet (about 120 kW reported) | nvidia.com/en-us/data-center/gb200-nvl72 |
| Rubin (Vera Rubin NVL72) | per GPU 288 GB HBM4 at **19.2 TB/s** (originally announced 22), NVLink 6 **3.0 TB/s** (originally 3.6); NVFP4 50 PFLOP/s sparse inference, 35 dense training; fp8 17.5 dense; bf16 4 dense | nvidia.com/en-us/data-center/vera-rubin-nvl72 (read 2026-12-18); the original figures from NVIDIA's January 2026 developer blog; the revision reported in November 2026 |
| MI300X | bf16 1,307.4 TFLOP/s dense, fp8 2,614.9 dense; 192 GB HBM3, 5.3 TB/s; 7 Infinity Fabric links of 128 GB/s bidirectional, 896 GB/s aggregate bidirectional; 750 W | AMD data sheets (via search excerpts; amd.com timed out from the bench: re-read before leaning on one) |
| MI355X | fp8 about 5 PFLOP/s dense, fp4 about 10; 288 GB HBM3E, 8 TB/s; 1,400 W | AMD product page and brochure (via search excerpts; re-read) |
| TPU v5p | 459 TFLOP/s bf16 per chip; 95 GiB usable HBM (96 physical), 2,765 GB/s; ICI 1,200 GB/s bidirectional per chip; 8,960 chips per pod, 3D torus | docs.cloud.google.com/tpu/docs/v5p |
| Ironwood (TPU7x) | 4,614 TFLOP/s fp8, 2,307 bf16 per chip; 192 GiB HBM, 7,380 GB/s; 6 ICI links of 200 GB/s bidirectional (1,200 per chip); 9,216 chips per pod = 42.5 fp8 EFLOP/s; Google's "1.77 PB" counts 192 GB decimal per chip (with 192 GiB: 1.90 PB = 1.69 PiB); no clock published | docs.cloud.google.com/tpu/docs/tpu7x |
| Llama 3 405B's cluster | up to 16,384 H100 80GB (700 W, HBM3) of a 24,576-GPU RoCE cluster, 400 Gbps per GPU, three-layer Clos, 3,072-GPU pods at full bisection, 1:7 oversubscribed above; 3.8e25 FLOPs; 380 to 430 TFLOP/s per GPU (38 to 43% bf16 MFU); 466 interruptions in 54 days, 419 unexpected, about 78% "confirmed or suspected" hardware, faulty GPUs 148 (30.1%) | arXiv 2407.21783v3 (PDF and sha256 in `published.json`) |

## Rerun everything
Environment (durable, outside the repo): `uv venv ~/kb_data/hardware/venv --python 3.12` and `VIRTUAL_ENV=~/kb_data/hardware/venv uv pip install -r requirements.txt` (torch 2.15.0 from the uv cache; about a minute; 5.4 GB of mostly hard links). Big artefacts live in `~/kb_data/hardware/` (`dl/` the whitepaper and the Llama 3 paper, `logs/`); models in `~/.cache/huggingface` (`HF_HOME` unset). Download the 7B guest under the download lock: `sh lock.sh acquire download <owner> && HF_HUB_DISABLE_XET=1 $P -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-7B-Instruct', revision='a09a35458c702b33eeacc393d103063234e8bc28')"; sh lock.sh release download <owner>` (the Xet transfer path stalled from this machine; plain HTTPS ran at about 5 MB/s, 50 minutes).

Run from this folder with `P=~/kb_data/hardware/venv/bin/python`:
| Step | Command | Time |
|---|---|---|
| CPU matmul (no lock; nothing else heavy running) | `nice -n 15 $P m_cpu.py` | 1.5 min |
| All GPU steps, one lock hold | `sh gpu.sh hw-world sh run_all.sh` | about 10 min (+ 7B) |
| One GPU step | `sh gpu.sh hw-world sh run_all.sh roofline` (steps: matmul fp8 memory roofline launch token05 token7b power transfer nccl) | 5 s to 2.5 min |
| Numbers and figure data | `$P build_numbers.py` | 1 s |
| Check | `$P check_world.py` (CPU; runs `node check_draw.mjs`) | 2 s |
Step times (the canonical run): token7b 1.5 min (plus about 20 s to load), matmul 1.5 min, fp8 10 s, memory 1.5 min, roofline 40 s, launch 2 s, token05 1 min, power 3.2 min, transfer 30 s, nccl 10 s. GPU time for building the world, development runs included: about 25 minutes.

## Figures for lessons
`world_draw.js` defines `window.HWWD` (load `figdata.js` first for the bench's data): `zoomLadder({hl})`, `timeline({rows:[{label, segs:[{ms, label, c}]}]})`, `roofline({roofs:[{name, tflops, gbps}], points:[{ai, tflops, label, roof}]})`, `sizePlot({series, marks, bands, yLog, xFmt})`, `benchCard({foot})`; `HWWD.draw(el, kind, o)` draws at the element's width. The roofline's legend (each roof's TFLOP/s and GB/s as given, 220.7 not 221) sits below the axis title, outside the plot, so it never covers a point; `o.height` is the plot's height without it. Colours from the page theme's variables, light and dark; nothing scrolls sideways at 390 px (`check_draw.mjs` checks every text's extent, and that no roofline text covers a measured point). `demo.html` shows each on the real data.

## Files
| File | What |
|---|---|
| `bench.py` | the library: lock check, NVML telemetry thread, spin-up, calibrated CUDA-event timing with repeats, `measure()`, environment record, `save()` to `runs/` |
| `gpu.sh` | runs one command under the bench lock |
| `run_all.sh` | every GPU measurement in order inside one lock hold |
| `m_matmul.py` | (a) matmul TFLOP/s by format and size, against the clock-corrected datasheet peak; a fine bf16 size sweep |
| `m_fp8.py` | the fp8 puzzle: kernels, accumulator range and precision, rate per clock |
| `m_cpu.py` | (b) the same matmul on the 9950X: numpy/OpenBLAS fp32, torch/MKL fp32, torch/oneDNN bf16; 1 to 8 pinned threads |
| `m_memory.py` | (c) DRAM read and copy bandwidth, the working-set sweep with the L2 cliff, pointer-chase latency |
| `m_roofline.py` | (d) the bf16 tensor-core roofline (rows x 8192 matmuls) and the fp32 lane roofline (k FMAs per element) |
| `token_lib.py`, `m_token.py` | (e) the token: decode steps eager, graphed and default-cache for batch 1 to 64, kernel counts and GPU time by category, prefill; `m_token.py launch` times one kernel launch |
| `m_power.py` | (f) idle power, 20 s of sustained bf16 (clock, power, temperature trace), zeros against random data, joules per token |
| `m_transfer.py` | (g) PCIe link state, pinned and pageable host-to-GPU and back, a 16-byte copy, GPU 0 to GPU 1 through the host |
| `m_nccl.py` | (g) NCCL all-reduce and all-gather between the two GPUs, 4 B to 1 GiB |
| `published.json` | destination systems' published numbers and the bench's datasheet, each with source and date read |
| `build_numbers.py` | writes `numbers.json` and `figdata.js` from `runs/` and `published.json` |
| `numbers.json` | every number a lesson may quote |
| `check_world.py`, `check_draw.mjs` | recompute and check everything (Python), then the figures (Node) |
| `world_draw.js`, `figdata.js`, `demo.html` | the shared figures, their data, and a demo page (not published) |
| `runs/*.json` | the canonical run files (each well under 1 MB) |
| `requirements.txt` | the venv |
