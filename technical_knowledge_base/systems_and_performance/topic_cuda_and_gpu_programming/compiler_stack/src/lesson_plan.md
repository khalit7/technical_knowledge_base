# Lesson 11: What the compiler makes of it
Question: what really runs on the card? Slogan: "Read what runs, not what you wrote." Needs lessons 1 to 9. Closes part 2.

Opening: two kernels that differ in one letter (0.99f, 0.99): 351 and 3,597 us, both right. Limit by bytes 316 us for both.

| # | Core idea (heading) | Worked on | Wrong idea or check |
|---|---|---|---|
| 1 | Three stations: C++, PTX, machine code | the square's working line as five jobs | read what runs |
| 2 | PTX | thread 6: 6 x 4 = 24, 1024, 2.5, 6.25, 2024 | endings are types |
| 3 | Machine code; where the if went | the same five jobs, four instructions; 32 warps x 17 = 544, counted | "PTX is what runs" |
| 4 | A double in a float kernel | 48 instructions, 1/64 of the speed: 3,408 us least, 3,597 measured | "as in PyTorch, float32 stays" |
| 5 | Aliasing, `__restrict__` | a = 1: 3 or 4; row sums 65, 2, 1 writes | a broken promise |
| 6 | Which card is it for? | four builds of one file | the message of lesson 1 |
| 7 | Compiling at run time | the square from Python; 500 steps in the text | pays after about 300 launches; the same text again is cheap |
| 8 | Flags | 5/3, 10^-40, 0.1 x 10 - 1 | fast math by habit |

Then: summary, part 2 in one table, combined problem (a double, a sum kept in memory, small thread blocks: the first repair shows only after the second), interview. Box "In a language model": torch.compile's first step.
To Advanced: the whole old Reading tab. Terms: `terms.json`.
