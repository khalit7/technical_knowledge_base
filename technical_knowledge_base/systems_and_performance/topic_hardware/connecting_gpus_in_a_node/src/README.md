# Connecting GPUs in a node: source

Lesson 8 of the hardware course (`../../src/course.md`). Build: `bash src/build.sh` (runs `lesson_numbers.py`, assembles `../index.html` from `parts/`, includes the course world's `figdata.js` and `world_draw.js` from `../../src/world`). Checks: `python3 src/check/check_embed.py` (89 numbers the Reading tab states from the runs match `out/lesson_numbers.json`, and every figure placeholder exists), plus the repo checks (`checkpage.sh`, `term_order.py` with `terms.json`, `ledger.py check`, `verify_layout.mjs`).

| File | What |
|---|---|
| `bench/m_link.py` | PCIe link state (NVML), `nvidia-smi topo -m`, peer access; host-to-GPU and back, pinned and pageable, 64 B to 1 GiB; a 16 B copy; GPU 1; six concurrent-copy cases; GPU 0 to GPU 1. `runs/l8_link.json` |
| `bench/m_coll.py <tag>` | torchrun, 2 ranks: all-reduce, all-gather, reduce-scatter, broadcast, 8 B to 1 GiB (tag `default`; other tags all-reduce only), bf16 extras 1,792 B and 114,688 B; NCCL's log to the course data folder. `runs/l8_coll_<tag>.json` |
| `bench/run_variants.sh`, `run_reps.sh`, `run_conn.sh`, `run_noview.sh` | The variants: `ce` (`NCCL_SHM_USE_CUDA_MEMCPY=1`), `simple`, `ll` (`NCCL_PROTO`), `rep2`, `rep3`; DDP with `CUDA_DEVICE_MAX_CONNECTIONS=32`; DDP with `gradient_as_bucket_view=False` |
| `bench/parse_nccl_choice.py` | NCCL's choices per size from its log. `runs/l8_nccl_choice.json` |
| `bench/m_ddp.py [tag]` | Forward and backward of the 0.5B guest (bf16, 256 tokens per sequence, batch 4 and 16 per GPU): alone, DDP, in series; a flat 988 MB all-reduce. `runs/l8_ddp*.json` |
| `bench/m_ddp_trace.py` | One DDP step (batch 16) under the PyTorch profiler: compute and NCCL intervals on GPU 0. `runs/l8_ddp_trace.json` |
| `bench/m_overlap.py [warm]` | All-reduce and matmuls alone and together; the all-reduce in 38 buckets. `runs/l8_overlap.json`, `runs/l8_overlap_warm.json` (the main run) |
| `bench/m_buckets.py` | Review round 3: DDP's bucket sizes for the 0.5B guest from PyTorch's own `_compute_bucket_assignment_by_size` on meta tensors (CPU only). `runs/l8_buckets.json` |
| `bench/run_warm.sh` | Review round 1: `m_coll.py warm` (1 s of matmuls on both GPUs before each size; `runs/l8_coll_warm.json`, the main collective run) then `m_overlap.py warm` |
| `lesson_numbers.py` | Every number the page shows, from the runs, the world's `numbers.json` and published figures; writes `parts/22_js_l8_data.js` and `out/lesson_numbers.json` |
| `ledger_build.py` | Labels `ledger.json` after `ledger.py init`, and adds the old Interconnects and scaling units in this lesson's scope with `from` pointers |
| `parts/` | `20_read_a..i` the lesson, `27_js_l8.js` its figures, `30_tab_adv_a.html` and `28_js_l8_adv.js` the Advanced tab, `39_tab_more.html` Further reading; head, split, tabs and helpers copied from lesson 5 |
| `lesson_plan.md`, `terms.json`, `ledger.json`, `reading_time.txt`, `viz_ideas.md` | The plan written before the HTML; term order; the knowledge ledger; the stated reading time; the figures and why |

All GPU runs on 2026-12-18 under the bench lock, one job at a time. NCCL logs and other large artefacts stay in the course's data folder, not here.

## Rebuilt as lesson 8 (2026-12-16 course)

New page, built 2026-12-18. Core reading time before: none (new); after: Reading 35 min (8,009 words) plus 3 in closed asides, Advanced 15 min, Further reading 1. Seven core ideas, each closed by a measurement on the bench or a dated published number; the opening's DDP table is answered row by row in the summary.

- Measured: link Gen 5 x8 on both GPUs (max x16), no peer access, topology PHB; pinned 28.65 GB/s, pageable 18.34 (1 GiB); copy alpha 2.25 us, beta 28.65 GB/s; GPU 0 to GPU 1 staged 24.2 GB/s; four copies at once 12.3 each, 49.2 in total; NCCL 2.30.7 all-reduce 12.0 GB/s busbw (three runs 11.9 to 12.1), floor 9.9 us; DDP of the 0.5B guest 180.4 ms against 95.9 alone (4,096 tokens per GPU); the traced step 91.4 ms compute plus 83.5 ms NCCL, 0.0 ms overlapped. Why DDP does not overlap here is stated as unknown (Advanced A7), as is which host part limits four simultaneous copies.
- Run-to-run against the course world: the world's all-reduce 13.18 GB/s and 9.4 us, GPU-to-GPU copy 25.8 GB/s; this page's 11.9 to 12.1, 9.9 to 10.2 and 24.2. Every number on the page is from this page's runs (A1 says so).
- Ledger: 573 units (434 drafted from this page plus 139 inherited from the old Interconnects and scaling ledger, ids 35 to 106, 172 to 219, 298 to 305, 340 to 347, 363, 367, 368); see `ledger.py check` for the counts. Inherited units on InfiniBand, RoCE, NIC comparisons, the laptop Gloo measurement, torus collectives, two-level all-reduces, Together AI's target and the Collective simulator are labelled owned by Interconnects and scaling (becoming lesson 9).
- Moved to Advanced: every run, PCIe encodings and datasheet conventions, the model's error at every size, NCCL's protocols and choice (with the LL, Simple and copy-engine runs), the collective cost table with busbw's meaning and published single-server nccl-tests, NVLink generations with sources, NVL72's trays and photo, NVLink-C2C, UALink, the Marvell-Lumentum bet (dated), DDP's missing overlap, corrections to older numbers (the old page's 255 ms; NVLink "7x"; lesson 0's 13.2 GB/s), and commands to check a node.
- Corrected from the old page: "the 8B's gradient all-reduce between two RTX 5090s takes about 255 ms" (it assumed x16 and 63 GB/s; the bench's all-reduce runs at 12.0 GB/s: about 1.34 s).

## Review round 1 (2026-12-18)

Applied from `fix_r1.txt` with the cold read, checker and expert reports (copies in `review/`). Reading 35 to 36 min (8,384 words by `audit_pages.mjs`), closed asides 3 to 4, Advanced 15 to 17.

- Clock rerun (item 1). The first collective runs logged GPU 0 at 195 MHz (idle) up to 4 or 16 MiB, and the first overlap test's all-reduce alone at 195 MHz. New runs `l8_coll_warm.json` and `l8_overlap_warm.json` spin both GPUs up with 1 s of matmuls before each size or case; GPU 0 held 2,917 to 2,970 MHz throughout. Results: floor 10.1 us (the first runs 9.9 to 10.2, so the clock barely moves it; the world's 9.4 us stays unexplained), plateau 13.1 GB/s (13.18 at 256 MiB, matching the world; the first runs gave 11.9 to 12.1 GB/s at large sizes although GPU 0 was then at 2,970 MHz, and GPU 1's clock was not logged, so that gap is recorded as unexplained), 1 GiB 82.3 ms, n-half 131 KB, the 988 MB sum alone 74.0 ms (13.4 GB/s; 77.3 in the first run). The main line now uses the warm runs; the protocol table (A4) still compares the no-spin-up runs like with like.
- One figure per quantity (item 2): main line 74.0 ms and 13.1 GB/s; a closed aside in section 5 and a paragraph in A7 say which run gave 77.3, 81.4, 83.5 and why compute is 95.9 against 91.4 and the step 180.4 against 179.4. Folded in: the model's arithmetic now uses the printed alpha and beta (75.4 ms); 25 all-reduce kernels plus DDP's buffer broadcast; A1 spreads 0.2 to 6.0%; 4 x 28.6 = 114; the 138.2 ms bound states its assumption (128.7 with the 74.0 ms call).
- Section 5: s names one step's fixed cost in the ring formula, alpha keeps section 3's meaning (a whole call); why a ring; all-gather's n in the main line; busbw as a normalised figure. The fitted line moved to A3 only.
- Section 7: the paragraph rewritten with a stream defined in a clause; Command Buffer Full, the hardware queues and the gradient views in a closed aside; throughput wording here and in the summary; 24 layers and why two all-reduces per layer; the embedding's bucket explained.
- Sections 2 and 4: pages and why the copy engine needs memory that cannot move; the staged copy's 84% tied to step 3's two-link loss. Peer-to-peer: NVIDIA staff stated it is not supported on the RTX 4090 (NVIDIA developer forum, reported by Tom's Hardware); no statement found for the RTX 5090, so the page says "likely". A9 says "may", pointing to NCCL's log.
- Smaller: Gb/s explained; HGX and AMD's MI300X introduced; the Grace cap cited to NVIDIA's NCCL 2.27 blog; Rubin's 36 links marked as first announced (they fit 3.6 TB/s, not 3.0); A5 "1.75 n to n"; A4 switch sizes per collective from `l8_nccl_choice.json`; the pinned code runs as written; the t_us comments print 2.3125 and 34489.7; lessons 1 to 7; no_sync; bf16 gradients; why x8 (AMD's 24 usable lanes).
- Paid for: section 5's fit sentence (to A3), the separate bytes-per-GPU paragraph (into the formula box), section 5's At scale cut, section 4's check (its 87 ms estimate also contradicted the measured exchange) and half of its Tempting box, section 7's H100 sentence (section 6 has it), and the "stream" wording in sections 4 to 6 (now "copies", so stream means only the CUDA queue).
- Not applied: nothing refused. The ledger's 7 problems are all units owned by `interconnects_and_scaling`, which another agent is rebuilding.

## Review round 2 (2026-12-18)

Applied from `fix_r2.txt` (cold read v2, expert v2) and the lesson 9 expert's UALink date. No new GPU runs. Reading 36 min (8,370 words, against 8,384 after round 1), closed asides 4 to 5, Advanced 17.

- Section 7: the traced step is now a four-line timeline (0, 54.7, 156.1, 179.4 ms; the trace has no marker for the end of the forward pass, so the page says so). A closed aside explains the 25 sums (DDP never splits a tensor; the tied 272 MB embedding table is one bucket; the other 716 MB fill 24 buckets of about 30 MB), why the tied table completes last (the output layer's part first in backward, the input lookup's last), and 83.5 against 74.0 ms (13% more; not the splitting, since 38 buckets alone took 74.7 ms; the 272 MB bucket ran at 11.7 GB/s; kernel time also counts waiting for GPU 1; cause not found). Tensor parallelism's reason rewritten: all-reduces on the critical path, and in training 7.3 MB each at 4,096 tokens, 48 of them about 27 ms of a forward pass on the bench against about 0.8 ms of transfer at 450 GB/s (`lesson_numbers.py`). "Small enough to hide" replaced by the comparison with 96 ms of compute. Opening caption: 179.4 traced against the 180.4 median.
- Section 5: one rate in the main line (13.1 GB/s; the 988 MB sum's 13.4 and section 4's 12.3 named in the aside); n stated for all-gather and reduce-scatter; the ring at p = 2 against a plain swap; broadcast's 26.3 against the staged copy's 24.2 (not explained); "these three"; "both spun up; GPU 0 at ...". A5 uses s per step.
- Section 4: the staged copy's hops run together piece by piece. Section 6: the RTX 5090 has no NVLink (NVIDIA's spec page); NVLink is faster mainly by width (18 links of 25 GB/s each way).
- Expert errors: n-half 132 KB; cold runs 11.9 to 12.2 GB/s at 1 GiB; A1 "from 16 or 64 MiB"; A8 13.0 to 13.2; A4's table labelled as runs without spin-up.
- Smaller: physical addresses and the driver; PCIe 6.0's levels and FLITs; the Grace cap's reason; the summary's busbw said once; tensor parallelism's partial sum. UALink 1.0: released 8 April 2025 (The Register, that day), not May.
- Paid for: section 4's At scale (to A9), section 6's "7 times" box (its point kept in A8), section 5's 12.3 sentence (to the aside), tighter wording in sections 5, 6 and 7.
- Lesson 9 relabels 43 interconnects units as owned here: all keys found except 5 pointing at the removed "7x PCIe Gen5" box; A8 now carries that phrase, so all 43 match.

## Review round 3 (2026-12-18)

Applied from `fix_r3.txt` (cold read v3, expert v3). No GPU runs; one CPU-only script, `bench/m_buckets.py`. Reading 36 min (8,373 words against 8,370), closed asides 5, Advanced 18.

- Section 4: peer-to-peer's path if it were on (up GPU 0's link to the CPU's PCIe root, down GPU 1's; `lspci -t` puts both GPUs on root ports of host bridge 00:01). Every staged byte is written into host memory and read out again, so the 24.2 GB/s copy moves about 48 GB/s through it, the same total as steps 3 and 5. Host memory for scale: AMD rates the CPU family's two channels at DDR5-5600 with two modules, 3600 with four (89.6 or 57.6 GB/s, calculated). The bench's modules cannot be read without root. The page's 8-thread CPU copy (`l8_link.json` host_copy, 32.8 GB/s read plus write) is below what the GPUs drew, so it is not quoted as host memory's limit. Section 6: the 34 times is about 16 from the link (450 against 28.65) and 2.2 from staging through shared host memory (28.65 against 13.1).
- Expert errors: the last bucket is 293.4 MB (the table plus 21 MB of layer 0), from PyTorch's bucketing function (8.7, 23 x 29.8, 293.4 MB; inferred, not logged); the 11.7 GB/s clause is dropped. NVLink: 2 lanes per direction per link, 36 lanes against 16, each about three times as fast.
- Section 7: tensor parallelism defined and linked; the split's partial sum; 2 all-reduces forward and 2 backward per layer (Megatron-LM); critical path defined; "cannot hide unless the matmuls are cut into pieces"; bucket sums 2.3 to 3.4 ms; why the first bucket is ready only at 54.7 ms.
- Section 5: the spin-up's clock clause moved to the aside (it did not move the plateau); busbw is the formula's beta at large sizes.
- Smaller: the course world and H800 in a clause; FLITs, signal levels and switch trays reworded; the Grace cap moved to A2 with Grace explained and "not why exactly 400"; section 6's figure now shows the all-reduce's 13.1; 2.5 to 2.8 times; "the warm run's"; the 9% gap already excludes the encoding.
- Paid for: Blackwell Ultra's quote and the Grace cap (to A2), section 4's Tempting box and 1 MiB figure, section 7's overlap paragraph tightened.
- Lesson 9's 43 units owned here: all match (the Grace key kept by wording A2 as before).

