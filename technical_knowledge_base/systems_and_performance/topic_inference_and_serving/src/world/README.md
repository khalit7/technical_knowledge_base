# The running world of the inference and serving course: the desk

Every lesson author reads this first. The course plan is [../course.md](../course.md); this folder holds the world's spec, the serving harness every lesson's scripts import (`serve_lib.py`), the four workloads, the toy server, the canonical run files (`runs/`), the canonical numbers (`numbers.json`, built by `build_numbers.py`, checked by `check_world.py`), the published numbers (`published.json`) and the figure code every lesson reuses (`world_draw.js`).

**Read "Kernels" before quoting any speed.** The bundled fast kernels of vLLM 0.35.0 do not run on this machine's driver; the desk runs on kernels rebuilt here (FlashAttention 2 and Marlin) in a separate venv. Every canonical vLLM number below is on those kernels.

## The story
**One chat service, from one user to a fleet.** A chat assistant runs on the bench (the hardware course's machine): Qwen2.5-7B-Instruct in bf16, served by vLLM 0.35.0 on one RTX 5090. Lesson 0 sends it one request and times every part of the trip; each later lesson adds users, memory pressure, long documents, fewer bytes, a second GPU or a fleet, and each new idea arrives as the answer to a measured puzzle on the same service. The first puzzle: one user's token takes about 9.6 ms, the weights' read alone takes 8.4 ms, and a naive server built on Hugging Face's `generate()` takes longer still; then a second user arrives and waits for the first to finish.

**The request timeline** is the recurring diagram (`world_draw.js` `requestTimeline`): HTTP in, chat template and tokens, queue, prefill, decode steps, stream and detokenize, slot freed. Lesson 0 draws one request; every lesson's summary lights the part it changed (`hl: "prefill"` and so on).

**The toy server** (`toy/`): lessons 0 to 3 build a server by hand in plain PyTorch over Qwen2.5-0.5B-Instruct, one mechanism per file, so the reader sees each mechanism before meeting it inside vLLM. The 0.5B is a guest: its decode is overhead-bound, not memory-bound (lesson 3 uses that as a contrast).

## Names (they must not read as notation)
The desk, the bench, the four workloads (*chat*, *edit*, *shared prompt*, *long document*), the guest models by name (the 7B, the 0.5B, the 14B). Kept free for standard symbols: **B** (batch), **S** or **n** (sequence length), **L** (layers), **T** (tokens or time), **d** (model width), **H** (heads), **V** (vocabulary). Users = requests in flight (the closed-loop concurrency); say "users", not "C".

## The bench (quoted from the hardware world, not re-measured)
Two NVIDIA RTX 5090 (Blackwell, sm_120), 32 GiB GDDR7 each, PCIe 5.0 x8 each through the CPU, no NVLink, no peer-to-peer. From `../../../topic_hardware/src/world/README.md` (canonical, 5 repeats each): DRAM read **1,684 GB/s (about 1.69 TB/s)**; bf16 matmul (8192) **220.7 TFLOP/s**; NCCL all-reduce between the two GPUs **13.2 GB/s** bus bandwidth, **9.4 us** for a small message. Driver 590.48 (CUDA 13.1). All runs here on GPU 0 unless they need both.

## Kernels (what runs, and why)
| piece | version | as installed from PyPI | on the desk |
|---|---|---|---|
| vLLM | 0.35.0, torch 2.14.0+cu130 | venv `~/kb_data/inference/venv` | `~/kb_data/inference/venv_fast`: the same packages with three kernel libraries rebuilt here |
| FlashAttention 2 (`_vllm_fa2_C`) | vllm-flash-attn 1b32c5ca | **fails**: `the provided PTX was compiled with an unsupported toolchain` | **works** (rebuilt) |
| Marlin int4 (in `_C_stable_libtorch`) | vLLM 0.35.0 | **fails** with the same PTX error (AWQ) | **works** (rebuilt): `MarlinLinearKernel` on the 112 linears |
| FlashInfer | 0.7.6.post1 (JIT) | **fails**: `BatchPrefillWithPagedKVCache failed with error invalid resource handle` | **works** with the CUDA_HOME fix below |
| Triton attention | Triton 3.8 | works (the probe used it for every number) | works; measured beside the others (`runs/vllm_backend.json`) |
| SGLang | 1.0.1, torch 2.15+cu132, venv `~/kb_data/inference/venv_sglang` | FlashInfer failed in the probe | **works** with the same CUDA_HOME fix (FlashInfer attention, its default) |

**Why the PyPI kernels fail.** `strings` on the shipped `_vllm_fa2_C.abi3.so` shows "Cuda compilation tools, release 13.2". FA2 and Marlin are built for `8.0+PTX`: their only machine code is for sm_80, so on sm_120 the driver must compile the PTX, and driver 590.48 (CUDA 13.1) refuses PTX made by a newer toolchain. torch itself ships sm_120 machine code and is fine.

**The fix taken (no root, no driver change, 2026-12-20, about 40 minutes of wall time):**
1. *A wheel built with CUDA 13.1 or older* (tried first, 10 minutes): none exists for 0.35.0. The GitHub release has only the default CUDA 13.2 wheel; wheels.vllm.ai's cu130 nightly is 0.34.0rc1 and its cu129 nightly is 0.32. Failed.
2. *Build the CUDA kernels from source* against pip's nvcc 13.0 (`nvidia-cuda-nvcc` in the venv), at vLLM 0.35.0 (commit 4cc0dd4), `TORCH_CUDA_ARCH_LIST="12.0"`, ninja `-j 6`, in `~/kb_data/inference/build/`, a CPU job (no bench lock). Three traps: CMake refused gcc 11.4 ("GCC >= 13 is required to build vLLM with CUDA"; only DeepGEMM needs it, so the check was turned into a warning locally); configure stalled cloning flash-attention's ROCm submodules (the flash-attention source was moved out and given through `VLLM_FLASH_ATTN_SRC_DIR`); and FlashInfer's linker took the system's CUDA 11.5 `libcudart.so` (next). Only the three targets were built (`_vllm_fa2_C`, `_C_stable_libtorch`, `_moe_C_stable_libtorch`; 190 steps, 17 minutes) and copied over the shipped ones in a copy of the venv, `venv_fast`. `strings` now shows "release 13.0"; the 7B serves on `FLASH_ATTN`, and the AWQ checkpoint's log picks `MarlinLinearKernel`.
3. *FlashInfer's "invalid resource handle"*: its JIT links `-L$CUDA_HOME/lib64 -lcudart`; pip's CUDA 13 has no `lib64`, so the linker found the system's `libcudart.so.11.0` and the kernel ran against a second CUDA runtime, whose stream handles the first one does not know. Fixed by giving every engine a `CUDA_HOME` (`~/kb_data/inference/cuda_home/<venv>`) with `lib64` and unversioned library links, and a fresh JIT cache (`FLASHINFER_WORKSPACE_BASE`). `serve_lib.engine_env` sets both; SGLang's FlashInfer works the same way.

**For lessons**: lesson 6 tells this as the install story on new hardware (three failures, three causes: a PTX newer than the driver, an old system CUDA picked up by a JIT linker, an old system compiler). Every canonical number says its attention backend; `check_world.py` fails if a canonical vLLM run is not on FlashAttention 2.

## The engines
| engine | version | venv | start (the harness builds this; `Server.describe()` records the exact command) |
|---|---|---|---|
| vLLM | 0.35.0 + the rebuilt kernels | `venv_fast` (falls back to `venv` without `venv_fast/.desk_ok`) | `python -m vllm.entrypoints.cli.main serve Qwen/Qwen2.5-7B-Instruct --port 8011 --revision a09a3545... --tokenizer-revision a09a3545... --attention-backend FLASH_ATTN --generation-config vllm --gpu-memory-utilization 0.9` |
| SGLang | 1.0.1 | `venv_sglang` | `python -m sglang.launch_server --model-path Qwen/Qwen2.5-7B-Instruct --port 8011 --enable-metrics --revision a09a3545... --attention-backend flashinfer` |
| llama.cpp | b13525 (CUDA 12.8 release build) | `~/kb_data/inference/llama.cpp` | `llama-bench`, `llama-server` |
| the toy server | this folder | `venv` | `toy/serve_http.py --port 8020` |

Environment for every engine (`serve_lib.engine_env`): `CUDA_DEVICE_ORDER=PCI_BUS_ID`, `CUDA_VISIBLE_DEVICES` (0, or 0,1), 8 CPU threads, `nice -n 15`, the `CUDA_HOME` above, `HF_HUB_OFFLINE=1` (pinned snapshots, never a silent download).

**vLLM 0.35.0 defaults that shape every number** (read from its source and logs; on a GPU under 70 GiB): `max_num_seqs` 256 (the cap on requests in one step), `max_num_batched_tokens` 2048 (the token budget per step, so a long prompt is prefilled in 2,048-token chunks), KV block 64 tokens, prefix caching on, chunked prefill on, CUDA graphs captured (piecewise and full), async scheduling on (vLLM switches it off for some configurations: `vllm/config/vllm.py`). `gpu_memory_utilization` unset means 1.0 with an extensible KV cache in 0.35; **the desk pins 0.9**. By default vLLM applies the model's `generation_config.json` (repetition penalty 1.05, temperature 0.7, top-k 20, top-p 0.8) to requests that do not set them: **the desk starts vLLM with `--generation-config vllm` and every request sets temperature 0, top-p 1, top-k off, repetition penalty 1** (lesson 2 measures what penalties cost). `/reset_prefix_cache` needs `VLLM_SERVER_DEV_MODE=1`.

**SGLang 1.0.1 defaults**: `mem_fraction_static` 0.772 on this GPU (its own choice), `chunked_prefill_size` 4096, `max_running_requests` 4096 (the KV pool, not a request cap, binds first), radix cache on, `stream_interval` 1, metrics off unless `--enable-metrics` (the desk turns them on).

## The models
| model | revision | licence | files | config | KV cache per token (bf16) | decode reads (counting rule) |
|---|---|---|---|---|---|---|
| Qwen2.5-7B-Instruct (the served model) | a09a35458c702b33eeacc393d103063234e8bc28 | Apache-2.0 | 15.2 GB bf16 | 28 layers, width 3,584, 28 query heads, 4 KV heads of 128, MLP 18,944, vocabulary 152,064, input and output tables separate (untied) | 2 x 28 x 4 x 128 x 2 B = **57,344 B = 56 KiB** | **14.14 GB**: floor 14.14 / 1.684 TB/s = **8.40 ms** |
| Qwen2.5-0.5B-Instruct (the toy server's) | 7ae557604adf67be50417f59c2c2f167def9a775 | Apache-2.0 | 0.99 GB | 24 layers, width 896, 14 query heads, 2 KV heads of 64, MLP 4,864, vocabulary 151,936, tied | 2 x 24 x 2 x 64 x 2 B = **12 KiB** | 0.99 GB: floor 0.59 ms (its step is overhead-bound: 5.8 ms eager in the hardware course) |
| Qwen2.5-14B-Instruct (lesson 11) | cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8 | Apache-2.0 | 29.5 GB bf16 | 48 layers, width 5,120, 40 query heads, 8 KV heads of 128, MLP 13,824, vocabulary 152,064, untied | 192 KiB | 28.0 GB: floor 16.6 ms |
| Qwen2.5-7B-Instruct-AWQ (lesson 8) | b25037543e9394b818fdfca67ab2a00ecc7dd641 | Apache-2.0 | 5.58 GB (int4, group 128, fp16 scales) | as the 7B | | |
| thoughtworks/Qwen2.5-7B-Instruct-Eagle3 (lesson 10's draft head) | ff17dda64a036cf5bd7bc56c0ab728325f1c0d0b | see its model card | | one decoder layer over the 7B's hidden states | | |
| GGUF: the 7B at bf16 and Q4_K_M (lesson 9) | `~/kb_data/inference/gguf/` | Apache-2.0 (from the 7B) | | | | |

**Vocabulary 152,064 against 151,936.** The tokenizer has 151,665 tokens (151,643 learned plus 22 special); the 7B and 14B pad their embedding tables to 152,064 rows (a multiple of 128 and of 256, friendlier to matmul tiles and to splitting across GPUs), the 0.5B to 151,936. The extra rows are never produced by the tokenizer and the model was not trained to emit them; they still cost bytes in the output layer (the counting rule counts all 152,064 rows).

**The counting rule** (the hardware course's): only multiplied weights count toward the bytes a decode step reads. The 7B's input table (152,064 x 3,584 x 2 B = 1.09 GB) is looked up, one row per token, not read whole; its output layer (the same size, separate) is multiplied and read. 7,615,616,512 parameters minus 544,997,376 = 7,070,619,136 multiplied, x 2 B = **14.14 GB**. The floor is a floor: weights only, no KV cache, no overheads.

## The workloads (fixed files in `workloads/`, 776 KB, licence-clean; `make_workloads.py` rebuilds them byte for byte)
| workload | file | what | size |
|---|---|---|---|
| *chat* | `chat.jsonl` | short real instructions with open answers, first user turns of OpenAssistant oasst1 (English, Apache-2.0) | 256 prompts, median 18 tokens |
| *edit* | `edit.jsonl` | "return a corrected copy": an oasst1 assistant answer with a typo seeded in about 1 word of 12 (fixed seed); the answer copies the prompt (lesson 10's n-gram speculation) | 160 prompts, median 292 tokens |
| *shared prompt* | `shared_prompt.json` | one system prompt of exactly 2,048 tokens (help-desk rules plus a manual made from vLLM's docs at commit 4cc0dd4, Apache-2.0) before each of 251 short questions (oasst1) | 2,048 + about 20 tokens |
| *long document* | `long_document.jsonl` | 8 documents of exactly 12,000 tokens (vLLM docs and oasst1 threads) with "Summarise the document above in five bullet points." | 12,000 + 12 tokens |

Sources and hashes: `workloads/MANIFEST.json`, `workloads/SOURCES.txt`. The probe's alpaca prompts (CC BY-NC) are not used. Token counts are with the 7B's tokenizer and chat template. **Speed sweeps use random token ids** (ids 1,000 to 100,000, `serve_lib.random_requests`), with a seed per run made from the run's name, users and repeat (`seed_for`): the probe found a reused seed flattered first-token time through the prefix cache.

## The harness (`serve_lib.py`)
- `Server(engine, model, tag, args, gpus, venv, attention, env)`: a context manager that starts one server by pid in its own session, polls `/health` once a second for at most 180 s while it starts, parses its log (KV tokens, KV blocks, weights, graph capture, attention and linear backends, preemption warnings) and stops it with TERM then KILL on its process group. Logs in `~/kb_data/inference/world/logs/`.
- `run_load(srv, requests, users, rate=None)`: a closed loop (users = requests in flight) or an open loop (Poisson arrivals at `rate` per second); streams every request and timestamps every chunk. Returns a summary (throughput, first-token time TTFT, time per output token TPOT = (end-to-end - TTFT) / (output tokens - 1), inter-token gaps, end-to-end), the engine's `/metrics` before and after (preemptions, prefix hits, speculation acceptance), its gauges polled every 0.25 s (running, waiting, cache use) and the GPU's telemetry (NVML every 0.1 s: clocks, power, temperature).
- **Two gap measures, named apart.** `itl_ms` is one gap per streamed chunk, exactly as `vllm bench serve` reports ITL; `token_gap_ms` spreads a chunk's gap over the tokens it carried. They differ when an engine streams several tokens per chunk (vLLM does at times; see the SGLang answer below). Tokens are counted from per-token log-probabilities (default) or the engine's usage stream; `tokens_per_chunk` says how many arrived together.
- Checked against `vllm bench serve` (`runs/client_check.json`, `r_check_client.py`): see the canonical numbers.
- `seed_for`, `random_requests`, `text_requests` (workload files through the chat template), `reset_prefix_cache`, `histograms` (vLLM's phase histograms: queue, prefill, decode, inference), `combine` (median and spread over repeats), `save` (refuses a run file over 900 KB).
- `gpu.sh <owner> <command>`: takes the bench lock (waits up to 10 minutes), touches it every 5 minutes, runs the command at nice 15 with 8 threads, releases it.

## The measurement protocol
- Every canonical number is the **median of 3 repeats**; its **spread** is (max - min) / median. A repeat is a fresh set of requests (its own seed) on a warm server (warm-up requests first), with the prefix cache reset where the step says so.
- Random-token sweeps: 512 tokens in, 256 out, end-of-sequence ignored, greedy; requests per repeat = 4 x users, at least 16 and at most 1,024. Users 1, 4, 16, 64, 256, 512.
- One GPU job at a time under the bench lock (owner `inf-world`); GPU 0 unless the run needs both.
- Every figure states its setup first: engine and version, attention backend, model and precision, GPU, workload, prompt and output lengths, users and requests, repeats; timings labelled rough.
- Smoke runs (`runs/smoke.json`) are one run each: they show a mechanism works here, they are not canonical; each lesson measures its own with repeats.

## The canonical numbers
CANONICAL_PLACEHOLDER

## The destinations (published only; `published.json`, every entry with its source, date and the sentence it was read from, read 2026-12-20)
DESTINATIONS_PLACEHOLDER

## Rerun everything
```
cd src/world
export KB_SCRATCH=~/kb_data/inference/scratch
P=~/kb_data/inference/venv/bin/python
$P make_workloads.py                      # CPU; needs the sources in ~/kb_data/inference/world/wl_src/ (fetch_oasst1.py)
sh gpu.sh inf-world sh run_all.sh         # every GPU run, one lock hold, about 2 hours; or name steps
$P build_numbers.py && $P check_world.py  # CPU, seconds
node check_draw.mjs --browser             # the figures in Chromium, light and dark, 390 and 1400 px
```
Steps of `run_all.sh`: `toy` (toy/test_toy.py, toy/bench_toy.py), `naive` (r_naive.py), `client` (r_check_client.py), `one sweep cap512 prefix chunk backend` (r_vllm.py), `sglang stream` (r_sglang.py), `smoke big14` (r_more.py). Each script's docstring says what it measures and how long it takes. The kernel build: `~/kb_data/inference/build/` (`configure.sh`, `build.sh`, `build.log`).

## Figures for lessons (`world_draw.js`, `window.INFWD`; data in `figdata.js`, `window.INFW_FIG`)
`requestTimeline` (one or more requests' parts, `hl` lights one kind), `latencyLoad` (log-log against users, with a target line and marks), `kvGrid` (blocks of 64 tokens by owner, partly filled, shared), `tokenGaps` (streams as ticks, long gaps marked), `deskCard` (the service in one card). Colours from CSS variables, so light and dark both work; no sideways scroll at 390 px; no network. `demo.html` shows every figure; `check_draw.mjs` checks them (with `--browser`, screenshots in `~/kb_data/inference/world/shots/`).

## Files
`README.md` (this), `serve_lib.py`, `gpu.sh`, `run_all.sh`, `r_naive.py`, `r_check_client.py`, `r_vllm.py`, `r_sglang.py`, `r_more.py`, `make_workloads.py`, `workloads/`, `toy/` (`model.py`, `kv_cache.py`, `s1_no_cache.py`, `s2_kv_cache.py`, `s3_static_batch.py`, `s4_continuous.py`, `serve_http.py`, `test_toy.py`, `bench_toy.py`), `runs/`, `numbers.json`, `published.json`, `build_numbers.py`, `check_world.py`, `world_draw.js`, `figdata.js`, `demo.html`, `check_draw.mjs`. Big artefacts outside the repo: `~/kb_data/inference/` (venvs, the kernel build, logs, the oasst1 sources, GGUFs).
