# Plan of the training runs, written on 2026-12-23 BEFORE any of them was scored

**Data.** `data.py`: of SciFact's 809 training claims, 274 are left out (272 share a marked abstract with a test claim, 1 is worded like one, 1 repeats another). 535 are clean: 400 to train on (445 pairs), 135 held out for choosing settings; claims linked by a marked abstract are never on both sides.

**Model.** MiniLM (all-MiniLM-L6-v2, the course's), 256 tokens, float32, dropout off, AdamW with a constant learning rate, whole abstracts (title and text). bge-small repeats the main arms.

**Settings, chosen on the 135 only** (`choose.py`): learning rate 1e-5, 2e-5, 5e-5, 1e-4 and 25 to 400 updates, batch 32, temperature 0.05, 3 seeds: the pair with the best mean nDCG@10. Then the temperature (0.01, 0.02, 0.05, 0.1, 0.2, 1) is looked at with those settings; 0.05 stays unless another is better by more than one point. Every arm below uses the same settings and the same number of updates.

**Arms, 5 seeds each (batch order and drawn negatives), each scored once on the 300** (`arms.py`), and on the 135 and on NFCorpus:
- `plain`: batch 32, the other rows' passages as wrong answers.
- `b8`, `b128`: other batch sizes, equal updates. `b8 x4 updates`: reads as many claims as `plain`.
- `accum`: batch 32 in 4 parts of 8, one update.
- one more column per claim: `random`; `bm25` and `self` (one of the first ten unmarked abstracts of BM25, of MiniLM as it was); `cleaned` (`self` after the reranker Qwen3-Reranker-0.6B has thrown out what it takes for right; threshold fixed on its score spread, before training); `margin` (`self` without candidates above 95% of the marked passage's cosine).
- `leak`: 400 claims drawn from the 674 not held out, so with their overlap to the test; `leak all`: all 674.
- `n25` to `n200`: fewer training claims, equal updates.
- `unpaired`: the network before anyone trained it on pairs (nreimers/MiniLM-L6-H384-uncased), as it is and after `plain`.
- `synthetic`: pairs whose claims Qwen2.5-7B-Instruct wrote from the library's abstracts, without the test claims' marked abstracts; `synthetic+real`.
- `matryoshka`: the loss at 384, 192, 96 and 48 numbers.
- `half`: the plain weights averaged with the weights before training.

**Compared.** Per claim the mean over the 5 seeds, then paired differences with 95% intervals (`ragw.paired`). Main questions, in this order:
1. `plain` against the model as it was, and against BM25, on nDCG@10 (the 300) and on "in the first three" (the 188).
2. `leak` against `plain`.
3. `b8` and `b128` against `plain`; `accum` against `plain` and `b8`.
4. `self` against `random`; `cleaned` against `self`.
5. NFCorpus, `plain` against the model as it was.
Everything is reported, whatever it says.

## Added on 2026-12-23 at about 17:15, after the first two seeds of the first arms were read

`plain` showed no gain on clean claims (0.6451 to 0.645 on the 300), and `leak` a large one. 400 pairs may simply be too few, or MiniLM may already have what they teach. A lesson on training should also look where there are many more pairs, so one more experiment, planned before any of it was scored:

**NFCorpus as the place to train.** Its own training questions (2,590) and marked documents (graded marks count alike); the settings chosen on its 324 development questions only (updates 100, 400, 1,600 at the learning rate 2e-5, one seed; then 5e-5 at the best number); its 323 test questions scored once per run, 5 seeds. Arms: all training questions; 400, 100 and 1,000 of them at the same number of updates. SciFact's 300 are the "elsewhere". Training questions worded like a test question (Jaccard of the stems 0.7 or more, the rule above) are left out. Training and test questions do share marked documents here: it is the same library, new questions. This is a different promise from the clean SciFact split, and the page must say so. `count.py` therefore also splits the 300 SciFact claims by whether `leak`'s overlap touches them.

## Added on 2026-12-23 at about 17:25: choices for NFCorpus made on its development questions (5e-5, 1,600 updates, the edge of what was tried); none of its test arms scored yet

On SciFact nothing separates the arms, because nothing is learnt there. So the questions about batch size and negatives are asked again where training does teach something, 3 seeds each, 1,600 updates, scored once on NFCorpus's 323 test questions: `food b8`, `food b128`, `food accum` (32 in 4 parts of 8), `food random`, `food self` (one of the ten closest unmarked documents, by MiniLM as it was), `food cleaned` (`food self` without what the reranker takes for right, limit 0.5 as before). Also `bge food`, 3 seeds. Compared: b8 and b128 against 32; accum against 32 and b8; self against random; cleaned against self.

## Added at about 17:45, after two seeds of `food` were read (NFCorpus up, SciFact down by about 0.14)

Two ways to forget less, 3 seeds each, looked at because of that result, so they are follow-ups and not planned comparisons: `food half` (the trained weights averaged with the old ones) and `food gentle` (2e-5 and 400 updates, a cell of choose_food.json).

(17:50: the order and the card of the remaining runs changed, because card 0 was needed by others; no arm was dropped.)
