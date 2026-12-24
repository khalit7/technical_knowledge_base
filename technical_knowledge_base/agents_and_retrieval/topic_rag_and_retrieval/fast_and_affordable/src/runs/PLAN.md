# Lesson 20: plan of the runs (written 2026-12-24, before any result)

wren is the course's Qwen2.5-7B-Instruct, bfloat16, greedy, in vLLM 0.35.0 on an RTX 5090. Its set-up is lesson 8's: MiniLM's vector of the claim and the two searches on the processor (4 threads), merged list (RRF), first ten put in order by the large reranker (Qwen3-Reranker-0.6B, same card), first three into the course's prompt. The 300 test claims, one after the other or arriving at random. Ranges: 95%, 10,000 redraws, paired, claims that share a marked abstract drawn together. A range that holds 0: we cannot tell.

**A. One at a time (calm).** All 300, whole chain, prefix reuse switched off (a different salt for every request). Per stage: seconds. Per request: first word, last word. Two passes; the first is the page's, the second says whether it repeats. Reported: median, mean, 95th percentile (the slowest five of a hundred), share of each stage. Expectation to be tested: "the search is the slow part".

**B. Smaller work.** Only wren's part changes, one request at a time, all 300 claims, against A's answers:
1. one passage in place of three; 2. three passages, each cut to its title and the three sentences closest to the claim (MiniLM); 3. a short answer (verdict and passage number, nothing else); 4. a smaller model (Qwen2.5-1.5B-Instruct), same prompt. Main comparison for each: right answers of the 300 (the 112 without a verdict count as right when the answer is "Unable"). Also the 188 and the 112 apart, seconds and tokens.
5. Small model first (a cascade): the small model answers; its answer stands if the chance it gave its first token is at least a limit, else wren answers. The limit is chosen on training claims that share no marked abstract with a test claim (with and without verdict): the lowest limit at which the pair gets at least as many right as wren alone. Then used once on the 300. Reported: right answers against wren alone, share that wren still has to answer, mean seconds.

**C. The same beginning.** A fixed beginning (rules and six solved examples from training claims). Three ways, 300 claims one at a time: claim first, then the fixed text, then the passages, reuse on; fixed text first, then passages, claim last, reuse on; the same prompts, reuse off. Reported: seconds to the first word, tokens reused, and for the last two whether the answers are the same text. Right answers of the two orders: secondary.

**D. Load.** Requests arrive at random moments (Poisson) at 2, 4, 6, 8, 10, 12, 14 a second, 300 each, all chain stages running at once; the reranker takes one claim at a time. Then the same with a reranker that takes up to six waiting claims together. First word and last word: median and 95th percentile; time spent waiting before each stage. And 1,000 different claims at the same moment. If a rate is above what the slowest stage can do, the waiting depends on how long the test runs: say so.

**E. The answer cache (processor only).** Claims in random order; each looks for the closest earlier one (MiniLM). Hit if the closeness is at least 0.80 to 0.99. SciFact, all 1,109 claims with their release labels: is the stored answer right (same verdict on the same abstract), the opposite, or about something else? Then ordinary questions: BANKING77 (13,083 real questions to a bank, 77 subjects), wrong if the subject differs. Five random orders. 50 wrong hits read by hand.

**F. The bill.** Tokens from A; prices from the makers' pages, read on the day.


**Added 2026-12-24, 17:23, before any answer of B was counted.** Reranking ten texts at a time gives another first three (or another order of them) than lesson 8's kept lists for 25 of the 300 claims (lesson 8 used batches of at most 64). B's prompts were made from lesson 8's lists, so B is compared with a run of the unchanged prompt on those same lists (`timed.py base`), not with A.

**Looked at after the result of B2:** whether the cut keeps the sentences that people marked as evidence (`cut_check.py`). **Memory:** `timed.py other` first ran out of memory (six claims at a time beside two servers) and was run again with one claim at a time.

**D was run twice.** In the first version (18:07 to 18:27) one Python process did the search, the reranking and the reading of all of wren's answers. Under load wren seemed to need about 0.15 s for each written token, which could have been that program and not the card. Version 2 (`load.py` as it stands) uses three processes and also reads the server's own times. Only version 2 is on the page; both versions are compared in README.md.

**D2, added 2026-12-24, 18:56, after the first three rates of version 2.** Reranker and wren slow each other on one card (the server's own clock: 0.016, 0.038 and 0.156 s between tokens at 2, 4 and 6 requests a second, against 0.009 when wren is alone). So one more run: the same arrivals with no reranker on the card (`load.py 0`, the merged list's first three), at 6, 10, 14 and 20 a second. It says what wren could do on a card of its own. With part A's time for the reranker alone it says what two cards could do; that sum is an estimate, not a run.