## Review round 4 (2026-12-18)

Applied from `fix_r4.txt` (cold read v4, expert v4). No runs. Reading 36 min (8,270 words, against 8,373), closed asides 6, Advanced 18.

- Section 7 rebuilt around what is known: the 138.2 ms bound first (1.39 times one GPU; 128.7 ms at one call's 74.0), the wire too slow for this work, about 2.2 ms on two H100s; then the traced timeline; DDP's 0.0 ms overlap as an open finding in one sentence, with the streams test and what was tried in one closed aside. Tensor parallelism moved to a closed aside with a one-sentence pointer, now with the column split of the first matrix, the row split of the last, and backward's two all-reduces (the gradients with respect to each block's input are partial sums). The opening's question no longer promises why the sum does not hide.
- Expert error 1 applied: the 23 middle sums run 2.3 to 3.2 ms (most about 2.4; `lesson_numbers.py` now excludes the first bucket's 3.4). Expert error 2 not applied as given: the step list renders numbers 1 to 5 with Setup as 1, so 48.7 and 49.2 are steps 4 and 5 as the reader sees them (the list's own "third and fourth steps" refers to 51.0 and 48.7, steps 3 and 4); the text now says "steps 4 and 5".
- Section 4: plain sentence on host memory's rated 57.6 to 89.6 GB/s (arithmetic in a closed aside), cited to AMD's 9950X page; what peer-to-peer would buy; x16 slots would not lift the shared cap; "host bridge" as the one name, root ports once; what `a` and `b` are.
- Section 6: 25 GB/s per link each way, two lanes per direction; each GPU sends 450 in total, shared among the others; "the published 450 against the measured 28.65".
- Smaller: PCIe packets; "the host side, not the wires"; the opening caption's gaps; the ring pays off as p grows; broadcast's two copies named; the protocol bump; DDP's buffers; Llama 3's pipeline, context and data parallelism; lessons 6 and 7 linked in the opening (the page never said lesson 7 was coming).

