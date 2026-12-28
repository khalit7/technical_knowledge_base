# Cold read, lesson 6 (text_v4): Near duplicates, MinHash and LSH

Reader: an ML engineer who knows only lessons 0 to 5's summaries about data curation.

## Opening: "Two pages, one date apart"

1. LOST AT: None (main line). The recap of lessons 1 and 5 is enough; "112 numbers per page" is a forward promise, flagged as such by "At the end you can ...".
2. UNEXPLAINED: "Cloudflare" is glossed in a clause (it hides e-mail addresses on the sites it serves), which is enough. "SHA-1" is named, and lesson 5 covered it. Nothing else.
3. EXPLAIN BACK: Stage 5 (exact dedup) hashes each normalised page and keeps one page per fingerprint; on WET text 235,787 pages go in and 226,419 come out. Two cocktail-blog pages of 119 words that differ only in a date line get unrelated fingerprints, so both are kept. 1,914 Cloudflare e-mail-protection notices differ in site and address, so all 1,914 are kept too. The lesson asks how to find pages that are almost the same without comparing every pair.
4. QUESTIONS:
   - "How do we find pages that are almost the same, here and among the billions of a real crawl, without comparing every pair?" Do near copies actually hurt the model, or are they only wasted tokens?
   - "so stage 5 kept all 1,914": is a page that is mostly a fixed notice even worth keeping one copy of (quality, not duplication)?
5. MISCONCEPTION: That exact dedup with a looser normalisation (for example removing digits) would fix this. The Cloudflare case (different site names and addresses) shows why it would not, but the page never says so outright.
6. FOLLOW: 5

## 1. Shingles

1. LOST AT: None (main line).
2. UNEXPLAINED: "Gopher (DeepMind, 2021)" in the aside: lesson 4 named Gopher's rules, so this is fine. "NeMo Curator" in the aside is glossed as NVIDIA's. In the code, `max(1, len(words) - 5 + 1)`: what a page under 5 words becomes (one short shingle) is not said.
3. EXPLAIN BACK: A page is lower-cased, its punctuation is removed, and it is split into words. Every run of 5 consecutive words is a shingle, and the page becomes the set of its shingles (no order, no repeats), so n words give n − 5 + 1 shingles at most. A changed run of 3 words touches 3 + 5 − 1 = 7 shingles, so the cocktail pair has 115 shingles each and shares 108. Shingles cross line ends. 5 words is FineWeb's choice: shorter shingles are shared by unrelated pages, and with longer ones scattered edits make pages look unrelated.
4. QUESTIONS:
   - "each run kept once": a page that repeats a paragraph ten times has the same set as one that has it once. Does that matter for duplicates?
   - "removing punctuation": does dropping punctuation and case make code pages or tables look alike when they are not?
   - "A choice, made together with how much overlap counts as 'almost the same'": how would 13-word shingles change which pairs count at the same threshold? The page gives no numbers for that.
5. MISCONCEPTION: That a shingle count of 115 means 115 words or lines. The page names this error (a shingle is a window across lines).
6. FOLLOW: 5

## 2. Jaccard similarity

1. LOST AT: None (main line). The union formula |A| + |B| − |A ∩ B| used for the notices is not stated, but the cocktail worked example makes it easy to infer.
2. UNEXPLAINED: "|A ∪ B| = 62 + 62 − 47" (inclusion-exclusion is used without being stated; minor). Why FineWeb picked 0.75 is not given.
3. EXPLAIN BACK: J(A, B) = |A ∩ B| / |A ∪ B|: shared shingles divided by the distinct shingles of both pages together. For the cocktail pair that is 108 / (108 + 7 + 7) = 0.885. For two notices it is 47 / (62 + 62 − 47) = 0.610, because a few changed words remove many shingles from a short page. A near duplicate is a pair whose J is above a chosen threshold, which is 0.75 for FineWeb. So the cocktail pair counts and the two notices do not.
4. QUESTIONS:
   - "FineWeb aims at pages 'at least 75% similar', J ≥ 0.75": why 0.75? Is there any evidence behind it?
   - "the two Cloudflare notices are not, though a reader would call them the same notice": Jaccard penalises short pages. Is there a measure that does not, and should the threshold depend on length?
   - What if one page is wholly contained in a much longer page (a quoted article)? J is low; is that a near duplicate?
5. MISCONCEPTION: That J = 0.885 means 88.5% of the words are the same. It is a share of 5-word windows over the union, and one changed word costs 5 shingles on each side (the Check yourself shows this).
6. FOLLOW: 5

