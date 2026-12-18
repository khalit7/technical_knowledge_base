# Visualisation ideas: Memory technology

What the text needs to be understood: why a read's cost depends on the reads before it (rows, banks); where bandwidth and energy go; the cache ladder as numbers, not a diagram; how bus width and pin rate make bandwidth; capacity against bandwidth as tiers; what the KV cache does to memory on real architectures. Scored 0 to 2 per criterion as in `.claude/skills/explainer-page/visuals/choosing.md` (reproduces/computable count double; build cost subtracted; +1 for a before/after animation).

## Built

| Idea | Placement | Score | Why |
|---|---|---|---|
| **One DRAM bank, the same 16 reads in three orders** (sequential row hits, random rows in one bank, random rows over 16 banks): Gantt of precharge, activate, column latency, burst on one time scale, banks strip, counters for time, rows opened, bytes opened vs used, effective rate | Reading s2 | 13 (anim 1) | The mechanism behind coalescing, row-buffer locality and bank parallelism, before/after on one input, drawn to scale. Timings illustrative and labelled; the JS (`BANKSIM`) equals `bank_sim()` in `code/build_data.py`. |
| **One conversation grows** on 7 real architectures (MHA, GQA, sliding window, local/global, alternating, hybrid linear, MLA): weights and KV drawn to scale inside one GPU's memory, 1K to 128K tokens, counters for KV, KV/weights, batch-1 ceiling, conversations that fit | KV tab | 13 (anim 1) | Khalid's favourite pattern: same input, the replaced and the new method, to scale. Does not repeat the DeepSeek page's MLA mechanism animation; this one is the memory view across architectures. |
| **Growth since A100** (BF16, bandwidth, capacity indexed; ridge; full-memory reads per second) | Reading s1 | 10 | The memory wall in NVIDIA's own numbers: bandwidth kept pace, capacity did not. |
| **Measured ladder** (bandwidth and latency against working set on the M1 Pro GPU, published cache sizes shaded) | Reading s3 and Memory lab | 12 (real data) | Real measurements; Little's law check against the CUDA root's simulator. |
| **Width x rate rectangles** (RTX 5090, H100, MI300X, one HBM4 stack; area = bandwidth) | Reading s4 | 9 | Makes the bandwidth equation visible: wide-and-slow vs narrow-and-fast. |
| **Energy bars** (Horowitz 45 nm table, log scale) | Reading s2 | 8 | Why bandwidth costs power, in one glance. |
| **Bandwidth ladder of tiers** (published SRAM to NIC; toggle: this laptop measured from caches to random 4 KiB SSD reads) | Reading s5 | 10 | Capacity against bandwidth as rungs, with measured rungs. |
| **Random-block bandwidth** (16 B to 16 KiB) | Memory lab 2, cited in s2 | 11 (real data) | Shows the line-granularity cliff and why KV blocks of a few KB read near full speed. |
| **Decode attention against cache bytes** (MHA, GQA, MQA; 1K to 128K) | Memory lab 3, cited in s6 | 11 (real data) | Decode is bound by bytes when the kernel is good; MQA shows when it is not. |
| **KV against context for 13 configs** + table + planner (conversations that fit, decode ceilings) | KV tab | 12 | Real configs; the planner's JS equals `plan()` on 1,170 cases. |

## Rejected
- **Contiguous vs paged KV allocation animation**: already built, at the paper's scale, on the PagedAttention paper page (tab "Simulate the KV cache"); linked instead.
- **MLA mechanism animation**: on the DeepSeek page; linked.
- **Decode token on four memories**: the parent root's section 3 animation; linked.
- **CPU latency ladder**: C++: the machine underneath (section 1) owns it; this page measures the GPU's.
- **Bandwidth against threads in flight**: the CUDA root's GPU simulator measured it on this GPU; cited for the Little's law cross-check.
- **HBM stack cross-section drawing**: a static picture with no numbers to read from; the mech cards and width x rate chart carry the idea.
- **Capacity vs bandwidth log-log scatter**: many tiers have no single capacity (links, host memory); the ladder bars show capacity as text instead.
- **HBM price history**: no primary-source prices (and Khalid removed price-history tabs elsewhere).

