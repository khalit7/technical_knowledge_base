# Lesson 7, fix list 4 (reports: coldread_v4.md, expert_v4.md; read both first). Section 8 is at 3 for the fourth time: CHANGE APPROACH (review.md rule).

## Section 8: rebuilt as six self-contained blocks
- Keep the one-sentence result and the numbered list of six explanations at the top (one line each).
- Drop the single big table from the main line (move it whole into a closed aside "All runs in one table", or Advanced, unchanged).
- Then six short blocks, one per explanation, in list order, each: heading "1. The positives" etc.; the one or two rows that test it as a tiny table (or one sentence if one number); the verdict in bold right there ("Ruled out as the fix here", "No control at 10%; weak at 30%", ...). No block refers to a row outside itself.
- Explanation 2 (the evaluation text): say whether section 7's losses on the Wikipedia and FineWeb-Edu contrast sets already count against it (they are other kinds of text on which the pick also loses: if your numbers support it, use them in this block; if not, say why not).
- The held-out OH-2.5 + ELI5-style set: one clause: "this set has no FineWeb seed spread, so its spread is the raw pooled one (no floor)".
- Explanation 5 (extracted text): no pending table row on the page. One sentence: "The course's running pipeline (the world) is still extracting all 200 files of the crawl; when it finishes, the same test on extracted text will be added here." Same in the summary if it mentions it.
- Explanation 6: give DCLM's 412M run's token count (8.2B) in the sentence so "50 times shorter" is checkable. Replace "explanation 3 fits it" with the plain claim.
- Closing verdict list: keep it as a 6-line recap (it repeats each block's bold verdict).

## Smaller
- Section 6 (expert error): "(median 1,366 against the pool's 839 for our OH-2.5 + ELI5 classifier's top 10%; DCLM's top 10%: 1,500, section 5)". Then square the length puzzle in two sentences: the score is a mean, so no credit for length by itself and the end mark's push is divided by N (shorter pages get more of it), yet kept pages are long because <the reason your data shows: e.g. long pages hold more of the words with positive pushes / short pages are mostly boilerplate>. Make the summary table's "short texts" wording agree.
- Opening: the world README's name first ("the first pipeline without quality, on WET text"), then "the WET pipeline for short"; move "(WET text skips extraction)" after "the other stages".
- Section 1: one clause why the classifier prints a minimum (fastText adds 1e-5 to each probability it prints).
- Section 2: name the two output rows before using them ("the classifier has one output row per label, hq and cc"); "times" -> "dot product"; the caption's "step 3" -> the right step.
- FineWeb: "as released in 2024".

## After
Rebuild, checks in ONE browser hold, main line at most 25.5 min, reports masked to src/review/, Review round 4 in src/README.md. CPU only. Report in under 250 words.