## Why not compare every pair?

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: 226,419 pages make n(n − 1)/2 = 25.6 billion pairs. At about 50 µs per exact Jaccard (917 shingles a page on average), that is about 15 days on one core. A billion pages make about 5 × 10^17 pairs, and almost all of them share nothing. Two things are needed: a fixed-size summary from which J can be read, and a way to meet only the likely pairs.
4. QUESTIONS:
   - "about 15 days on one core": 1,000 cores would make that hours. Is the real obstacle the pool or the crawl (5 × 10^17 pairs)? Say so in one clause.
   - "nearly every pair shares nothing": could an inverted index on shingles (meet only pages that share a shingle) do the job instead?
5. MISCONCEPTION: That the cost is about computing Jaccard. It is about the number of pairs; a faster Jaccard does not help.
6. FOLLOW: 5

## 3. MinHash signature

1. LOST AT (main line): "Only the last 32 bits are kept, which scrambles any order left from x; the bug figure in 'The bug' shows what happens without it." Nothing so far says why a function (A·x + B) mod P would leave any order from x. A reader has to work out alone that a line keeps x's order until the mod wraps. The reason is deferred to a later section. The sentence before it ("In practice such a line mod a large prime spreads the values evenly, and different A and B give nearly independent orders (the classic Carter and Wegman family)") must also be taken on trust. That is acceptable, but it stacks two unexplained claims in one paragraph.
2. UNEXPLAINED: "bottom-k" (named only to be set aside; harmless but noise); "xxh32" (glossed as a fixed 32-bit hash, which is enough); "Carter and Wegman family"; "P = 2^61 − 1" (why this prime, why so large); "order left from x"; in the code aside, "uint64 ... wraps around 2^64" and "as datasketch does" (datasketch never introduced); in the At scale aside, "At 64 bits a number", while the code keeps only 32 bits (why store 64?).
3. EXPLAIN BACK: A hash function gives each shingle a fixed random-looking number, so sorting by those numbers puts shingles in a random order. A page's min-hash under one function is the smallest number among its shingles. Two pages' min-hashes are equal exactly when the smallest number of their union falls on a shared shingle, which happens with probability J. Steps of the algorithm:
   1. For each page, shingle the text.
   2. For each shingle, compute x = xxh32(shingle).
   3. For each of 112 functions t, compute ((A_t·x + B_t) mod P), keeping only the last 32 bits.
   4. For each t, keep the smallest value over the page's shingles.
   5. Store the 112 minimums as the page's signature; the shingles are discarded (said only later, in the stage aside).
   6. For two pages, the share of positions where the minimums are equal estimates J: 99/112 = 0.884 for the cocktail pair, against a true 0.885.

   The estimate's spread is √(J(1 − J)/k), 0.030 there. I could write all of this. I could not say why the 32-bit cut is needed.
4. QUESTIONS:
   - "Each of the 5 is equally likely to be that shingle": this holds only if the hash favours no shingle, so what makes a hash function good enough? (The bug section later shows a bad one, but here the reader cannot tell.)
   - "The k minimums, one per hash function, are the signature (not the k smallest numbers of one function, a different scheme called bottom-k)": why mention bottom-k? Is it worse, or just different?
   - "Halving the spread takes four times as many hash functions": why 112 and not 256? What does more cost?
5. MISCONCEPTION: That MinHash computes J. The page names this one. A second likely error: that "the hash function" of MinHash is the same kind as SHA-1's fingerprint and so needs no care. The section never says that the min-hash needs independent random orders, which is the property the bug breaks.
6. FOLLOW: 4

## 4. LSH banding

