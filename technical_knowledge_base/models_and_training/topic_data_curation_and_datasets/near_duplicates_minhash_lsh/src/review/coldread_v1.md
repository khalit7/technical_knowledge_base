# Cold read, lesson 6 (Near duplicates: MinHash and LSH), text_v1

Reader: an ML engineer who knows only lessons 0 to 5's summaries about data curation.

## Opening: Two pages, one date apart

1. LOST AT: None in the main line. In the figure caption, "page 2 shows its first 4 lines" is unclear: does the figure show only page 2's first 4 lines, or does page 2 start with 4 lines that page 1 lacks?
2. UNEXPLAINED:
   - "a different address" (Cloudflare notice): an e-mail address, the site's address, or the visitor's IP? Section 2 later says "the visitor address", which does not settle it.
   - "112 numbers per page" (a preview, so acceptable).
   - "spaces trimmed": lesson 5 said "runs of spaces to one". Small, but the two descriptions differ.
3. EXPLAIN BACK: Stage 5 hashes each normalised page with SHA-1 and keeps the first copy of each fingerprint: 235,787 pages in, 226,419 out. Two cocktail-blog pages that differ by one date line have different fingerprints, so stage 5 kept both. The same goes for 1,914 Cloudflare notices that differ by a site name, a request number and an address. The lesson asks how to find almost-equal pages without comparing every pair.
4. QUESTIONS:
   - "each copy names a different site, a different request number and a different address": what exactly is this page, and why does Common Crawl hold 1,914 of them? Is it junk that a later stage should drop anyway?
   - "among the billions of a real crawl, without comparing every pair?": is near-duplicate removal done before or after the quality step, and does the order matter?
5. MISCONCEPTION: that "almost the same" means a few changed characters, so some edit distance on the raw text is what will be used.
6. FOLLOW: 5

## 1 Shingles

1. LOST AT: "Every shingle holding a word of the date 'august 16 2017' differs on the second page: 7 of them" (main line). The 7 is not derived: a 3-word date touches 3 + 5 − 1 = 7 windows. A reader must count it or trust it; the rule "one word touches 5" only appears in section 2's Check yourself answer.
2. UNEXPLAINED:
   - "max(1, len(words) - 5 + 1)": what happens to a page under 5 words (one shingle of the whole page) is not said.
   - The aside's "NVIDIA's NeMo Curator uses 24 characters": character shingles are never defined, and NeMo Curator is unknown.
   - "re.sub(r\"[^\\w\\s]\", ...)" is fine for this reader.
3. EXPLAIN BACK: A page's text is lower-cased, its punctuation removed and it is split into words. Every run of 5 consecutive words is a shingle, and the page becomes the set of its distinct shingles. A page of n words gives n − 5 + 1 shingles (115 for 119 words). A changed word alters every window that holds it, so a 3-word date makes 7 shingles that the other page lacks, and the other 108 are shared. Shingles cross line ends.
4. QUESTIONS:
   - "each run kept once": a page that repeats its menu ten times counts it once. Is that intended, and does it make a boilerplate-heavy page look more like its neighbours?
   - "Whole pages are too coarse ... single words too fine": was 5 chosen by measuring anything, or is it convention? The aside says it is a choice, but chosen how?
   - "The other 108 are the same on both pages": does the same hold when the change is an inserted paragraph rather than a substituted line, or does an insertion shift everything?
5. MISCONCEPTION: that a shingle is a line or a sentence (the page warns against this), or that the order of shingles is kept.
6. FOLLOW: 4

## 2 Jaccard similarity

