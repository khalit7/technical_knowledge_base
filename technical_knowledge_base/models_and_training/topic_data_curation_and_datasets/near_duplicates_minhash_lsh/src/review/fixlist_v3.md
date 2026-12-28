# Lesson 6, fix list 3 (reports: coldread_v3.md, expert_v3.md; read both first)
"Stage 6, run once" is at 3 for the second round: words alone are not working. CHANGE OF APPROACH: teach the bug with a worked example and a small figure, and move the steps' prose into that example.

## 1. The bug: a worked example beside the paragraph (split layout: text left, figure right)
Use real numbers from the reconstruction (P = 2^61 - 1, stated in the main line where the formula first appears in section 3).
- A static figure or a short stepper (your choice by the visuals guide): x on the horizontal axis for one page's shingles (say 8 to 12 shingle hashes, sorted), A·x + B as a rising line, and A·x + B mod P as the same line cut into at most four rising stretches (each drop is one subtraction of P). Mark the minimum: it falls on the smallest x or on the first shingle just after a drop.
- A second function (another A below 2^31) on the same shingles: its drops are elsewhere, yet its minimum again often falls on the smallest x. Show both minimums.
- Third panel or step: the fixed code (the last 32 bits kept): the order of x is gone (scattered points), minimums fall anywhere.
Text beside it, in order: (a) what the first code did; (b) what the figure shows: within each stretch the order of x is kept (the expert's wording: "keeps the order of x within each of at most four stretches"), so each minimum is the smallest x or just past a drop; (c) so about half the 112 functions share one minimum and the rest spread over others (about 52 different minimums per page, against 104 with the fixed code); a shared smallest-x shingle fixes about half of every band's 8 values, so two pages sharing it match bands far more often than their Jaccard says: independence is gone; (d) the effect, 2,184 against 971; (e) the cut: keeping the last 32 bits scatters the order (rank correlation 0.00 against 0.41), 973.
Section 3 then states the reason for the 32-bit cut in one clause and points to the figure; give "why each shingle is hashed twice" in one clause (a fixed 32-bit hash turns the words into a number; the 112 lines then give 112 different orders).

## 2. Expert's errors and minors
- "the rest only a few others" -> about 52 different minimums in all, against 104 (above).
- "reorders the values little" -> "keeps the order of x within each of at most four stretches" (above).
- "fills whole bands" -> "about half of every band".
- Code box: + B can also wrap: (((A·x mod 2^64) + B) mod 2^64) mod P.
- Section 7: give FineWeb2 section 4.5's stated reason (FineWeb's warning that extra dedup artificially upsamples unique low-quality pages; cluster sizes kept to upsample selectively, weights from filter removal rates), and label "Removal takes the choice away from the crawl's copy counts" as our reading. Say in the main line how pages are chosen and how often (the U shape, weights 1 to 10) in one sentence. Nemotron-CC in a clause.

## 3. Cold read, smaller
- Verdict parenthesis: "(on the pooled spread alone it would be 4.4; two seeds are too few to trust that)". Describe the table in one sentence.
- One sentence that answers "cannot tell looks decided in advance": we predicted a small effect, and the run tests whether it is visible at all.
- Section 4: in what sense 14 x 8 is "about 0.75" (0.77 at 0.75; half point 0.685).
- Section 6: give the count of pairs between 0.6 and 0.75 instead of "many"; the section's verdict for the reader (check or not, at what cost), one sentence.

## After
Rebuild, all checks in ONE browser hold (look at the new figure in light and dark, 920 and 1400), main line at most 25 min (if the figure's text adds length, move other detail to closed asides), reports to src/review/ masked, Review round 3 in src/README.md. Report in under 250 words.
