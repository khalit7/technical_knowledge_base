# The running world of the inference and serving course: the desk

Every lesson author reads this first. The course plan is [../course.md](../course.md); this folder holds the world's spec, the serving harness every lesson's scripts import (`serve_lib.py`), the four workloads, the toy server, the canonical run files (`runs/`), the canonical numbers (`numbers.json`, built by `build_numbers.py`, checked by `check_world.py`), the published numbers (`published.json`) and the figure code every lesson reuses (`world_draw.js`).

**Read "Kernels" before quoting any speed.** The bundled fast kernels of vLLM 0.35.0 do not run on this machine's driver; the desk runs on kernels rebuilt here (FlashAttention 2 and Marlin) in a separate venv. Every canonical vLLM number below is on those kernels.

## The story
**One chat service, from one user to a fleet.** A chat assistant runs on the bench (the hardware course's machine): Qwen2.5-7B-Instruct in bf16, served by vLLM 0.35.0 on one RTX 5090. Lesson 0 sends it one request and times every part of the trip; each later lesson adds users, memory pressure, long documents, fewer bytes, a second GPU or a fleet, and each new idea arrives as the answer to a measured puzzle on the same service. The first puzzle: one user's token takes about 9.7 ms, the weights' read alone takes 8.4 ms, and a naive server built on Hugging Face's `generate()` takes longer still; then a second user arrives and waits for the first to finish.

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

**What the fix bought, measured (`runs/vllm_backend.json`, table under "The canonical numbers"): working Marlin int4 (AWQ), working FlashInfer in both engines and SGLang, and the backend vLLM itself chooses. Not attention speed.** On this card the rebuilt FlashAttention 2, which vLLM picks by default, is the slowest of the three backends: at 1 user 9.73 ms per token against 9.53 (FlashInfer) and 9.32 (Triton); at 256 users 4,118 output tokens/s against 4,571 and 4,597 (Triton is about 12% ahead). The build is a Release build at -O3 (`~/kb_data/inference/build/cm/CMakeCache.txt`), so this is the kernel, not the build. The probe's 9.27 ms and 4,564 tokens/s were on Triton with `--max-model-len 4096`; the `ctx4096` smoke runs (one run each) show the backend, not the context limit, makes the difference: at 4,096 FlashAttention 2 gives 9.59 ms and 4,120 tokens/s, Triton 9.34 ms and 4,605. The desk keeps vLLM's own choice (FlashAttention 2) for every canonical number, so a reader who runs `vllm serve` with no flags gets the desk; lesson 6 (Inside vLLM, the knobs that matter) can use the table as its "the default is not the fastest here" exhibit.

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

**SGLang 1.0.1 defaults**: `mem_fraction_static` 0.772 on this GPU (its own choice), `chunked_prefill_size` 4096, `max_running_requests` 2,742 as SGLang sets it at start-up on the desk (its KV pool holds 175,512 tokens; lesson 7's `sglang/src/runs/l7_startup.json`), so the KV pool, not a request cap, binds first, radix cache on, `stream_interval` 1, metrics off unless `--enable-metrics` (the desk turns them on).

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
- **Two gap measures, named apart.** `itl_ms` is one gap per streamed chunk, exactly as `vllm bench serve` reports ITL; `token_gap_ms` spreads a chunk's gap over the tokens it carried. They differ when an engine streams several tokens per chunk: neither engine does in plain decoding here (1.000 tokens per chunk, below), but vLLM does with speculative decoding (about 1.1 to 3.1 tokens per chunk in the smoke runs), and there `itl_ms` overstates the gap a reader sees per token. Tokens are counted from per-token log-probabilities (default) or the engine's usage stream; `tokens_per_chunk` says how many arrived together.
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
<!-- canonical:start -->
Generated by `build_numbers.py` from `numbers.json` (do not edit by hand; `check_world.py` fails if it is stale). Medians of 3 repeats, spread = (max - min) / median; vLLM 0.35.0 on GPU 0, the 7B in bf16, attention backend FlashAttention 2 (vLLM's own choice here) unless a row says otherwise. Keys are `numbers.json` keys.

**The decode floor and the naive server** (the 7B, batch 1, 512 tokens in, 256 out)

| what | value | spread | key |
|---|---|---|---|
| weights read per decode step (counting rule) | 14.1 GB |  | `model.7B.multiplied_gb` |
| floor at 1,684 GB/s | 8.40 ms |  | `model.7B.floor_ms` |
| KV cache per token | 57,344 B |  | `model.7B.kv_bytes_per_token` |
| HF generate(): time per output token | 12.0 ms |  | `naive.7B.tpot_ms` |
| HF generate(): floor / measured | 0.70 |  | `naive.7B.floor_fraction` |
| HF generate(): first token | 38.6 ms | 1.5% | `naive.7B.ttft_ms` |
| HF static batch of 8: output slots wasted | 0.39 |  | `naive.7B.static8.out_slot_waste` |
| HF static batch of 64: output slots wasted | 0.45 |  | `naive.7B.static64.out_slot_waste` |
| HF static batch of 64: useful tokens/s | 1,086 | 0.2% | `naive.7B.static64.useful_tok_s` |
| HF uniform batch of 64 (no waste): tokens/s | 2,108 |  | `naive.7B.uniform64.tok_s` |
| vLLM, one user: first token | 35.1 ms | 0.3% | `vllm.one.ttft_ms.median` |
| vLLM, one user: time per output token | 9.73 ms | 0.0% | `vllm.one.tpot_ms.median` |
| vLLM, one user: queue (vLLM histogram) | 0.01 ms |  | `vllm.one.phase.request_queue_time_seconds_mean_ms` |
| vLLM, one user: prefill of 512 tokens (histogram) | 33.1 ms | 0.3% | `vllm.one.phase.request_prefill_time_seconds_mean_ms` |
| vLLM, one user: decode (histogram) | 2,481 ms |  | `vllm.one.phase.request_decode_time_seconds_mean_ms` |
| vLLM, chat prompt sent as text: first token | 14.0 ms | 9.6% | `vllm.one.text_ttft_ms` |
| the same prompt sent as token ids: first token | 13.4 ms | 10.3% | `vllm.one.ids_ttft_ms` |
| chat template + tokenize on the client (CPU) | 0.08 ms |  | `vllm.one.template_tokenize_ms_client` |
| vLLM floor / measured at 1 user | 0.86 |  | `vllm.floor_fraction_c1` |

**The sweep, vLLM** (512 random tokens in, 256 out, closed loop; `vllm.sweep.c<users>.*`)

| users | output tokens/s | first token median | first token p99 | per token median | per token p99 | gap per chunk p99 |
|---|---|---|---|---|---|---|
| 1 | 102 (0.1%) | 35.1 ms | 36.8 ms | 9.71 ms (0.1%) | 9.73 ms | 10.7 ms |
| 4 | 384 (0.2%) | 136 ms | 140 ms | 9.92 ms (1.1%) | 10.3 ms | 10.9 ms |
| 16 | 1,243 (0.0%) | 306 ms | 524 ms | 11.7 ms (0.0%) | 12.7 ms | 13.6 ms |
| 64 | 3,196 (0.1%) | 398 ms | 2,117 ms | 18.3 ms (0.2%) | 19.5 ms | 132 ms |
| 256 | 4,128 (0.1%) | 637 ms | 9,244 ms | 60.2 ms (0.1%) | 61.4 ms | 164 ms |
| 512 | 4,107 (0.1%) | 16,552 ms | 25,314 ms | 61.0 ms (0.1%) | 62.1 ms | 164 ms |

**The sweep, SGLang 1.0.1 (FlashInfer attention, its defaults)** (512 random tokens in, 256 out, closed loop; `sglang.sweep.c<users>.*`)

| users | output tokens/s | first token median | first token p99 | per token median | per token p99 | gap per chunk p99 |
|---|---|---|---|---|---|---|
| 1 | 104 (0.1%) | 36.2 ms | 37.4 ms | 9.48 ms (0.2%) | 9.49 ms | 9.82 ms |
| 4 | 396 (0.0%) | 130 ms | 132 ms | 9.63 ms (0.0%) | 9.98 ms | 10.0 ms |
| 16 | 1,337 (20.1%) | 326 ms | 515 ms | 10.7 ms (0.7%) | 11.8 ms | 10.6 ms |
| 64 | 3,192 (0.2%) | 1,077 ms | 2,053 ms | 15.9 ms (0.7%) | 19.9 ms | 17.7 ms |
| 256 | 4,219 (0.1%) | 4,168 ms | 14,562 ms | 37.8 ms (0.3%) | 52.6 ms | 55.8 ms |
| 512 | 4,210 (0.1%) | 17,463 ms | 29,063 ms | 37.8 ms (0.3%) | 52.6 ms | 75.8 ms |

| what | value | spread | key |
|---|---|---|---|
| vLLM KV cache (from its log) | 236,544 tokens |  | `vllm.sweep.server.kv_tokens` |
| the same in 64-token blocks | 3,696 |  | `vllm.sweep.server.kv_blocks` |
| requests of 768 tokens that fit | 308 |  | `vllm.kv_requests_of_768` |
| vLLM start to healthy | 35.0 s |  | `vllm.sweep.server.ready_s` |
| compute at the best level | 166 TFLOP/s |  | `vllm.achieved_tflops_at_best` |
| of the bench's 220.7 TFLOP/s matmul | 0.75 |  | `vllm.achieved_fraction_of_matmul` |
| 512 users, max_num_seqs 512: output tokens/s | 3,405 | 0.0% | `vllm.cap512.c512.out_tok_s` |
| the same: per token median / p99 | 85.0 / 124 ms | 0.3% | `vllm.cap512.c512.tpot_ms.*` |
| the same: longest gap in a stream | 9,656 ms | 1.0% | `vllm.cap512.c512.itl_ms.max` |
| the same: requests preempted per run | 187 | 0.5% | `vllm.cap512.preemptions` |
| the same: most requests running at once | 372 |  | `vllm.cap512.running_max` |
| SGLang KV pool (its log) | 175,512 tokens |  | `sglang.server.kv_tokens` |
| SGLang: most requests running at 256 users (stream run) | 228 |  | `stream.sglang_c256.running_max` |
| SGLang: peak share of its KV pool in use at 256 users | 0.99 |  | `stream.sglang_c256.kv_usage_max` |

**Prefix caching** (shared prompt: 2,048-token system prompt + a question, 32 tokens out; `vllm.prefix.*`)

| users | caching | first token median | requests/s | prompt tokens from the cache |
|---|---|---|---|---|
| 1 | on | 15.5 ms (2.1%) | 3.08 | 0.93 |
| 1 | off | 142 ms (0.1%) | 2.25 | none (caching off) |
| 16 | on | 62.2 ms (2.1%) | 37.3 | 0.98 |
| 16 | off | 536 ms (0.0%) | 6.58 | none (caching off) |

First token 9.17x faster at 1 user and 8.62x at 16; 5.67x the requests per second at 16 users.

**Chunked prefill** (16 users streaming 1,024-token chat answers while four 12,000-token documents arrive one after another; `vllm.chunk.*`)

| chunked prefill | chat gap median | chat gap p99 | chat longest gap | document first token |
|---|---|---|---|---|
| on | 10.9 ms | 129 ms (1.3%) | 168 ms (0.5%) | 930 ms |
| off | 10.9 ms | 13.4 ms (0.5%) | 917 ms (0.1%) | 935 ms |

Both halves matter: on, every chat token during a document's prefill waits for a 2,048-token step (many gaps of about 130 ms, so the p99 is worse); off, each document is one step and every stream freezes for about 0.9 s (the longest gap is far worse).

**Attention backends** (`vllm.backend.<backend>_c<users>.*`; `auto` is vLLM's choice, FlashAttention 2)

| backend | 1 user: per token | 256 users: output tokens/s | 256 users: per token | 256 users: gap p99 |
|---|---|---|---|---|
| auto | 9.72 ms (0.0%) | 4,120 (0.1%) | 60.3 ms | 164 ms |
| FLASH_ATTN | 9.73 ms (0.0%) | 4,118 (0.1%) | 60.3 ms | 165 ms |
| TRITON_ATTN | 9.32 ms (0.0%) | 4,597 (0.1%) | 53.4 ms | 136 ms |
| FLASHINFER | 9.53 ms (0.0%) | 4,571 (0.1%) | 53.8 ms | 136 ms |

**The stream question** (one repeat each, 512 in, 256 out; `stream.<engine>_c<users>.*`)

| engine, users | tokens per streamed chunk | gap per chunk p99 | gap per token p99 | per token median |
|---|---|---|---|---|
| vllm, 64 | 1.000 | 132 ms | 132 ms | 18.3 ms |
| vllm, 256 | 1.000 | 163 ms | 163 ms | 60.3 ms |
| sglang, 64 | 1.000 | 16.5 ms | 16.5 ms | 15.7 ms |
| sglang, 256 | 1.000 | 58.4 ms | 58.4 ms | 37.7 ms |

**The 14B** (Qwen2.5-14B-Instruct, bf16; `big14.*`)

| what | value | key |
|---|---|---|
| one card, context 32,768: starts | False | `big14.one_gpu.default_context.started` |
| one card, context 4,096: starts | False | `big14.one_gpu.context_4096.started` |
| one card, context 4,096, vLLM's default memory (all of the card): starts | False | `big14.one_gpu.default_util_context_4096.started` |
| one card: weights loaded (GiB) before vLLM gives up (no memory left for KV blocks at 0.9) | 27.6 | `big14.one_gpu.context_4096.weights_gib` |
| two cards (tensor parallel 2): KV tokens | 123,904 | `big14.tp2.kv_tokens` |
| two cards, 1 user: ms per token | 11.5 | `big14.tp2.c1.tpot_ms.median` |
| two cards, 256 users: ms per token (KV-bound: requests preempted) | 104 | `big14.tp2.c256.tpot_ms.median` |
| two cards, 16 users: output tokens/s | 772 | `big14.tp2.c16.out_tok_s` |
| two cards, 64 users: output tokens/s | 1,571 | `big14.tp2.c64.out_tok_s` |
| two cards, 256 users: output tokens/s | 1,602 | `big14.tp2.c256.out_tok_s` |
| floor on one card, ms (28.0 GB / 1,684 GB/s; half of it per card at tensor parallel 2) | 16.6 | `model.14B.floor_ms` |

**The toy server** (the 0.5B; `toy.*`): all four stages match HF generate token for token in float32: True. Per step at token 256 of a 512-token prompt: no cache 9.61 ms, KV cache 6.44 ms. Useful tokens/s at 64 users: static batching 4,194, continuous batching 4,040; first token at 64 users: static 2,134 ms, continuous 6.90 ms.

**The client** (`client.*`): the desk's client against `vllm bench serve` on the same server, 1 user 102 vs 103 tokens/s, 256 users 4,118 vs 4,144.

**Smoke runs** (one run each, not canonical; `smoke.*`): see `runs/smoke.json`; each lesson measures its own with repeats.

| run | value |
|---|---|
| `smoke.plain_chat_c1.tpot_median` | 9.72 |
| `smoke.plain_edit_c1.tpot_median` | 9.72 |
| `smoke.ngram_chat_c1.tpot_median` | 9.01 |
| `smoke.ngram_chat_c1.acceptance` | 0.03 |
| `smoke.ngram_edit_c1.tpot_median` | 3.02 |
| `smoke.ngram_edit_c1.acceptance` | 0.54 |
| `smoke.eagle3_chat_c1.tpot_median` | 6.20 |
| `smoke.eagle3_chat_c1.acceptance` | 0.22 |
| `smoke.eagle3_edit_c1.tpot_median` | 4.74 |
| `smoke.eagle3_edit_c1.acceptance` | 0.37 |
| `smoke.fp8_c1.tpot_median` | 6.11 |
| `smoke.fp8_c256.out_tok_s` | 6,247 |
| `smoke.fp8_c256.tpot_median` | 40.0 |
| `smoke.awq_c1.tpot_median` | 4.09 |
| `smoke.tp2_c1.tpot_median` | 6.25 |
| `smoke.dp2_c256.out_tok_s` | 7,823 |
| `smoke.dp2_c256.tpot_median` | 29.6 |
| `smoke.ctx4096_c1.tpot_median` | 9.59 |
| `smoke.ctx4096_c256.out_tok_s` | 4,120 |
| `smoke.ctx4096_c256.tpot_median` | 60.3 |
| `smoke.ctx4096_triton_c1.tpot_median` | 9.34 |
| `smoke.ctx4096_triton_c256.out_tok_s` | 4,605 |
| `smoke.ctx4096_triton_c256.tpot_median` | 53.4 |
<!-- canonical:end -->

## What the runs settled
**SGLang's low inter-token p99 is real scheduling, not stream chunking** (the probe's open question 4). Both engines stream exactly one token per chunk at 64 and 256 users (`stream.*.tokens_per_chunk` = 1.000), so the gap per chunk is the gap per token. The difference is a scheduling choice: vLLM's chunked prefill puts new prompts into the same steps as everyone's decode, so every running stream feels each prompt a little (gap p99 132 ms at 64 users, 163 ms at 256; longest gap 136 and 217 ms) and new users get their first token fast (median 398 ms at 64 users, 637 ms at 256). SGLang 1.0.1 does not mix prefill into decode batches by default (`enable_mixed_chunk` False in its logged server arguments): it runs prefill batches apart and prefers them, so the typical gap is short (p99 16.5 and 58.4 ms) but first tokens wait longer (median 1,077 and 4,168 ms). Its longest gaps (2.0 s at 64 users, 7.3 s at 256) all sit in one place: in the 8 kept streams of the first wave, between token 1 and token 2, while SGLang prefills every other waiting prompt before its first decode step; after that no kept stream waits more than 53 ms (`runs/stream_check.json`; no retraction appears in its log). Output throughput is the same within 3% (4,219 against 4,128 tokens/s at 256 users). The cleanest comparison is at 64 users, where both run all 64: at 256 SGLang's running count stops at 228 (median 184) because its KV pool (175,512 tokens, inside its static memory fraction of 0.772) is full (peak use 0.99), not because of a request cap, so part of its lower time per token there is a smaller decode batch. Compare it with vLLM's FlashInfer row, not only with the desk, before calling it an engine difference: the attention backend alone moves vLLM by 11% at 256 users.

**The 14B does not serve on one card and does across two.** At `gpu_memory_utilization` 0.9 one RTX 5090 (31.84 GiB, of which vLLM sees 31.36) gives vLLM 28.22 GiB; the 14B's weights take 27.56 GiB, and after the activations vLLM stops with "No available memory for the cache blocks", at the default context and at 4,096 alike; with vLLM's own memory setting (`gpu_memory_utilization` unset: all of the card, the extensible KV cache) and 4,096 tokens it also stops, with nothing left for the cache after the model, its activations and CUDA graphs (`big14.one_gpu.default_util_context_4096`). With tensor parallel across both cards it starts with 123,904 tokens of KV cache: 11.5 ms per token at 1 user (the one-card floor is 16.6 ms, half per card), 772 output tokens/s at 16 users and 1,571 at 64; at 256 users the KV cache binds (242 preemptions per run, 1,602 tokens/s, 104 ms per token). The two cards talk over PCIe through the CPU (no NVLink, no peer to peer); how much of its first-token time (median 885 ms at 64 users, against 398 ms for the 7B on one card) that costs is lesson 11's to measure, since a model twice the size explains most of it. The 7B across two cards in the smoke runs: 6.25 ms per token at 1 user with tensor parallel; 7,823 tokens/s at 256 users as two replicas (one run each).

**Two things lesson authors should know.** At 256 users vLLM's first-token p99 is about 9.2 s while the median is 637 ms: the closed loop starts with every user arriving at once, and the first wave (256 prompts of 512 tokens, 64 steps of the 2,048-token budget) most likely queues behind itself; lesson 5 should measure it with an open loop before explaining it. With `max_num_seqs` 512 the KV cache (308 requests of 768 tokens) binds instead of the cap: 187 preemptions per run, 372 requests at most running, throughput falls from 4,128 to 3,405 tokens/s and the longest gap reaches 9.7 s.

## The destinations (published only; `published.json`, every entry with its source, date and the sentence it was read from, read 2026-12-20)
Every number a lesson quotes about the systems the desk grows into. Keys are `published.json` keys; the file holds each one's source URL, publication date and the quoted sentence. Lessons cite the original source, not this table.

| what | number | key | published |
|---|---|---|---|
| Llama 3.1 70B: 80 layers, width 8,192, 64 query heads, 8 KV heads of 128, vocabulary 128,256, untied | 70.55 B parameters; 69.50 B multiplied (input table 1.05 B looked up, not read) | `llama31_70b_*` | config.json (NousResearch mirror; Meta's repo is gated) |
| its KV cache per token | 320 KiB in bf16, 160 KiB in fp8 | `llama31_70b_kv_cache_bytes_per_token_*_calc` | calculated |
| H200 SXM | 141 GB, 4.8 TB/s, 989.5 TFLOP/s bf16 dense, 1,979 fp8 dense, NVLink 900 GB/s, 700 W | `h200_sxm_*` | NVIDIA product page (dense = half the sparse figure printed) |
| an 8 x H200 node (HGX) | 1,128 GB, 38.4 TB/s | `hgx_h200_8gpu_*_calc` | calculated |
| Llama 3.1 70B fp8 decode floor, one step | **14.48 ms** on one H200; **1.81 ms** across 8 (tensor parallel 8), weights only, 69.50 GB / (GPUs x 4.8 TB/s), without the embedding overcount | `llama31_70b_fp8_floor_*_calc` | calculated |
| MLPerf Inference v5.0, llama2-70b, 8 x H200 (NVIDIA) | Offline 34,988 tokens/s; Server 33,072; Interactive 19,424 | `mlperf_v50_*` | 2025-04-02 |
| MLPerf Inference v5.0, llama2-70b, 8 x H100 (NVIDIA) | Offline 31,307 tokens/s | `mlperf_v50_llama2_70b_h100_nvidia_offline` | 2025-04-02 |
| MLPerf Inference v5.1, llama2-70b, 8 x H200 (Dell) | Offline 35,317; Server 33,244; Interactive 21,916 | `mlperf_v51_*` | 2025-09-09 |
| MLPerf Inference v5.1, Llama 3.1 405B, 8 x H200 (Nebius) | Offline 553 tokens/s | `mlperf_v51_llama31_405b_h200_nebius_offline` | 2025-09-09 |
| MLPerf Inference v5.1, DeepSeek-R1, DGX B200 (8 x B200, fp4) | Offline 33,379 tokens/s | `mlperf_v51_deepseek_r1_b200_nvidia` | 2025-09-09 |
| MLPerf latency limits (first token / per token) | llama2-70b Server 2 s / 200 ms, Interactive 450 / 40 ms; Llama 3.1 405B Server 6 s / 175 ms, Interactive 4.5 s / 80 ms; DeepSeek-R1 Server 2 s / 80 ms | `mlperf_*_ttft_tpot` | inference_rules v5.1 |
| DeepSeek-V3 | 671 B parameters, 37 B active per token, 61 layers, MLA cache 576 elements per token per layer | `dsv3_*` | arXiv 2412.19437v2, config.json |
| DeepSeek-V3 deployment (report) | prefill unit 4 nodes (32 GPUs, EP32); decode unit 40 nodes (320 GPUs, EP320) | `dsv3_report_*_unit` | arXiv 2412.19437v2 |
| DeepSeek's serving, one day (Day 6 overview) | prefill 4 nodes (EP32), decode 18 nodes (EP144); about 73.7k input tokens/s per H800 node in prefill, 14.8k output in decode; 56.3% of input tokens hit the KV cache on disk; peak 278 nodes, average 226.75; USD 87,072 per day; theoretical margin 545% | `ds_day6_*` | 2025-03-01 |
| SGLang, DeepSeek-V3 with prefill/decode split and large expert parallelism, 12 x 8 H100 | 52.3k input and 22.3k output tokens/s per node | `sglang_96h100_per_node_throughput` | 2025-05-05 |
| paper headlines | Orca 36.9x over FasterTransformer (GPT-3 175B); vLLM 2 to 4x over FasterTransformer and Orca, earlier systems use 20.4 to 38.2% of their KV memory for real tokens; DistServe 7.4x more requests or 12.6x tighter targets; Splitwise 1.4x throughput at 20% lower cost, or 2.35x at the same cost and power | `orca_headline`, `vllm_*`, `distserve_headline`, `splitwise_headline` | OSDI 2022, SOSP 2023, OSDI 2024, ISCA 2024 |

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
