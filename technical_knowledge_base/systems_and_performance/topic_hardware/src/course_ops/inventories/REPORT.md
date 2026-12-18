# Hardware course: what this machine can show (world probe, 2026-12-18)

All runs on GPU 0 unless stated, under the bench lock (owner hw-probe), each a few seconds to about a minute.
Scripts and raw outputs are beside this file (pN_*.py -> pN_*.txt). Venv: ~/kb_data/llm_training/venv
(torch 2.15.0+cu132, triton 3.9.0, transformers 5.27.1, NCCL 2.30.7). Datasheet: NVIDIA RTX Blackwell GPU
Architecture whitepaper, Appendix A (dl/wp.pdf, sha256 906ff2a4...95fa, from images.nvidia.com).

## 1. The machine (01_*.txt, p1_machine.txt)
- 2x NVIDIA GeForce RTX 5090 (GB202, sm_120), 170 SMs, 680 tensor cores, 96 MiB L2, 32 GiB GDDR7, 512-bit bus,
  28 Gbps (memory clock 14001 MHz), datasheet 1792 GB/s. Boost clock on the datasheet 2407 MHz; observed under
  load 2475 to 2932 MHz (max 3105). Driver 590.48, CUDA 13.1 driver.
- Power limit: GPU0 600 W, GPU1 575 W (different board defaults; both allow 400 to 600 W). Changing it needs
  root (nvidia-smi -pl), so no power-limit sweep; we can observe power and clocks but not set them.
- PCIe: each GPU Gen 5 capable of x16 but running **Gen 5 x8** (the board splits lanes). Topology PHB: the two
  GPUs talk through the CPU's host bridge. **No peer-to-peer** (can_device_access_peer False both ways; NCCL
  says "P2P is disabled", uses SHM through host memory). No NVLink.
- CPU AMD Ryzen 9 9950X, 16 cores / 32 threads, one NUMA node, 60 GiB RAM.
- Tools: triton works (used for custom kernels); system nvcc is 11.5, too old for sm_120 (would need a newer
  CUDA toolkit or the pip nvcc wheel; not needed: triton covers pointer chase and custom kernels).

## 2. Compute: achieved matmul throughput (p2_compute.txt), square n x n, torch/cuBLAS
| dtype | 256 | 1024 | 2048 | 4096 | 8192 | datasheet dense (sparse) at 2407 MHz |
|---|---|---|---|---|---|---|
| fp32 (no tensor core) | 4.1 | 49.6 | 68.8 | 64.7 | 68.3 | 104.8 FP32 non-tensor |
| tf32 | 4.1 | 65.6 | 82.6 | 105.6 | 116.4 | 104.8 (209.5) |
| bf16 (FP32 accumulate) | 7.4 | 149 | 179 | 225 | 237 | 209.5 (419) |
| fp16 (FP32 accumulate) | 7.4 | 150 | 179 | 223 | 234 | 209.5 (419); 419 with FP16 accumulate |
| fp8 e4m3 (_scaled_mm) | 4.2 | 338 | 598 | 569 | 648 | 419 FP32-acc, 838 FP16-acc (x2 sparse) |
| int8 (_int_mm) | 8.0 | 326 | 588 | 554 | 673 | 838 TOPS (1676) |
Units TFLOP/s (TOPS for int8). Rough, single runs.
- Measured beats datasheet for tf32/bf16 because the card runs above its 2407 MHz rated boost (about 2.7 GHz).
- At 256 every dtype is ~4 to 8 TFLOP/s: a 256 matmul takes 4 to 8 us, i.e. launch and fill overhead, not math.
- fp8 at 648 TFLOP/s exceeds the datasheet's 419 "FP8 with FP32 accumulate" even scaled for clock (~435 at
  2.5 GHz); use_fast_accum True gave 626 (no gain). **Open question**: why. Do not teach "GeForce FP8 is half rate
  with FP32 accumulate" without resolving it.
- **Power is the real ceiling** (p2b_*): a 15 s bf16 8192 burst sits at 600 W, throttle reason 0x4 (software
  power cap), SM clock 2700 -> 2655 MHz, 224 TFLOP/s sustained; fp8 burst also 600 W, clock 2520 -> 2475 MHz,
  ~590 TFLOP/s; temperature 50 -> 63 C over 15 s.
