# Hardware: choosing and sizing (lesson 13): source

Build: `bash src/build.sh` (runs `sizing.py`, then assembles `../index.html` from `parts/` with the course world's `figdata.js` and `world_draw.js` from `../../src/world`, expands the `{{text|link}}` macros and fills the reading time from `reading_time.txt`). Checks, after a build:
- `node src/check/check_numbers.mjs`: the page's sizing formulas (goodput, run cost, serving ceiling) against `out/expected.json`, and the prose numbers computed from it (96 checks, 0 failures on 2026-12-19, after expert round 1).
- `node src/chips/check_page.mjs` and `python3 -B src/chips/recompute.py`: the Chip atlas tab (embedded data, ridges, peel, growth, prose numbers).
- `node src/calc/check_calc.mjs` (507 values, 0 mismatches) and `node src/calc/check_prose.mjs` (31 checks, 0 failures): the Sizing calculator tab.
- then `sh html_utils/checkpage.sh`, `python3 html_utils/ledger.py check`, `node html_utils/verify_layout.mjs`.

## What the page is

The read-last synthesis and reference of the hardware course (course.md, row 13). It assumes lessons 0 to 12 and re-teaches none of them: each term is defined in a clause and linked to its owner. It owns the cross-lesson comparisons, the Chip atlas, the Sizing calculator and the symptom table (OWNERS row to add at publish).

Reading tab: the answer in one screen (three demands, one question, a hero roofline of four chips with six kinds of work placed on the H100's roof); 1 every chip on the same axes (13 SKUs, one axis at a time, and a table); 2 the three demands workload by workload (Llama 3.1 8B on one H100: two floors per step, a table, the measured and published communication cases, choosing by job); 3 sizing a job (does it fit, the run in four lines, goodput from lesson 12's failure model, a sizing widget for runs and serving fleets, worked runs); 4 the GB200 NVL72 against H100 headline peeled in one division at a time; 5 prices with their terms and dates, per-dollar bars on two axes, cost per million tokens; 6 the misreadings table (17 rows, symptom, cause, how to check, owning lesson); a closing paragraph of the whole course. Tabs: Chip atlas and Sizing calculator (moved from the root, corrected below), Further reading (the course in order with each lesson's time).

## Files

- `sizing.py`: every number the Reading tab computes (CPU only). Reads `chips/chips.json` and the world's `numbers.json`; writes `parts/22_js_cs_data.js` (window.CSD) and `out/expected.json`.
- `parts/`: 01_head (title changed; buddy loader), 02_split, 05z_errbox, 21_js_rd_common, 99_js_tabs (tab key `hwcs-tab`) copied from lesson 11; 10_header; 20_read_a..h, z the Reading tab; 23_js_cs.js its figures and the widget (the formulas repeat sizing.py's); 31_* the Chip atlas and 32_* the Sizing calculator, copied from the root's parts and changed as listed below; 39_tab_more Further reading.
- `chips/` and `calc/`: the two moved tabs' data, recompute and check scripts (copied from the root's `src/chips` and `src/calc`; their scripts now write into this page's parts).
- `check/check_numbers.mjs`, `ledger.json` (210 units), `root_relabel.json` (the root ledger units whose content now lives here, each with its key on this page), `reading_time.txt`, `viz_ideas.md`.

## Sources and dates

- Chip figures: the Chip atlas's vendor pages, read 2026-10-05; the HGX B300's memory from NVIDIA's HGX and DGX B300 pages (2.1 TB for 8 GPUs), read 2026-12-19; Rubin's revised 19.2 TB/s and NVLink 6 3.0 TB/s from the Vera Rubin NVL72 page, read 2026-12-18; the GB200 NVL72 and H100 headline figures from NVIDIA's product pages (as in the atlas).
- The bench (RTX 5090, GPU 0, 2026-12-18): bf16 matmul 220.7 TFLOP/s at 2,647 MHz and DRAM read 1,684 GB/s (lessons 2 and 3); the 0.5B guest's decode step (batch 1: 1,205 kernels, graph 2.40 ms, eager 5.77 ms, floor 0.59 ms; batch 64: 1,301 kernels, graph 2.823 ms) and decode rates 416 and 22,670 tokens/s, the 7B guest 3,665 (lesson 6, world `numbers.json`); PCIe and DDP runs (lesson 8).
- Published clusters: Llama 3 (arXiv 2407.21783v3: 419 unexpected interruptions in 54 days on 16,384 GPUs, 400 TFLOP/s per GPU, 3.8e25 FLOPs); DeepSeek-V3 (arXiv 2412.19437v2, "approximately 1:1", via lesson 9's Advanced A6); Llama 3 405B's link costs (lesson 9).
- Prices (on demand, per GPU-hour or chip-hour): Lambda https://lambda.com/pricing read 2026-12-18 and again 2026-12-19 (HGX H100 $4.59, HGX B200 $7.69, HGX A100 80 GB $3.19; it also lists "NVIDIA B300 SXM6" at 288 GB per GPU, $9.50) and https://lambda.ai/pricing read 2026-10-05 (H100 $3.99, B200 $6.69, A100 $2.79); RunPod https://www.runpod.io/pricing read 2026-12-18 (RTX 5090 $1.39, Secure Cloud, "Updated December 15, 2026"); Nebius read 2026-10-19 (H100 $4.50, H200 $5.40); Google Cloud TPU pricing read 2026-10-05 (v5e $1.20, v6e $2.70, v5p $4.20, TPU7x $12.00 per chip-hour).
- Lesson 12 numbers leaned on (lesson 12 was in review when this page was written; recheck them when it publishes): the failure rate (419 in 54 days on 2,048 eight-GPU servers, 3.79 per 1,000 server-days), checkpoint write 5 min, downtime 10 min, recovery 5 min, the exact goodput formula with the optimal interval by search (72.55% at 16,384 GPUs, interval 44.8 min; Young's 48.1 min; 26.96% at 131,072, 17.1 min), and the system power per GPU (1.667 kW in a GB200 NVL72 rack of about 120 kW, 1.275 kW per H100 in a DGX H100).

## Decisions

- **Bench ridge.** The hero and the prose use the bench's measured roofline (220.7 TFLOP/s, 1,684 GB/s, ridge 131); the atlas table keeps the datasheet row (209.5, 1.792 TB/s, ridge 117), and says so.
- **Training traffic.** Section 2's training row counts weight traffic only (bf16 weights read three times, gradients written once: 8 bytes per multiplied weight per micro-batch), stated as a lower bound; activations would lower the intensity, which stays far past the ridge either way.
- **Goodput applies to every run**, including small ones (8 GPUs lose 0.5%), so the worked runs show the cost before and after it. The guest runs' GPU counts are chosen so each takes about a month.
- **Per watt has two answers** (chip limit 1.47x, system share 1.93x) and both are shown; **per dollar is left unsettled** for the GB200 (no public per-GPU price), with the HGX B200 drawn hatched as a different SKU.
- **The calculator keeps PaLM's full-square 12LHQT attention convention** (stated in its text, and now beside both uses: its own list and the Reading tab's run formula); lesson 6 counts the causal half. Its published checks depend on the full count, so it was not changed.
- **The moved tabs were corrected**, not just moved: FLOPs now count multiplied weights only (an untied input table is looked up, lesson 6), which moves Llama 3.1's card-implied MFU for the 8B from 13.9% to 13.0% and DeepSeek-V3's fp8 MFU from 17.6% to 17.1%, and "61% at 32,768" to 62%; H100 and B200 prices are Lambda's of 2026-12-18 ($4.59, $7.69), the RTX 5090 RunPod's $1.39; the bench gets measured rows; the M1 Pro rows are labelled as the laptop the atlas was first built on; links to the root's Roofline lab now go to lesson 4; batch is "batch" not B; three calculator sections and four atlas charts sit in split layouts.
- **Not moved here** (left for the lead): the root's landscape section (lesson 10 and 11 own the vendors), its interview questions (each owned by a lesson), and the root's own pointers to the child pages.

## Review: expert round 1 (2026-12-19)

Report: `review/2026-12-19_expert_v1.md` (10 errors, 4 doubtful). Every number below was recomputed here (sizing.py, chips/recompute.py, calc/recompute.py) or read from the world, the lesson pages or the cited page.

Applied:
1. Goodput: "below a few thousand GPUs" now reads below a few hundred (97.5% at 185); 2,048 GPUs keep 91.09%.
2. Lesson 12's C, D, R are called illustrative (C = 5 min is the write Kokolis et al. assume; D = 10 and R = 5 chosen inside their 5 to 20 min of restart; lesson 12 says the same). Meta's "higher than 90% effective training time" now stands beside the model's 72.55% (section 2's table, section 3, the goodput and runs table notes), and a new paragraph under the worked runs gives the 405B's 26.4M GPU-hours of training, 36.4M billed at the model's goodput against the card's 30.84M, and at 90%: at most 29.3M GPU-hours, 74.6 days, $134.6M (sizing.py `l405_meta90`).
3. HGX B300: memory 262.5 GB (NVIDIA's HGX and DGX B300 pages: 2.1 TB for 8, read today), power left blank like an unstated SKU limit (Blackwell Ultra up to 1,400 W in the blog), 405B in bf16 needs 4 (3 at the 288 GB maximum). Changed in chips_data.py (so the Chip atlas's row, capacity counts and growth caption follow) and section 1. Conflicting source, reported: Lambda's pricing page lists its "NVIDIA B300 SXM6" instances at 288 GB per GPU. The GB300 rows keep the blog's 288 GB and 1,400 W; the GB300 NVL72 page's 20 TB per 72 GPUs is 278 GB, said so.
4. TPU pods: "no packet switches", with lesson 10's optical circuit switches set per job.
5. RTX PRO 6000: 503.8 TFLOP/s bf16 with fp32 sums (lesson 5, whitepaper Table 4), double per SM per clock, 2.40 times in all (188 SMs at 2,617 MHz against 170 at 2,407).
6. MBU at batch 64: one basis per figure. Lesson 6's 22.0% is against 1,792 GB/s; the widget's preset now uses the MBU derived from the world (bytes over the graphed 2.823 ms step, 23.43% of the measured 1,684), so it gives 22,670 tokens/s, 45 GPUs, $0.017 (check_numbers asserts it); a preset now computes from its exact values (fields only when edited), so the widget reads 22,670. The calculator's memory bar labels the stored weights "weights stored" (16.1 GB for the 8B) apart from the 15.0 GB read per step. `root_relabel.json` key 442 follows the rewritten MoE unit.
7. Section 3: 1,301 kernels at batch 64. Section 6 (batch 1, eager) keeps 1,205 and now adds the rest as lesson 4 does: 5.61 ms of issuing plus 0.15 ms for the GPU to finish, 5.77 ms.
8. DeepSeek-V3: 36.6B multiplied active weights (37.6B includes the 0.93B input table), in section 2 and the calculator's list (check_prose updated).
9. Calculator decode bytes: an untied input table is read one row per sequence (model.py and 32_js_calc_1core.js, dense and MoE branches); capacity still counts it. Llama 3.1 8B, batch 1, 4,096 context, H100: 15.01 GB of weights, 215.5 tokens/s, as the Reading tab. Moved with it: the 70B drill (139.0 GB read, 192.8 tokens/s; its "2 x 70.6B FLOPs" corrected to 69.5B, the multiplied weights), the 8B short-context crossover (308, was 330), the old-page FP8 64K check (151.9 tokens/s, was 145.4). check_calc 507 values, 0 mismatches.
10. Ridges: ten of the twelve datacenter chips lie between about 200 and 320; TPU v5p (166) and Gaudi 3 (500) are outside.

Doubtful points, applied: 52.9% is lesson 6's eager step with attention counted; 53.1% its compiled step by 6N only (said in section 3's aside and section 5). The full-square disclosure now sits by both uses. Lambda re-read 2026-12-19: H100 $4.59 and B200 $7.69 unchanged, A100 80 GB $3.19 (was $2.79 on 2026-10-05, kept as the earlier reading); every Lambda date on the page is now 2026-12-19, RunPod's stays 2026-12-18.

Left to the lead (outside this folder): lesson 6 still prints DeepSeek-V3's 17.6% and 35.1% (17.1% and 34.3% here); lesson 12's $3.99 H100 price is stale ($4.59). verify_layout reports 3 problems, all the buddy's kb_index.json fetch over file:// (kb_buddy.js looks for the site index 2.5 s after load, and fetch cannot read file:// URLs; this page's views stay open long enough to hit that timer, lesson 11's do not; its 01_head.html loader is identical). The build before this round gives the same 3; nothing in the page itself.

Ledger: 14 units rewritten, 2 added (the conservative model, the 405B against Meta), 210 units, 0 problems. Reading time (audit_pages.mjs): Reading 7,014 words core and 360 closed (was 6,484 and 335): 30 min plus 2; Chip atlas 3,114 and 1,078 (14 plus 5); Sizing calculator 4,238 (18).

## Review: expert round 2 (2026-12-19)

Report: `review/2026-12-19_expert_v2.md` (round-1 fixes confirmed; 7 small errors, 2 doubtful).

Applied:
1. Calculator check, old page's 5090 FP8 64K row: the note now reads 1,792 / (7.50 + 4.29) GB = 152 tokens/s (from 239 at short context, about 36% lower).
2. Old page's 70B TP8 row: the value is now this page's rule (69.5B multiplied weights, 139.0 GB read, 192.8 tokens/s), the note keeps the old page's 140 GB giving 191; it matches drill 4.
3. Section 1: "in fp8 most ridges double"; TPU v5p's and Gaudi 3's do not (fp8 at the bf16 rate). Not applied: "v5p has no fp8". Google's TPU v5p page (docs.cloud.google.com/tpu/docs/v5p, read 2026-12-19) lists "Peak compute per chip (FP8) (TFLOPs) | 459" beside BF16 459 and has no INT8 row, so the atlas keeps 459.
4. Drill 8: model FLOP/s from N = 7.50B multiplied weights (2.25e15), MFU 28.4%; the option "30%" stays the nearest.
5. Ridges rounded half up in sizing.py as in the atlas's JavaScript: the GB200 is 313 in both tabs (312.5).
6. Chip atlas, RTX PRO 6000: bf16 503.8 and fp8 1,007.6 (dense, fp32 sums) derived from the RTX Blackwell whitepaper v1.1 Table 4 as lesson 5 does; ridge 503.8 / 1.792 = 281.
7. Lambda dates now 2026-12-19 in section 1's table note, section 4 (twice) and the calculator's 405B price check; Rubin and RunPod stay 2026-12-18.

Doubtful, applied: section 1's sources add Lambda's "B300 SXM6" at 288 GB per GPU, with which 3 would hold 405B in bf16; the 405B bound at 90% says it assumes the whole run at 400 TFLOP/s per GPU on 16,384 GPUs.

Checks: check_numbers 96/0, check_calc 507/0, check_prose 31/0, chips check_page OK, checkpage fail=0, ledger 210 units, 0 problems. Reading (audit_pages): 7,080 words core and 360 closed, 31 min plus 2; Chip atlas 3,117 and 1,078 (14 plus 5); calculator 4,259 (18).
