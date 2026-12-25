# Source of lesson 19, FSDP2

`bash build.sh` assembles `../index.html` from `parts/`; `lesson19/build_data.py` fills in programs, recorded output and table rows. The plan is `lesson_plan.md`.

- `lesson19/code/`: the programs of the page. They need the course's `src/model` on `PYTHONPATH`; some import `split.py`.
- `lesson19/measure.py` runs all of them and `facts.py` (counts, comparisons), `trace.py` (one step, event by event), `memory.py` (live bytes from the profiler), `moments.py` (every tensor in memory, by kind: the two highest moments, `foreach` and `fused`, 16 bits), `written.py` (bytes gloo sends), `again.py` (older statements run again, what `dcp.load` fills), `advanced.py`, and writes `l19.json`: about 6 minutes, CPU with gloo, at most 4 processes with one thread each, cards hidden.
- On one card, by hand (their numbers are kept in `l19.json`, "card"; `measure.py` does not run them): `rank0.py` (rank 0 of 2 or 4 with PyTorch's "fake" process group: all memory, nothing sent; DDP with one NCCL rank), `one_rank.py` (a mesh of one rank; in its second case the first model, 103.2 MB, was still there, so its rest is 410.7 and not 307.5). `life.py cpu|cuda gloo|fake N`: when each message is made and let go.
- `lesson19/speed.sh OWNER`: time and memory on two cards, DDP against FSDP2. Run once, by the lead, on 2026-12-24: `speed.json`. Every further run needs both cards and a new approval. `sh speed.sh dry` tests the script on the CPU.
- `lesson19/check_numbers.py`: hand calculations and quoted numbers against the record. `node lesson19/check_lesson.mjs [folder]`: figures in a browser. `terms.json`, `ledger.json`, `lesson19/time.txt`: order of terms, what came from the old page, reading time.

**Things to know**
- Every mesh is made by hand with `"cpu"`: without one, `fully_shard` takes the cards if there are any.
- `trace.py` looks into private objects of FSDP2 2.16.0; another version may need changes. That a block is whole together with the message it came in is what gloo on a CPU shows.
- `moments.py` counts about 0.1 to 3 MB less than the profiler (`memory.py`): short-lived memory inside operations. The profiler's 53.4, 69.9, 248.9, 518.1 are the page's highest moments; the table of section 3 takes its first row from it.
- The times in section 5 are `lesson19/speed.json`: one run, medians, no ranges. DDP ran in 32 bits only, so the bfloat16 rows say nothing about FSDP2 against DDP. Two DDP times of lesson 18 (`distributed_pytorch/src/lesson18/speed.json`: 105.6 and 4.35 ms) are quoted beside them as a check.
- The memory profile varies by about 0.1 MB from run to run; the rule of section 8 is calculated from the rounded figures on the page.
- Advanced: A1 and A3 to A9 replace A4 and A9 of lesson 18's page. Old recordings (2.14.1, Apple M1 Pro) are marked there.
- Colours: blue and orange are ranks 0 and 1 in section 2; in stepper B blue is parameters, orange slopes, green arriving, violet a message.