## Review round 5 (2026-12-18)

Applied from `fix_r5.txt` (cold read v5, expert v5). No runs. Reading 36 min (8,261 words, against 8,270), closed asides 6, Advanced 18.

- Section 5: the measured prose became a table, one row per collective (bytes each GPU sends at p = 2, fixed cost, 1 GiB time, algbw, busbw; the all-gather, reduce-scatter and broadcast floors 9.8, 9.9 and 11.1 us come from the warm run), with n's convention stated once above it and two sentences after it (busbw, and broadcast's two copies). Broadcast's busbw factor is 1 (nccl-tests PERFORMANCE.md).
- Section 4: the totals behind the host-side cap are a table by run and value (staged copy about 48, both directions 51.0, two copies in 48.7, two out 54.9, four 49.2), no step numbers in prose. Expert error applied: peer-to-peer would skip host memory, though not the host bridge, which may be the shared limit.
- Section 7: the two bounds in one sentence with their sources (83.5 ms in the step: 138.2; 74.0 alone: 128.7); "last transformer block"; "critical path" dropped from the main line (kept, defined, in the aside); the H100 comparison against an estimated 21 ms of compute (95.9 ms x 220.7 / 989.5, labelled an estimate) with the last bucket's 0.65 ms exposed (293.4 MB at 450 GB/s); Llama 3's other parallelisms linked to LLM training lesson 6.
- Section 1: "what traffic in both directions, and from both GPUs, shares on the host side". Opening caption: 91.4 ms of kernels against 95.9 ms of wall clock.
- Paid for: section 1's links and encoding sentences tightened, the token's 10.2 us left to the tensor-parallelism aside, the ring's p = 2 remark folded into "Why a ring", shorter Tempting box and section 4 sentences.

