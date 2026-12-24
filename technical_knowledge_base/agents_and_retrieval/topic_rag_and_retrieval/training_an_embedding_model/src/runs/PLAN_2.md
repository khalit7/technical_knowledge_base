# Plan of the second round of runs, written on 2026-12-24 BEFORE any of them was started

A reviewer pointed out that the one gain of the first round (NFCorpus, +0.043) has the fault that the lesson warns of: nearly every document marked for a test question is also marked for a training question. The reviewer's single run, stopped at half length, is known to us: +0.069 on documents used in training, +0.003 on new ones. So run A repeats a question whose likely answer has been seen once; it is not a blind test of it.

## A. Does the gain on NFCorpus reach documents that training has not seen? (`new_docs.py`)
- For each of 5 seeds a fresh random half of the 3,633 documents is hidden: every training pair whose document is in the hidden half is dropped, and questions left with no document are dropped. Settings as already chosen (all questions, 32 pairs, 1,600 updates, learning rate 5e-5). Nothing is chosen again.
- Scored on the 323 test questions, nDCG@10, before and after, once per seed: (1) library = the hidden half only, (2) library = the other half only; each on the questions that have a marked document in that half.
- **Main numbers**: the gain in (2), the gain in (1), and the difference of the two gains on the questions that have marked documents in both halves.
- Second, reported whatever it says: the whole library searched, with only the hidden (or only the other) documents counted as right, as in a library to which new documents are added; and the same scores for the trained weights averaged with the old ones.
- What it would mean. Gain in (1) with a range above 0: training taught something that reaches new documents, and the page says how much. Range around 0: no gain on new documents that we can tell, and the page's +0.043 is a gain on documents trained on. Range below 0: training harms on new documents. Difference above 0: part of the gain belongs to the documents trained on, whatever (1) says.

## B. Equal seeds for the comparisons on NFCorpus (`arms.py`, seeds 3 and 4)
`food b8`, `b128`, `accum`, `random`, `self`, `cleaned`, `half`, `gentle` and `bge food` have three seeds, `food` has five. The two missing seeds of each are run, nothing else changes. Comparisons as in PLAN.md: 128, 8 and accumulated against 32; accumulated against 8; random, uncleaned and cleaned hard negatives against none; cleaned against uncleaned. A range that contains 0 is reported as "we cannot tell", also where three seeds said otherwise.

## C. A control for section 1 (`shuffled.py`)
The first-stage network trained on the 400 clean claims with their abstracts dealt out at random, 5 seeds, against the same network trained on the right pairs. If the wrong pairs reach the same score, the pairs teach nothing and any training would do. Also the first network as it is, with the mean vector of the library (and of the claims) subtracted. The reviewer's one run gave 0.054 against 0.259.

## Ranges, from now on for the whole page
Each comparison uses the same seeds on both sides. A range is the middle 95% of 10,000 draws; each draw takes the questions with replacement AND the seeds with replacement. For run A the hidden half changes with the seed, so drawing seeds draws halves too. On SciFact the check with claims that share an abstract drawn together stays.
Nothing is read before all runs have ended. Everything is reported.

(2026-12-24: run A was read when its five seeds had ended and before run B had, at the coordinator's request. B does not depend on A, and nothing in B was changed. B's remaining runs were shared between two cards, with the same script and settings.)
