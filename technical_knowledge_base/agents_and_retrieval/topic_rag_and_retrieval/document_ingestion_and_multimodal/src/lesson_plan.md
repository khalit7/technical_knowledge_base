# Lesson plan: Getting text out of documents (lesson 10)

**Question.** wren's library came as clean text; real documents come as PDFs, scans, tables and slides. What does the search get to read, and what is lost before it starts?

**One world.** One cell of one real page: PLOS ONE 0099190 (PMC4059661), page 5, Table 3, stage IV, WB-SAS: 19.8±2.9. The page was chosen after the rule-based readers had run, because its text layer says "6" where the page shows "±"; the lesson says that it is chosen, and counts on 148 pages separately.

**Eight core ideas.** The text layer; reading order; table structure; the layout model; transcription (OCR, vision language models); evidence survival; metadata; page-image retrieval.

**Path.** 1 what a page stores (visual: the row's characters, drawn and stored) -> 2 two fixed orders (visual: the line over the page, 4 steps) -> 3 a number needs its row and column (visual: the row with less and less of its table) -> 4 a layout model on the page: right cell, wrong number (visual: boxes, order, grid, 4 steps) -> 5 OCR and vision language models on the scan: visible and invisible mistakes (visual: one DNA sequence, counts) -> 6 evidence survival, by hand on the page, then 148 pages, beside the ceiling -> 7 the same question answered from each text -> 8 what to store beside the text -> 9 search the picture: one vector against many -> 10 which one when -> summary.

**Not in the main line.** Figures and other formats, the parser market, public scores of parsers, OCR routing, updates of the index: Advanced (A4, A5, A7, A9). Updates wait there for the lesson "Keeping it right".

**Reader knows** lessons 0 to 9. MaxSim (lesson 9) is said again in one sentence. Paired comparison and ranges: a clause, link to the evaluation course.

**Runs.** `src/runs/PLAN.md` (written before the runs, with its amendments); results in `out.json`.
