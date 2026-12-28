# Cold read, lesson 6 (Near duplicates: MinHash and LSH), text v2

Reader: an ML engineer who knows only lessons 0 to 5's summaries about data curation.

---

## Opening: "Two pages, one date apart"

1. **LOST AT:** None. The recap (WARC, recipe, sparrow, WET, stage 5 with SHA-1 fingerprints) matches lessons 0, 1 and 5, and the problem (one changed line gives a new fingerprint) follows from lesson 5.
2. **UNEXPLAINED:** "112 numbers per page" (in the goals; fine as a preview). "WARC 39" in the caption is clear from the doc id formula. Nothing blocking.
3. **EXPLAIN BACK:** Stage 5 keeps the first of pages whose normalised text has the same SHA-1 fingerprint, so 235,787 pages go in and 226,419 come out. Two cocktail-blog pages that differ only by a date get completely different fingerprints, so both are kept. 1,914 Cloudflare e-mail-protection notices, each naming a different site and address, all survive stage 5 for the same reason. The lesson asks how to find pages that are almost the same without comparing every pair.
4. **QUESTIONS:**
   - "change one character and the whole fingerprint changes, so stage 5 kept both." Does it matter for training that both are kept, if each is read only once or twice? (Answered much later, in "What stage 6 removed".)
   - "each copy names a different site and address": are these notices worth keeping at all, as one copy? Is that a dedup question or a quality question?
5. **MISCONCEPTION:** That near duplicates are mostly harmless variants of good pages like the cocktail pair. The biggest group turns out to be junk notices.
6. **FOLLOW:** 5

---

## 1 Shingles

