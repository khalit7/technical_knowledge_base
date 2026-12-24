# Source of lesson 14, Mixed precision

`bash build.sh` assembles `../index.html` from `parts/`; `lesson14/build_data.py` fills in programs, recorded output and table rows.

- `lesson14/code/`: the programs of the page. `stored.py` needs lesson 5's `alice.py`, `evaluate.py`, `loop.py` and the book beside it; the others need the course's `src/model` on `PYTHONPATH`.
- `lesson14/on_cpu.py` writes `cpu.json` (about 1 minute). `lesson14/on_card.py <part>` writes one key of `card.json`; every part takes under 100 s. `ops.py` is the table of operations and types.
- `lesson14/why/`: the scripts of the expert review (round 1) for sections 2, 3, 6 and 7: which error of the slopes makes the model forget (`pieces.py`), signs and moves (`signs.py`), pieces lost at each matmul (`where.py`), queries and keys by block (`queries_keys.py`), the GPT stored in bfloat16 at three step sizes (`stored_wide.py`), the puzzle with another step size or `scores.float()` (`step_size.py`), kernels (`matmul_kernels.py`, `small_gpt_kernels.py`). Round 2 added `sums_and_signs.py` (sums that flip), `stored_dropped.py` (share of the updates dropped by storing in bfloat16, and the cause isolated), `tf32_slopes.py`, `inf_in_adamw.py`. Their numbers were put together once in `why.json` from the review's output files; the scripts were renamed and not run again. The second card was busy: times are rough.
- `lesson14/check_numbers.py`: numbers in the text against the recorded ones. `lesson14/check_lesson.mjs [folder]`: figures in a browser.
- `ledger.json`: what the page took over; `terms.json`: order of terms; `lesson14/time.txt`: reading time.

**Things to know**
- Runs on the card are not equal to the last bit: a repeated `float16` run at width 512, first start, ended at 0.31 and in an earlier series at 0.43. The conclusions of the page were the same in both series.
- `F.cross_entropy` on CUDA under autocast runs `log_softmax` in the type of the scores: `LossNLL.cpp` passes `self.scalar_type()`, and autocast respects a given dtype. Seen with a dispatch mode (`card.json`, key `inner`).
- The timing has five rounds with all settings in each round. The computer's other card was at 100% during it; the card that was measured was free.
- Colours: blue 32 bits, orange 16 bits (in the figures of losses and bars: `bfloat16` blue, `float16` orange).
