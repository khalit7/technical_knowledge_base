# Plan of the parsing runs (written 2026-12-23, before any page was parsed)

Question: what does each way of reading a page keep, and what does the loss cost wren's answer?

## Pages
- Population: papers behind the 5,183 abstracts of wren's library (SciFact's corpus) that are open access under CC BY in PubMed Central (matched by title in Europe PMC; licence read again from PMC's own record). The truth is PMC's XML of the same paper.
- One page per paper: the first page that holds a whole table (3 or more data rows, 3 or more columns, a grid without holes after spans are filled, at least 6 numeric cells that qualify below), upright. Papers in the order of a seeded shuffle (seed 10); the first 10 are for development (prompts, code), the next **150** are the test. Papers that do not qualify are skipped and counted.
- Every page exists twice: **digital** (cut out of the PDF) and **scan** (rendered, then turned a little, blurred, unevenly lit, with noise and strong JPEG, saved as a PDF that holds only a picture). The scans are made here, not photographed.

## Questions
- Three cells per page, drawn by the seed: **450** questions per version. A cell qualifies if it holds a number of two or more digits, its text is unique in its table, its row label and its column header are unique, and it has no superscript.
- Wording by one template (table title, row, column). No model writes or picks a question.
- Why 150 pages: if two parsers differ on 30% of the questions and questions of one page go together (correlation 0.4), the 95% interval of a paired difference is about +-7 points. The old page's 58 questions gave about +-18. Intervals: bootstrap over pages, not questions.

## Readers (versions pinned in sources.json)
1. pypdf (rules; the order in the file). 2. pdfplumber (rules; lines across the whole width): the wrong order on purpose.
3. Docling (layout model, table model, its default OCR for pictures). 4. LightOnOCR-3-1B (small model trained to write pages out). 5. Qwen3.5-4B (general vision language model, thinking off).
Ceiling: the text of the page from the XML, tables as Markdown. A check: the same with tables as HTML.

## Measures
- Paragraph survival: paragraphs of the XML that stand whole on the page; three-word runs found in the output; whole at 90% or more, damaged from 50%, lost below. pypdfium2 decides which paragraph is on which page (none of the readers under test).
- Cell kept (primary for tables): the output has a table row with the cell's row label, and the value stands in it under a header that holds the column's words. Weaker: the value stands anywhere in the output.
- Answers (primary): Qwen2.5-7B-Instruct gets the question and the page's text as that reader wrote it. Right: the numbers of the answer equal the numbers of the cell, in order. Then the kinds of failure: "Not found", another cell of the table, a number that is not on the page.
- Search: BM25 (wren's) over the 150 pages of one version, the question as the query: right page first, right page in the first three. The same after the paper's title is put in front of each page.
- Numbers not on the page: numbers of two or more digits in the output that the PDF's own text layer does not hold, digital pages; checked by eye before any is shown.
- Seconds per page, one page at a time, RTX 5090 for 3 to 5, one CPU thread for 1 and 2.
- Page as a picture: one multi-vector page-image model, the same questions, right page first; vectors and bytes per page.

## Comparisons fixed now
Each reader against the perfect text (digital, scan); Docling against pypdf (digital); LightOnOCR against Qwen3.5-4B (digital, scan); LightOnOCR against Docling (digital, scan). Everything else is looking, and is called that.

## Amendment, 2026-12-23, before any page was parsed
Half of the open papers have no table at all (41 of the first 95 looked at), so 526 papers cannot give 160 pages from 160 papers. Changed: a paper may give a second page (another table on another page), taken only after every paper has given its first. Intervals: bootstrap over papers.

## Amendment 2 (2026-12-23, before any layout or vision output had been scored; the Docling output of one page, PMC4059661, had been read by eye)
Both graphics cards were in use by other work. Docling therefore reads all pages on the CPU (4 threads); its text does not depend on that as far as we know, its seconds do, so 30 test pages are also timed on the card. The two vision models read on the card as planned. vLLM runs without its FlashAttention kernels, which stop on this machine with "PTX was compiled with an unsupported toolchain" (attention_backend TRITON_ATTN, vision encoder TORCH_SDPA).

## Amendment 3 (2026-12-23, after 32 failed cells of LightOnOCR and Docling, digital, had been read by eye)
"Cell kept" counted correct cells as lost when a label was spelt with its spaces elsewhere ("IC50value" in the XML itself) or with one letter misread. A label now also matches if its letters and digits, without spaces, are contained or at least 80% alike. The value must still match number for number. Same rule for every reader. The primary measure (answers) is untouched.

## Amendment 4 (2026-12-23, before any answer was generated)
A check of the scorer on the perfect text found that 22 of the 160 "perfect" texts lacked the table that is asked about: those papers keep their tables outside the body of the XML. The builder now takes tables from there too and stops if the table is missing. Pages, questions and pictures are unchanged (compared byte for byte); no reader ran again.

## Amendment 5 (2026-12-24, before any answer had been read)
Two of the 150 test pages (PMC5388857, PMC5388856) break the rule "a whole table on the page": their tables run over several pages, and the cells asked for are not on ours, so no reader could be right. They are out for every reader: **148 pages, 444 questions**. Found because one "perfect" text was longer than the model can read; all other pages were then checked with check_onpage.py.

## Amendment 6 (2026-12-24, after the answers from single pages)
"Cell kept" read only HTML and Markdown tables. Qwen3.5-4B writes LaTeX tables on many scanned pages, and its answers were right far more often than its "kept" cells allowed (292 against 189), which is how this was found. LaTeX tables now count for every reader: Qwen on scans 189 -> 343, Qwen on clean pages 322 -> 324, all others unchanged. The strict rule for answers stays the main one; a looser count (the first number of a cell with two is enough) is reported beside it because the strict rule fails "37.6" for "37.6 (4.8)".

## Amendment 7 (2026-12-24, after the second review)
The weaker count, "the value stands anywhere in the output", took the minus of a cell for a hyphen when a word stood before it ("hsa-let-7 g -0.33"), and so gave 435 of 444 for the perfect text, which must be 444. A minus with a space before it and a number after it now counts as a minus, for every reader: perfect text 435 -> 444, pypdf 421 -> 428, Docling 422 -> 429 clean and 357 -> 361 scan, LightOnOCR 435 -> 444 and 434 -> 443, Qwen 426 -> 436 and 426 -> 433. Cells kept, answers and search are unchanged. Of the numbers that stand in pypdf's text wren found 245 of 428 (before: 242 of 421).

After the third review one more value counts as standing in the text: the list "27, 30, 33", which Docling wrote without its spaces on a scan ("27,30,33"): Docling scan 361 -> 362, and 33 of 166 instead of 33 of 165. (pdfplumber, clean: 415 -> 417.) The stricter rules for a kept cell and for an answer were left as they are; both count this one as lost, so 196 and 177 are each low by one at most.

## After the first review (2026-12-24): `robust.py`
Not amendments; other looks at the same outputs, asked for by a reviewer. The rule for a kept cell as first written and with each change alone; the search with only row and column in the question; the looser count with three pages; how many pages lose their ± in the text layer. Results in `robust.json`.

## After the third review (2026-12-24): `signs.py`
Not an amendment. The check for made-up numbers that section 5 advises, run on LightOnOCR's text of the clean pages: how many numbers raise an alarm, how many alarms are false, how often a number with one changed digit still passes. A reviewer's own code, which cuts the text into numbers a little differently, gave 144 alarms in 17,126 numbers on 12 pages; ours gives 142 in 18,340 on 10. Also: how many of the questions that only LightOnOCR's text got right, and Docling's did not, have a sign that the text layer stores as a digit. Results in `signs.json`.