1. LOST AT: None in the main line.
2. UNEXPLAINED: "the visitor address" (whose address, and is it an IP?).
3. EXPLAIN BACK: J(A, B) = |A ∩ B| / |A ∪ B|: shared shingles over distinct shingles of both pages. For the cocktail pair, 108 / (108 + 7 + 7) = 0.885. For two Cloudflare notices of 62 shingles that share 47, the union is 62 + 62 − 47 = 77, so J = 0.610. Short pages lose more of J to a few changed words. A near duplicate is a pair above a chosen threshold; FineWeb aims at 0.75.
4. QUESTIONS:
   - "the two Cloudflare notices are not, though a reader would call them the same notice": then is J ≥ 0.75 the wrong measure for short pages? Why not a threshold that depends on length?
   - "J = |A ∩ B| / |A ∪ B|": what about a short page whose text sits wholly inside a long one (an excerpt)? Its J is low. Is that a near duplicate, and does anyone use containment, |A ∩ B| / |A|?
   - "FineWeb aims at pages 'at least 75% similar'": why 75 and not 80 or 90? Was it measured?
5. MISCONCEPTION: that J ≥ 0.75 means "75% of the text is identical" in characters or words, rather than in shingles. One changed word costs 5 shingles, so word-level overlap is much higher than J.
6. FOLLOW: 5

## Why not compare every pair?

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: 226,419 pages make n(n − 1)/2 = 25.6 billion pairs. At about 50 microseconds per exact Jaccard of two Python sets, that is about 15 days on one core. A billion pages make about 5 × 10^17 pairs, and almost every pair shares nothing. Two things are needed: a fixed-size summary per page from which J can be read off, and a way to meet only the likely pairs.
4. QUESTIONS:
   - "nearly every pair shares nothing": then why not an inverted index from shingle to pages, comparing only pages that share at least one shingle? What is wrong with that (common shingles, memory)?
   - "no amount of hardware does that": the pool alone is 15 days on one core, so about 3.5 hours on 100 cores. Is exact all-pairs actually used at pool size?
5. MISCONCEPTION: that the cost is only the arithmetic, not the number of pairs.
6. FOLLOW: 5

## 3 MinHash signature

1. LOST AT: In the main line, the code comment "112 hash functions as (A*x + B) mod P, x = a shingle's 32-bit hash". The prose defined a hash function as a rule giving each shingle a random-looking number. The code shows two layers instead: xxhash (unknown) gives a 32-bit number, then 112 linear formulas modulo a prime, then "& 0xFFFFFFFF". Three things are missing: why a line mod a prime counts as a "different random hash function", why P is prime, and why only the last 32 bits are kept. The reason for the 32-bit cut appears only in the bug aside two sections later.
2. UNEXPLAINED:
   - "xxhash.xxh32_intdigest"
   - "P = (1 << 61) - 1  # a large prime": why prime, and why this one?
   - "rng"
   - "& 0xFFFFFFFF"
   - "At 64 bits a number": the code keeps 32 bits, yet storage counts 64 bits (896 bytes, 203 MB later). Why store 32-bit values in 64 bits?
   - "Over all 120 orders of five shingles": "order" means which shingle gets the smallest number. It is clear only after the aside.
   - "600 pairs with true J between 0.70 and 0.75 had estimates spread by 0.045": the spread of what, exactly? The estimates themselves vary also because the true J varies across the bin; is it the spread of estimate minus true J?
3. EXPLAIN BACK: The quantity is computed as follows. For each of k hash functions, every shingle of a page gets a number, and the page's min-hash for that function is the smallest number among its shingles. The signature is the k min-hashes (k = 112), whatever the page's length. Two pages' min-hashes for one function are equal exactly when the smallest-numbered shingle of their union is shared. That happens with probability J, so the share of the 112 that agree estimates J (99/112 = 0.884 against 0.885), with spread √(J(1 − J)/k), about 0.03. The algorithm, per page:
   1. Compute its shingles.
   2. Hash each shingle to 32 bits.
   3. For each of 112 (A, B) pairs, compute (A·x + B) mod P and keep the last 32 bits.
   4. Store, per function, the smallest value (112 numbers) and discard the shingles.

   What I could not write from the page: why this family of linear functions behaves like independent random hash functions. The binomial spread formula assumes the 112 agreements are independent, and that is not said.
4. QUESTIONS:
   - "The k smallest numbers are the signature": is it the smallest number of each of k functions, or the k smallest numbers of one function? The sentence reads both ways.
   - "Each of the k min-hashes is a yes-or-no draw with probability J": are the 112 draws independent? With linear functions sharing the same base hash x, why should they be?
   - "Halving the spread takes four times as many hash functions": then why 112? What decided it (memory, the band layout 14 × 8)?