## What the methodology lacked
A rule for measured data whose labels are inferences (cache levels read off a curve without performance counters): the page shades published sizes "for orientation only" and says the steps do not line up exactly.

## 2026-10-23 rebuild
- Built: hero, a static annotated ladder of one H100 server's rungs (SRAM, HBM3, host DRAM over PCIe, CXL, another node, SSD) with log bandwidth bars and the Llama 3.1 8B batch-1 ceiling (bandwidth / 16.06 GB) on each rung. Chosen over a capacity/bandwidth butterfly because several rungs have no sourced capacity.
- Moved inline from the Memory lab tab: random blocks (section 2), working-set table (section 3 chart mode), decode attention against cache bytes (section 6), SSD table (closed, section 7).
- Added real photos: HBM2 stack edge-on (P100), Fiji and TPU v4 packages.
- Rejected: a new decode-on-four-memories animation (the parent root already draws it; this page states the bound as a formula and links the parent's Performance calculator); a CXL latency chart (one paper's numbers, a sentence says it).

## 2026-11-12 rollout (split layout, 3D stages v2)
- Built: Fig. 1 (hero) one H100 server from the die outward as a 3D stage, one rung per step with the camera gliding to it, streams to the die whose dot count is 4 x log10 of the bandwidth, ceilings in the labels; it replaces the 2D hero rows (their numbers are in the step list). Fig. 2 HBM against GDDR7: the H100 package (5 stacks, an unused site), one stack opened (8 dies drawn, TSVs), the 5,120-wire bus as 80 arcs (one per 64 wires) with dots at a speed proportional to 5.23 Gb/s, the RTX 5090 board with a 512-bit bus as 8 lanes at 28 Gb/s; it replaces the 2D width-by-rate rectangles. Fig. 3 what one decode step reads: the 80 GB tray, the weights and each conversation's key and value halves drawn as 32 layer slabs to one byte scale, the cache growing to 32K and 128K, then a batch of 4 and of 13 (vLLM's 92%).
- Changed: the DRAM bank animation from 17 frames (one per read) to five explained stretches with step lists per order; the per-read caption carousel is gone (the lists carry it).
- Kept 2D: the generations chart (lines over years, log ratios), random-block reads and the measured ladder (log-log curves), Horowitz's energy table and the tiers across products (log bandwidth bars), decode attention against cache bytes (log-log), the spec and SSD tables, and the two package photos.
- Rejected: a 3D capacity slab per product (several tiers have no single capacity, and the message is a number on a log axis); a 3D on-chip ladder (GPU memory hierarchy owns it and has one, Fig. 1 there).

## Lesson 3 (2026-12-18)
- Built: the bench card (world), a four-level ladder (bar = size on a log axis, labels = measured wait and read speed), the pointer-chase staircase and the working-set sweep with the L1 run (world `sizePlot`, both log), the two cells as a schematic, all SRAM against DRAM to scale (1 square against 205), the block-size chart with the constant-read-rate line, peak/read/copy bars, energy per byte by level against per FLOP (log), the token's weights against the L2 and all SRAM, and the zoom ladder at rung 3. Reused from the earlier page: the bank animation (section 4) and the HBM against GDDR7 stage (section 6), with the P100 stack photo.
- Rejected: a 3D die floorplan of where SRAM sits (the bench's floorplan is lesson 2's, and position carries no number here); an animation of the cache cliff (the change is a curve, read best as a static plot; the closed Why aside walks the 5-line example in words).
- Idea for later: a small widget where the reader picks a working-set size and sees the sweep's measured speed and the hit-rate formula's estimate side by side.
