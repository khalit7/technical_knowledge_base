# World setup progress (paused 2026-12-20 01:25 for the night; resume from here)

State at pause: no GPU job, no server, no build, no download running; bench and download locks free. Nothing committed.

## Kernel fix: DONE, worked (no root, no driver change)
- (a) No vLLM 0.35.0 wheel for CUDA <= 13.1 exists (failed, 10 min).
- (b) Built `_vllm_fa2_C`, `_C_stable_libtorch`, `_moe_C_stable_libtorch` from source (vLLM v0.35.0 commit 4cc0dd4, pip nvcc 13.0, arch 12.0, ninja -j6, 17 min) in `~/kb_data/inference/build/` (cm/ build dir, fa-src via VLLM_FLASH_ATTN_SRC_DIR, local CMakeLists patch: gcc>=13 check made a warning). Copied into `~/kb_data/inference/venv_fast` (cp -a of venv + the 3 .so). `strings` shows release 13.0. Verified: 7B on FLASH_ATTN; AWQ picks MarlinLinearKernel. `venv_fast/.desk_ok` exists, so serve_lib uses venv_fast.
- (c) FlashInfer "invalid resource handle": JIT linked system libcudart.so.11.0. Fixed by `~/kb_data/inference/cuda_home/<venv>` (lib64 + unversioned links, built by `serve_lib._cuda_home`) and `~/kb_data/inference/flashinfer_ws/<venv>`. Works in vLLM and SGLang (SGLang 7B flashinfer smoke OK).
- Kernel test numbers (one run): FA2 7B c1 TPOT 9.71 ms, c64 2,272 tok/s; AWQ Marlin c1 4.11 ms; SGLang c1 9.48 ms.

## Harness decisions made
- vLLM started with `--generation-config vllm`; every request sets temperature 0, top_p 1, top_k -1, repetition_penalty 1 (model generation_config otherwise adds penalty 1.05 etc.).
- Token counting by logprobs: costs about 0.14 ms/token at 1 user vs usage stream; client agrees with `vllm bench serve` within 1% (runs/client_check.json).
- Probe used `--max-model-len 4096` (9.27 ms, 4,564 tok/s at 256); desk uses default 32,768 (9.73 ms, about 4,114). Smoke step now includes ctx4096 runs (FA2 and Triton) to explain this.

## Canonical runs (src/world/runs/)
Done: toy_test.json (PASS, all 4 stages identical fp32), toy_bench.json, naive_hf.json (7B TPOT 11.99 ms, 70% of floor), client_check.json, vllm_one.json (incl. text vs ids TTFT).
Not done, in order: sweep (interrupted at c=256; rerun whole step), cap512, prefix, chunk, backend, sglang, stream, smoke, big14.
Resume: `cd src/world; KB_SCRATCH=~/kb_data/inference/scratch nohup sh gpu.sh inf-world sh run_all.sh sweep cap512 prefix chunk backend sglang stream smoke big14 > ~/kb_data/inference/world/logs/run_all.out 2>&1 &` (about 1.5 to 2 h).
14B download complete (dl.log has size, licence, index sha256).

## Written, still to finish
- published.json: done (57 sourced entries + 3 calculated destination entries; MLPerf dates from results repos, mlcommons.org blocked).
- build_numbers.py, check_world.py, check_draw.mjs, demo.html, run_all.sh, r_check_client.py: written, not yet run end to end (need all runs; check_draw needs figdata from chunk run).
- README.md: drafted; fill CANONICAL_PLACEHOLDER and DESTINATIONS_PLACEHOLDER from numbers.json / published.json; verify every number quoted.
- world_draw.js: written, untested. Then `node check_draw.mjs --browser`, look at screenshots.

## Remaining from world_brief.txt, in order
1. Rerun remaining canonical steps (above). 2. build_numbers.py, check_world.py pass. 3. check_draw (390 px light/dark). 4. Finish README. 5. Cleanup: no servers, locks free, nothing over 1 MB, no em-dashes, no commit. 6. Final report.

Notes: toy continuous batching (iv) does per-request prefill, so its throughput is about equal to static batching (iii) at 8 and 64 users; it wins on latency (TTFT 7 ms vs 1.5 to 2.1 s). Toy no-cache vs cache at 512 tokens: 8.5 to 9.6 ms vs 6.4 ms (0.5B is overhead-bound; longer prompts show the growth better). GPU time used so far: about 35 min.
