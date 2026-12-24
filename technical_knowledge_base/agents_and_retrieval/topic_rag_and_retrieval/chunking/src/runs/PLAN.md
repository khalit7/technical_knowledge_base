# Written before any ranking was computed (2026-12-23)

Data: QASPER development papers (281). Questions: those for which at least one annotator marked sentences that all stand in the paper's text (no table, no figure): 753. Every question is asked inside its own paper: many ("which datasets did they use?") make no sense without it.
Found = every marked sentence of at least one annotator is, complete, in the text handed over.
Tokens read: the ranked pieces are read from the top until exactly 1,000 tokens are used; the last piece is cut. (Also 250, 500, 2,000; and "the first 5 pieces", to show what that hides.) Repeated text (overlap) is paid for again, as a plain system would.
Halves: papers shuffled with seed 11; 140 to choose settings, 141 to report. Ranges: papers are drawn, not questions.

Fixed beforehand:
1. MAIN COMPARISON, on the report half, bge-small, 1,000 tokens: pieces at the document's own breaks (`own-200`) against a cut every 200 tokens (`windows-200`). 200 is the lower end of the published advice (200 to 400) and fits both models. MiniLM is the repeat.
2. Same pieces (`own-200`), one change each, bge-small, 1,000 tokens: the section heading in front; a line of context in front (written by Qwen2.5-7B-Instruct, which sees the whole paper); late chunking against the same model without it (modernbert-embed-base, an averaging model with a limit of 8,192 tokens). The line and the heading help the search only: the text handed over is the original piece, so all are compared at equal original text; what handing them over as well would cost is counted.
3. Overlap 50 and 100 on `windows-200`, against none.
4. Size: the best of 50, 100, 200, 400 is chosen on the choose half, for windows and for own breaks; the report half shows all.
5. Search small, hand over large: sentence to paragraph, and `own-100` to whole section, against `own-200`; the better of the two on the choose half is reported.
6. Answers: wren answers from 1,000 tokens (`windows-200`, `own-200`, and the best cure), and from the marked paragraphs; QASPER's own F1 (best over annotators). If the range of the difference is wider than 5 points on either side, the page says that it could not be told.
Many comparisons are made; only number 1 carries the lesson. A result with a range that contains 0 is "cannot tell".

7. Back to wren's library (written before running): every abstract is cut between sentences into pieces of at most 100 tokens, its title in front of each piece; an abstract's score is its best piece's; wren would still read whole abstracts. Compared with one vector for each abstract: in the first three, the 188 claims with a verdict, MiniLM (main) and bge-small. Claims that share a marked abstract are drawn together.

8. The cures again with all 281 papers in one library (written before running any of it): inside one paper every piece shares the paper's subject, so a line that names it cannot help much; in a shared library it might. `own-200` against heading, title and heading, line, and (its own model) late chunking; a piece counts only if it comes from the question's paper. The questions were not written for this ("which datasets do they use?"), so only the differences are read, not the level.

# Added on 2026-12-24, after the results and the first review

- **A mistake in `late.py`, corrected.** modernbert-embed's tokenizer puts the space before a word into the word's token. The script looked for the first token that *begins* at or after the piece's start, and so lost the first word of every piece that follows a space (15% of `own-200`, 45% of `own-100`, 76% of `windows-200`, 72% of `sentence`). `test_spans.py` now checks every piece of every cut. All late-chunking numbers were computed again. The numbers before the correction, report half, 1,000 tokens (do not use them): own-200 −8.1 (−13.7 to −2.6), windows-200 −0.5 (−5.4 to 4.3), own-100 −5.2 (−9.5 to −1.0), sentence −1.3 (−5.8 to 3.2); all papers as one library own-200 −2.1 (−6.1 to 1.8), windows-200 −3.1 (−6.3 to 0.0); the example's sentence at place 6. After it: own-200 −8.7 (−14.2 to −3.0), windows-200 −0.3 (−4.9 to 4.3), own-100 −5.5 (−9.8 to −1.3), sentence −0.3 (−4.5 to 4.2); as one library −2.4 (−6.4 to 1.6) and −2.9 (−6.1 to 0.3); place 8.
- **A control for size** (proposed by the review): `own-200` has a limit of 200 tokens but its pieces have 136 on average, those of `windows-200` 196. So a blind cut every 136 tokens was compared with it as well (178, 171 and 165 of 381 against 250, 228 and 212).
- **Not planned as comparisons, reported as extras:** overlapping text paid for once (the rule was in the code before the rankings, the plan only had the other one); `own-200` to whole section (planned was `own-100` to section, which gives the same conclusion); `sentences-200` as a step between the two; the row "whole paper" for the answers.
- The limit of 200 was not chosen on our data: it was fixed beforehand from published advice.
