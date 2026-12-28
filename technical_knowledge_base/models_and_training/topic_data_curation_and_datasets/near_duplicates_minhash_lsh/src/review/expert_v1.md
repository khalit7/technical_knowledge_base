# Lesson 6 expert review, v1 (scripts and outputs: review_work/expert_l6/)

## Errors
1. "about 112 GB of signatures per billion pages": 896 B x 10^9 = **896 GB**. The page's own Band designer computes 1e9*b*r*8 = 896 GB.
2. "about 7,800 pages were removed only through pairs between 0.5 and 0.75": 7,789 (18,021 - 10,232) depend on pairs **below 0.75**. Pairs between 0.5 and 0.75 account for **7,302** (17,534 - 10,232).
3. Letters aside, "CS336 lecture and RefinedWeb ... ('20 buckets of 450'), which puts the steep part at 0.993" (the source given is G.3.1): RefinedWeb has the swap only in the **wording of section 3.3**. Its G.3.1 uses Lee's letters (b = 20, r = 450, 1 - (1 - s^b)^r) and gives the right 76% at 0.75 and 99.4% at 0.8. Only CS336 computes 0.993.
4. "kept 20T tokens (version 1.0)": 20T is what per-dump dedup kept, before FineWeb's later filters; version 1.0 is **15T** (the dataset card the page cites).
5. "sparrow meets most pages once either way" (the plan says the same): at 0.52 epochs about **half the pages are never read**, and both pages of a near pair are read only about 27% of the time (0.52^2). FineWeb's Fig. 14 is a sample of 1 in 20,000, a different regime; the plainer reason is that near copies are 4.9% of the tokens. Call it the course's extension of FineWeb's argument, not "FineWeb's own simulation predicts".
6. "the four tests stay within their seed spread (at most 1.4 spreads)" contradicts itself (1.4 is more than one spread). Write "under 3 spreads (at most 1.4, SciQ)".
7. "The k smallest numbers are the signature" describes bottom-k MinHash, which is in fact how Lee et al. describe it. Write "the k minimums, one per hash function".
8. Minor:
   - Lee et al. is **2022** (ACL; arXiv v2, March 2022), here and in A5.
   - "spaces trimmed" does not match lesson 5 ("runs of spaces become one").
   - "changes nothing measurable" should say "cannot tell".
   - The lesson 7 link goes to the existing page, still titled "Quality classifiers and data selection": make it plain text until lesson 7 publishes.

## Doubtful
- The bug: 2,184 reproduces, but the README's means (0.88 against 0.51; fixed code 0.77 against 0.73) do not (here 0.788 against 0.335, and 0.707 against 0.712), and the old code is not in git. Write "most likely the pair"; "caught only by comparing" has no source.
- 10,232 pairs each page only with the first page of its bucket. Checking all pairs inside each bucket (648,867) gives 10,763 at 0.75 and 17,674 at 0.5. Worth a clause.
- The maximum slope of 14 x 8 is at 0.708, not 0.719; caption it "about".
- "The pool holds 1,914 copies": the count is over the pages after stage 5.
- The Method comparer is lesson 5's `t-cmp`, with the same runs, including the exact-hash and suffix-array steps; it has no Bloom filter. This **duplicates lesson 5**: keep one owner and link from the other.
- The lean is described honestly. The pooled ratio is 4.36 (src/README says 4.3). Add a clause linking to lesson 5's memorization finding.
- World: minhash.py's docstring says "about 0.5 at s = 0.75"; the formula gives 0.772.
- Not re-checked here (taken from facts_a): Gopher's 13, NeMo Curator's 24 characters, Olmo 3's details, CS336's lines.

## Correct (recomputed independently)
- Pair: 115 shingles, 108/122, 99/112, full bands 1, 4, 6, 10, signatures match; toy 72/120.
- All S-curve values; 0.237, 4.9%, 0.2%; the 7 x 16 answers; thresholds 0.719/0.744/0.737/0.993; measured gap 0.017; spreads 0.030 and 0.042. Lee's letters confirmed in the paper.
- Connected components in place of union-find: 18,021 removed, kept set equal to the world's; 4,961 clusters, 22,982 pages, 2,936 pairs, 16 of 100 or more; the Cloudflare cluster (1,914 pages, 1,914 hosts, root 324). Chain (3 pages, bands 8 and 14). Per WARC 3,696. Candidates 35,728/14,129/17,447/642; checks 17,534/10,232; 1,906 notices stay.
- Pairs and days, 203 MB, 4.9% of tokens, 11%, the epochs, bug 2,184/971/973, datatrove 980/971/805, the sparrow numbers.
- Privacy: no e-mails, phones, IPs or addresses on the page or in src/; shop hosts masked.