1. **LOST AT:** None in the main line. In an aside: "NeMo Curator uses 24 characters": a shingle was defined as a run of words, and character shingles are not explained.
2. **UNEXPLAINED:** "max(1, len(words) - 5 + 1)" in the code: what happens to a page under 5 words (one short shingle) is not said. "Gopher (DeepMind, 2021)" (aside; the name is known from lesson 4's rules, but not as a dedup setting). "24 characters" (aside).
3. **EXPLAIN BACK:** A page is lower-cased, its punctuation removed, and split into words. Every window of 5 consecutive words is a shingle, and the page becomes the set of its shingles, each kept once. A page of n words has n − 5 + 1 shingles (119 words give 115). A changed run of m words touches m + 5 − 1 windows, so the 3-word date touches 7 shingles and the two pages share the other 108. Windows run across line ends. I could write all of this from the page.
4. **QUESTIONS:**
   - "each run kept once": a page that repeats one paragraph ten times has the same set as one that has it once. Is that intended? Does it make a long repetitive page look like its short version?
   - "FineWeb ... uses 5 words, as our pipeline does": does 5 work for languages without spaces between words, or for code?
   - "119 words give 119 − 5 + 1 = 115 shingles": what does a page with fewer than 5 words become?
5. **MISCONCEPTION:** That a shingle is a line or a sentence (the page names and corrects this one). Also likely: that the order of shingles is kept. It is not, but the figure shows them "in page order", which can suggest it is.
6. **FOLLOW:** 5

---

## 2 Jaccard similarity

1. **LOST AT:** None.
2. **UNEXPLAINED:** "47 / (62 + 62 − 47)" uses |A ∪ B| = |A| + |B| − |A ∩ B| without stating it (I can work it out). "FineWeb aims at pages 'at least 75% similar'": the number is given, the reason for 0.75 is not.
3. **EXPLAIN BACK:** J(A, B) is the number of shingles two pages share divided by the number of different shingles they have together. For the cocktail pair: 108 shared, union 108 + 7 + 7 = 122, so J = 0.885. Two Cloudflare notices share 47 of their 62 shingles each: J = 47 / 77 = 0.610. A near duplicate is a pair with J above a chosen threshold; FineWeb's is 0.75, so the cocktail pair counts and the two notices do not.
4. **QUESTIONS:**
   - "FineWeb aims at pages 'at least 75% similar', J ≥ 0.75." Why 0.75 and not 0.6? Was it tested by training?
   - "the two Cloudflare notices are not, though a reader would call them the same notice." So is J at 5-gram level the wrong measure for short pages? Should the threshold depend on length?
   - What about a short page that is copied whole inside a long page? Its J is small, though all its text is a copy.
5. **MISCONCEPTION:** That J is a percentage of the words that differ. It measures shingles, and one changed word costs 5 shingles on each side (the Check yourself shows this, but it is optional).
6. **FOLLOW:** 5

---

## Why not compare every pair?

1. **LOST AT:** None.
2. **UNEXPLAINED:** Nothing.
3. **EXPLAIN BACK:** n pages make n(n − 1)/2 pairs: 25.6 billion for the 226,419 pages. At about 50 microseconds per exact Jaccard (917 shingles a page on average), that is about 15 days on one core; a billion pages make about 5 × 10^17 pairs. Nearly every pair shares nothing. The fix needs a fixed-size summary of each page from which J can be read, and a way to meet only likely pairs.
4. **QUESTIONS:**
   - "that is about 15 days on one core": on 64 cores that is about 6 hours. Is the pool itself really out of reach, or is the argument only about a real crawl?
   - "nearly every pair shares nothing": could an inverted index from shingle to pages (compare only pages sharing a shingle) do it instead? Why is that not the answer?
5. **MISCONCEPTION:** That the pairwise cost is the cost of each Jaccard, so a faster Jaccard would fix it. The count of pairs is the problem.
6. **FOLLOW:** 5

---

## 3 MinHash signature

1. **LOST AT:** "The last 32 bits are kept so each value is a fresh 32-bit number (section 5's bug shows why)." (main line). What "fresh" means and why the cut is needed are not said here. The bug is in the unnumbered section "Stage 6, run once on the pool", not section 5, and its reason is only in an aside there. Also in the main line, without a reason: "With P a large prime, such a formula sends shingles to numbers that look random, favouring none". Why prime, and why this formula rather than 112 independent hash functions, is not given.
2. **UNEXPLAINED:** "bottom-k" (named only to be set aside). "(A_t·x + B_t) mod P" (the formula is given, the reason is not). "32-bit number x", "xxhash" (in the code aside). The code computes `np.outer(h, A) + B` in uint64 with A up to 2^61, which overflows. So it does not compute (A_t·x + B_t) mod P as the text says; this is only explained two sections later in an aside ("wraps around 2^64"). "At 64 bits a number" in the 896 GB aside, while the code keeps 32-bit values. "standard deviation" (known).
3. **EXPLAIN BACK:** A hash function gives every shingle a random-looking number, the same number on every page. A page's min-hash for that function is the smallest number among its shingles. Two pages' min-hashes are equal exactly when the smallest number in their union falls on a shared shingle, so they agree with probability J. The loop per page:
   1. Shingle the page.
   2. Hash each shingle once to a 32-bit number x.
   3. For each of the 112 functions t, compute (A_t·x + B_t) mod P for every shingle and keep the last 32 bits.
   4. Store the smallest value per function: 112 numbers, whatever the page's length.

   The share of the 112 positions where two signatures agree estimates J (99/112 = 0.884 against the true 0.885), with spread √(J(1 − J)/k), about 0.03. What I could not write from this section: that the shingles are thrown away after signing (said only in "Stage 6, run once"), why the formula needs a prime, and why the last-32-bits cut matters.
4. **QUESTIONS:**
   - "The last 32 bits are kept so each value is a fresh 32-bit number (section 5's bug shows why)." Fresh in what sense? What breaks without it?
   - "With P a large prime, such a formula sends shingles to numbers that look random, favouring none." Why does one base hash plus 112 linear maps count as 112 independent random orders? The proof in the aside assumes each function "favours none". Does it also need the 112 functions to be independent of each other?
   - "k = 112 numbers per page in FineWeb's setting": why 112? It looks chosen to split into 14 × 8 (answered implicitly in section 4).
5. **MISCONCEPTION:** That MinHash computes J (the page names and corrects this). Also likely: that the toy's numbers are real hash values that come from the formula. Sources says they are illustrative, but the main line does not.
6. **FOLLOW:** 4

---

## 4 LSH banding

1. **LOST AT:** "The usual estimate of where it is steep is (1/b)^(1/r) = (1/14)^(1/8) ≈ 0.719 (exactly: steepest at 0.708, one half at 0.685)." (main line). Where (1/b)^(1/r) comes from is not said (it is where s^r = 1/b). Right after, four numbers (0.719, 0.708, 0.685 and FineWeb's 0.75) compete for "the threshold", and the reader cannot tell why a setting whose midpoint is 0.685 "aims at 0.75".
2. **UNEXPLAINED:** "(1/b)^(1/r)" (no derivation). "steepest" (the point of maximum slope; fine for this reader, but why it is the right summary is not said). "found with 64 other hash functions" and "32 bands of 2" (aside and sources). The formula 1 − (1 − s^8)^14 assumes the 112 min-hashes agree independently of each other; the page never says so. "Lee et al. (2022)", "edit similarity" (later aside).
3. **EXPLAIN BACK:** Each 112-number signature is cut into 14 bands of 8 numbers. The loop:
   1. For each band b, keep one dictionary.
   2. For each page, use its 8 numbers in band b as a key.
   3. If the key is already present, the page and the page stored there become a candidate pair.
   4. Otherwise store the page under the key.

   That is 14 lookups per page and no pairwise comparison. A pair with similarity s agrees on a whole band with probability s^8, so it becomes a candidate with probability 1 − (1 − s^8)^14: an S-curve (0.211 at 0.6, 0.772 at 0.75, 0.924 at 0.8, 0.9987 at 0.885). More rows per band move the S right and make it steeper; more bands move it left. The cocktail pair matches in bands 1, 4, 6 and 10. I could write all of it except where the steep-point formula comes from.
4. **QUESTIONS:**
   - "So '14 × 8 aims at 0.75' means: a pair at 0.75 is caught 77% of the time". If the half point is 0.685, why did FineWeb describe this as 0.75? Would 0.75 not need a curve centred at 0.75?
   - "P(candidate | J = s) = 1 − (1 − s^r)^b": this multiplies per-number probabilities, which assumes the 112 min-hashes are independent draws. What happens when they are not? (This is exactly the bug two sections later, but the link is never made.)
   - "The world's code pairs each page only with the first page stored in its bucket": can that miss a pair whose two pages both match the stored page but not each other? (The aside in section 6 says little changes.)
5. **MISCONCEPTION:** That "threshold 0.75" is a hard cut (the page names and corrects this). A second one the page invites: that the threshold is where the S crosses one half. It is not 0.75, and the reader is left unsure which number is "the" threshold.
6. **FOLLOW:** 4

---

## 5 Union-find clusters

1. **LOST AT:** None in the main line. Small stumble: "both were removed or kept as one group". The figure says the left page was kept and the other two removed, so "both removed or kept" reads oddly.
2. **UNEXPLAINED:** "with probability 0.237" for J = 0.610 (computable from the formula, but the S-curve gave 0.211 at 0.6, and a reader may think it is a different number). "shortening the path" in the code (path halving; fine). "Advanced, A2" (a pointer, fine).
3. **EXPLAIN BACK:** Candidate pairs overlap, so the stage groups pages linked by any chain of pairs into clusters. Union-find steps:
   1. Every page starts as its own root (parent[i] = i).
   2. For each candidate pair (i, j), follow parents up to each root.
   3. If the roots differ, point the larger root at the smaller.
   4. At the end, keep every page that is its own root and remove the others as "near duplicate of" their root.

   Stored per page: one parent index. The result does not depend on pair order; the lowest id stays. The 1,914 notices formed one cluster (doc id 324 kept, 1,913 removed). Overall there are 4,961 clusters, 22,982 pages and 18,021 removals. Chaining can join pages that are only 0.30 alike through a middle page.
4. **QUESTIONS:**
   - "each of the 1,914 copies ... needs only one matching band with any other copy to join the group, and every one did". With pairing only to the first page stored in each bucket, how sure is it that no copy was left out? Was this simply counted?
   - "The world's code keeps the lowest doc id ... arbitrary but repeatable". If the kept copy is the worst version (a truncated page), is the good one lost?
   - "A cluster can hold pages that are not alike at all": how many of the 18,021 removals are chain removals like this? (Section 6 answers in part.)
5. **MISCONCEPTION:** That every removed page is a near duplicate (J ≥ 0.75) of the page kept for it. The "near duplicate of its root" label suggests so, but the root can be 0.30 alike.
6. **FOLLOW:** 5

---

## Stage 6, run once on the pool

1. **LOST AT:** "A·x + B then stays under about 4P, "mod P" barely reorders it, and the 112 functions mostly pick the same shingle." (main line). The step from "barely reorders" to "the same shingle" (an increasing line keeps the order of x, so the minimum is always the shingle with the smallest x) is only in the closed aside. The main line also never says which of the two faults matters. The aside says the cut alone already fixes it (973 removed) and the large multipliers alone would too, but not why keeping the last 32 bits restores a random order. Section 3's "fresh 32-bit number" does not explain it either.
2. **UNEXPLAINED:** "203 MB for the pool": 226,419 × 112 × 8 bytes, that is 64-bit storage of 32-bit values, not said. "the world's 20-file test set" (not introduced in earlier summaries). "In our reconstruction" (it becomes clear only in the aside that the old code was lost). "datatrove" (aside, explained there). "21% of this draw's multipliers below 2^29" (aside).
3. **EXPLAIN BACK:** The stage's loop on the 226,419 pages:
   1. Shingle each page.
   2. Compute its 112 min-hashes, store the 112-number row and discard the shingles.
   3. Insert each page into 14 band dictionaries; a page whose band key already exists becomes a candidate with the page stored there.
   4. Join each candidate pair with union-find, lowest id as root.
   5. Remove every non-root page.

   Result: 208,398 kept and 18,021 removed (8.0% of pages, 4.9% of tokens, because removed pages are short). 1,913 of the removals are Cloudflare notices. A first version with small multipliers and no 32-bit cut made the 112 functions mostly one function. It removed 2,184 pages instead of 971 on a 20-file test set, and its signatures claimed 0.788 similarity where the truth was 0.335. I could not explain from the main line why the bug makes the functions pick the same shingle, or which of its two faults the cut repairs.
4. **QUESTIONS:**
   - "Its removals looked like duplicates at a glance, yet ... their true Jaccard was 0.335." How could pages at 0.335 look like duplicates? Were they same-template pages?
   - "most likely that pair; the old code is not kept": the aside says the cut alone fixes it. Is the lesson then that either fix suffices, and why does keeping 32 low bits re-scramble the order?
   - "Check a sample against the truth before trusting a stage." How large a sample, and against which truth (exact Jaccard of the removed page and its root)? This is the verification of section 6. Is that the intended link?
5. **MISCONCEPTION:** That the bug was a bad random seed or bad luck. It was a systematic loss of independence between the 112 functions, which makes the S-curve formula of section 4 false. The page does not connect the bug to that formula's assumption.
6. **FOLLOW:** 3

---

## 6 Candidate verification

1. **LOST AT:** None in the main line.
2. **UNEXPLAINED:** "distinct candidate pairs" (distinct from what? The same pair can be proposed by several bands; that can be inferred from "four times over" in section 4). "edit similarity" (aside, Lee et al.). "recall" (aside, RefinedWeb's quote; a known ML term). Missing: verification needs the shingles, which "Stage 6, run once" said are thrown away after signing. The page does not say they are recomputed from the text.
3. **EXPLAIN BACK:** LSH only proposes. Before a candidate pair joins two clusters, compute its exact Jaccard from the two pages' shingles and accept it only at or above a threshold. On the pool, the 14 bands proposed 35,728 distinct pairs: 14,129 at 0.8 or more, 17,447 below 0.75, 642 below 0.5. The many pairs between 0.6 and 0.75 are each caught 21 to 77% of the time. With no check 18,021 pages are removed; with a check at 0.5, 17,534; at 0.75, 10,232. The check at 0.75 would keep 1,906 of the 1,913 removed Cloudflare notices. It costs one exact Jaccard per candidate, 35,728 here.
4. **QUESTIONS:**
   - "Which is right is not decided by the counts." Then how is it decided? By training sparrow on each? (The next section trains without a check and with 28 × 4, but not with the check.)
   - "with a check at 0.75, 1,906 of the 1,913 removed notices would stay." The notices are junk, so is the check making the recipe worse here? Should the check's threshold be lower for short pages?
   - "before a candidate pair joins two clusters": checked pairs can still chain (A–B at 0.76, B–C at 0.76, A–C at 0.55). Does the check fix chaining, or only the unlucky pairs? (The Olmo 3 aside hints at checking inside clusters.)
5. **MISCONCEPTION:** That candidate verification is the correct way and FineWeb's no-check is a mistake. The page says it is not settled, but the numbers ("17,447 below the 0.75 target") make it look like an error.
6. **FOLLOW:** 4

---

## What stage 6 removed, and what sparrow gained

1. **LOST AT:** "Why so small (our own reasoning, extending FineWeb's argument, whose Figure 14 is about a 1-in-20,000 sample)." (main line). FineWeb's argument is never stated (only a hint in Sources), so "extending" it cannot be followed, and "a 1-in-20,000 sample" means nothing without it. Smaller stumble: "both seeds of each recipe on their own side": I guessed it means both seeds without stage 6 are worse than both seeds with it. And "The harsher 28 × 4 is 'cannot tell' too (C4 +0.007, 0.5 spreads)" does not say +0.007 against which recipe, or in which direction.
2. **UNEXPLAINED:** "Read in 160M" (the column; understood later from "sparrow reads 0.52 of its recipe"). "(4.4 on the pooled spread alone, too small to trust from two seeds)": the pooled spread is said to be too small to trust, but it is not stated. "FineWeb's argument", "Figure 14", "1-in-20,000 sample". "each page at most once" (assumes sampling without repeats within a partial epoch; never stated as how the trainer works).
3. **EXPLAIN BACK:** Three WET recipes were trained at a fixed 160M tokens, 2 seeds each:
   - without stage 6: 226,419 pages, 309.3M tokens, 52% read;
   - FineWeb's 14 × 8: 208,398 pages, 294.0M tokens, 54% read;
   - 28 × 4: 194,304 pages, 283.4M tokens, 56% read.

   A gap counts at 3 spreads or more, where the spread is the larger of the pooled seed spread and FineWeb's noise floor (0.0114 on C4). Every verdict is "cannot tell". The closest is C4, where the recipe without stage 6 is 0.025 worse (2.2 spreads). The reason offered: sparrow reads only about half of each recipe, so both pages of a near pair are read together only about 27% of the time, and near copies are 4.9% of tokens. The real gain is that the Cloudflare notice is read about 1,000 times without stage 6 and at most once with it, which lesson 5 suggests could make sparrow recite it. That was not tested, because the weights were not kept.
4. **QUESTIONS:**
   - "That is a reason for more seeds, not a result." Why were more seeds not run, if 2.2 spreads leans so clearly?
   - "These runs' weights were not kept, so we cannot test the notice". Why not keep them, or rerun one seed and test the notice's recitation directly, since that is the one gain the lesson predicts?
   - "Removing them changes little of what sparrow reads." Does that reverse when a model reads its recipe several times (several epochs), as at a large scale with a small dataset?
5. **MISCONCEPTION:** That near-duplicate removal does not matter for model quality. The page's message is narrower: not visible at this size, epoch fraction and measure set.
6. **FOLLOW:** 4

---

## 7 Global and per-crawl deduplication

1. **LOST AT:** "FineWeb2 (2025) deduplicates globally within each language, keeps each page's cluster size, and repeats pages in training by it (up to 10 times): rehydration." (main line). Why remove copies and then repeat the kept page is not answered in the main line. "Repeats pages by it" suggests that more copies means more repeats, while the aside says the weights come from removal rates (a U shape), not from size alone. Also in the main line: "add repetition back by quality". "Quality" as a score has not been taught (lesson 7 is next).
2. **UNEXPLAINED:** "by quality" (no quality score taught yet). "Nemotron-CC" (named, never introduced). "2013-48" (a crawl name; its form can be inferred from CC-MAIN-2024-30). "the 31B tokens kept trained a worse model than 171B tokens of the removed pages": trained at equal token budget? Not said. "weight 10 for the size removed least, 1 above the average rate" (aside; hard to parse).
3. **EXPLAIN BACK:** Global dedup runs stage 6 over all the data at once; per-crawl or per-file dedup runs it on each crawl or file separately and never compares across them. On the pool, file by file removes 3,696 pages and across the pool 18,021, because a crawl spreads a site's pages over many files. FineWeb deduplicated its 96 crawls together first (newest first) and removed up to 90% of old crawls' pages for little gain. In crawl 2013-48 the kept 31B tokens trained worse than the removed 171B, because what survives is what nobody copied. So FineWeb went per crawl. Later recipes (FineWeb2, Nemotron-CC, Olmo 3) go global again and repeat kept pages in training by cluster size or quality (rehydration). Which is better is disputed; the pool, one crawl, cannot test it.
4. **QUESTIONS:**
   - "repeats pages in training by it (up to 10 times)": if repetition is added back anyway, what has dedup bought? Only control over how many times each text is read?
   - "what survives a global pass is what nobody copied, often not the best". Why would uncopied pages be worse? Because copying signals that a page is worth copying?
   - "FineWeb then deduplicated each crawl alone." Then a page that appears in all 96 crawls is still in FineWeb 96 times. Is that not the repetition that dedup was meant to remove?
5. **MISCONCEPTION:** That global dedup is always better because it removes more. The FineWeb 2013-48 result is the counterexample, but a newcomer may skim past it, given the per-file numbers just before (a wider net catches more).
6. **FOLLOW:** 4

---

## What near-duplicate detection cannot see, and the summary

1. **LOST AT:** None.
2. **UNEXPLAINED:** "Advanced A4" (a pointer). "embedding ... nearest neighbours" is known to this reader. The summary's New terms include "global, per-crawl and per-file" and "rehydration", which were defined. The summary table and numbers match the sections.
3. **EXPLAIN BACK:** Shingle-based detection cannot see paraphrases: same meaning in different words gives J near 0. Semantic dedup compares page embeddings and nearest neighbours instead; it costs far more and its removals are harder to check. The summary lists the seven ideas with their pool numbers, and stage 6's in, removed and kept counts in pages and tokens. sparrow could not tell any recipe apart. The next question is whether the page that stays is worth training on: lesson 7, quality classifiers.
4. **QUESTIONS:**
   - "removes pages for reasons that are harder to check." Harder how? Is there no equivalent of exact Jaccard to verify a semantic pair?
   - "one of the 1,914 Cloudflare notices is still in the recipe." Would a quality classifier remove it, or does it need a rule?
5. **MISCONCEPTION:** That semantic dedup is just a better version of MinHash and should replace it.
6. **FOLLOW:** 5

---

## The three places most likely to make a newcomer give up

1. **The hash-function bug, split across section 3 and "Stage 6, run once".** Section 3 says "the last 32 bits are kept so each value is a fresh 32-bit number (section 5's bug shows why)". The bug is not in section 5, "fresh" is never defined, and the bug paragraph's key step (an increasing A·x + B keeps x's order, so every function picks the same shingle) is only in a closed aside. That aside then says the 32-bit cut alone fixes it, without saying why. A reader ends up not knowing what each of the two code details protects.
2. **Which number is "the threshold" in section 4.** (1/b)^(1/r) = 0.719 appears without derivation, followed by 0.708, 0.685 and FineWeb's 0.75, in one paragraph. "Aims at 0.75" for a curve whose half point is 0.685 is left unexplained.
3. **The sparrow verdict paragraph.** "2.2 spreads at the noise floor (4.4 on the pooled spread alone, too small to trust from two seeds)", "both seeds of each recipe on their own side", "C4 +0.007" with no reference recipe or direction, then "extending FineWeb's argument, whose Figure 14 is about a 1-in-20,000 sample" with the argument never stated. Each item is small, but together they make the result paragraph hard to parse.

## The single change that would help most

In section 4, state in one main-line sentence that the S-curve formula assumes the 112 min-hashes are independent draws (each agrees with probability s, regardless of the others). Then, in "Stage 6, run once", rewrite the bug paragraph around that assumption, in the main line: "With small multipliers and no cut, A·x + B only grows with x, so every function's smallest value falls on the same shingle (the one with the smallest x). The 112 min-hashes are then mostly one min-hash repeated, the independence the S-curve needs is gone, one lucky agreement fills whole bands, and pairs at 0.335 become candidates." Say in one clause why the 32-bit cut (or multipliers up to P) restores a random order, and fix section 3's reference ("section 5's bug" becomes "the bug in 'Stage 6, run once on the pool'"). This turns the lesson's most confusing passage into a direct check of the theory it just taught.