- **Data-dependent power** (p4 D): bf16 8192 matmul on zeros: 488 W at 2932 MHz, 245 TFLOP/s; on random data:
  600 W at 2670 MHz, 233 TFLOP/s. Switching bits costs energy; a nice transistor-level hook.

## 3. Memory (p3_memory.txt, p3g_l2sweep_resident.txt, p3f_chase3.txt)
- DRAM: read-only sum of 1 to 4 GiB: **1687 GB/s (94% of 1792)**; copy (read+write) 1524 to 1529 GB/s (85%).
- Working-set sweep (triton read kernel, .cg loads bypass L1, all programs resident, random data):
  1 MiB 5.0 TB/s (too little parallelism), 4 to 96 MiB **~7.0 to 7.3 TB/s (L2)**, 112 MiB 4.3, 128 MiB 1.9,
  >= 256 MiB 1.70 TB/s (DRAM). Clean cliff exactly at the 96 MiB L2. L2 is ~4.2x DRAM bandwidth.
  Pitfalls found on the way (worth a "debugging a benchmark" aside): without .cg the sweep measured L1 (47 TB/s at
  16 MiB); with more programs than fit at once the cliff moved to ~128 MiB (each wave only touches part of the
  buffer); constant vs random data made no difference here.
- Latency (pointer chase, one thread, triton, dependent loads, L2 flushed, one warm lap):
  8 to 64 KiB **~17 ns (L1)**, 128 KiB to 48 MiB **~127 ns (L2)**, 64 to 96 MiB 133 to 223 ns (transition),
  >= 112 MiB **~320 ns (DRAM)**, 256 MiB once 427 ns (likely TLB misses). Rough.
  The latency staircase and the bandwidth cliff both put L2 at 96 MiB, measured two ways.

## 4. The roofline (p4_roofline.txt)
- CUDA cores, fp32, k FMAs per element over 256 MiB in + out: flat 1520 GB/s and TFLOP/s rising linearly from
  0.4 (k=1, 0.25 flop/B) to 97 (k=256, 64 flop/B), then **compute roof ~121 TFLOP/s at 128 flop/B**.
  A textbook roofline in eleven points.
- Tensor cores, bf16 (M x 8192) @ (8192 x 8192): M=1 reads the 128 MiB weight at 1.6 TB/s, 1.6 TFLOP/s;
  M=8 11 TFLOP/s; M=64 93; **M=128 180 TFLOP/s (bend, ~124 flop/B)**; M>=512 210 to 234. Time per call is
  ~92 to 97 us flat from M=1 to M=128: "8 rows cost the same as 1" (the batching argument for decode).
  cuBLAS heuristic dips at M=16 (183 us) and M=256 (189 us): real-world kernel selection noise, worth showing.
- Ridge points: fp32 CUDA cores ~80 flop/B (121 TFLOP/s / 1.52 TB/s), bf16 tensor cores ~135 flop/B.

## 5. Power and clocks: see section 2. nvidia-smi samples at 250 ms (power.draw, clocks.sm, clocks.mem,
temperature, throttle reasons) work without root. Setting power limits or locking clocks needs root: not done.

## 6. LLM-shaped workload (p6_llm.txt, p6b_llm.txt, p6c_graph.txt), bf16, prompt 128, decode with KV cache
| model | weights | prefill B=64 (tok/s) | decode B=1 step / tok/s | decode B=64 step / tok/s | decode B=256 tok/s |
|---|---|---|---|---|---|
| robin 27M (robin-base) | 52 MiB | 2.24M | 1.31 ms / 761 | 1.34 ms / 47.8k | 112k |
| heron 206M (random init) | 393 MiB | 387k | 2.59 ms / 387 | 3.32 ms / 19.3k | 32.6k |
| Qwen2.5-0.5B-Instruct | 942 MiB | 161k | 5.98 ms / 167 | 6.34 ms / 10.1k | 40.0k |
- Decode step time is nearly flat in batch (1 -> 64: 1.31 -> 1.34 ms robin, 5.98 -> 6.34 ms Qwen): one step
  serves 64 users for the price of one, so tokens/s scale ~60x. Prefill runs 2 to 3 orders of magnitude more
  tokens/s than B=1 decode.