5. MISCONCEPTION: that the signature is the k smallest hashes of one function (a bottom-k sketch), or that the 112 functions are 112 unrelated algorithms rather than one formula with 112 random (A, B) pairs.
6. FOLLOW: 4

## 4 LSH banding

1. LOST AT: "steepest near (1/b)^1/r = (1/14)^1/8 = 0.719" (main line). This is stated without any reason, and the notation "^1/r" is ambiguous in text: it means (1/14)^(1/8). A second problem follows: "This S-curve is what 'threshold 0.75' means in practice", yet the steep point is 0.719, not 0.75, and at 0.75 only 77% are caught. How 14 × 8 "targets" 0.75 is never said.
2. UNEXPLAINED:
   - "(1/b)^1/r" (origin)
   - "found with 64 other hash functions" (aside): how do 64 functions find pairs per exact-J bin?
   - "Lee et al. (2021), the paper behind much dedup practice": not named.
   - "RefinedWeb": defined in the aside.
   - "bytes" in "map(bytes, sigs[...])": fine.
   - "...": the code leaves what happens to a candidate to section 5.
3. EXPLAIN BACK: The 112 min-hashes are cut into 14 bands of 8. For each band, a dictionary is keyed by the band's 8 numbers. The algorithm:
   1. For each band b and each page i, read i's 8 numbers as a key.
   2. If the key is already stored, page i and the stored page are a candidate pair.
   3. Otherwise, store i under the key.

   Only the dictionaries are stored, and the work is 14 lookups a page. One band agrees with probability s^8, so P(candidate) = 1 − (1 − s^8)^14. That is an S-curve: 0.053 at 0.5, 0.211 at 0.6, 0.772 at 0.75, 0.924 at 0.8, 0.9987 at 0.885. More rows per band shift it right and steepen it; more bands shift it left. What I could not write: where the steep point (1/b)^(1/r) comes from. There is also a mismatch: the definition pairs every two pages in a bucket, but the code pairs each page only with the first page stored.
4. QUESTIONS:
   - "Two pages that land in the same bucket for at least one band ... become a candidate pair": if 1,914 notices share a bucket, are there 1.8 million candidate pairs or 1,913? The code suggests 1,913, but this is only stated in section 6.
   - "all 8 of a band with s^8": this assumes the 8 min-hashes agree independently. Is that true of the linear hash family?
   - "FineWeb's 14 × 8 targets pages 'at least 75% similar'": why not pick a setting whose steep point is exactly 0.75? And why 112 = 14 × 8 rather than 7 × 16 with more functions?
5. MISCONCEPTION: that "threshold 0.75" is a hard cut (the page warns against this), or that the steep point equals the threshold.
6. FOLLOW: 4

## 5 Union-find clusters

1. LOST AT: "with A–B and B–C, removing B from the first pair and C from the second would remove both copies of something, and the order of the pairs would decide what survives" (main line). The example is confusing. Removing B and C leaves A, which is exactly what the cluster rule also does (keep one of A, B, C). So it is not clear what goes wrong that clustering avoids. The order argument is clear; the "both copies" argument is not.
2. UNEXPLAINED:
   - "parent[i] = parent[parent[i]]" ("shortening the path"): the mechanism is clear but its purpose (speed) is not stated.
   - "band 8 and band 14 matched" (figure).
   - "the older page" (sources: "the older page's union-find walk-through ... in Advanced, A2"): what older page?
3. EXPLAIN BACK: Each page stores a parent index, and at first every page is its own root. The algorithm:
   1. For each candidate pair (i, j), find each root by following parents, shortening the path as it goes.
   2. If the two roots differ, point the larger root at the smaller.
   3. At the end, keep every page that is its own root and remove the rest as "near duplicate of" its root.

   A cluster is all pages linked by chains of candidate pairs. The 1,914 Cloudflare notices formed one cluster although any one pair is a candidate with only 0.237 chance; the lowest id, 324, was kept. On the pool there were 4,961 clusters, 22,982 pages and 18,021 removed. Chaining can put pages only 0.30 alike in one cluster through a middle page.
