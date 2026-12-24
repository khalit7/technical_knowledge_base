# Written before the run (2026-12-23): wren on the reordered list

**Question**: section 8 calls the reordered list (BM25's first hundred, put in order by Qwen3-Reranker) the better one for wren, because more marked abstracts reach its first three. Does wren also give more right answers with it?

**Run** (`answers_reordered.py`): Qwen2.5-7B-Instruct, bfloat16, greedy, the world's prompt with three passages, where wren may say "Unable to answer", batches of 24, all 300 test claims. The jobs stand in the order of the world's `answers.py` (four per claim), with the reordered list in the joined list's place. So BM25's, MiniLM's and the marked abstracts' prompts are answered again: how many verdicts differ from the saved ones is reported, as a measure of what the batch alone changes. The saved answers stay the ones that count for BM25 and for the joined list.

**Reported whatever comes out**
1. Right of the 188 (Supported or Contradicted, as labelled; "Unable to answer" counts as not right).
2. Right of the 300 (for the 112 claims without a verdict, "Unable to answer" is the right answer).
3. For both: the reordered list minus BM25, and minus the joined list, paired, with 95% intervals from drawing the claims again.

**How it will be read**: an interval that holds zero is "cannot tell". If the reordered list is not clearly better than the joined list or than BM25, the page says so, and section 8 speaks of finding only. One run, no second setting.
