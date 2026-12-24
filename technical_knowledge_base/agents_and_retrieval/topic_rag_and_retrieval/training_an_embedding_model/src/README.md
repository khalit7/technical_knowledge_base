# Training an embedding model: source

`bash build.sh` writes `../index.html` from `parts/`, the course's world scripts and `build_data.py` (the figures' data, the code of section 4, the measured tables and the reading time go in from their files). Lesson 4 of the RAG course. Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1 to 3), `b` (4, code), `c` (5), `d` (6), `e` (7, 8), `f` (9, summary). Ids and classes `te-*`. **Advanced**: `30_tab_adv`.
- **Runs** (`runs/`, one GPU; the plan and its dated additions: `PLAN.md`): `loop.py` (the printed program, and `fit()` with the experiments' switches), `test.py` (both give the same weights; our loss equals sentence-transformers'), `data.py` (the clean split), `choose.py` and `choose_food.py` (settings, never on test claims), `pairs.py`, `step.py`, `extras.py`, `prep.py` (mining, cleaning, written claims), `arms.py` (every trained model), `new_docs.py` and `shuffled.py` (second round, `PLAN_2.md`), `count.py` (writes `results.json`). The scores per claim (about 200 kB a run) stay outside the repo.
- **Checks**: `check_numbers.py` (the text against the runs), `check_page.mjs <shots folder>`.
- **Versions**: sentence-transformers 6.3.0, torch 2.14.0, transformers 5.27.1, one RTX 5090.
- **The network before the pairs**: nreimers/MiniLM-L6-H384-uncased, MIT, revision and sha256 in `runs/prep.json`.

## 2026-12-23, first build
- **Ledger**: 75 units taken over from the page on embedding models before the course (its sections 4, 5, 6, 13, Matryoshka's loss from 8, the Training lab, the batch figure): core 31, depth 38, fat 6 (headings, a pointer, how to use the old lab's controls). They were read from git, and that page still keeps its text in its own Advanced tab.
- **Corrected**: the old finding "training on the 809 claims takes bge-small from 0.713 to 0.746" came from abstracts shared by test and training claims. Repeated: 0.771 with the overlap, 0.716 without, against 0.713.
- **Not planned at the start, and said so in `runs/PLAN.md`**: training on NFCorpus (after the clean SciFact runs showed no gain), and the two ways to forget less (after the loss on SciFact was seen).
- **Length**: see `reading_time.json` (audit, 230 words a minute): about 25 minutes for eight ideas. The runs' tables beyond one per section, the settings, gradient caching, written claims and published results are in Advanced.
- **Ranges** on SciFact were repeated with claims that share an abstract drawn together (`results.json`, "linked claims drawn together"): every conclusion holds. On NFCorpus this cannot be done: nearly all questions are linked.

## 2026-12-24, after the first round of reviews (cold read, checker, expert)
- **Section 6 rests on a new split** (`new_docs.py`): the old +0.043 on NFCorpus came from documents that test and training questions share. With a random half of the documents hidden, five runs: +0.070 on documents used in training, +0.009 (range contains 0) on new ones. Averaging the new weights with the old ones, planned as a second result, does reach new documents: +0.030.
- **Ranges** now draw claims and seeds, with the same seeds on both sides (`count.py`, `span`). For this the NFCorpus arms got the two seeds they lacked, run on two cards with the same script.
- **Added**: the sets of section 5 as a table, batch size on SciFact as planned (A11), a published gain on other libraries (Contriever).
- **Corrected**: MiniLM saw about 102 million pairs, not 1.17 billion (that is the pool); "hard negatives did harm" and "a longer line-up forgets more" compared unequal seeds or unequal reading.
- **The control with shuffled pairs** (`shuffled.py`) goes into the notes of sections 1 and 5 by itself when `runs/shuffled.json` exists: run it, then `count.py`, then `build.sh`.

## 2026-12-24, final polish after the second round of reviews
The table of who shares abstracts with whom stands before the first score of section 5; averaging has its row in the hidden-half table, marked as the second comparison; uncleaned hard negatives against the random document are reported in section 8. No new runs.
