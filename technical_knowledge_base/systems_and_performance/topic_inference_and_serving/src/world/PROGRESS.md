# World setup progress

**Status: ALL STEPS DONE (2026-12-20 13:35).** The rerun (`big14u chunk smoke`, 13:14 to 13:30, log run_all2.out) finished; build_numbers, check_world (654 checks), check_draw --browser all OK; README prose numbers rechecked against numbers.json. No servers, bench and download locks free, nothing over 900 KB, no em-dashes in the world folder. Nothing committed (the brief says not to). To rerun anything: README "Rerun everything".

## Done
- Kernel fix (worked, no root, no driver change): FA2 and Marlin rebuilt against pip nvcc 13.0 into `~/kb_data/inference/venv_fast` (17 min build); FlashInfer fixed by a per-venv CUDA_HOME with lib64 (its JIT had linked the system CUDA 11.5 libcudart). Details in README "Kernels".
- All canonical runs in `runs/` (14 files): toy_test, toy_bench, naive_hf, client_check, vllm_one, vllm_sweep, vllm_cap512, vllm_prefix, vllm_chunk, vllm_backend, sglang_sweep, stream_check, smoke, big14. GPU 11:38 to 13:06 this session (88 min), about 35 min before: about 2 h in all, plus the rerun (16 min): about 2 h 20 min in all.
- numbers.json (build_numbers.py), check_world.py (OK), published.json, world_draw.js + demo.html + check_draw.mjs (OK in Chromium, light and dark, 390 and 1400 px), README (canonical section generated from numbers.json between `<!-- canonical:start/end -->`; check_world fails if stale).

## Findings (for the coordinator)
- The rebuilt FA2, vLLM's auto choice, is the SLOWEST backend here: 1 user 9.73 ms vs Triton 9.32, FlashInfer 9.53; 256 users 4,118 tok/s vs 4,597 and 4,571. Release -O3 build. Canonical numbers kept on FA2 (vLLM's own choice); a decision for the coordinator.
- SGLang's low inter-token p99 is scheduling, not chunking (1.000 tokens per chunk); its multi-second gaps are first-wave token 1 to 2 waits while it prefills everyone.
- The 14B fails on one card at 0.9 and at vLLM's default memory (ctx 4,096); serves on two with tensor parallel.

## This session's changes
- serve_lib.metrics: SGLang labels (engine_type, is_streaming, pid) stripped and summed over; sglang_sweep.json ran before the fix (no gauges; the stream run has them).
- figdata: static-batch figure at the measured step time; invented stream segment dropped; timeline colours fixed (padding no longer the prefill colour).
- check_draw.mjs: falls back to the newest cached headless shell (html_utils' Playwright 1.65.1 expects chromium 1255; 1259 installed).
- make_workloads.py: em-dashes in quoted text become " - "; edit.jsonl and long_document.jsonl changed (chat.jsonl, shared_prompt.json byte-identical), so chunk and smoke are being rerun.
- r_more.py `big14u`: the 14B on one card at vLLM's default memory (result: does not start).
