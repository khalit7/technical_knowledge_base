# Lesson 0 (Topic: rag-and-retrieval, the course root): the plan

Written before the HTML, 2026-12-23. Question: what goes wrong when a model answers from memory, and what does giving it a passage change? World: `world/README.md`; own runs: `lesson0/` (made-up handbook).

Opening: wren and the self-harm claim. Core ideas (8): parametric memory; retrieval-augmented generation; the baseline; abstaining; facts outside the weights; the library (change, privacy, source); finding and answering; the path from documents to a cited answer.

1. **Parametric memory**. Whole prompt, "Unable to answer". Why a fact seen rarely is not kept; no source. Wrong idea: a fluent answer means it knows.
2. **RAG**. Whole prompt with three passages, "Contradicted", passage 1. Same weights; only the prompt changed. The program and its output. Find, paste, answer. In use.
3. **The baseline**, step by step: 106; 125 (40 fixed, 21 broken); always "Supported" 124; must choose 141 and 150, interval -2.1 to 11.7. Do not report 106 to 125 as knowledge.
4. **Abstaining**: "Unable" on 57 of 188 and 40 of 112 from memory (30%, 36%: it does not depend on the evidence); 42 and 87 with passages (22%, 78%). Plus a source: 124 of 146 verdicts name a passage, 114 a marked one. Caveats: the label is about the cited abstracts, and the prompts differ.
5. **Facts outside the weights**: 20 made-up notes. Open questions: 14 invented, 6 decline, 0 right; with notes 20 of 20. Claims: 0, then 37 of 40. Forced from memory: 11.
6. **The library**: one value changed in each note, same model: 39 of 40 follow it. Change, private, source. Fine-tuning compared (published).
7. **What it does not fix**: missing (18 of 20 say so, 2 answer from a wrong note, with a citation); wrong note (followed); found and misread: the self-harm claim itself, on the full library, is answered "Supported" with the passage quoted. Admitting: others measured the opposite.
8. **Finding and answering**: 167 of 188 found, 118 right; 21 missed, 7 right.
9. **The path**: stepper, the map of the course.
10. When not to use it.
Summary, still open (how to find: lesson 1), course list.

Not here: how BM25 or embeddings work, metrics, chunk sizes, prompts.
Advanced: the old Reading tab whole, ids kept, sections called A1 to A8, with a correction box where the inventory found a wrong claim.
