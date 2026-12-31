# Lesson plan: Linux's fair scheduler (lesson 6, wider)

Prerequisite: lesson 5 (running, ready, sleeping; slices; ticks; forced switches; nice). Handed over by lesson 5: by which rule does the kernel pick, and what is a program owed that has slept?

- **Puzzle**: nice 0 against nice 5 gives 4.52 and 1.48 s of 6; two equal programs of which one sleeps first give 4.50 and 1.50, not 3 and 3. Why, and by which rule?
- **Slogan**: Whoever is owed time, and is due first.
- **World**: the small machine with weights 7, 2, 1 (about nice 0, 5, 10) and turns of 14 ms, so that v grows by 2, 7 and 14 and V = t / 10.

| Section | Core idea | Calculation in the main line | Visual | Tempting wrong idea |
|---|---|---|---|---|
| 1 | The ideal machine | 3 ms turns against thirds | areas, ideal and real | |
| 2 | Weight | 1024 / 1359 × 6 s | measured parts | nice 5 means a quarter |
| 3 | Virtual runtime | 98/7 = 28/2 = 14/1 | bars before and after dividing | |
| 4 | Lag, owed time | 7 × (1.4 - 2) = -4.2 | dashed ideal, filled real | |
| 5 | Eligible | v against V at three moments | clocks at 42 ms | the one owed most runs |
| 6 | Virtual deadline | due = v + slice / weight; ten picks | animation, 11 steps, with step list | a deadline is a promise |
| 7 | Waking up | 3 + 1.5 = 4.5 s; two worked wake-ups; 1 of 8 ms = 12.5% | who may be picked at the wake-up; owed time over 140 ms | Linux recognises interactive programs |
| 8 | CFS | the two orders, 28 against 14 ms | two schedules | the smallest v runs next |
| 9 | Real-time programs | 0.95 of each second | one second, twice | real-time for training |

Interview questions of the course plan: "How does Linux choose the next task?" (5, 6, and the interview list), "What does nice do exactly?" (2), "CFS or EEVDF?" (8).
Left for lesson 7: limits of containers, thread counts, groups.