## Review round 6 and final polish

Round 6's newcomer read put every section at 4 or 5 (opening 5, sections 1, 2, 4, 5, 6 and 7 at 4, section 3 at 5). The expert found one error, caused by a round-5 change; this polish fixed it and the rest, checked against the runs and the world:

- Section 7's H100 estimate is now a floor: "at least about 21 ms" (95.9 ms x 220.7 / 989.5 = 21.4), saying that 220.7 is the bench's measured rate, 989.5 the H100 SXM's datasheet peak that no H100 reaches, and that memory-bound kernels gain only about 2 times (3.35 TB/s against 1,684 GB/s, world `published.json`); NVIDIA's H100 page added to the sources line. Last bucket "about 0.7 ms" (0.65).
- Summary: the "What a datacenter node does instead" row now sets the H100's 2.2 ms against its own (at least about 21 ms) compute, not the bench's 96; the collectives item says busbw is algbw normalised.
- One main-line number for the gradient sum, 74.0 ms at 13.1 GB/s; the opening caption says once that inside the step its kernels ran 83.5 ms, 13% longer (83.5 / 74.0 = 1.128), in 25 calls. "Which run gave which number" is now a three-row table; the first runs' 89.3 ms at 1 GiB dropped from the Reading tab (still in A1 and the runs).
- Smaller: the opening's 91.4 against 95.9 ms "probably" (no one-GPU trace); the Llama 3 parentheses merged; host memory "the number of memory modules fitted, which this page could not read"; the ring stepper says which chunk each GPU sends; busbw x 1 for broadcast explained; gradient accumulation in section 7's Tempting box; section 3's 64 KiB given as 65.5 KB; sections 4 and 5 now put the heading before the figure (s3L before s3R in the source).
- Paid for by trims in sections 5, 6, 7 and the summary: audit core 8,254 words against 8,261 before; reading time unchanged.
