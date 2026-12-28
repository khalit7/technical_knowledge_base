# Lesson 6: Measuring a kernel

- **Question**: how fast is it, and how fast could it be? **Slogan**: "Bytes or calculations: know which one binds." Prerequisite: lesson 5. Reader: good Python and PyTorch, the C++ of lessons 0 to 5. Opens Part 2, "Make it fast".
- **Puzzle**: one square kernel over 268,435,456 numbers gives 1.5, 7,015 and 1,402 µs, timed in three ways. What did each measure, and is the right one good? Answer: the order, five kernels, one kernel; 90 % of what its bytes allow.
- **One running kernel**: the squares of 268,435,456 numbers; `work`, the course world's `more_work`, wherever calculations must bind.

| section | one idea | worked with | visual | tempting wrong idea |
|---|---|---|---|---|
| 1 Event | a mark in the queue that holds a time | mark a, kernel, mark b | stepper: queue and two events | waiting at the end is enough |
| 2 Warm up, repeat, middle | first launch, clock, scatter | 1,000,000 squares, launches 1 to 300; rests; 301 in a row | 301 dots | take the shortest |
| 3 Bytes | the bill (start, bytes, calculations; no launch is faster than its longest entry), then bytes / bandwidth | 8 bytes per number: 1,263 µs | the bill, first entry; three speeds | count the bytes that are really moved |
| 4 Calculations | calculations / 121 trillion | 170 × 128 × 2 × clock; 1,024 steps: 4,543 µs | the bill, second entry; 170 SMs, one opened | |
| 5 Which one binds | the larger limit | 1 to 2,048 calculations per number | the bill of 1,024 steps; time against calculations | (fewer calculations always help) |
| 6 Share | least time / measured | 90 % and 33 % | two bars | 100 % GPU-Util is full speed |
| 7 Cache | a share above 100 % is a wrong limit | 10,000,000 squares | two memories | |
| 8 Small launches | the start, last entry of the bill | the empty kernel over five sizes; thread blocks of 32; 10,000,000 squares in blocks of 256 to 1,024 | three bills; two curves, logarithmic | |
| 9 Why? | a time does not say why | the routine in four steps | none | |

- **C++ and tools new here**: `cudaEvent_t` and its calls, `std::sort`, `#pragma unroll`, `CUDA_MODULE_LOADING`.
- **Left to others**: order of reading (7), thread block size (9), profiler (10), machine code (11), joining kernels (13), tensor cores (15), several queues (21). The roofline (here only a closed box) belongs to the hardware course.
