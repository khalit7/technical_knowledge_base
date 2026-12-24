# Lesson 20, final expert check

One error remains, in a closed box. My round 2 replacements are in, with their meaning unchanged.

## MUST
**s6, "Can a cache check before it answers?"** "where the documents changed, only 2 of 100 questions still got one, and the rest were written anew." The 2 of 100 comes from the paper's other question set (mtRAG, Table 3). The box describes HotpotQA, where Table 1 gives 0.5 to 6 of 100 over all six tests. ->
"Search and check run every time, and most stored answers fail the check: in no test did more than 6 of 100 questions get one, and the rest were written anew."

## MAY
- s6: "Of 13,083 questions 2,490 hit" -> "At the same limit, 2,490 of 13,083 questions hit".

## Checked, correct
- **Only misses stored:** 224 hits (125, 12, 83, 5), 52 of 90 at 0.99, more than half opposites from 0.90 on, 2,490 bank hits with 2 of 100 on another subject.
- **GroundedCache times:** 1.04 and 1.07 are speed-ups; 1.05 against 1.09 s (Table 5) and A3's 1.06 against 1.13 (Table 6) are right. My round 1 and 2 checks missed the old misreading.
- **Section 7:** text and "inside one step" agree with the serving course. The picture is marked as a drawing; the sum is marked as inferred.
- **Rest:** $0.00024, 22 of 64, writing time unchanged by the store, section 8, the four things in the summary.
