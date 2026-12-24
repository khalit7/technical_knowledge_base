# Lesson 8, Storage, strides and views: plan (2026-12-24)

**Question:** why is transpose free, and why does view then fail? **Slogan:** "One block of bytes, many ways to read it."
**Before:** lessons 1 and 2 only. **Next:** lesson 9, The dispatcher. Opens Part 2.
**Puzzle:** `a` has a million numbers, `b = a.t()`. A write to `a` changes `b`; both begin at the same address; `a.view(1_000_000)` works and `b.view(1_000_000)` fails. One cause: b is a new note (shape, strides, offset) on a's storage.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Storage | grid 10 to 60, 24 bytes | grid above its row of bytes |
| 2 | Strides | 1 x 3 + 2 x 1 = 5; (2, 4, 3) gives (12, 3, 1) | stepper, 4 steps |
| 3 | View | t(), a row, a column, a slice; offset | stepper, 5 steps |
| 4 | Shared storage | row[1] = 0 changes grid; table of who shares; same_storage() | two notes on one storage, a clone |
| 5 | Expand | (2, 1) to (2, 3), stride 0, 8 bytes; `+=` refused, `wide[0, 0] = 7` not | six cells, two numbers |
| 6 | Contiguous | steps +1 / +3 -2 / +1 +2 +1; view, reshape, contiguous | position against reading order: straight, zigzag, bend |
| 7 | Cache lines | 1,000 numbers: 63 lines or 1,000 | 8 lines of 16 numbers |
| 8 | What a slice keeps | 4,000 of 4,000,000 bytes; files of 4,001,577 and 5,545 | bar to scale |
| - | Try it | two operations on grid, 156 cases checked against PyTorch | widget |

**Traps to defuse:** same storage is not the same positions; not contiguous does not mean that view fails; an expanded tensor is not always protected from writes; reshape is not always a copy; the cache-line count is not a time.
**Not here:** timing (11), autograd and views, version counters (10), pinned memory (11), channels_last (Advanced A1).
**Advanced:** the first version of this page, whole (A0 to A5). A2 is material for lesson 9, A3 for lesson 10.
**Terms, in order:** address, storage, position, stride, view, offset, shared storage, expand, contiguous, cache line.