1. LOST AT: None in the main line's mechanism. The paragraph after the formula gives four thresholds-like numbers in a row: 0.75 the target, 0.685 the half point, 0.719 the quick estimate, 0.708 the steepest point. A newcomer has to stop and sort out which one "the threshold" is. The last sentence ("This S-curve is what 'threshold 0.75' means in practice") helps.
2. UNEXPLAINED: "(one matching band expected)": the expected number of matching bands is b·s^r. Some thought gets you there, but it is not written out. In the asides: "Lee et al. (2022)" (glossed as the paper behind much dedup practice); "RefinedWeb" (glossed); how the measured aside's pairs were "found with 64 other hash functions" (only in Sources: 32 bands of 2). In the S-curve figure, "Dashed: the usual estimate" is clear.
3. EXPLAIN BACK: Each 112-number signature is cut into 14 bands of 8. For each band, a dictionary keyed by the band's 8 numbers maps to the first page stored there. A page whose band key is already present becomes a candidate pair with that stored page, so there are 14 lookups per page and no pair comparisons. If min-hashes agree independently with probability s, a band matches with probability s^8, and the pair is a candidate with probability 1 − (1 − s^8)^14. That is 0.9987 at 0.885, 0.772 at 0.75 and 0.211 at 0.6: an S-curve, not a cut. More rows move the S right and make it steeper; more bands move it left. Measured on the pool, the formula holds within 0.02.
4. QUESTIONS:
   - "a pair at 0.75 becomes a candidate with probability 0.77, and the curve rises fastest just below it": why would FineWeb choose a setting whose steep part sits below its own target? (The reason, recall over precision, comes only in section 6's aside, through RefinedWeb.)
   - "The world's code pairs each page only with the first page stored in its bucket": if A and B share a band key and C matches B on another band, does anything get lost? (Section 6's aside answers it: little.)
   - "Rows sharpen, bands widen": with more hash functions, could one have both a steep curve and the right position? What does that cost (896 bytes a page per 112)?
5. MISCONCEPTION: That "threshold 0.75" is a cut. The page names this one. Another likely error: that a bucket holds similar pages in the sense of near J. A bucket holds pages whose 8 numbers are exactly equal.
6. FOLLOW: 4

## 5. Union-find clusters

1. LOST AT: None (main line).
2. UNEXPLAINED: "shortening the path" (in the code aside; why it matters, speed, is not said; optional). "4,961 clusters ... 22,982 pages in all": that 22,982 − 4,961 = 18,021 removed is left for the reader to work out (fine).
3. EXPLAIN BACK: Candidate pairs link pages, and a cluster is everything joined by a chain of pairs. Union-find steps:
   1. Each page starts as its own root (parent = itself).
   2. For each candidate pair (i, j), find each page's root by following parents.
   3. If the two roots differ, point the larger root at the smaller one.
   4. At the end, keep pages that are their own root (the lowest id of each cluster) and remove the rest as "near duplicate of" the root.

   Clusters make the result independent of pair order. The 1,914 notices all joined one cluster even though one pair is a candidate only 23.7% of the time, because each needed one matching band with any copy. Chaining can join pages only 0.30 alike through a middle page.
4. QUESTIONS:
   - "The first and third share only 30% of their shingles, yet they fell into one cluster": how many of the 18,021 removals came through such chains? (Section 6's check at 0.5 hints: few.)
   - "None of them chooses the best copy by content": would choosing the longest or cleanest copy change anything measurable?
   - Even with a check on each pair (section 6), can chains still link dissimilar pages (A–B 0.76, B–C 0.76, A–C 0.5)? This is never said.
5. MISCONCEPTION: That every removed page is a near duplicate (J ≥ 0.75) of the page kept for it. Chaining and the S-curve both break that; the page shows it, but the reason "near duplicate of" its root sounds like a guarantee.
6. FOLLOW: 5

## Stage 6, run once on the pool

1. LOST AT: None.
2. UNEXPLAINED: "203 MB for the pool" (that is 226,419 × 112 × 8 bytes, 64-bit storage of 32-bit values; not explained, minor).
3. EXPLAIN BACK: Shingle, sign (112 min-hashes, shingles dropped), band (14 dictionaries), cluster (union-find, lowest id as root), remove the non-roots. On the 226,419 pages after stage 5 it keeps 208,398 and removes 18,021 (8.0%), but only 4.9% of tokens, because removed pages are short. The 1,913 extra Cloudflare notices are 11% of the removals.
4. QUESTIONS:
   - "Sections 1 to 5 chained": the five-step summary of the whole algorithm is in a closed aside. Is this the main line's only full statement of the stage?
   - "removed pages are shorter than average": is that because short pages are more often templates, or because J is easier to reach on them?
5. MISCONCEPTION: That 8% of the data was duplicate content. In tokens it is 4.9%.
6. FOLLOW: 5

## The bug: hash functions that were not independent

1. LOST AT (main line): "With x below 2^32, A·x + B stays below 2^63, about 4P, so it never wraps and 'mod P' subtracts P at most three times." "Wraps" (uint64 overflow around 2^64) was explained only in section 3's closed code aside. A reader who skipped it does not know what wrapping would have been or why its absence matters. The next paragraph ("each time it passes P, 2P or 3P, 'mod P' drops the following values by one more P") also assumes the reader pictures the shingles sorted by x; the figure presumably shows that, but the text does not say it.
2. UNEXPLAINED: "never wraps" (see above); "following values" (following in order of x); "51.5%" (why about half, and not a quarter, is not explained in the main line; the aside's "21% of the multipliers below 2^29" is part of the answer); "rank correlation" (the reader probably knows Spearman, but it is not defined); "the world's notes" (fine: the running world).
3. EXPLAIN BACK: The first version drew A and B below 2^31 and did not cut to 32 bits. Then A·x + B never exceeds about 4P, so mod P only subtracts P up to three times. Each function's values therefore keep the order of x within at most four stretches, and its minimum is always the first shingle of some stretch, often the smallest x. About half the 112 functions picked the same shingle, so two pages sharing it agreed on half of every band at once. The min-hashes were not independent, the S-curve failed, and pairs near J = 0.34 were removed: 2,184 pages instead of 971 on the test set. Keeping only the last 32 bits scatters the order (rank correlation 0.00 against 0.41) and fixes it alone (973). I could not explain from the page why the small-x shingle wins about half the time rather than a quarter.
4. QUESTIONS:
   - "Keeping only the last 32 bits fixes it alone": would drawing A up to 2^61 (as the fixed code also does) have fixed it alone too?
   - "about half of the 112 functions (51.5%) take the same shingle": why half?
   - "Check a sample of removals against exact Jaccard (section 6) before trusting a stage": is that how the bug was found, and how big a sample is enough?
5. MISCONCEPTION: That "mod a large prime" alone makes a good hash. The section shows the opposite, but a reader may conclude the 32-bit cut is a general rule rather than a repair for small multipliers.
6. FOLLOW: 3

## 6. Candidate verification

1. LOST AT: None (main line).
2. UNEXPLAINED: None new. The subtraction "7,302 of them (17,534 − 10,232) through pairs between 0.5 and 0.75" compares two different clusterings. The reader accepts it, but it is an approximation that is not flagged.
3. EXPLAIN BACK: Before a candidate pair joins two clusters, recompute both pages' shingles from their text, compute exact J, and join only if it reaches the threshold. Of 35,728 distinct candidates on the pool, 17,447 are below 0.75 and 642 below 0.5, because pairs at 0.6 to 0.75 are caught 21 to 77% of the time and there are many of them. A check at 0.5 removes 17,534 pages (barely fewer). A check at 0.75 removes 10,232, 43% fewer, and keeps 1,906 of the 1,913 Cloudflare notices. Checking costs one Jaccard per candidate (35,728 instead of 25.6 billion). FineWeb and RefinedWeb skip it for recall; Lee et al. and Olmo 3 check.
4. QUESTIONS:
   - "a check at 0.75 also keeps junk copies a reader calls the same": then why not loosen LSH (more candidates) and check at a lower threshold? Precision and recall are never put side by side.
   - "LSH proposes; the check decides": the check can only veto. How many true pairs above 0.75 did LSH never propose (about 23% at exactly 0.75)?
   - "recomputed from their text, since the stage keeps only signatures": at a billion pages, re-reading text for candidates is a second pass over the data. Is that why FineWeb skips it?
5. MISCONCEPTION: That a check at 0.75 makes the stage remove exactly the pairs at J ≥ 0.75. It removes the proposed ones that pass; misses stay missed.
6. FOLLOW: 5

## What stage 6 removed, and what sparrow gained

1. LOST AT (main line): "The table on the right gives, for each measure, the gap between two recipes, the spread used and the verdict." The text I was given does not contain that table's values (only the C4 gap and the at-most-1.4 for the tests). A reader relying on the text cannot check the per-measure verdicts. If the figure shows them, fine; if not, this is a gap.
2. UNEXPLAINED: the per-measure table; "Wikipedia and FineWeb-Edu lean the same way" (no numbers); typo in the plan paragraph: "(C4 0.0114),;".
3. EXPLAIN BACK: Three WET recipes were trained for 160M tokens each, two seeds each: without stage 6 (309.3M tokens, 52% read), with FineWeb's 14 × 8 (294.0M, 54%), and with 28 × 4 (283.4M, 56%). A gap counts at 3 spreads or more, where the spread is the larger of the pooled seed spread and FineWeb's noise floor. Every verdict is "cannot tell". The closest is C4, where the recipe without stage 6 is worse by 0.025 (2.2 spreads at the floor; 4.4 on the pooled spread, but two seeds are too few). The effect is small because each run reads about half of its recipe once, so both pages of a near pair are read only about 27% of the time and near copies are 4.9% of the tokens. The likely gain is not reading the Cloudflare notice about 1,000 times, which these measures cannot see.
4. QUESTIONS:
   - "sparrow reads 0.52 of the recipe without stage 6, each page at most once": at real scale, where trillions of tokens are read, would dedup show? The FineWeb Figure 14 argument suggests the effect grows with the sample, but the page does not say what to expect.
   - "These runs' weights were not kept, so we cannot test it": why not keep them? The memorization test from lesson 5 was the obvious measure for this exact claim.
   - "1.4634 against 1.4382": how do these compare with lesson 3's WET 1.4810 and lesson 1's FineWeb rows 1.380 (different recipes and sizes)?
5. MISCONCEPTION: That near-duplicate removal does not matter for training. The page says "cannot tell at this size", but a newcomer may read four "cannot tell" verdicts as "no effect".
6. FOLLOW: 4

## 7. Global and per-crawl deduplication

1. LOST AT (main line): "per cluster size it measures the share its quality filters later remove (a U shape: no copy and the most copied fare worst) and repeats the size removed least 10 times, sizes removed more than average once." Which cluster size is "removed least", and what weight the sizes in between get, are not said (the sources mention weights 1 to 10). The reader has to guess the scheme.
2. UNEXPLAINED: "quality filters" (lesson 4's rule filters, or lesson 7's classifiers?); "deduplicated on their own" for the 171B tokens (deduplicated within themselves? per crawl?); "repeat pages by a quality score" (forward reference to lesson 7, flagged).
3. EXPLAIN BACK: Global dedup runs one stage 6 over all the data; per-crawl or per-file dedup runs it separately, so copies in different crawls or files are never compared. On the pool, file by file removes 3,696 pages against 18,021 across the pool, because a crawl spreads a site's pages over many files. FineWeb found that global dedup over 96 crawls removed up to 90% of old crawls for little gain, and that what survives is what nobody copied, often not the best. So it deduplicated per crawl. FineWeb2, Nemotron-CC and Olmo 3 go global but repeat chosen pages (FineWeb2 by its cluster size: rehydration).
4. QUESTIONS:
   - "Why remove, then repeat?": if copies are repeated later, what exactly did removal buy? The page's answer ("takes the choice ... away from the crawl's copy counts") is a reading in parentheses.
   - "a U shape: no copy and the most copied fare worst": why do unique pages fare badly? Because they are what nobody linked or copied?
   - "Which is better is still disputed": does anything in this course's world bear on it, or is the pool simply unable to say?
5. MISCONCEPTION: That global dedup is always better because it removes more. The FineWeb 2013-48 result is the counterexample, and the page gives it.
6. FOLLOW: 4

## What near-duplicate detection cannot see, and what comes next

1. LOST AT: None.
2. UNEXPLAINED: "page embeddings and nearest neighbours" (an ML engineer knows embeddings; fine); "Advanced A4".
3. EXPLAIN BACK: A paraphrase shares almost no 5-word shingles, so its J is near 0 and stage 6 keeps both pages. Finding it needs a model that compares meaning (semantic dedup), which costs far more and is harder to check. Stage 6 also says nothing about whether the kept page is worth training on.
4. QUESTIONS:
   - "A paraphrase is invisible": is a paraphrase even harmful, or is it useful variety?
   - What about a short page contained in a long one, or test sets copied into the web (contamination)? Neither is mentioned.
5. MISCONCEPTION: That after stages 5 and 6 the recipe is free of repetition.
6. FOLLOW: 5

## End

Three places most likely to make a newcomer give up:

1. **The bug section** ("With x below 2^32, A·x + B stays below 2^63, about 4P, so it never wraps ..."). It rests on uint64 wrapping (taught only in a closed aside), on picturing shingles sorted by x, and on an unexplained "about half" of functions sharing one minimum.
2. **Section 3's hash-construction paragraph** ("The code makes 112 hash functions from one formula ... Only the last 32 bits are kept, which scrambles any order left from x"). It makes two claims to take on trust (Carter and Wegman, mod a large prime) and one whose reason is deferred to a later section.
3. **Section 4's numbers after the formula.** Four nearby values (0.75 target, 0.685 half point, 0.719 estimate, 0.708 steepest) arrive in one paragraph, and the letters aside swaps b and r across papers. A reader loses which number is "the threshold". A close fourth is FineWeb2's rehydration rule in section 7.

The single change that would help most: in section 3's main line, show one tiny worked hash function, for example A = 3, B = 1, P = 11 on four shingle values x, before and after the 32-bit cut (or the mod). The reader then sees that a line keeps x's order until it wraps, and why a cut scrambles it. "The bug" section would build on something already seen instead of on a closed aside. Also fix the typo "(C4 0.0114),;" in the sparrow plan paragraph, and make sure the per-measure table's numbers appear in the text or figure.
