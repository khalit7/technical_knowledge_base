# Local inference: llama.cpp, GGUF and one machine: sources, runs and how to rebuild

**Since 2026-12-21 this page is lesson 9 of the inference and serving course** (section "Rebuilt as lesson 9" at the end). The sections between here and there describe the earlier page, whose Reading is now the Advanced tab (`t-adv`, parts `30_tab_adv_a.html` to `30_tab_adv_z.html`, moved with plain `mv` from `20_read_a.html` to `20_read_z.html`).

Child page of Topic: inference-and-serving. Built 2026-10-10; rebuilt 2026-10-23 to the teaching contract, absorbing the sibling Model formats (see the rebuild section below). Tabs: Reading (`t-read`, parts `20_read_a.html` to `20_read_n.html`), File explorer (`t-bytes`), Fit and speed (`t-fit`), Further reading (`t-more`). Ids and classes use the `lo-` prefix; parts absorbed from Model formats keep its `mf-` prefix; since 2026-11-12 also `stg-` stages and `sx-` step lists. Storage key `lo-tab`.

## Machine and versions (every "measured here" number)
Apple M1 Pro laptop (10-core CPU, 16-core GPU, 16 GB unified memory, 200 GB/s by Apple's spec), shared with other agents: every run records the one-minute load average. llama.cpp Homebrew 0.5.0 (build 11146, commit 7fe450e19), MLX 0.32.3 with mlx-lm 0.32.0, Ollama 0.40.1 (the installed app's binary, run as a separate server on a scratch port with a scratch model store). Source read at those versions (Ollama at tag v0.40.1, commit cf2a313a).

Models (downloaded to a scratch folder, never the repo): Qwen/Qwen3-1.7B @ 70d244cc and Qwen/Qwen3-4B @ 1cfa9a72 safetensors (sha256 matched the Hub), converted here to F16 GGUF with llama.cpp b11146's `convert_hf_to_gguf.py`, then quantized with `llama-quantize`; Qwen/Qwen3-4B-GGUF Q4_K_M @ bc640142 (the official file, measured as one more point). MLX variants converted here with `mlx_lm convert`. Perplexity text: WikiText-2 raw test. Importance-matrix calibration: bartowski's calibration_datav3 (gist eb213dcc..., sha256 200e109b...), checked to share no 60-character passage with the test text.

## Scripts (`scripts/`, copies of what ran)
| Script | What it does |
|---|---|
| `qladder.sh` | One model's ladder under the shared bench lock: F16 base logits (`llama-perplexity --kl-divergence-base`, 40 chunks of 512), `llama-imatrix` over the calibration text, then per type: `llama-quantize` (with `--imatrix` for `+i`), `llama-bench -p 512 -n 128 -r 5 -fa 1`, `llama-perplexity --kl-divergence`; deletes each file after measuring. |
| `speedpass.sh` | Speed only, a second pass at another time (re-quantizing), so speed has two passes with their loads. |
| `collect_q.py` | Compacts a ladder run into `results/q17.json`, `results/q4b.json`. |
| `blocks.py` | Reads one real block (blk.14.attn_q row 0) from the F16 and quantized GGUFs with gguf-py: stored scales and codes, dequantized values, tensor-type mix per file. |
| `mlxq.py`, `mlxjob.sh` | MLX conversions of Qwen3-1.7B and their perplexity and KLD against MLX bf16 on the same token ids and windows as llama-perplexity; `mlx_lm benchmark`. |
| `srvlab.py` | llama-server experiments (defaults, slots sweep, split against unified KV, context shift, cache reuse, router mode); each starts its own server on port 8170 and stops it. Load generator: the parent's `src/bench/scripts/loadgen.py`. |
| `ollamalab.py` | Ollama 0.40.1 on port 8172 with a scratch store against llama-server on the same GGUF. |
| `conv.sh` | The conversions. |

## Data and checks
- `gen_data.py`: reads `results/`, imports the parent's `src/plan/plan.py` (model shapes from config.json, unchanged) and writes `parts/20_js_lo_data.js` (`window.LO`) and `out_lo_data.json`. Every number the prose quotes is in `LO.facts`, filled into `<span data-lo="key">`.
- `check_data.py`: the page embeds exactly `out_lo_data.json`; every `data-lo` key exists; facts recomputed from results; bits per weight from block structs.
- `check_ui.mjs <shots dir>`: puppeteer, 390 px dark and 920 px light, every control; since 2026-11-12 it also asserts that the three 2D Reading animations play once in view and the File explorer widget does not.
- `check_stages.mjs [shots dir]`: the 2026-11-06 rollout checks (below).
- `viz_ideas.md`: visuals built and rejected.