4. QUESTIONS:
   - "each notice only needs one matching band with any other copy to join the group, and every one did": how likely is that? A one-line calculation would help (with 1,913 partners at 0.237 each, missing all is essentially impossible, if pairs were independent).
   - "Clusters can chain dissimilar pages": how often on the pool? Is the shop chain one of a few, or common in the 16 clusters of 100+ pages?
   - "None of them chooses the best copy by content": why not, if the cost is small? Would keeping the longest copy, or the one from the most reputable site, help?
5. MISCONCEPTION: that every page in a cluster is near-identical to the kept page, so a cluster is a set of mutual near duplicates.
6. FOLLOW: 4

## Stage 6, run once on the pool

1. LOST AT: "drew its 112 multipliers and offsets below 2^31 and did not keep only the last 32 bits" (main line). Why that breaks hashing is not in the main line; it is in the aside. The main lesson (check against exact J) survives without it, but a reader guesses at the cause.
2. UNEXPLAINED:
   - "the world's 20-file test set": the same 20 files as lesson 3?
   - "run_global.py"
   - "4 processes"
   - Aside: "for a fifth of the multipliers it stays below P": staying below P for all 32-bit x needs A < 2^29, a quarter of the range below 2^31, so "a fifth" is either a count of this draw or a slip.
   - Aside: "the 64-bit product then wraps around 2^64 before the modulus": so the fixed code does not compute (A·x + B) mod P as section 3 says.
3. EXPLAIN BACK: The stage runs in this order:
   1. Shingle each page.
   2. Sign it with 112 min-hashes; store 112 numbers per page (203 MB) and throw the shingles away.
   3. Band it into 14 dictionaries; a key collision makes a candidate pair.
   4. Join the candidate pairs with union-find, the lower id as root.
   5. Remove every non-root.

   On the pool: 226,419 pages in, 18,021 removed (8.0% of pages, 4.9% of tokens, since removed pages are shorter), 1,913 of them Cloudflare notices, in under a minute on 4 processes. An earlier buggy version removed 2,184 pages instead of 971 on a 20-file set. Its estimated similarity to the kept page averaged 0.788 against a true 0.335, and only comparing estimates with exact J caught it.
4. QUESTIONS:
   - "the shingles are thrown away": then section 6's check (exact J from shingles) must re-shingle each candidate's text. Is that cheap?
   - "The fixed code draws A and B up to P − 1 ... the 64-bit product then wraps around 2^64": is the wrapped result still a "good" hash family, or does it only happen to work? Is datatrove's agreement (805 of 971/980 shared) the evidence?
   - "removed pages are shorter than average": is that because short pages (boilerplate, notices) have more near copies, or because short pages are more easily matched by chance (one changed word costs a larger share)?
5. MISCONCEPTION: that a stage which runs and removes plausible-looking pages is correct; or that the bug was "small multipliers" alone (the aside says it was the pair).
6. FOLLOW: 4

## 6 Candidate verification

1. LOST AT: "about 7,800 pages were removed only through pairs between 0.5 and 0.75" (main line). From the table, 18,021 − 10,232 = 7,789, but that difference includes pages removed through pairs below 0.5. The pages lost only to pairs between 0.5 and 0.75 are 17,534 − 10,232 = 7,302. A careful reader stops to reconcile the numbers.
2. UNEXPLAINED:
   - "(each page paired with the first page of its bucket, as in the code)": this contradicts section 4's definition (any two pages in a bucket). It is the first time the main line says so.
   - "recall" in the aside (known to an ML engineer, fine).
   - "edit similarity" (aside, undefined).
