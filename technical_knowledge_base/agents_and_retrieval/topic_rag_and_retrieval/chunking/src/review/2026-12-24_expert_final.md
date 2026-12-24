# Lesson 11, expert final check

**Nothing false in the lesson's results or its main line. One small-print sentence is wrong; the lesson is ready once it is changed.**

## MUST
1. Section 8, note: "The table shows chunks of 200, which we added later, because then only what is handed over differs from the first row." The comparison was not added later: it was already in `score.py` before the first ranking was computed (file times), only not in the plan. Replace with: "The table shows chunks of 200, which were not in the plan: there only what is handed over differs from the first row."

## MAY: none

## Checked
- **My three replacements** (the same 73 questions, all chunks that hold the evidence, one of five marked abstracts) are in, meaning unchanged. "It cuts too much" is supported by 84 against 139 on the 308.
- **`cut_evidence.py`:** my rerun prints the saved output. Ranges agree with mine within 0.3.
- **New numbers:** places 2 of 94, 2 of 47, 8 of 24, 7 of 12; 100 to section −8.9 (−14.0 to −4.0).
- **bge-small** takes the start mark's vector (its pooling file) and stops at 510 tokens.
- **BM25:** "the gain does not depend on vectors" follows from +12.9 (8.4 to 17.3).
- **Shortened sentences:** none says more than was measured, and nothing needed was lost. The main line still says that the planned pair was 100 to section, and that sections lose at equal tokens.

