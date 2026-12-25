# Source of lesson 20, DTensor

`bash build.sh` assembles `../index.html` from `parts/`; `lesson20/build_data.py` fills in programs, recorded output and table rows. The plan is `lesson_plan.md`.

**Built as lesson 20 (2026-12-24)**
- `lesson20/code/`: the programs of the page. Some need the course's `src/model` on `PYTHONPATH`. `broken.py` is the problem that closes Part 4; `mend.py K` is the same script with the first K repairs.
- `lesson20/measure.py` runs all of them and `facts.py` (calls and bytes of each change of placement, the MLP's four orders, whole models on 2 and 4 ranks, small claims) and `facts_more.py` (one cut layer between whole tensors or slices, what PyTorch chooses, copies that start different, saving, what is borrowed on 2 by 2), and writes `l20.json`: about 3 minutes, CPU with gloo, at most 4 processes with one thread each, cards hidden.
- `lesson20/check_numbers.py`: hand calculations and quoted numbers against the record. `node lesson20/check_lesson.mjs [folder]`: figures and the taken-over explorers in a browser. `terms.json`, `ledger.json`, `lesson20/time.txt`: order of terms, what came from the old page, reading time.

**Things to know**
- One example everywhere: weight [[1, 2, 3, 4], [3, 1, 2, -3]], x [2, 1, -1, 3]. Rows and columns are always those of `.weight`, stored (out, in): cut the results = `Shard(0)` = `ColwiseParallel`; cut the inputs = `Shard(1)` = `RowwiseParallel`.
- Making a DTensor with `distribute_tensor` sends rank 0's numbers. Messages are counted without the making.
- Bytes are counted in one way: what a rank lacks (gets at the least), on two ranks. The recorder's first number of an all-gather and of an all-reduce equals it there; for a reduce-scatter it is the second.
- `Shard` to another `Shard`: gloo on the processor gathers everything and cuts again; on cards the source calls an all-to-all (not run here). The table of section 5 gives what is needed, by hand.
- On four ranks `mlp.fc.weight` has `_StridedShard(dim=0, sf=2)` beside `Shard(0)`, because both cut its rows; the page shows `proj.weight`, which is cut along two dimensions.
- `parts/22_dpt_data.js`, `23_`, `24_`, `25_`, `27_`, `28_`, `32_` and the Advanced text came from lesson 18's page (recorded on 2.14.1, Apple M1 Pro, by `distributed_pytorch/src/exp/`). `dtensor_prop.py`, `tp_sp.py`, `cp.py` and `fsdp_tp.py` were run again on 2.16.0: same placements, counts and losses; only the recorder's names for some calls changed, and a gradient reduce-scatter is recorded as one. `pp_sched.py` and `compose3d.py` (8 processes) were not run again.
- Colours: blue is rank 0, orange rank 1; striped means parts of a sum.
