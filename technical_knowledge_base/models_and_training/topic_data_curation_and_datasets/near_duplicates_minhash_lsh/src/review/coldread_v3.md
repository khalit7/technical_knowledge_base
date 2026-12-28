# Cold read, lesson 6 (text_v3): Near duplicates, MinHash and LSH

Reader: ML engineer, knows only lessons 0 to 5's summaries about data curation.

---

## Opening: "Two pages, one date apart"

1. LOST AT: None (main line). Every term reused (WARC, WET, recipe, sparrow, stage 5, SHA-1 fingerprint) is re-defined in a clause.
2. UNEXPLAINED: "112 numbers per page" (a teaser, explained in section 3; fine). "of pages with the same fingerprint only the first is kept": first in what order (doc id? file order?) is not said here; it is answered only in section 5's aside for stage 6.
3. EXPLAIN BACK: Stage 5 keeps one page per exact fingerprint, so two pages differing by one date line (119 words each) both survive, because changing one character changes the whole SHA-1 fingerprint. Among the 226,419 pages after stage 5 are 1,914 near-identical Cloudflare notices, each naming a different site and address. The lesson asks how to find pages that are almost the same without comparing every pair, and lists seven ideas to get there.
4. QUESTIONS:
   - "1,914 copies of one notice from Cloudflare": why did the rule filters of lesson 4 keep a boilerplate notice in the first place? (Partly answered at the very end: stage 6 is not a quality stage.)
   - "without comparing every pair": how expensive would comparing every pair be? (Answered after section 2.)
5. MISCONCEPTION: That near duplicates are mostly the same page fetched twice (like the cocktail pair); the Cloudflare case, different pages built from one template, is the bigger share, and the reader may not notice the two cases differ.
6. FOLLOW: 5

## 1 Shingles

1. LOST AT: None in the main line. In the code: `max(1, len(words) - 5 + 1)` gives a page under 5 words one shorter "shingle"; not said, harmless.
2. UNEXPLAINED: "re.sub(r\"[^\\w\\s]\", ...)" (what counts as punctuation: also apostrophes, so "don't" becomes "dont"; minor). "NVIDIA's NeMo Curator" (aside; named only as a tool, enough).
3. EXPLAIN BACK: A shingle is a run of 5 consecutive words of the page's text after lower-casing and removing punctuation; each distinct run is kept once, so a page becomes a set. A page of n words has n − 5 + 1 shingles if none repeat (119 words: 115). A changed run of m words touches m + 5 − 1 shingles (the date, 3 words, touches 7), so the pair shares 108 of 115. Shingles run across line ends. The length 5 is a choice (Gopher used 13, NeMo Curator 24 characters).
4. QUESTIONS:
   - "each run kept once": a page that repeats one line 50 times counts it once; does that make a spam page look like a clean page with the same line?
   - "FineWeb ... uses 5 words, as our pipeline does": was 5 chosen by an ablation, or inherited? The aside says "a choice ... not a law" but not how anyone chose.
   - "lower-casing it and removing punctuation": is this the same normalisation as stage 5's (lesson 5 lower-cased and merged spaces but kept punctuation)? Why remove punctuation here and not there?
5. MISCONCEPTION: That J later is a share of words alike; in fact one changed word costs 5 shingles on each page (the page says so in the check-yourself, but only in a closed box).
6. FOLLOW: 5

## 2 Jaccard similarity

1. LOST AT: None.
2. UNEXPLAINED: Nothing new. "47 / (62 + 62 − 47)" uses |A ∪ B| = |A| + |B| − |A ∩ B| without saying it; an engineer sees it.
3. EXPLAIN BACK: J(A, B) = (number of shingles both pages have) / (number of distinct shingles the two have together). For the cocktail pair: shared 108, union 108 + 7 + 7 = 122, so J = 0.885. Two Cloudflare notices share 47 of 62 shingles each: union 77, J = 0.610. A near duplicate is a pair with J at or above a chosen threshold; FineWeb aims at 0.75, so the cocktail pair is one and the two notices are not.
4. QUESTIONS:
   - "FineWeb aims at pages 'at least 75% similar'": why 0.75? Was it measured, or a round number?
   - A short page copied whole inside a long one (a quote, a footer page): J is small because the union is large. Is that a near duplicate? Jaccard does not see containment; the page does not discuss it.
   - "a reader would call them the same notice": then is J ≥ 0.75 the wrong rule for template pages? The page promises section 5; the answer comes only in section 6.
