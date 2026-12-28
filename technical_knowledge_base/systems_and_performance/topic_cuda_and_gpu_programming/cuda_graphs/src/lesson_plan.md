# Lesson 22, CUDA graphs

Part 5 "Around the kernel" (21 streams and copies, 22 CUDA graphs, 23 two cards, 24 the map). Question: what if starting a kernel costs more than the kernel? Slogan: "Record once, start often."

**Puzzle.** The small GPT of the PyTorch course writes one character at a time. The card works for about half of the time, without any copy or second stream. The same kernels as one CUDA graph take half the time. Cause: the processor (Python) needs longer to give the orders than the card to do them, and the card pauses between two kernels of a stream.

| Section | Core idea | Calculation | Visual | Run |
|---|---|---|---|---|
| Start | the puzzle | time - work = idle | the kernels of one character, recorded | `gpt` |
| 1 | the cost of a launch (processor's part, card's pause) | 2.07 - 0.6; work + 65 pauses | ten microseconds to scale | `bill`, `line`, `gpt` |
| 2 | recording | none | stepper: 100 orders become one | `graph` |
| 3 | what a graph saves, and its price | price + first start against one round | live box with the rule | `bill`, `gpt`, `sizes` |
| 4 | what is fixed | 3 x 2, 3 x 7, 10 x 7 | one entry and what it points to | `fixed`, `inside` |
| 5 | what is missing | 10 + 101 = 111 | where three launches went | `outside`, `inside` |
| 6 | the overwritten output | none | stepper: one place, forty names | `text`, `stale` |
| 7 | one graph for each size | padding 5 to 8 | graph for eight, memory of six graphs | `sizes` |
| 8 | when not | share saved | bars by number of texts | `sizes`, `ask` |

Where the plan's questions are answered: "What problem do CUDA graphs solve?" in 1 to 3, "Why do my kept losses all look the same?" in 6, "Why several graphs for several batch sizes?" in 7; all three again in the interview blocks.

Assumed from earlier lessons and defined again in a clause: kernel, launch, stream, default stream, `cudaStreamSynchronize`, `CHECK`, pinned memory. Left to others: kinds of entries, graphs with conditions, changing single entries, CUDAGraph Trees (Advanced tab of lesson 21), `torch.compile` (PyTorch course, lesson 16), the server (Inside vLLM), several cards (23).