- **But eager decode here is not DRAM-bound, it is launch-bound.** Weight bytes / step time is only 42 GB/s
  (robin), 159 (heron), 165 (Qwen), against 1700 available. Profiler: one Qwen B=1 step is 981 GPU kernels
  summing 2.15 ms of GPU time inside a 6 ms wall step; robin 322 kernels, 0.45 ms GPU in 1.31 ms wall.
  Under a CUDA graph Qwen B=1 drops to 2.61 ms (383 tok/s), now bound by many small kernels; the DRAM floor
  would be 0.58 ms. A ladder to teach: DRAM floor 0.58 ms < kernel time 2.15 ms < graph 2.61 ms < eager 6 ms.
- **robin's weights (52 MiB) fit in the 96 MiB L2.** robin cannot show a DRAM-bound decode on this GPU.
  heron (393 MiB) or Qwen (942 MiB) can, and only once launch overhead is removed (CUDA graphs, fused kernels or
  a synthetic decode stack). The clean memory-bound demo is the M=1 matmul: 128 MiB read at 1.6 TB/s.

## 7. Host and two GPUs (p1_machine.txt, p7_nccl.txt)
- Host to device: pageable 19 GB/s (H2D) / 18 (D2H) at 1 GiB; **pinned 28.8 / 28.6 GB/s** (PCIe 5.0 x8
  theoretical ~31.5 GB/s, so ~91%). 16 B pinned copy ~2.2 us GPU time, 6.7 us round trip with sync.
- GPU0 -> GPU1 copy (no P2P, staged through host): 11.6 GB/s at 1 MiB, **24.9 GB/s at 256 MiB+**.
- NCCL all-reduce, 2 ranks, ring over SHM: **latency floor ~9.3 us** up to 16 KiB; 1 MiB 10.1 GB/s;
  **plateau 13.0 to 13.1 GB/s bus bandwidth** from 16 MiB to 1 GiB (for n=2 busbw = algbw).
  Datacenter contrast (published only): NVLink 4 on H100 900 GB/s per GPU, NVLink 5 on B200 1.8 TB/s: ~70x to
  140x this machine's all-reduce bandwidth.

## Candidate running worlds

### A. "One token's trip" (recommended): follow one decode step of Qwen2.5-0.5B (guest) or heron down and up the stack
Running question: "why does generating one token take 6 ms here, and what would make it 0.6 ms, or 400 tokens at once?"
Spine (rough reading 20 to 35 min each):
0. Lesson 0 (root): the token's trip in one picture; the measured ladder 0.58 / 2.15 / 2.61 / 6 ms.
1. Numbers and the multiply-add: bits, fp32/bf16/fp8/int8 formats, an FMA as gates; measured: data-dependent
   power (zeros 488 W vs random 600 W). Published: transistor counts, energy per op (Horowitz-style tables).
2. The SM and the tensor core: warps, CUDA cores vs tensor cores; measured: fp32 vs tf32 vs bf16 vs fp8 vs int8
   matmul table, size sweep showing small matmuls are overhead.
3. The memory hierarchy: registers, L1/shared, L2, DRAM; measured: latency staircase 17/127/320 ns and bandwidth
   cliff 7.2 -> 1.7 TB/s at 96 MiB. Published: HBM stacks vs GDDR7.
4. The roofline: measured two rooflines (CUDA cores, tensor cores), ridge 80 and 135 flop/B; places decode
   (M=1, 1 flop/B) and prefill on it.
5. From kernels to a model step: launches, kernel count, CUDA graphs, fusion; measured the 6 -> 2.6 ms ladder,
   981 kernels. (Owner check: inference/serving pages may own batching detail.)
6. Batching, prefill vs decode, KV cache bytes: measured flat step time 1 -> 64, tokens/s table.
7. Power, clocks, heat: measured 600 W cap, 0x4 throttle, clock drift with temperature; published: TDPs,
   perf/W across generations.