3. EXPLAIN BACK: Candidate verification computes the exact Jaccard of each candidate pair before union-find joins it, and accepts the pair only at or above a threshold. On the pool, LSH proposed 35,728 pairs: 14,129 at 0.8 or above, 17,447 below 0.75, 642 below 0.5. That happens because many pairs lie at 0.6 to 0.75, where the S-curve still catches 21 to 77%. With no check, 18,021 pages are removed; with a check at 0.5, 17,534; at 0.75, 10,232. At 0.75 most Cloudflare notices (1,906 of 1,913) would stay. The check costs one exact J per candidate. Whether to check is a choice: Lee et al. and Olmo 3 check, while FineWeb and RefinedWeb do not, for recall.
4. QUESTIONS:
   - "each page paired with the first page of its bucket": with a check, a page rejected against the first page of a bucket might pass against another page in that bucket. Does the star pairing make the checked counts lower than a full check would?
   - "Which is right is not decided by the counts": then what would decide it? A sparrow run with the check at 0.75 is the obvious experiment; was it run?
   - "Olmo 3 computes exact Jaccard inside every cluster of under 500 pages": section 4's At scale said Olmo 3 keeps a pair only at J ≥ 0.80. Are these the same step? And what happens to clusters of 500 or more?
5. MISCONCEPTION: that LSH candidates are near duplicates by FineWeb's own 0.75 definition. About half are not.
6. FOLLOW: 4

## What stage 6 removed, and what sparrow gained

1. LOST AT: "The prediction, from FineWeb's own simulation: a run that reads half its recipe once meets most pages once whether or not their near copies were removed" (main line). The simulation is not described in the main line (what was simulated, with what numbers), and the reasoning is compressed. It also seems to clash with the lesson's own example. Without stage 6, the 1,914 Cloudflare notices are in the recipe, and reading 52% of it means meeting about 1,000 of them. Lesson 5 showed that sparrow recites pages copied 100 times. So why "meets most pages once"? Presumably because most clusters are pairs (2 × 0.52 ≈ 1 read), but the page does not say so.
2. UNEXPLAINED:
   - "stages 1 and 3 to 5 the same": why not stage 2? Presumably because extraction does not run on WET, but this is not said.
   - "on all three reference sets": the plan names only C4. The other two (Wikipedia and FineWeb-Edu, from lesson 2) are not named here.
   - "C4 +0.007, 0.5 spreads": +0.007 relative to which recipe, and in which direction? 0.007 / 0.0114 is 0.6, so the pooled spread must have been larger than the floor; this is not stated.
   - "with both seeds of each recipe on their own side"
3. EXPLAIN BACK: sparrow was trained on three recipes at fixed compute: 160M tokens each, two seeds each. The recipes are no stage 6 (309.3M tokens, 52% read), stage 6 at 14 × 8 (294.0M, 54%) and 28 × 4 (283.4M, 56%). The plan, written before the runs, compares them on C4 bits per byte and four accuracies. A gap counts only at 3 or more pooled spreads, with spreads never below the noise floor. Every comparison came out "cannot tell". Without stage 6, C4 bits per byte is worse by 0.025 (2.2 spreads), with every seed on its own side. That is a reason for more seeds, not a result. What I could not write: why the prediction holds for the large clusters.
4. QUESTIONS:
   - "a run that reads half its recipe once meets most pages once whether or not their near copies were removed": what about the 1,914-notice cluster, read about 1,000 times? Does sparrow memorize the notice, as lesson 5's 100-copy pages were memorized? A memorization check would answer what stage 6 buys at this size.
   - "The lean on bits per byte is a reason for more seeds": were more seeds run, or planned? At 2.2 spreads with both seeds separated, how many more would settle it?
   - "stage 6 should be invisible on these measures at this size": then at what size or number of epochs would it become visible? Is there a measure of repetition cost the course could show instead?
5. MISCONCEPTION: that near-duplicate removal does not matter, because sparrow could not tell. The honest reading is that this setup (reading half the recipe once, two seeds) cannot show it.
6. FOLLOW: 3

## 7 Global and per-crawl deduplication

1. LOST AT: "that removed up to 90% of the oldest crawls' pages" (main line). Why the oldest? It depends on which copy is kept (the newest?) or on the processing order, which the page does not say. A second stop is the At scale box: "its rehydration weights are set from removal rates, not from size alone". Removal rates of what (by which filters, measured per cluster size)?
2. UNEXPLAINED:
   - "Nemotron-CC" (what it is)
   - "add repetition back by quality" (how quality is known: the next lesson)
   - "removal rates"
   - "version 1.0"
   - "matched RefinedWeb's quality"