Rebuild: `python3 -I gen_data.py && (cd formats && python3 -I gen_data.py) && sh build.sh && python3 -I check_data.py && (cd formats && python3 -I check_data.py) && node check_ui.mjs <scratch shots dir>`, then from the repo root `sh html_utils/checkpage.sh technical_knowledge_base/systems_and_performance/topic_inference_and_serving/local_and_on_device_inference` and `node technical_knowledge_base/systems_and_performance/topic_inference_and_serving/local_and_on_device_inference/src/check_stages.mjs <shots dir>` (about five minutes).

## Speed measurements on a shared laptop
Other agents used the same GPU, and the load average does not see GPU use. Speed was therefore measured in up to three passes at different times (the ladder itself, `speedpass.sh` pass 2, pass 3); the page uses the fastest pass per file (another job can only slow a run) and shows every pass in the Quant ladder tab. Qwen3-4B's ladder pass and pass 2 overlapped another agent's job after the shared lock went stale during a long item (the lock was taken over after 45 minutes without a touch; later runs kept a background toucher), so Qwen3-4B speeds come only from pass 3; its quality numbers do not depend on timing. The reduced Qwen3-4B ladder (no IQ1/IQ2/IQ3_XXS files) is why: those quantizations took 30 to 50 minutes each under contention, and Qwen3-1.7B covers them.


## Build additions (2026-10-23)
- `bake_facts.py` (run by `build.sh`): writes every `<span data-lo>` and `<span data-mf>` number into the static HTML, so the prose numbers show without script and `html_utils/ledger.py` can find them. The script still fills them at load (same values).
- `formats/`: everything Model formats measured on 2026-10-11 (its `results/`, `scripts/`, `inputs/research_2026-10-11.md`, `viz_ideas.md`), with its `gen_data.py` (writes `parts/20_js_mf_data.js`, `window.MF`) and `check_data.py` (embedded MF equals a fresh build; prose numbers typed into the parts match `results/`). Its scripts, versions and models are as recorded in that page's README: PyTorch 2.14.1, transformers 5.19.0, safetensors 0.8.0, onnx 1.23.2, ONNX Runtime 1.31.0, gguf-py 0.19.0, llama.cpp b11146, mlx 0.32.3; Qwen3-0.6B @ c1899de2, the Unsloth Qwen3-0.6B BF16 GGUF @ 50968a44.
- JS parts from Model formats: `22_js_mf_read.js`, `23_js_mf_pickle.js`, `24_js_mf_charts.js`, `25_js_mf_conv.js` (was its Conversion map tab), `31_js_bytes.js` + `31_tab_bytes.html` (File explorer). `25_js_lo_ladder.js` is the old Quant ladder tab's code, now drawing inline. `26_js_lo_hero.js` was the hero (removed 2026-11-12; Fig. 1 is `40_js_sc_hero.js`). `21_js_rd_common.js` and `99_js_tabs.js` are the skill templates (recopied 2026-11-12: animations now play once in view).
- `check_ui.mjs`: every control in every tab at 390 dark and 920 light, plus a motion check (inverted 2026-11-12: the Reading animations play once in view; the File explorer widget never moves by itself).

## The 2026-10-23 rebuild: what changed and why
- **Top**: the core sentence (speed = bandwidth / bytes per token; fit = weights + KV inside the GPU's share of memory; so choose a file and an engine), a new static hero (one 2.49 GB file in the M1 Pro's memory to scale, and the bytes each token reads with its 80 and 23 tok/s ceilings against the measured 43.2), "You need" (the parent; Quantization and Precision owns the methods; Distillation and small language models owns model choice), new terms, the stack diagram. The local-against-datacenter table and versions are a closed reference block.
- **Model formats folded in** as section 3, "The file": three layers, what a file holds, pickle, safetensors, GGUF, MLX layout, ONNX, the repo and compressed-tensors, conversions, loading, choosing; compiled artifacts closed; on-device formats merged into section 11's runtime table; ternary packing merged into section 10; the Q4_K_M recipe and super-block layout merged into section 4 (one explanation, not two); the tied-embedding duplicate told once (section 3) and used in section 4. Its mistakes and interview questions merged with this page's (closed).
- **Lab tabs moved into Reading** beside the claims they prove: speed against size (section 1), quality against size (section 5), every-file table and every llama-server/Ollama/CPU run (closed blocks), the conversion map (section 3). Remaining tabs are tools used across the page: Fit and speed, File explorer.
- **Depth closed**: CPU against GPU, transfer notes, pickle security history, safetensors limits and shards, GGUF splitting, history and parser CVEs, ONNX operator detail, repo files, published loading numbers, TensorRT, _S/_L recipes, the hand-decoded blocks, newer-model and benchmark evidence, server options and metrics, MLX modes and multi-Mac, LM Studio versions, published two-card numbers, the dual RTX 5090 setup, the very-low-bit products table, the per-runtime table, mistakes, interview.
- **Section numbers** now: 1 speed, 2 fit, 3 the file, 4 quantisation, 5 types measured, 6 llama-server, 7 MLX, 8 Ollama and LM Studio, 9 NVIDIA, 10 very low bits, 11 phones. References in `gen_data.py` and the JS were updated.

