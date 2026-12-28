# Lesson 23, Two cards: NCCL

Part 5 "Around the kernel" (21 streams and copies, 22 CUDA graphs, 23 two cards, 24 the map). Question: how do two cards add their slopes? Slogan: "Same calls, same order, on both cards."

**Puzzle.** `puzzle.py`: card 0 brings 1,000 numbers, card 1 brings 1,001 to one `dist.all_reduce`. No error, both wait, after the time limit both go on with wrong numbers. Cause: the sum is two kernels that wait for each other's bytes; nobody compares the calls. Each card cuts by its own length, so half of the sums join wrong pairs, and the last marks never come.

| Section | Core idea | Calculation | Visual |
|---|---|---|---|
| Start | the puzzle | none | which places held which value after the time limit |
| 1 | by hand, through the processor's memory | plain / at once | stepper, four copies |
| 2 | all-reduce, halves; the ring | 2 x (N - 1) / N | stepper on 2, 7, -1, 8 and 9, -4, 6, 12 |
| 3 | NCCL's own kernels, the letter box, marks | none | stepper on the paper numbers |
| 4 | the way sets the time | 4 x 12,747,776 bytes / the processor's memory | bars, one, two and four copies at once |
| 5 | sending while calculating | exchange + step against measured | recorded step of the wider GPT |
| 6 | all-gather, reduce-scatter | half of the all-reduce each | four numbers |
| 7 | calls that do not fit | 500 + 500 and 504 + 497 | the letter box of section 3 with two lengths |
| 8 | the routine | none | the two lists of the flight recorder |

Left to others: DDP, buckets, shares, the list of causes in scripts (PyTorch lesson 18); FSDP2 and DTensor (19, 20); PCIe, NVLink, alpha and beta (hardware, Connecting GPUs in a node); streams, events, pinned memory (21).
