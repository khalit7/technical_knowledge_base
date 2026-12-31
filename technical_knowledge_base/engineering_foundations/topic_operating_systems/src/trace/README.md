# Syscall tracer tab (t-trace): sources and how to rebuild

**Since 2026-12-31 the tab shows only the start methods** (fork, spawn, forkserver, replayed). The phases, the explorer, the import storms, buffered writes, the five languages and the method are the Call tracer of lesson 1 (`system_calls`, with its own copy of data and scripts); the SIGTERM path is lesson 4, Advanced S9; the checkpoint is lesson 16, Advanced 6. All recordings stay in `raw/`: lessons quote them.

- `JOB.md`: the running example every tab uses (job code in `job/`).
- `lab/Dockerfile`: the shared image `kb-os-lab:1`; `Dockerfile.tr`: this tab's `kb-os-tr:1` (adds Rust and Node).
- `run_all.sh`: re-records everything into `raw/` (untraced timings first, alone), redacts (`scripts/redact.py`), and rebuilds `data/trace_data.json` and `../parts/32_js_tr_0data.js` (`scripts/parse.py`, `scripts/parse_jobs.py`, `scripts/strace_parse.py`).
- `scripts/check_embed.py`: the page embeds exactly what `parse.py` builds from `raw/`; no home paths, tokens or private patterns.
- `scripts/check_ui.mjs`: clicks every control at 390 dark and 920 light (run from the repo root).
- Page parts: `32_tab_trace.html`, `32_js_tr_0data.js` (generated: `page_data()` in `parse.py`), `32_js_tr_2core.js`, `32_js_tr_4anim.js`.

Notes. `train.py` now labels its first-batch line with the start method actually used ("fork (default)" when workers run and none is named); earlier recordings elsewhere (the processes page's shutdown runs) show the old label "none (no workers)" for that case, although their workers used fork. The lane label "main threads (N thread IDs over the run)" counts every thread seen during a run, not threads alive at once. The three traced job runs were recorded before `train.py` gained `--preload`, `--second-iter` and the earlier start of the first-batch clock; those changes are inactive by default or do not make system calls, so the traces are unaffected. The language stacks were re-recorded later with deeper backtraces (`bt 40`). Raw traces over 1 MB are gzipped.