5. MISCONCEPTION: That J = 0.885 means 88.5% of the text is the same (here 3 of 119 words differ, about 97.5% of words).
6. FOLLOW: 5

## Why not compare every pair?

1. LOST AT: None.
2. UNEXPLAINED: "917 shingles a page on average" (fine, a fact).
3. EXPLAIN BACK: n pages make n(n − 1)/2 pairs: 25.6 billion for 226,419 pages. At about 50 microseconds per exact Jaccard that is about 15 days on one core; a billion pages make about 5 × 10^17 pairs. Two things would help: a fixed-size summary of each page from which J can be read (section 3) and a way to meet only likely pairs (section 4).
4. QUESTIONS:
   - "about 15 days on one core": 15 days on one core is an hour on 400 cores; for the pool this is not impossible. Is the real argument only the billion-page case (quadratic growth)? Saying so would close the objection.
   - "nearly every pair shares nothing": then why not an inverted index from each shingle to the pages that hold it, and compare only pages that share one? Why is that not the answer? (Common shingles such as "click here to read more" would make huge lists, but the page does not say.)
5. MISCONCEPTION: That the summary in section 3 alone solves the problem; it only makes each comparison cheap, the pairs are still 25.6 billion (the page does say this in section 3's "So far").
6. FOLLOW: 5

## 3 MinHash signature

1. LOST AT: Main line, the paragraph after the wobble aside: "Then only the last 32 bits are kept: that scrambles the order of the values once more, so each function ranks the shingles differently (the bug in "Stage 6, run once on the pool" shows why it matters)." The reader cannot see why, without the cut, the functions would not already rank shingles differently: the reason is deferred two sections. The sentence before it ("In practice such a line, taken mod a large prime, spreads the values evenly, and different A and B give nearly independent orders (the classic Carter and Wegman family)") must be taken on trust; that is acceptable, but together they make the one paragraph a newcomer skims without understanding. Everything before it (definition, toy, the rule, the real pair) is clear.
2. UNEXPLAINED:
   - "bottom-k" (named only to say it is not this; a distraction for a newcomer).
   - "the classic Carter and Wegman family" (a name, no content).
   - "P a large prime" (its value 2^61 − 1 appears only in the closed code aside; the bug section later needs it).
   - "hashed once to a 32-bit number x": why hash twice (once to x, then 112 times)? Not said.
   - Code aside: "xxhash.xxh32_intdigest", "datasketch" (unexplained library name), "np.outer" (known to a PyTorch user).
   - At-scale aside: "At 64 bits a number": the code keeps only 32 bits of each value, yet stores 64 (203 MB for the pool = 226,419 × 112 × 8 bytes). Why store 64 bits of a 32-bit number? Unexplained mismatch.
3. EXPLAIN BACK: A hash function gives every shingle a fixed random-looking number; a page's min-hash for that function is the smallest number among its shingles. Loop, per page: (1) shingle the text; (2) hash each shingle once to a 32-bit x; (3) for each of 112 functions t, compute (A_t·x + B_t) mod P for every shingle, keep its last 32 bits, and store the smallest over the page's shingles; (4) store the 112 minimums (the signature) and discard the shingles. Two pages are compared by the share of the 112 positions where their numbers are equal. This works because for one function the smallest number over the union of both pages falls on any of its shingles with equal chance, and the min-hashes agree exactly when it falls on a shared shingle: probability J (toy: 3/5; 72 of 120 orders). On the cocktail pair 99 of 112 agree, 0.884 against the true 0.885, with a spread of √(J(1 − J)/k) = 0.030. I could not write from the page why the last-32-bits step is needed (deferred).
4. QUESTIONS:
   - "k = 112 numbers per page in FineWeb's setting": why 112? Is it chosen for the spread, or to make 14 × 8? (Section 4 suggests the latter, but never says.)
   - "each shingle is first hashed once to a 32-bit number x": with 917 shingles a page and billions of distinct shingles in a crawl, two different shingles get the same x sometimes; does that matter?
   - "Over all 120 orders of five shingles, exactly 72 agree": does the argument need the hash to be truly random over all orders, and does (A·x + B) mod P give that? (The page says "nearly independent"; the bug later shows what happens when it does not.)
5. MISCONCEPTION: That one hash function suffices if it is good (a single min-hash only says "agree or differ"; the k functions are what give a share), or that the 112 numbers are the 112 smallest shingle hashes of one function (the page heads this off with "not ... bottom-k").
6. FOLLOW: 4

## 4 LSH banding

1. LOST AT: None in the main line that stops a reader. Closest: "FineWeb's 14 × 8 aims at about 0.75 in this sense: a pair at 0.75 becomes a candidate with probability 0.77, and the curve rises fastest just below it." The curve passes one half at 0.685 and is steepest at 0.708, so a newcomer asks in which sense this is "0.75"; the page gives probabilities but not the reason FineWeb calls it 0.75. Aside "Letters differ between papers" is dense (Lee et al., RefinedWeb, CS336, three conventions in one paragraph) but optional.
2. UNEXPLAINED:
   - "For each band, put every page in a bucket": that each band has its own buckets (band 1's key never meets band 2's) is clear only from "14 lookups" and the code aside / stage list ("14 dictionaries").
   - "The world's code pairs each page only with the first page stored in its bucket": the consequence needs union-find (section 5), not yet taught; the reader is told to wait for section 6.
   - "Lee et al. (2022), the paper behind much dedup practice" (aside): what the paper is, beyond that.
   - "found with 64 other hash functions" (aside): how pairs at a given exact J were found, roughly; fine for an aside.
3. EXPLAIN BACK: Cut each 112-number signature into b = 14 bands of r = 8 numbers. Loop: for each band, keep one dictionary; for each page, take its 8 numbers in that band as a key; if the key is already there, the page and the page stored under it become a candidate pair; otherwise store the page under it. Stored: one page id per key per band; nothing is compared pairwise, so the work grows with pages. Treating min-hashes as independent, a pair at J = s matches a band with s^8 and becomes a candidate with 1 − (1 − s^8)^14: 0.9987 at 0.885, 0.924 at 0.8, 0.772 at 0.75, 0.211 at 0.6, 0.053 at 0.5; the quick estimate of the steep part is (1/b)^(1/r) = 0.719. More rows per band move the curve right and steeper, more bands move it left (7 × 16 near 0.885, 28 × 4 near 0.435); measured pool pairs sit on the formula.
4. QUESTIONS:
   - "Rows sharpen, bands widen": why not take more numbers (say 20 bands of 20) to get a steeper curve at 0.75? What does a larger k cost (signature size, time), and why did FineWeb stop at 112?
   - "This S-curve is what 'threshold 0.75' means in practice": if FineWeb really wanted 0.75, why choose a setting whose half point is 0.685? Is erring towards removing more intended?
   - "The formula treats the 112 min-hashes as independent draws": are they? (Answered by the measured dots in the aside, and later by the bug.)
5. MISCONCEPTION: The page names it ("threshold 0.75 catches every pair above"). A second: that a pair that is a candidate in four bands is "more of a duplicate" than one in one band; the stage treats both the same.
6. FOLLOW: 4

## 5 Union-find clusters

1. LOST AT: None.
2. UNEXPLAINED: "parent[i] = parent[parent[i]]" in the code (path halving; "shortening the path" is enough). "Advanced, A2" (a pointer).
3. EXPLAIN BACK: A cluster is the set of pages linked by a chain of candidate pairs. Loop: (1) every page starts as its own root (parent = itself); (2) for each candidate pair (i, j), follow parents up to each page's root; (3) if the roots differ, point the larger root at the smaller, so a cluster is named by its lowest id; (4) at the end keep every page that is its own root and remove the rest as "near duplicate of" its root. Stored: one parent per page. Clusters make the result independent of pair order. On the pool: 4,961 clusters, 22,982 pages, 18,021 removed; all 1,914 Cloudflare notices formed one cluster though any two become candidates only with probability 0.237. Clusters can chain: two pages 0.30 alike joined through a middle page.
4. QUESTIONS:
   - "each of the 1,914 copies ... needs only one matching band with any other copy": the code pairs a page only with the first page in its bucket, not "any other copy"; is that the same for clusters? (It is, since all pages in a bucket join its first page, but the reader has to work it out.)
   - "None of them chooses the best copy by content" (aside): why not keep the longest or best-scored copy? Cost? Lack of a quality score until lesson 7?
   - "unlucky draws, with chances of 4.9% and 0.2%": with 35,728 candidates, how many such unlucky links are there, and how big can a chained cluster get? (Partly answered in section 6.)
5. MISCONCEPTION: That every page in a cluster is near-identical to the kept page; chaining means the removed page may be only 0.3 alike to the kept one.
6. FOLLOW: 5

## Stage 6, run once on the pool

1. LOST AT: Main line, "Then A·x + B grows with x and stays under about 4P, so "mod P" subtracts P at most three times and reorders the values little: each function's smallest value falls on the shingle with the smallest x or on one of at most three shingles just past a subtraction." To check "under about 4P" the reader needs P = 2^61 − 1, which is only in section 3's closed code aside (main line said "a large prime"), and must compute 2^31 × 2^32 = 2^63 ≈ 4P. Then "one of at most three shingles just past a subtraction" needs a picture of the value rising with x and dropping by P at each subtraction; the page gives none. The next step, "about half of the 112 functions pick the same shingle as their minimum (51.5% ...)", is a measured number with no reason why half, and "one lucky agreement fills whole bands" needs the reader to join these steps alone.
2. UNEXPLAINED:
   - "P" as 2^61 − 1 (main line never gives it); "4P".
   - "the world's 20-file test set (22,879 pages)": new here; is it lesson 3's 20 files?
   - "the world's notes", "a reconstruction" (explained in the aside, acceptable).
   - "datatrove" (aside, defined in a clause; fine).
   - "15.3M of 309.3M sparrow tokens": fine.
3. EXPLAIN BACK: The stage runs: shingle each page; sign it with 112 min-hashes, storing one row of 112 numbers (203 MB) and discarding shingles; band into 14 dictionaries, making candidate pairs; join candidates by union-find, lower id as root; remove every non-root. On the pool: 226,419 in, 208,398 kept, 18,021 removed (8.0% of pages, 4.9% of tokens, since removed pages are short); 1,913 Cloudflare notices are 11% of removals. A first version drew A and B below 2^31 and did not keep the last 32 bits, so its 112 functions ranked shingles almost by x and often chose the same minimum; the min-hashes were not independent, the S-curve failed, and pairs near J = 0.34 were removed (2,184 removed against 971 on the test set). Keeping the last 32 bits alone fixes it (973). I could not reconstruct from the page why the minima land on the same shingle for about half of the functions.
4. QUESTIONS:
   - "Check a sample of removals against exact Jaccard (section 6) before trusting a stage": how large a sample, and what result would mean the stage is broken? (Section 6 compares all candidates, not a sample.)
   - "the first code removes 2,184 pages where the fixed code removes 971": the bug doubled removals, yet would sparrow have noticed? Was the buggy recipe ever trained? (Given section "What sparrow gained", probably not detectable; the page does not say.)
   - "datatrove ... removes 980 pages, the fixed code 971, and 805 pages are removed by both" (aside): 175 pages differ out of about 975; is that within what the S-curve predicts, or a sign of another difference?
5. MISCONCEPTION: That the fix is "use bigger multipliers"; the page says the 32-bit cut alone repairs it, but a skimming reader will remember "A below 2^31 was the bug".
6. FOLLOW: 3

## 6 Candidate verification

1. LOST AT: None in the main line. Weakest step: "The S-curve says why: pairs at 0.6 to 0.75 are caught only 21 to 77% of the time, but there are many of them." How many pairs of the pool lie in that range is not given, so "many" is asserted.
2. UNEXPLAINED: "7,302 of them (17,534 − 10,232) through pairs between 0.5 and 0.75": reading a difference of removal counts as "removed through pairs in a band" is a simplification (a page can be linked by several pairs); not explained. "edit similarity" (aside, Lee et al.): unexplained.
3. EXPLAIN BACK: Candidate verification computes the exact Jaccard of each candidate pair from the two pages' shingles (recomputed from text, since only signatures are kept) and lets the pair join clusters only if it reaches the threshold. On the pool LSH proposed 35,728 pairs: 14,129 at 0.8 or above, 17,447 below 0.75, 642 below 0.5. Without a check 18,021 pages go; checking at 0.5, 17,534; at 0.75, 10,232 (43% fewer). With the check at 0.75, 1,906 of the 1,913 removed Cloudflare notices would stay. Lee et al. and Olmo 3 check, FineWeb and RefinedWeb do not (for recall); a check costs one exact Jaccard per candidate.
4. QUESTIONS:
   - "Which is right is not decided by the counts" (aside): then what decides it? The sparrow section trains without stage 6, with 14 × 8 and with 28 × 4, but not with the checked stage; a learner expects the check at 0.75 to be the fourth recipe.
   - "With it, 1,906 of the 1,913 removed Cloudflare notices ... would stay": that is the case the reader was told to call "the same notice". So does checking make the stage worse on exactly the junk we wanted gone? Which matters more is left open.
   - "LSH proposes; the check decides": the check cannot add pairs LSH missed (7.6% of pairs at 0.8); is the stage after a check exact? Not said in the main line.
5. MISCONCEPTION: That a checked stage finds every pair at J ≥ 0.75; it only removes false candidates, the misses of the S-curve remain.
6. FOLLOW: 4

## What stage 6 removed, and what sparrow gained

1. LOST AT: Main line, "The closest: on C4, sparrow without stage 6 is worse by 0.025 bits per byte (1.4634 against 1.4382), 2.2 spreads at the noise floor (4.4 on the pooled spread alone, too small to trust from two seeds), ..." The parenthesis can be read as "4.4 is too small to trust" when it means the pooled spread from two seeds is too small to trust; and the "table on the right" with the spread used for each measure is not in the text, so the reader cannot see the spreads or the accuracies. Followable with effort.
2. UNEXPLAINED:
   - "the table on the right gives the spread used for each" (aside): table and figure "sparrow on three recipes" have no described content; the four accuracies and their gaps are never given as numbers (only "at most 1.4, SciQ").
   - "C4 bits per byte 0.007 higher" for 28 × 4 against 14 × 8: which recipe is higher is implied, not stated.
   - "Wikipedia and FineWeb-Edu lean the same way": no numbers.
3. EXPLAIN BACK: Stage 6 removes 8.0% of pages but 4.9% of tokens. sparrow (60M, same settings) trained for 160M tokens, two seeds, on three recipes: no stage 6 (309.3M tokens, 52% read), stage 6 at 14 × 8 (294.0M, 54%), stage 6 at 28 × 4 (283.4M, 56%). A gap counts at 3 spreads, the spread being the larger of the two recipes' pooled spread and FineWeb's three-seed spread (C4 0.0114). All verdicts are "cannot tell"; closest, C4 without stage 6 is 0.025 worse (2.2 spreads). The reason: reading about half the recipe once, sparrow rarely meets both pages of a near pair (about 27%), and near copies are 4.9% of tokens. The exception is the Cloudflare notice, read about 1,000 times without stage 6, at most once with it; lesson 5 showed pages read 100 times get recited, but these runs cannot test it.
4. QUESTIONS:
   - "Without stage 6 sparrow reads 0.52 of its recipe, each page at most once": the design almost guarantees no effect; does near-dedup matter only when a run reads its data several times, as large models do? The page implies it but never says what it expects at real scale (a "does this still hold in a large system?" question).
   - "what stage 6 probably buys here is fewer texts read hundreds of times": lesson 5's recitation was on exact copies; do 1,000 near copies (different site and address) get recited too, or only their shared part?
   - "That is a reason for more seeds, not a result": then why were more seeds not run, if the course's GPU budget allows three recipes?
5. MISCONCEPTION: That near-duplicate removal is useless because sparrow shows no gain; the page's own reasoning says the experiment reads too little to see it.
6. FOLLOW: 4

## 7 Global and per-crawl deduplication

1. LOST AT: Main line, "Removal takes the choice of how often a text is read away from the crawl's copy counts; the recipe then repeats the cluster sizes its filters judged best, "to obtain more performant models"." "Repeats the cluster sizes" and "its filters" (quality filters, not taught until lesson 7) leave the reader guessing how FineWeb2 decides which pages to repeat and how often; the answer (removal rates per cluster size, the U shape, weights 1 to 10) is only in the closed aside.
2. UNEXPLAINED:
   - "Nemotron-CC" (no clause saying what it is).
   - "add repetition back by a quality score": a quality score is lesson 7 (pointed to; acceptable).
   - "31B tokens kept trained a worse model than 171B tokens from the removed pages": trained at what budget? Same tokens each? Not said, so "worse" cannot be weighed.
   - "version 1.0's 15T" (aside).
3. EXPLAIN BACK: Global dedup runs one stage 6 over all the data; per-crawl or per-file dedup runs it on each crawl or file separately, so copies across them are never compared. On the pool, per file removes 3,696 pages, across the pool 18,021 (almost 5 times as many), because one site's pages spread over many files. FineWeb first deduplicated its 96 crawls together, newest first, removing up to 90% of old crawls with little gain; in crawl 2013-48 the kept pages trained worse than the removed ones deduplicated alone, because what survives a global pass is what nobody copied. So FineWeb deduplicated per crawl. FineWeb2 deduplicates globally per language but records copy counts and repeats chosen pages up to 10 times (rehydration); Nemotron-CC and Olmo 3 go global and add repetition by quality. Which is better is disputed; one crawl cannot test it.
4. QUESTIONS:
   - "what survives a global pass is what nobody copied, often not the best": so being copied is a sign of quality? Then is removing near duplicates inside one crawl also removing a quality signal (the Cloudflare notice suggests not)? The page does not reconcile the two.
   - "Many pages come back in every crawl": if per-crawl dedup keeps a page once per crawl, a page in all 96 crawls is read up to 96 times; is that the repetition FineWeb accepts, and is it different from rehydration?
   - "Our pool is one crawl": our "global" over one crawl is FineWeb's "per crawl"; is that right? The page implies it but the wording "across the pool (what the world does)" may read as the course doing what FineWeb rejected.
5. MISCONCEPTION: That the course's pipeline does global deduplication in FineWeb's disputed sense; over one crawl it is per-crawl dedup.
6. FOLLOW: 4

## What near-duplicate detection cannot see, and what comes next

1. LOST AT: None.
2. UNEXPLAINED: "Advanced A4" (pointer). "an embedding of each page, then nearest neighbours": known to an ML engineer.
3. EXPLAIN BACK: Paraphrases share almost no 5-word pieces, so J is near 0 and stage 6 keeps both. Finding them needs a model comparing meaning (embeddings and nearest neighbours), semantic deduplication, which is costlier and harder to check. Stage 6 also says nothing about whether the kept page is good: one Cloudflare notice stays; quality is lesson 7.
4. QUESTIONS:
   - "It is far costlier and removes pages for reasons that are harder to check": how much costlier, and do production recipes use it at all?
   - "one of the 1,914 Cloudflare notices is still in the recipe": would a quality filter remove it, or would a simple rule have done so earlier?
5. MISCONCEPTION: That near-dedup plus exact dedup removes all redundancy.
6. FOLLOW: 5

## Summary for later

Matches the body; numbers consistent with the sections (I checked the arithmetic: 115, 7, 108 / 122, 47 / 77, 25.6 billion pairs and 14.8 days, √(J(1 − J)/k) = 0.030, the S-curve values 0.9987, 0.924, 0.772, 0.211, 0.053, (1/14)^(1/8) = 0.719, half point 0.685, 7 × 16 near 0.885 and 0.66 / 0.07, 28 × 4 near 0.435, 0.237 for the notices, 4.9% and 0.2% for the chain, 22,982 − 4,961 = 18,021, 1,913 / 18,021 = 11%, 18,021 − 10,232 = 7,789, 17,534 − 10,232 = 7,302, epochs 52 / 54 / 56%, 0.025 / 0.0114 = 2.2, 3,696 against 18,021 = four fifths; Lee et al. 0.737 and RefinedWeb 76% at 0.75; Olmo 3 0.744). No errors found.

---

## End

### The three places most likely to make a newcomer give up

1. The bug paragraph in "Stage 6, run once on the pool" ("Then A·x + B grows with x and stays under about 4P ..."). It needs P = 2^61 − 1, given only in a closed code aside of section 3; it then chains four unexplained steps (at most three subtractions, minima at the smallest x or just past a subtraction, half the functions on one shingle, bands filled by one agreement) with no picture or worked numbers.
2. Section 3's hash-formula paragraph ("The code makes 112 hash functions from one formula ..."). Two hashings, a named family (Carter and Wegman) taken on trust, and a "keep the last 32 bits" step whose reason is deferred two sections; the code aside adds overflow mod 2^64 and datasketch. Coming right after a very clear toy, this is where the main line turns into code detail.
3. The sparrow verdict ("2.2 spreads at the noise floor (4.4 on the pooled spread alone, too small to trust from two seeds)"). The parenthesis reads two ways, the spreads and accuracies sit in a table the text does not describe, and the experiment's design (each page read at most once) makes "cannot tell" look predetermined. Together with section 6 leaving "check or not?" open and untested, the reader ends the measurement part without a takeaway they can act on.

### The single change that would help most

Give the bug paragraph a worked example in the main line (or a small stepper beside it): state P = 2^61 − 1, take A below 2^31 and four shingles' x values, show A·x + B rising with x and dropping by P at each subtraction so the minimum lands on the smallest x or just past a drop, then show that a second function with another small A lands on the same shingle, so two pages sharing that one shingle agree on many functions at once and fill whole bands. That one picture also supplies the reason section 3 defers ("why keep the last 32 bits"), so section 3 can say it in one clause with a pointer.