8. The node: PCIe, host memory, pinned vs pageable, no P2P; measured 28.8 / 19 / 24.9 GB/s.
9. Many GPUs: collectives; measured all-reduce 9.3 us floor, 13 GB/s plateau; published NVLink/NVSwitch,
   NVL72, InfiniBand/Ethernet, topology.
10. The data centre: racks, power density, cooling, cost per token; published only.
11. Other chips: AMD MI300X, TPU, Trainium, Groq/Cerebras; published only; placed on the same roofline.
Synthesis (read last): one table of every level, our measurement against the datacenter datasheet.

### B. "One matrix multiply" (8192 x 8192 bf16, 1.1 TFLOP) from the FMA to the cluster
Same lessons 1 to 4 ordered around one matmul: how long it takes (4.6 ms here), where its bytes live, how
tiling into SMs and L2 makes it compute-bound, what power it draws, then sharding it across two GPUs (all-reduce
cost) and across a pod (published). Cleaner for the hardware-internals goal and the roofline; weaker on the LLM
serving and interview questions (decode, batching, KV cache) unless a lesson bolts them on.

### C. "Robin's training step" (the LLM course's robin, 27M, ~0.68M tok/s)
Continuity with the finished LLM course: one training step's forward, backward and optimizer bytes and FLOPs,
then data-parallel across the two GPUs. Weak as a hardware world: robin fits in L2, its kernels are tiny and
launch-bound, so it hides the DRAM story; would need heron for memory lessons anyway. Good as a guest in a
"what does this mean for training" lesson, not as the spine.

Recommendation: A, with B's matmul as the visual unit inside lessons 2 to 4 (the token's step is mostly matmuls).
Use Qwen2.5-0.5B for the real token and heron (or a synthetic decode stack of the same shapes, under a CUDA graph)
when a clean, controllable number is needed. Keep robin for continuity only.

## What must stay published-only
NVLink / NVSwitch / NVL72 bandwidth and topology; InfiniBand and RoCE fabrics; HBM (stacks, TSV, bandwidth);
datacenter tensor-core rates (H100, B200/GB200, MI300X, TPU v5p/Trillium/Ironwood) and their sparse/dense
labelling; MIG; rack power and cooling (liquid, 120 kW racks), data-centre PUE; chip manufacturing (nodes, CoWoS);
ECC behaviour at scale; multi-node collective scaling. Numbers to be fetched from datasheets, not quoted from memory.

## Risks
- Consumer part: GDDR7 not HBM (1.79 vs 3.35 to 8 TB/s); FP32-accumulate tensor rates are half of datacenter
  per-SM rates by product segmentation; no NVLink, no P2P, PCIe 5.0 x8 through the host bridge, so two-GPU numbers
  (13 GB/s all-reduce) are 70x to 140x below datacenter and must be framed as "the shape, not the speed".
- Clocks run 12 to 22% above the datasheet boost and drift with power and temperature: every throughput number
  needs its clock and power next to it; repeat runs (noise not yet measured: do 5 repeats for published numbers).
  GPU0 and GPU1 have different power limits (600 vs 575 W): use one GPU for all single-GPU numbers.
- fp8 measured above the datasheet's FP32-accumulate figure, unexplained: resolve before teaching fp8 rates.
- Small models are launch-bound in eager PyTorch: easy to misread as memory-bound. The course must measure the
  ladder (DRAM floor, kernel time, wall) rather than divide bytes by wall time.
- Benchmarks are easy to get wrong (L1 caching, partial waves, cached chase paths all bit this probe): each
  measurement lesson should state its controls.
- No root: no power-limit or clock-lock sweeps; no hardware counters: /usr/bin/ncu is 2021.3 (CUDA 11.5, predates Blackwell)
  and the driver has RmProfilingAdminOnly=1, so Nsight Compute counters need root or a driver setting change
  (Khalid's decision); the torch profiler (kernel names and times) works without root. nvcc 11.5 cannot target sm_120: CUDA C demos would need a newer
  toolkit (ask Khalid) or stay in triton.
- Shared machine: other work on the GPUs would disturb numbers; check nvidia-smi before each run.

Times quoted (lesson minutes, run seconds) are rough.
