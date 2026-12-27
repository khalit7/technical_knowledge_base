# Lesson 1: Your first kernel

- **Question**: what happens between your line and the card? **Slogan**: "Two memories: copy, launch, copy back." Prerequisite: lesson 0. Reader: good Python and PyTorch, no C++, nothing about cards.
- **Puzzle**: `nvcc square.cu -o square` prints nothing, the program ends well, 999 of 1,000 squares are wrong. Answer (section 7): built for sm_75 plus PTX; a driver older than nvcc refuses the PTX; a launch has no result, nobody asked `cudaGetLastError()`, the copy back fetched uncleared memory. Cure: `-arch=sm_120` and a check.
- **Running example**: x[i] = i * 0.5, 1,000 numbers, 4 thread blocks of 256; thread 5 turns 2.5 into 6.25. The small launch of the figure uses the first ten of the same numbers in thread blocks of 4.

| section | one idea | worked with | visual | tempting wrong idea |
|---|---|---|---|---|
| 1 The program | one file, two workers; reading C++ from Python | the 27 lines | the listing, kernel lines coloured | the whole program runs on the card |
| 2 Pointer | an address, not the numbers | p + 5 = 20 bytes further | row of boxes, choose a place | copying a pointer copies the numbers |
| 3 Two memories | reserve, copy, launch, copy back | 4,000 bytes; the crash of `cx[5]` | animation A: host and device memory | (the crash itself) |
| 4 The kernel | what one thread does | threads 5, 261, 999, 1,000 | animation B: 12 threads, 10 numbers | (why no loop, why void) |
| 5 The launch | round up; the `if` guards the end | 1,000 and 256; 3 thread blocks leave 232 | live box, checked against 63 runs | adding 256 in place of 255 |
| 6 Returns at once | order given, work later; the copy back waits | 1.5 against 1,405 µs | two rows of time | the stopwatch around the launch |
| 7 Errors | codes and one question after a launch; plain ifs, then CHECK; generation, PTX, driver | the puzzle | five calls and one question | "the copy went well, so all went well" |
| 8 Wrong memory | nobody checks whose address it is | 82, 3,752, 46,439 µs; address 0 | bars; table who may open what | the line that reports is the line that caused; `cudaMalloc` is optional now |
| 9 PyTorch | a tensor holds such an address | `data_ptr()`, 20 bytes further | two tensors, one row | |

- **Left to others**: the formula for "my number" (2), writes past the end and the tools (5), times (6), size of a thread block (9), PTX (11), the operator in PyTorch (20), copies that wait or not (21).
- **Handed over by the PyTorch course**: the square as an operator: section 9 says what is there and what is missing. Building for the card: section 7 and "Your turn".
