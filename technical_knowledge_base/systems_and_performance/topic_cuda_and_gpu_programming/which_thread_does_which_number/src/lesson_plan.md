# Lesson 2: Which thread does which number?

- **Question**: how does a thread find its work? **Slogan**: "One formula turns an index into work." Prerequisite: lesson 1.
- **Puzzle**: a kernel adds a bias to the scores. It rounds up and has an `if`. 64 x 64: right. 64 x 43: about 200 wrong, only in columns 0 to 4, another count each time. Answer (section 6): threads of 16 x 16 cover 48 columns; the five beside the table calculate places of the next row and pass the test on the flat index; the last writer stays.
- **Data**: section 1 the ten numbers of lesson 0 plus 100; from section 4 on each number is its place and the bias is 1,000 x (column + 1).

| section | one idea | worked with | visual | tempting wrong idea |
|---|---|---|---|---|
| 1 The index | full thread blocks before mine x size + my place | thread block 1, thread 2: 6 | choose one of 12 threads | the list is an order in time |
| 2 The way back | `/` and `%` | number 1,000: 3 and 232 | four bars of 256 | `threadIdx.x` is the number |
| 3 The last thread block | a size that fits hides mistakes | 8 and 7 windows | 76 thread blocks, the last one | right with my batch, so right |
| 4 Row after row | row x width + column | 3 x 6: place 11; 64 x 43: 134 | animation A: rows go down | row x number of rows |
| 5 Broadcasting | bias[i % cols] | indices 5, 8, 11, 17 | choose an index | make the bias as large as the table |
| 6 .x and .y | x column, y row, a test for each | thread block (0, 1), thread (1, 1); the puzzle | animation B: the stranger; then the same walk with 43 columns | the test on i is enough |
| Try it | every thread of any launch | live box, 96 launches as reference | live box | |
| 7 Flattening | any shape is one index | (2, 10, 5): 5,939 | three zooms | |
| 8 The largest index | int turns negative and passes the test | 3 billion bytes | one thread step by step, the line that falls | the `if` protects |
| 9 The split | free for the answer, not the time | 32, 256, 16 x 16, 256 x 1; an empty kernel | four bars with the limit | the shape never matters |

- **Left to others**: warps (3), two threads in one place (4), tools (5), measuring (6), order of reading (7), rectangles for tiles (8), size of a thread block (9).