## Length judgement
| | Before (2026-10-23 audit) | After |
|---|---|---|
| Reading, core (230 words a minute, `audit_pages.mjs`) | 49.0 min (this page) + 34.4 (Model formats) | 52.2 min (first pass), 39.6 min (second pass) |
| Reading, closed details | 3.5 + 1.5 min | 35.5, then 53.2 min |
| Other tabs, core | Quant ladder 3.2, Fit 3.0, server lab 4.5 (+ Model formats: explorer 3.6, conversion map 2.6) | File explorer 3.6, Fit 3.0 |
| Visuals drawn inline in Reading (SVG, audit count) | 3 (+ 0 on Model formats) | 6, plus 10 HTML charts and steppers absorbed from Model formats |

**Second pass (2026-10-23, at the lead's request: core towards 35 to 40 min, no unit lost).** Section 3 now keeps one short paragraph per format beside its visual (layers, what a file holds, pickle stepper, safetensors hex, GGUF map, MLX groups, ONNX, repo, conversion rules and map, loading bars, choosing table); the byte layouts, measured tables, edge cases and provenance are closed blocks. The same treatment in the other sections: the KV-read and prefill numbers, the Mac working set, the calibration caveat and how-to-check boxes, how quality was measured, three of the seven ladder lessons, slot choice, context shift mechanics, MLX background and server limits, Ollama's runner paths and adds, the Ollama method, LM Studio, the layer-against-tensor-split detail and the ternary measurements each became a two-line core summary plus a closed block holding the original text. Restatements the merge created were reduced to cross-references (the tied-embedding duplicate is told in section 3 and referenced in section 4; mmap is explained once, in section 3). Every visual stays inline (audit: 6 SVG visuals plus the HTML charts). Header: "Reading: 40 min, plus 53 in closed details."

Why about 40 minutes is right (the first pass argued for 52): the page now owns two subjects that used to take 83 minutes of core reading plus 17 of lab tabs across two pages, and it carries every non-fat unit of both (ledger below). The core is what is needed to choose and run a model locally: the two rules (bandwidth, fit), what is in the file and what loading it costs, how the quantised types work and what each costs measured, and the four engines' real defaults and traps. About a fifth of the core words are captions, script-rendered results and the opcode listing of the pickle stepper. Everything that is evidence, provenance, history or a per-item list is closed (35 minutes, optional).

**Third pass (2026-11-16, condensing the longest pages): 48 to 42 min core, 53 to 49 closed.** Restatements cut: step lists that repeated their own intro paragraphs (Fig. 1, 3, 4, the block stepper, the cache-reuse lists), closed blocks that opened by restating the core sentence above them (pickle, safetensors, GGUF, MLX, ONNX, the repo, conversions, mapping, context shift, how quality was measured, why small models average more bits, layer against tensor split, what MLX is), and the closed common-mistakes list, every item of which restated a section (its 18 units are labelled fat; the facts stay in their sections). Interview answers that restated sections were dropped; the three that derive something new stay. Moved into closed blocks: the bits-per-weight source note, the exact use_more_bits rule, the Ollama history correction, Ollama's speech endpoint, the MLX ladder table, the context-shift and router runs, the MacPaw Neural Engine numbers, BITCOS's bitmap packing (now in its table row), and the perplexity-against-KLD lesson. Thirteen pairs of adjacent closed blocks were merged. The format table lost its "Reach for it when" column, which repeated the Choosing a format table (LiteRT's "especially vision and audio" moved there). The garbled ternary sentence in section 10 was fixed. dtypes now point to Numerical computing, which owns float formats.

Why 42 and not 35: the page still owns two subjects (local engines and model formats, merged from a sibling), every visual is inline with its step list (four 3D stages, three animations, the conversion map, the charts), and about a fifth of the core words are figure captions, script-rendered results and step lists for the stepper modes that `check_stages.mjs` requires. Pushing further would mean closing the decision tables (choosing a format, choosing an engine, Ollama's defaults) or the measured results the prose cites, which are what a reader comes for. The ledger: 796 units, problems 0 (fat rose from 39 to 85: the restated mistakes, interview answers and headings).

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
785 units: core 354, depth 395, fat 36 (after the second pass; 523 / 226 / 36 after the first). Labels were recomputed from where each key now sits: core when outside a closed block. 449 were drafted from this page's old build and 308 from Model formats' (ids `mf*`, section prefixed "absorbed from model_formats", `where` empty: they live here), both with the prose numbers filled in; 28 were added by hand for script-rendered charts, tables and steppers (ids `hand*`), keyed to their static titles. Keys were chosen per unit as the most distinctive phrase (a number where possible) of the unit found on the new page, labelled core or depth by whether it sits outside or inside a closed block, and checked: every number of every non-fat unit is on the page or in its embedded data (section 10 now gives log2 3 as 1.585, as Model formats did). Fat units carry a `note` (wind-ups, headings, tab pointers, interview answers that restated a section). Model formats' own ledger listed its 320 units labelled `owned:` this page (19 fat) and checked with problems 0; it was never committed, and the `model_formats/` folder was removed when the page was merged here (2026-10-23).

## Departures
- The page is long because it absorbed a sibling; it is still one owner per concept (formats and local engines both live here).
- The dual RTX 5090 setup is reasoned from sources, not run (closed block).
- The conversion map's default node changed to GGUF BF16 so its first view shows one lossless and one lossy route instead of nine.


## The 2026-11-06 rollout (split layout, 3D stages v2), done 2026-11-12
Briefs `rebuild-page.md` and the layout-rollout brief (retired; in git history). Templates copied unchanged: `02_split.html` (in `build.sh` after `01_head.html`), `25_js_s3.js`, `21_js_rd_common.js`, `99_js_tabs.js` (key `lo-tab`). The page's `#t-read .an-ctl` rules skip `.stg-bar`; `build.sh` writes the em-dash detector's character as bytes. The static SVG hero `26_js_lo_hero.js` is gone (Fig. 1 replaces it); the never-autoplay check in `check_ui.mjs` is inverted.

**No new runs.** The four scenes read the page's own data at load: `LO.q` (llama-bench speeds and file bytes measured on this laptop), `LO.hw` (makers' memory sizes and bandwidths), `LO.models` (KV bytes per token from the configs), `LO.facts.wsGB` (measured working set). Derived numbers in the step lists (ceilings 93, 157, 163, 64, 719; the 11 GB spill) are checked against that data by `check_stages.mjs`, as are the cache-reuse and safetensors step lists (`LO.reuse`, `MF.tinySt`).

| Tab | Section | Layout | Visual | Step list |
|---|---|---|---|---|
| Reading | Top: core idea | split | **3D** `stg-hero` (Fig. 1): the M1 Pro's 16 GB pool to scale, Qwen3-4B Q4_K_M+i weights and full-context KV, bytes per token, ceilings 80 and 23 against the measured 43.2 | yes, 5 |
| Reading | You need, new terms | full width | none | no |
| Reading | The stack | split | **3D** `stg-stack` (Fig. 2): llama.cpp and MLX stacks, file to apps, one Ollama request down | yes, 6 |
| Reading | Running examples, reference block | full width | none | no |
| Reading | 1 Bandwidth | split | **3D** `stg-bw` (Fig. 3): four Qwen3-1.7B files, GB per token against ceiling and measured speed, then the 16K KV cache | yes, 6 |
| Reading | 1 The ceiling | split | 2D scatter, every file (two modes) | no |
| Reading | 1 Prefill, CPU against GPU | full width | none (closed blocks) | no |
| Reading | 2 Will it fit | split | **3D** `stg-mem` (Fig. 4): a Mac's pool against system RAM, PCIe and a 32 GB card | yes, 6 |
| Reading | 2 Why a Mac has one pool | split | **real image**: an M1 package on a Mac mini board (CC BY-SA 4.0) | no |
| Reading | 2 When it does not fit | full width | none | no |
| Reading | 3 Intro, every format | full width | layer cards | no |
| Reading | 3 What a file holds; dtypes | split x2 | 2D repo bar; 2D bit strips with a value box | no |
| Reading | 3 Pickle | split | 2D stepper, three modes | yes, 8 + 5 + 7 |
| Reading | 3 safetensors; GGUF; MLX | split x3 | hex dump; 2D byte map; 2D group layout | no |
| Reading | 3 ONNX; the repo | full width | none | no |
| Reading | 3 Conversions; loading | split x2 | 2D conversion map; 2D load bars | no |
| Reading | 3 Choosing a format | full width | table | no |
| Reading | 4 The idea: a scale per block | split | 2D stepper, five formats | yes, 5 |
| Reading | 4 Three generations | full width | table | no |
| Reading | 4 Recipes | split | 2D type-mix bars | no |
| Reading | 4 Importance matrices | full width | predict | no |
| Reading | 5 Types measured | split | 2D quality scatter (log, four views) | no |
| Reading | 5 What the ladder teaches | full width | none | no |
| Reading | 6 Slots | split | 2D bars and line | no |
| Reading | 6 Cache reuse | split | 2D stepper, two modes | yes, 5 + 5 |
| Reading | 6 Context shift, router, options | full width | none | no |
| Reading | 7 to 11, depth | full width | tables | no |
| File explorer | Field walk | split | 2D widget (long-replay rule b: reader-driven, never autoplays, no step list) | no |
| File explorer | Tensor and file tables | full width | tables | no |
| Fit and speed | Calculator | split | 2D lab (controls, memory bar, numbers) | no |
| Fit and speed | Check against measured | full width | table | no |
| Further reading | | unchanged | | |

Kept 2D and why: the speed and quality scatters (many files, a log axis, a ceiling curve), the slots bars and line, the dtype bit strips, the byte maps, the type-mix bars, the load bars and the calculator all read best flat; the three 2D steppers draw a 32-weight plot, an opcode listing and token bars, which depth would not clarify. The 3D figures carry the spatial ideas: where the bytes sit (one pool against two memories), the stack as layers, and bytes against speed side by side. The pickle stepper's 13 key opcodes were grouped into 8 explained stretches (long-replay rule a). The File explorer's field walk is a widget (rule b).

Real image: one, the M1 package photo (memory beside the processor in one package), credited in `img/CREDITS.md`; the caption's claim is sourced to Apple's M1 announcement. No RTX 5090 board photo was added (the PC side's point is the separate memory and the link, which Fig. 4 draws).

### Length judgement
| | Before (2026-11-12, `audit_pages.mjs`) | After |
|---|---|---|
| Reading, core | 9,340 words, 40.6 min | 10,971 words, 47.7 min |
| Reading, closed details | 12,247 words, 53.2 min | 12,247 words, 53.2 min |
| File explorer, core | 3.6 min | 3.9 min |
| Fit and speed, core | 3.0 min | 3.0 min |
| Visuals in Reading (audit count) | 6 | 10 (4 of them 3D stages), plus the HTML charts and steppers, plus one photo |

Why about 48 minutes is right: the extra 7 minutes are the step lists of the four new figures (about 1,000 words) and the captions of the three 2D steppers, which were drawn by script before (not counted by the audit) and are now the static step lists on the left; the removed predict box in section 1 and the old stack table were folded into the lists. Nothing was added to the closed blocks. Each step list replaces a paragraph a reader would otherwise need beside the figure; the prose around them was not lengthened.

### Ledger
796 units: core 362, depth 395, fat 39 (problems 0). Eight units were added by hand for the new figures (`hand29` to `hand36`); five keys were updated where the rewording moved them (lo30, lo31, lo32, lo34 in section 1; mf271 in the File explorer). The root's ledger check stays at problems 0.

## Rebuilt as lesson 9 (2026-12-16 course), 2026-12-21

**What changed.** The page became lesson 9 of the from-zero inference and serving course: "how do you serve one person on their own machine, and what changes when the GPU is small or absent?", taught on the course's running world, the desk (Qwen2.5-7B-Instruct, the RTX 5090, now with its CPU too). New Reading tab (`20_read_a.html` to `20_read_i.html`): an opening with the puzzle (five measured speeds), seven core ideas (GGUF; block quantization, Q8_0; K-quants and recipes, Q4_K and Q4_K_M; the bandwidth rule on one machine; partial offload; a local server, llama-server and Ollama; unified memory, Apple silicon and phones), and a summary with formulas, a "which is which" table, the puzzle answered and the terms table. Every number in it is an `@@key@@` filled from `out/l9.json`, written by `code/l9_numbers.py` from `runs/` and `inputs/`. Figures: `27_js_l9_figs.js` (static diagrams; the Q4_K zoom and the context buttons are reader-driven), data `22_js_l9_data.js` (generated). The earlier Reading moved whole to the Advanced tab with an opening (what it measured, on which machine, which Reading section each A-section extends) and a corrections box (RTX 5090 datasheet against measured bandwidth; the "40 times" FP16 claim; peer-to-peer forum post; vLLM NVFP4 claim; versions; the 1.2 TB/s figure; Ollama refusing, not truncating, a too-long request on 0.32.15; Q4_K repacking on CPUs). Title changed to "Local inference: llama.cpp, GGUF and one machine" (pages.json still has the old title: not edited here).

**Runs (all 2026-12-21, under the bench lock, owner inf-l9; llama.cpp b13525, commit a902b6a, CUDA build; timings rough).**
- `code/l9_membw.c`: OpenMP read of a 4 GiB array, 1, 2, 4, 8 threads, 5 passes after a warm-up: 51.4, 55.2, 55.4, 56.4 GB/s (median). AMD Ryzen 9 9950X, 16 cores, 32 threads; at most 8 threads used on this shared machine.
- `code/l9_runs.py` steps `membw`, `cpu` (CUDA_VISIBLE_DEVICES empty, 8 threads, 3 repeats), `gpu` (GPU 0, 5 repeats), `offload` (`-ngl` 0 to 28 and 99, GPU memory sampled with nvidia-smi; `--no-op-offload` at 0), `server` (llama-server on port 8091, five chats of 128 tokens, GPU then CPU), `ollama` (Ollama 0.32.15 from /usr/local/bin on port 11481 with its own model store outside the repo; the machine's system Ollama service was not touched), `extra` (llama-server at verbosity 4 for its memory log and `/props`; Ollama with Vulkan off on port 11482, and a 12,040-token document at a 4,096-token context). Every server was started in its own session and stopped by its process group. Results: `runs/l9_*.json`; logs kept outside the repo.
- `code/l9_bytes.py`: the safetensors headers and the three GGUF files (bf16, Q8_0, Q4_K_M, made by the course in lesson 8) read with gguf-py from the llama.cpp tree; one Q8_0 block and one Q4_K super-block (blk.14.attn_q row 0) decoded by hand and checked against `gguf.quants.dequantize` (both match). `runs/l9_bytes.json`.
- Published: `inputs/apple_llamacpp_4167.json` (llama.cpp discussion #4167 rows, read 2026-12-21); Ollama's context defaults (docs.ollama.com/context-length); AMD EPYC 9005 datasheet (12 channels of DDR5-6400; 614.4 GB/s is calculated); Apple's Mac Studio announcement (5 March 2025); Apple's foundation models tech report (about 3B at 2 bits); Llama 3.1 70B and the H200 from the course world's `published.json`; lesson 8's `q8_llama.json` for the GGUF files' perplexity.

**Findings worth keeping.** The CPU runs every file at 93 to 97% of bandwidth over bytes; the GPU at 78 to 94%. Threads stop helping at 4. A split model is predicted within 6% by adding the two reads (time = CPU share x 81.2 ms + GPU share x 3.33 ms). `-ngl` counts 29 parts (the output layer is part 28), so `-ngl 28` leaves layer 0 on the CPU (176.7 tok/s, not 300). With a GPU visible and no layers on it, prompts still run on the GPU (op offload, 1,962 against 181 tok/s); `--no-op-offload` gave 303, still above the CPU-only 181, not explained (noted on the page as not looked into). llama-server reserves a 32,768-token KV cache (1,792 MiB) shared by 4 slots; Ollama picks the context from total VRAM across every GPU it sees, including through Vulkan (on this two-card machine it ran on the second card at first).

**Reading time.** Before: Reading 41 min core, 49 in closed details (9,448 and 11,347 words, `audit_pages.mjs` 2026-12-21). After: Reading 32 min core plus 7 closed (7,420 and 1,636 words); Advanced 43 min plus 49 (the earlier Reading plus its opening and corrections, 9,988 and 11,347 words); File explorer 4 min, Fit and speed 3 min. Why shorter: the lesson teaches one question on the desk; the earlier page's breadth (MLX, LM Studio, pickle and model formats, very low bits, consumer GPUs, interview questions) is kept whole in Advanced, each section opening with the Reading section it extends.

**Ledger.** 796 units: core 347, depth 351, fat 98, problems 0. All 682 units of the earlier Reading relabelled to tab `t-adv`. Thirteen more units labelled fat, each navigation (old tab list, section menu, Further reading cards, self-references to the old title); eight keys updated where the Advanced opening or the "Extends Reading section" lines moved text (lo2, lo3, mf2, mf3, lo56, lo265, lo416, mf280).

**Checks.** `bash src/build.sh`; `sh html_utils/checkpage.sh` fail=0, emdash 0, errbox 1, buddy 1, clipped 0; `python3 html_utils/term_order.py` 0 problems (`terms.json`); `python3 html_utils/ledger.py check` problems 0; `node html_utils/verify_layout.mjs` only the AI buddy's `kb_index.json` fetch under `file://`; `src/check_ui.mjs` OK (now opens Reading and Advanced) and `src/check_stages.mjs` (now on `t-adv`).

## Review round 1 (2026-12-21)

Newcomer scores: sections 3 and 5 at 3, the rest 4 or 5; the expert found 8 errors and 5 doubtful points. Applied, each checked first:
- Section 5 rebuilt on time against speed: every layer moved saves about 2.5 ms (measured from -ngl 4 to 28; 2.5 by the sum), so half the bytes on the card about halves the time (42.3 ms against 81.2 by the sum, 1.9 times the speed; the measured 59% split, -ngl 16, gives 36.3 ms and 2.2 times; corrected in round 2). The figure now has a milliseconds panel (a straight line) above tokens a second. The new wrong idea is "half the model on a 25 times faster card gives half the card's speed". The sum's fractions are printed to 3 places (0.415 and 0.585), so the printed sum gives 35.6.
- Ollama: a new run, step `trunc` (its own server on port 11483, its own store, Vulkan off, GPU 0, num_ctx 4096; the machine's own Ollama service not used) -> `runs/l9_trunc.json`. A 25-message chat of 5,095 words was answered from its last 3,473 tokens, with no warning, and the model could not recall the first message's word. One 5,000-word message (7,615 tokens) was refused. The same behaviour shows in its v0.32.15 code: `server/prompt.go` chatPrompt. Section 6, the summary and the Advanced corrections box now split the two cases.
- Errors fixed: section 7 now says bandwidth is the ceiling and the share depends on chip and build (M5 Max 119.9 against M3 Ultra 92.1). The 512 GB Mac is now the M5 Ultra (Apple, 25 August 2026, 1.2 TB/s; 400 GB gives 3 tokens/s). "About 17 times coarser" (254/15). A K-quant's half bit buys both a scale and a minimum. Q6_K's layout (16 sub-blocks of 16) is in the definition. The largest weight is -0.017456, code -127. Prompt FLOP/s leave out the output layer (1.5 and 186 TFLOP/s; still 124 times).
- Doubtful points settled: --fit, the 24 cached prompt tokens, Ollama's sampling defaults (0.8, 40, 0.9, from api/types.go), its 23/47 GiB switch, and --cpu-moe against --n-cpu-moe.
- One value per quantity: section 5 uses the offload sweep's own ends and names section 4's runs. The thread sweep is named as a 64-token run. The input table is explained in section 2. The Which-is-which table gains rows for these.
- Reader questions answered in a clause each: why not vLLM at home; that this 4-bit file is not lesson 8's AWQ file; that Q8_0 is integer arithmetic, not fp8 (mmvq.cu, ggml-cpu); the 399 placeholder token rows; merge rules; why the data is aligned and that llama.cpp refuses misaligned files (gguf.cpp); a file larger than memory (aside); why 4-bit prompts are faster on the CPU; the core limit; one chat can use all 32,768 tokens (kv_unified, n_ctx_slot 32768); choosing N; PCIe defined; and F16 is not bf16. The promise to place a phone on the rule was dropped.
- Main line kept from growing (core words 7,395 before, 7,387 after, by the build's count):
  - The Apple table and the Which-is-which table moved into closed asides.
  - Section 4's code block, which repeated the formula, was removed.
  - A summary aside "Which setup for my machine" was added.
- Checks: checkpage fail=0, term_order 0, ledger 0, check_ui OK. verify_layout and check_stages show only the buddy's file:// kb_index fetch errors.

## Review round 2 (2026-12-22)

Every section scored 4 or 5. The expert found 2 errors, both in section 5. Applied, each checked first:

**Section 5**
- Exactly half the bytes gives 42.3 ms by the sum (1.9 times the speed). The measured 59% split, -ngl 16, gives 36.3 ms (2.2 times the sweep's -ngl 0).
- Each of the 28 layers saves about 2.5 ms. The output layer, moved first (0.45 GB), saves about 8.0 ms by the sum. The time is straight against GB on the card.
- The -ngl order is stated plainly: the output layer first, then layer 27, 26, and so on.
- The activations transfer is about 10 us, from the world's 9.4 us small-message figure.
- The code block was removed; the check-yourself answer now derives the two speeds.

**New run: step `small`** (`runs/l9_small.json`, bench lock, GPU 0)
- A Q3_K_M file, made with llama-quantize from the bf16 file without an importance matrix. It is 3.81 GB and reads 3.57 GB a step.
- Wholly on the card it makes 340.2 tokens a second with a peak of 4.36 GB on the card. The 4-bit file at -ngl 24 takes 4.45 GB and makes 62.2.
- Quality, with lesson 8's llama-perplexity text, settings and bf16 logits: perplexity +6.2% (Q4_K_M +2.0%); the top token is the same at 87.7% of positions (93.4%).

**Section 6**
- The Ollama runs are named.
- llama-server refuses both a too-long message and a too-long chat, per server-context.cpp.
- The limit is raised with num_ctx or OLLAMA_CONTEXT_LENGTH (envconfig).
- The shared cache holds only on auto slots; `-np` set by hand without `-kvu` splits it.
- The main line drops the input-table row and the nvidia-smi line. Which-is-which now names the log's 589 MiB "unaccounted".

**Section 7**
- The ceiling (bandwidth) and the share (chip and build) are now separate. Speeds run from the M1's 14.2.
- The shares are 40 to 84% for Macs and 93% for the desk's CPU. Why the Ultras are low is not known here.
- The M4 Max to M5 Max share gain is given: 1.44 times the speed for 1.12 times the bandwidth.
- The dashed line uses the Macs' 3.82 GB file, so the desk's own ceiling sits 13% lower.
- The phone bandwidth claim was dropped.
- The summary gives the range to expect on an unknown machine.

**Other sections**
- Section 3 opens with what a code means and notes that the file's 4.68 GB includes the 0.31 GB input table.
- The pointer in section 1 and the opening's card wording are fixed.
- Section 4 compares served one-user times: vLLM's 9.71, 6.11 and 4.09 ms against llama-server's 3.90 on the 4-bit file, a different file. Bare llama-bench times were not compared with served ones.

**Space**
- The thread sweep moved to an aside, and the CPU server timings to the server-speed aside.

**Totals and checks**
- Core words: 7,387 before, 7,381 after.
- checkpage fail=0, term_order 0, ledger 0, check_ui OK.
- verify_layout reports only the buddy's file:// fetch.

## Review round 3 (2026-12-22)

Newcomer: section 3 at 3, the rest 4 or 5. The expert found 3 errors. No new run. Applied, each checked first:

**Section 3** now starts from one sub-block:
- Two plain numbers (step 0.002233, lowest value -0.01754) and one weight coded and read back.
- Why a super-block: 16 bits each would cost 1 bit a weight, and the super-block halves that.
- Then Q4_K's 144 bytes, then the recipe.
- Q6_K's layout moved to the recipe aside.
- The definition box stays first (course rule) but holds one idea.
- On quality: the measurement, not the 13 times larger weight error, says how much is lost.

**Section 7**
- The "newer GPUs raised the share" sentence is replaced. In discussion #4167 (read 2026-12-22, row added to inputs/) the M2 Ultra goes from 94.27 on 8e672ef to 125.21 on c1d0e7a with flash attention, 1.33 times on the same chip, so chip and build cannot be separated. The M2 Ultra reaches 60% on the newer build.
- The desk's share is against a measured bandwidth.
- Phones: no speed is given, since none was found published with its bandwidth.
- The narrow summary figure drops the M5 Ultra label, which overlapped the card's points.

**Summary**
- The setup table is corrected: a split gives about twice the CPU's speed; a machine reaches 40 to 93% of its ceiling.
- The 3-bit file is "with a short context". The two are level near 9,200 tokens (8,900 beyond the 256 both peaks already held; corrected in the final polish): at 32,768 tokens the 3-bit file needs 6.22 GB against the split's 5.98 (computed in l9_numbers.py).

**Section 6** (the paragraph after the memory table)
- The paragraph is unpacked: the cache is reserved at start; each server's context length; what each does when a chat outgrows it.
- Plan on nvidia-smi's 7.04 GB: an 8 GiB card leaves about 1.5 GB.
- Slots, -np/-kvu, --fit, the cached prompt tokens and the source files moved to a new aside.
- The defaults table drops its speed row.
- Raising Ollama's limit: num_ctx in its own API, PARAMETER num_ctx for its OpenAI API (Ollama docs), or OLLAMA_CONTEXT_LENGTH.

**Section 5**
- The activations note now gives 14 KB over PCIe 5.0 x8 (rated 32 GB/s), about 0.5 us, and PCIe is defined here.
- One CPU baseline in the main line.
- The 1.15 GB figure is dropped.
- "95% of the summed time".

**Smaller fixes**
- Section 2: the w_back comment is fixed, and the cost of block size is answered (16/n bits).
- Section 1: the mapping sentence is split; safetensors can be mapped too; GGUF is a container.

**Not applied:** dropping the vLLM comparison. Its 4.09 ms is lesson 8's own repeated run (runs/q8_awq.json, median of 3: 4.088, 4.091, 4.093), not only the world's smoke run. Its source is now named.

**Totals and checks**
- Core words: 7,381 before, 7,379 after.
- checkpage fail=0, term_order 0, ledger 0, check_ui OK. verify_layout reports only the buddy's file:// fetch.

## Final polish (2026-12-22)

Round 4 scores: opening 5, s1 4.5, s2 5, s3 4, s4 5, s5 4, s6 4, s7 4, summary 5. The expert found 3 wording errors and 3 doubtful points. Changed:

**Section 3**
- Definition: of the types on this page only Q4_K stores a lowest value (Q6_K and Q3_K store a scale only).
- Q4_K's d is named apart from Q8_0's.
- Why a 6-bit multiple is enough: in the decoded super-block the 8 steps differ by at most 1.5 times (s from 42 to 63), so a whole multiple sets each within 1.2%.

**Section 5**
- Each layer's KV cache stays beside its layer (llama-kv-cache.cpp, dev_layer).
- Every GB is labelled as weights or card memory used, figure bars included.
- "Or a smaller file" is rewritten as three plain sentences.
- The level point moved to a new aside "Why with a short context": 9,200 tokens, not 8,900, because both peaks already held a 256-token cache. Fixed in l9_numbers.py.
- The PCIe transfer now adds a fixed delay per copy.
- The "95%" clause is dropped from the main line.

**Section 6**
- The Tempting box uses nvidia-smi's 7.04 GB (KV cache 27%).
- The gap to the log's 6.4 GB is named: 589 MiB unaccounted.
- The tokens-per-second sentence left the main line; it is in the aside.
- The Ollama error is paraphrased (the quote stays in Advanced).

**Section 7**
- The three-bracket sentence is split; "build" is defined as the llama.cpp version.
- The older Ultras' 40 to 45% is stated as not known here.
- "The M5 Pro, Max and Ultra reach higher shares than older rows of their class" (the base M5, at 79%, does not).
- The near-neighbours example, the phone byte ratio and the October note are cut.

**Section 4:** for one user the two engines are about as fast (different files and prompts).

**Opening:** "2.3 times the CPU run above".

**Summary:** unchanged in this polish.

**Space:** section 1 lost two sentences, and section 3 lost the "giving the step" clause.

**Figures:** all figures looked at, 1400 light and 390 dark.

**Totals and checks**
- Core words: 7,379 before, 7,371 after.
- checkpage fail=0, ledger 0, term_order 0, check_ui OK. verify_layout reports only the buddy's file:// fetch.
