# Lesson plan: Is this ranking any good? Recall@k, MRR and nDCG (lesson 2)

**Question**: lesson 1 counted "in the first three". What does that miss, and which number should I look at?
**Slogan**: First ask who reads the list, then pick the number.
**Prerequisites**: lessons 0 and 1 (wren, BM25), restated in a clause. Not assumed: any metric, logarithms (worked at log2 of 4 and 8), intervals.

| Section | One idea | Numbers (`runs/out.json`) |
|---|---|---|
| 1 The row of marks | keep only marked or not per place; hit@k and three things it misses | tiny row: place 5; full row: 3, 5, 11, 36 |
| 2 Recall@k, precision@k | divide by what there was to find, or by what was read | 1/4 and 1/3 at k = 3; 2/4 and 2/10 at 10 |
| 3 MRR | the place of the first one; blind after it | (1 + 0.2 + 0) / 3 = 0.4; 1/3 |
| 4 nDCG@k | all of them, and the order | 0.887 / 2.562 = 0.346; tiny row 0.387 |
| 5 Swap two | what each number notices; the code | five swaps |
| 6 The mean over claims | the choice of claims moves the number | BM25 0.676 on 300, 0.825 on 188 |
| 7 Paired comparison | subtract claim by claim, give the range | -0.046 (-0.090 to -0.005); 320 new claims alone cannot tell |
| 8 Two winners | reordered against joined | nDCG@10 +0.035, recall@100 -0.021, both clear |
| 9 Unjudged is not irrelevant | one label moves two scores in opposite directions | 0.346 to 0.640; 0.956 to 0.830; TREC-COVID |
| 10 Which number | who reads the list, how far down | right of 188 with three lists: 125, 133, 141 |

**Order**: each number answers a failure of the one before (hit: how many; recall: how early; MRR: the others; nDCG: both).
**Two rows of the same claim**: the tiny row has one mark, which cannot show recall between 0 and 1 or the ideal order, so the full library's row of the same claim joins it.
**Not here**: judging the answers (evaluation lesson 11), how the bootstrap works (evaluation lesson 1), why the order inside the three may matter to a model (lesson 13).
