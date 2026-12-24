# Lesson 6, Dataset and DataLoader: plan (2026-12-24)

**Question:** why is the model waiting? **Slogan:** "Have the next batch ready."
**Before:** lesson 5, The training loop. **Next:** lesson 7, A small GPT, and proof that it is right.
**Puzzle:** 100 steps on a card, pages that take 10 ms each: the next batch was ready 0 times without a worker, 0 times with one, 99 times with two. The page then repeats it without a card.

| # | Core idea | Worked instance | Visual |
|---|---|---|---|
| 1 | Dataset | 9 characters, 5 windows; 128,693 in the book | windows |
| 2 | DataLoader | by hand, then the loader; 16,086 batches and 5 left | stepper, five steps |
| 3 | collate | see, he, sees: 1.4478 against 1.7328 | padded words and losses |
| 4 | Workers | 80 ms against 50 ms; ticks counted; prefetch_factor; proof with one batch | lanes, stepper of the queue |
| 5 | Copies of the dataset | asked 8 against 0; list against tensor | three copies |
| 6 | Random numbers in workers | 85, 63, 51, 26 four times | printed columns |
| 7 | Pinned memory | four ways to copy; numbers changed too early | two ways |
| 8 | IterableDataset | 12 items out of 6 | read twice, shared out |
| 9 | The place in the data | seed and items used; start the loader, then restore: 0 against 5 of 5 equal | table |

**Traps to defuse:** a dataset does not deliver batches; one worker does help; more workers are not always better; the filler looks like 'e'; a seed from the worker's number alone; non_blocking without pinning; saving the loader's generator.
**Not here:** packing, tokenising, file formats (their own topics); streams of the card and time measurements (lesson 11); several cards (18).