3. EXPLAIN BACK: Global deduplication runs stage 6 over all the data at once; per-crawl or per-file deduplication runs it on each piece separately, so copies in different pieces are never compared. On the pool, per file removes 3,696 pages against 18,021 across the pool, because a site's pages are spread over many files. Across crawls, FineWeb found that global dedup removed up to 90% of the oldest crawls and gave little improvement. In crawl 2013-48, the 31B tokens kept trained worse than 171B tokens from the removed pages, so FineWeb chose per crawl. Later recipes (FineWeb2, Nemotron-CC, Olmo 3) dedup globally and add repetition back: FineWeb2 repeats a page up to 10 times according to its cluster size (rehydration).
4. QUESTIONS:
   - "the 31B tokens global dedup kept trained a worse model than 171B tokens from the pages it had removed": at fixed compute (lesson 2), with the same number of training tokens? Otherwise more data could explain it.
   - "the pages that survive a global pass are the ones nobody copied, often not the best": if copied pages are better, does that also argue against our stage 6 within one crawl?
   - "FineWeb2 measured that cluster size relates to quality in a U shape": how was quality measured there, and how do chained clusters (section 5) distort cluster size?
5. MISCONCEPTION: that more deduplication (a wider net) is always better.
6. FOLLOW: 4

## What near-duplicate detection cannot see

1. LOST AT: None in the main line. "in Advanced A4, with the older page's measurements": "the older page" is never explained.
2. UNEXPLAINED: "the older page"; "nearest neighbours" over embeddings (familiar enough to this reader).
3. EXPLAIN BACK: Paraphrases share almost no 5-word pieces, so their J is near 0 and stage 6 keeps both. Finding them needs embeddings of each page and nearest neighbours (semantic deduplication), which is costlier and harder to check.
4. QUESTIONS:
   - "removes pages for reasons that are harder to check": does any recipe in the course use it, and did it help?
5. MISCONCEPTION: that stage 6 removes all redundant content.
6. FOLLOW: 5

## Summary for later

It matches the lesson. The table and the seven ideas are consistent with the body. It inherits the "three reference sets" against "five measures" vagueness from the sparrow section.

## End

The three places most likely to make a newcomer give up:

1. The sparrow section's prediction ("a run that reads half its recipe once meets most pages once ..."). The reasoning is compressed, the simulation is not described, and it seems to contradict the lesson's own 1,914-notice cluster, which would be read about 1,000 times while lesson 5 showed memorization at 100 copies. A reader leaves unsure what stage 6 is for.
2. Section 3's code, and the bug that depends on it. The prose defines a hash function as a random number per shingle. The code is xxhash, then 112 lines mod a 61-bit prime, then a 32-bit cut, with an unmentioned 64-bit wrap. The bug's explanation needs all of that, and its reasons come only in closed asides two sections later.
3. Section 4 together with section 5. The steep point (1/b)^(1/r) is given without a reason and does not equal the 0.75 "target". The definition (every pair in a bucket) differs from the code (each page with the bucket's first page), which is only revealed in section 6. Section 5's "why clusters, not pairs" example (A–B, B–C) describes an outcome that clustering also produces.

Also check: "about 7,800 pages were removed only through pairs between 0.5 and 0.75" should be about 7,300 (17,534 − 10,232). And "a fifth of the multipliers" stays below P, where a quarter (A < 2^29) is expected.

The single change that would help most: rewrite the sparrow prediction paragraph to give the actual arithmetic. A page with c copies in a recipe read at fraction f is met about c × f times; most clusters are pairs, so about 1 read. Then state the large-cluster exception: the Cloudflare cluster is read about 1,000 times without stage 6. Either measure memorization of that notice (lesson 5's test), or say plainly that the main measures cannot see it. This ties the stage to what it buys, which is the course's question for every lesson.
