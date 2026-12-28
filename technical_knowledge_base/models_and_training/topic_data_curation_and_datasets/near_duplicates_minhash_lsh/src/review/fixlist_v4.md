# Lesson 6, fix list 4 (reports: coldread_v4.md, expert_v4.md; read both first)
Expert: no errors, 3 small points. Newcomer: "The bug" at 3 (third round for this content), all else 4 to 5. Round 5 is the last full round; it rechecks only what changes here.
Note: the newcomer reads a text dump; the figure's content is invisible to them. So the main text must carry the example in numbers, not only the figure.

## 1. Section 3: a tiny worked hash in the main line (before the bug ever appears)
One short paragraph plus a 4-column mini table: P = 11, A = 3, B = 1, four shingle values x = 1, 2, 3, 4, already sorted.
- A·x + B = 4, 7, 10, 13; mod 11 = 4, 7, 10, 2: rising until the value passes P, then it drops once and rises again. The minimum is either the smallest x (here x=1 gives 4) or the first value just after a drop (x=4 gives 2). Say: "a line mod P keeps the order of x except where it passes a multiple of P".
- Then say in one clause that real hashes avoid this because A is drawn up to P and the result is cut to 32 bits, which scrambles the order; the bug section shows what goes wrong without it. (Verify the toy numbers.)
- "Wraps" defined in this paragraph in one clause (a number that does not fit in 64 bits loses its top part).
- Keep the Carter and Wegman sentence but make it modest: "such lines, with A and B drawn at random up to P, behave like independent random hashes for this purpose (the Carter and Wegman family)".

## 2. "The bug": exact sentence sequence of the main line (the figure stays on the right)
(1) What the first code did: A drawn below 2^31, and no 32-bit cut.
(2) With the shingles sorted by x (as in section 3's toy), A·x + B rises with x; below 2^63 it does not wrap, and it passes P at most three times, so mod P leaves at most four rising stretches (the figure, top).
(3) So each function's minimum is the smallest x or the first shingle of a stretch: at most four candidates out of the page's shingles, the same few for every function.
(4) Why about half pick the smallest x itself: the first stretch starts at the smallest x and, with A below 2^31, often does not drop below its start later (state the measured 51.5% and, if you can say why in one checked clause, do; otherwise say "measured").
(5) So the 112 minimums are far from independent: about 52 different ones per page instead of 104, and two pages that share their smallest-x shingle agree on about half of every band's values.
(6) The effect: pairs well below 0.75 become candidates; 2,184 pages removed against 971.
(7) The fix: keeping the last 32 bits scrambles the order (figure, bottom; rank correlation 0.00 against 0.41); 973 removed with that alone.

## 3. Section 4: the threshold paragraph in this order
"The threshold" = 0.75 in this sense: a pair at 0.75 becomes a candidate 77% of the time. Then, in a closed aside or one sentence: the half point 0.685, the usual estimate 0.719 (s^r = 1/b), the steepest point 0.708. The main line shows only 0.75 and 0.77.

## 4. Smaller
- Sparrow: put each measure's gap, spread used and verdict in the text as one compact sentence or make sure the table is in the text dump (a real <table>, not a figure).
- Section 7: say which cluster size is removed least and what weights the sizes in between get (FineWeb2 4.5).
- Plan typo "(C4 0.0114),;".
- Expert: "removes the candidates below its threshold (it cannot add pairs LSH missed)"; "below 2^63 + 2^31" or "about 3.9P".

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min (move other detail to closed asides), reports to src/review/ masked, Review round 4 in src/README.md. Report in under 200 words.
