# Lesson 6 expert review, round 2

**Errors: none of substance.** One small label is inconsistent (point 1 below), and two sentences need tighter wording.

## Round-1 points: all fixed and re-checked
- 896 GB per billion pages, on the page and in A5's Band designer.
- 7,789 and 7,302 are now told apart.
- The letters aside is right: RefinedWeb swaps the letters only in the wording of its section 3.3; its G.3.1 uses Lee's letters (76% at 0.75, 99.4% at 0.8); only CS336 computes 0.993.
- 20T, then 15T in version 1.0.
- "k minimums, one per hash function", with bottom-k named as a different scheme.
- Lee et al. 2022 everywhere.
- Lesson 5's normalisation wording now matches.
- "under 3 spreads (at most 1.4, SciQ)"; 28 x 4 is "cannot tell".
- Lesson 7 is plain text.
- The bug is "most likely" the pair, and the reconstruction is labelled.
- All-pairs check: a9_allpairs.py gives 648,867 pairs, 10,763 and 17,674, matching my round-1 numbers.
- Curve points: steepest at 0.708 and one half at 0.685 (I recomputed 0.6847); 0.772 at 0.75.
- 21% of the drawn multipliers are below 2^29.
- The Method comparer tab is gone from index.html.

Sparrow section, as reordered:
- 0.52 epochs, each page read at most once, about half never read, 27% (0.52^2), 4.9% of tokens: all correct.
- About 1,000 reads of the Cloudflare notice: 1,914 x 0.517 = 990.
- Lesson 5's 48 of 100 matches lesson 5.
- Pooled ratio 4.36, shown as 4.4: correct.
- The new pair-order example in section 5 checks out (A kept in one order, C in the other).

## Small points
1. The S-curve caption still reads "Dashed: the steep point, 0.719". The text now says the steepest point is 0.708, so write "Dashed: the usual estimate (1/b)^(1/r), 0.719".
2. Section 7: "171B tokens of the removed pages". FineWeb deduplicated the ~460B removed tokens on their own to get 171B. Write "171B tokens from the removed pages, deduplicated on their own".
3. Bug, main text: "'mod P' barely reorders it". For the 79% of multipliers above 2^29, A·x + B wraps past P one to three times, so the order is partly reshuffled. "Reorders it little" or "keeps much of the order" is accurate; the aside's 51.5% figure carries the point.

## Skimmed for new problems: none found
- FineWeb's global pass, newest crawl first, matches the paper's description.
- FineWeb2's weights (10 for the size removed least, 1 above the average rate) match facts_a.
- "Each copy names a different site and address": 1,914 hosts and 1,914 distinct texts.
- The table row labels and the epochs match the result.json files.
- The privacy masking is unchanged.
