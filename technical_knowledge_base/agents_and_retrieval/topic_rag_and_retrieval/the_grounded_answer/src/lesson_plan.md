# Plan of lesson 13, "The grounded answer" (2026-12-24)

- **Question.** The right abstract is in the prompt. Is the answer now right, and can a reader check it?
- **World.** wren, the full library, merged list (BM25 + MiniLM, RRF, k = 60), greedy. Running claims: self-harm (1270), Samoa (384, nothing settles it), varenicline (1359, exact quote, misread). The made-up handbook of lesson 0 for section 7.
- **From where to where.** Can already: build a list, merge, rerank, choose what goes into the prompt (lessons 1 to 12). Leaves with: a prompt whose answers can be checked by a program and a person, a way to choose the number of passages, their order and the rule for "Unable", ALCE's count by hand, and a chain that says which step to repair.

| section | question | core idea | visual | numbers from |
|---|---|---|---|---|
| start | found, read, still wrong | | the claim, the sentence, the old answer | saved answers |
| 1 | what is a grounded answer? | grounded answer | three checks on the old answer | |
| 2 | what must the prompt ask for? | quote before verdict | the answer line by line (plays) | form |
| 3 | how many passages? | distractors | right answers and evidence by k, switch 188 / 112 | depth |
| 4 | does the order matter? | position effect | first, middle, last at 3, 5, 10 | order |
| 5 | when should it say "Unable"? | abstention rule | three rules; slider: price of a wrong verdict | rule |
| 6 | is the citation any good? | citation recall and precision | the count on one real answer (plays) | cites, judge, used |
| 7 | what if passages disagree? | | 20 notes, both orders, switch of the rule | small |
| 8 | where does an answer get lost? | the chain | 188 squares, switch k | form, depth |
| 9 | which one when? | | table | |

- **Order of definitions.** wren, library, marked, the 188 and the 112, merged list (start); grounded (1); number, quote, verdict line, range (2); distractor (3); abstain (5); citation recall and precision, judge (6); chain (8).
- **Wrong ideas met on the page.** "With the right study in the prompt the answer is right." "A quote proves the verdict." "More passages, more chances, so better." "Tell it to say it does not know: free." "A citation shows where the answer came from."
- **Not here.** Judging a whole system (evaluation lesson on RAG), hallucination in general, long context (lesson 16), prompt injection (lesson 19).
