# Cold read, lesson 6 (text_v5): Near duplicates, MinHash and LSH

Reader: ML engineer, knows only lessons 0 to 5's summaries about data curation.

---

## Opening: Two pages, one date apart

1. LOST AT: None (main line). Every term (WARC, recipe, WET, SHA-1 fingerprint, stage 5) is recalled in a clause.
2. UNEXPLAINED: "Cloudflare" (what the notice looks like and why one notice is on 1,914 pages is described only briefly: "hides e-mail addresses on the sites it serves"); "112 numbers per page" (forward reference, flagged as something to come, acceptable).
3. EXPLAIN BACK: Stage 5 removes a page only if its normalised text has exactly the same SHA-1 fingerprint as an earlier page; 235,787 pages enter and 226,419 leave. Two cocktail-blog pages of 119 words that differ only in a date line have completely different fingerprints, so both survive. 1,914 Cloudflare notices differing only in site name and address also all survive. The lesson asks how to find pages that are almost the same without comparing every pair.
4. QUESTIONS:
   - "change one character and the whole fingerprint changes, so stage 5 kept both." Is keeping both actually harmful for training, or only wasteful? (Answered much later, in the sparrow section.)
   - "1,914 copies of one notice from Cloudflare": these are junk; why did lesson 4's rules not remove them?
5. MISCONCEPTION: That near-duplicate detection is a softer hash (a fingerprint that changes little when the text changes little).
6. FOLLOW: 5

---

## 1 Shingles

1. LOST AT: None (main line).
2. UNEXPLAINED: "max(1, ...)" in the code (a page under 5 words gives one shingle; not said); "NeMo Curator" (aside, named only).
3. EXPLAIN BACK: A page is lower-cased, its punctuation removed, split into words, and every run of 5 consecutive words (a word 5-gram, a shingle) is put into a set, each kept once. A page of n words gives n - 5 + 1 shingles (119 words: 115). A changed run of m words touches m + 5 - 1 windows (the 3-word date: 7), so the cocktail pair shares 108 of each page's 115. Shingles cross line ends; 5 is FineWeb's choice, Gopher used 13.
4. QUESTIONS:
   - "lower-casing it and removing punctuation": is this the same normalisation as lesson 5's (which lower-cased and merged spaces but did not remove punctuation)? Why the difference?
   - "each run kept once": a page that repeats one paragraph many times loses that repetition; does that matter for what counts as a near duplicate?
   - "A choice, made together with how much overlap counts as 'almost the same' (section 2), not a law." Was 5 measured to work better, or just inherited?
5. MISCONCEPTION: That shingles are sentences or lines (the page names and corrects this in an aside).
6. FOLLOW: 5

---

## 2 Jaccard similarity

1. LOST AT: None (main line).
2. UNEXPLAINED: None of substance.
3. EXPLAIN BACK: J(A, B) = |A ∩ B| / |A ∪ B|: shared shingles over all distinct shingles of the two pages, from 0 to 1. For the cocktail pair the intersection is 108 and the union 108 + 7 + 7 = 122, so J = 0.885; two Cloudflare notices of 62 shingles sharing 47 give 47 / 77 = 0.610. A near duplicate is a pair with J above a chosen threshold; FineWeb targets J >= 0.75. One changed word costs 5 shingles on each side.
4. QUESTIONS:
   - "the two Cloudflare notices are not, though a reader would call them the same notice." So the threshold misses exactly the junk that motivated the lesson; is 0.75 then the wrong threshold, or is J the wrong measure for short pages?
   - "FineWeb aims at pages 'at least 75% similar'": why 0.75; was it tuned on training results?
   - Short pages are penalised more by the same edit (15 of 62); should the threshold depend on length?
5. MISCONCEPTION: That J measures the share of words in common (it is of 5-word windows, so one word changed costs 5 shingles).
6. FOLLOW: 5

---

## Why not compare every pair?

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: 226,419 pages make n(n - 1)/2 = 25.6 billion pairs; at about 50 microseconds per exact Jaccard (917 shingles a page on average) that is about 15 days on one core, and a billion pages give about 5 × 10^17 pairs. Two things are needed: a fixed-size summary from which J can be read, and a way to meet only likely pairs.
4. QUESTIONS:
   - "nearly every pair shares nothing": could a cheap prefilter (same host, similar length) cut the pairs enough instead?
   - "about 15 days on one core": with many cores this is parallel; is it the billion-page case that makes it impossible?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

---

## 3 MinHash signature

1. LOST AT: Main line: "Real code must not keep that order: A is drawn up to P, so A·x passes 2^64 and wraps (a number that does not fit in 64 bits loses its top part), and only the last 32 bits are kept, which scrambles the order." Two sentences earlier the page says lines (A·x + B) mod P "behave like independent random hashes for this purpose (the Carter and Wegman family)"; the tiny example then shows such a line keeps the order of x, and this sentence says real code must break it with a 64-bit wrap and a 32-bit cut. The reader cannot tell whether the formula works as stated or only with these two extra tricks, and why "keeping the order" is harmful is not said here (only "The bug below shows what goes wrong"). Also unclear: is the large A alone (true mod P arithmetic would pass P on almost every step) enough, or is the cut needed too?
2. UNEXPLAINED: "Carter and Wegman family" (named, not explained); "xxh32" (glossed as a fixed 32-bit hash, enough); "bottom-k" (named only to exclude it, fine); "datasketch" (code aside, not explained); "uint64", "np.outer" (code aside, fine for a PyTorch user); "rank correlation" is not here but the cut's effect is asserted without a measure here; "64 bits a number" in the at-scale aside while the code keeps 32-bit values (why 64 bits stored?).
3. EXPLAIN BACK: The MinHash signature of a page is k = 112 numbers. Loop: (1) shingle the page; (2) for each shingle compute x = xxh32(shingle); (3) for each of the 112 functions t compute (A_t·x + B_t) mod P, keep the last 32 bits, and store only the smallest value over the page's shingles; (4) the 112 minimums are stored, the shingles discarded. One min-hash of two pages agrees exactly when the smallest-numbered shingle of their union is shared, which happens with probability J; so the share of the 112 that agree estimates J (cocktail pair: 99/112 = 0.884 against 0.885), with spread √(J(1 - J)/k), about 0.03. I could not write from the page why the order of x must be scrambled, i.e. what fails if a function keeps it (deferred to the bug section).
4. QUESTIONS:
   - "behave like independent random hashes for this purpose (the Carter and Wegman family)": if they do, why are the wrap and the 32-bit cut needed? If they do not, why cite the family?
   - "Halving the spread takes four times as many hash functions." Is 0.03 accurate enough? Why did FineWeb choose 112 and not 256?
   - "two pages are now compared in 112 steps instead of hundreds of shingles": but we still do not want to compare all pairs, so what does the signature buy on its own? (Answered in section 4.)
5. MISCONCEPTION: That MinHash computes J exactly (the aside corrects it); second, that the "line mod P" is the essential idea, rather than "any random order of shingles".
6. FOLLOW: 4 (the toy and the rule are fully clear; the code paragraph on order and wrapping loses the reader).

---

## 4 LSH banding

1. LOST AT: Main line: "The threshold of FineWeb's 14 × 8 is 0.75 in this sense: a pair at 0.75 becomes a candidate 77% of the time." "In this sense" is not a definition: the reader does not know what property of the curve makes 0.75 its threshold, and the aside then gives 0.685 (one half), 0.708 (steepest) and 0.719 (quick estimate), none of them 0.75. So what is a setting's threshold?
2. UNEXPLAINED: "threshold" of a band setting (see above); "Rows sharpen, bands widen" ("widen" means move left, not obvious); "edit similarity" (in section 6's aside, but Lee et al. is introduced here); "64 other hash functions ... 32 bands of 2" (how the measured pairs were found; sources only).
3. EXPLAIN BACK: Cut the 112-number signature into b = 14 bands of r = 8. Loop: for each band, keep a dictionary from the band's 8 numbers to the first page stored with them; for each page, look up its band; if present, (page, stored page) is a candidate pair, else store the page. 14 lookups per page, no pair comparisons. Treating min-hashes as independent, a pair with J = s becomes a candidate with probability 1 - (1 - s^r)^b: 0.9987 at 0.885, 0.924 at 0.8, 0.772 at 0.75, 0.211 at 0.6, 0.053 at 0.5; measured on the pool it matches within 0.02. More rows move the S-curve right and make it steeper; more bands move it left.
4. QUESTIONS:
   - "This S-curve is what 'threshold 0.75' means in practice.": how did FineWeb pick 14 × 8 for 0.75 when its steep part is near 0.71? Is the target "77% at 0.75", or something else?
   - "The world's code pairs each page only with the first page stored in its bucket": does this lose pairs? (Deferred to section 6.)
   - "a pair at 0.8 is missed 7.6% of the time": could we just add bands to catch them, and what does that cost?
5. MISCONCEPTION: That "threshold 0.75" is a sharp cut (the page names and corrects it).
6. FOLLOW: 4

---

## 5 Union-find clusters

1. LOST AT: None (main line).
2. UNEXPLAINED: "shortening the path" in the code comment (aside; not needed); "Advanced, A2" (pointer only).
3. EXPLAIN BACK: Candidate pairs are joined into clusters (connected components). Loop: (1) every page starts as its own root (parent = itself); (2) for each candidate pair (i, j), follow parents to each root; (3) if the roots differ, point the larger root at the smaller, so the cluster is named by the lowest id; (4) at the end, a page that is its own root is kept, every other page removed as "near duplicate of" its root. Clusters make the result independent of pair order. All 1,914 Cloudflare notices formed one cluster although each pair is a candidate only 23.7% of the time; chaining can join pages only 0.30 alike through a middle page.
4. QUESTIONS:
   - "each of the 1,914 copies needs only one matching band with any other copy to join, and every one did": what is the chance that one copy fails to match any of 1,913 others? (Not computed; inferable.)
   - "None of them chooses the best copy by content.": why not, when quality is the point?
   - "unlucky draws, chances 4.9% and 0.2%": over 25.6 billion pairs, how many such unlucky pairs are expected, and how big can a chain grow?
5. MISCONCEPTION: That every removed page is similar to the page kept for it (chaining breaks this).
6. FOLLOW: 5

---

## Stage 6, run once on the pool

1. LOST AT: None.
2. UNEXPLAINED: None.
3. EXPLAIN BACK: Shingle, sign (112 numbers per page, 203 MB for the pool, shingles dropped), band (14 dictionaries), cluster (union-find, lower id root), remove non-roots. On 226,419 pages it keeps 208,398 and removes 18,021 (8.0%), 15.3M of 309.3M tokens (4.9%); the 1,913 extra Cloudflare notices are 11% of removals.
4. QUESTIONS:
   - "removed pages are shorter than average": why are near copies short (templated notices, product pages)?
   - How long did the whole run take?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

---

## The bug: hash functions that were not independent

1. LOST AT: Main line: "The world's first version drew its 112 multipliers A (and offsets B) below 2^31 and did not keep only the last 32 bits (most likely that pair; a reconstruction with both faults matches the world's notes exactly)." The reader cannot tell whether the page knows what the first code did ("most likely") and what "the world's notes" are; the explanation is in a closed aside. Second stop: "it stays below 2^63 + 2^31 (at most 3.92P)": 2^63 is about 4P, so the reader cannot see where 3.92 comes from (presumably the largest A actually drawn).
2. UNEXPLAINED: "the world's notes"; "3.92P"; "competes on equal terms with each stretch start" (asserted, not argued); "rank correlation" (a term an ML engineer may know, but the 0.41 is not tied to a figure in the main line); "104 with the fixed code" (why not 112: repeated minimums by chance not explained).
3. EXPLAIN BACK: With A below 2^31 and no 32-bit cut, A·x + B never wraps 64 bits and passes P at most three times, so after mod P the shingles sorted by x form at most four rising stretches; each function's minimum is the smallest x or a stretch start. The smallest x wins about (1 + 1/2 + 1/3 + 1/4)/4 ≈ 52% of the functions, so a page has about 52 distinct minimums instead of about 104, and two pages sharing their smallest-x shingle agree on about half of every band at once, which breaks the S-curve. On the 20-file test set the buggy code removed 2,184 pages against 971 (removed pages' true J 0.335 on average); keeping the last 32 bits alone fixes it (973).
4. QUESTIONS:
   - "The fix. Keeping only the last 32 bits scrambles the order": why does taking the low 32 bits of a value scramble an order that mod P kept? (The aside says it equals (A·x + B + k) mod 2^32; the main line gives no reason.)
   - Would drawing A up to P without the cut have been enough? Section 3 implies both are needed; this section says the cut alone suffices.
   - "Check a sample of removals against exact Jaccard (section 6) before trusting a stage.": would section 6's check have caught this bug automatically?
5. MISCONCEPTION: That the bug was in the mod P formula itself (Carter-Wegman), rather than in drawing small multipliers without a final scramble; or that "independent" means only "different A for each function".
6. FOLLOW: 3

---

## 6 Candidate verification

1. LOST AT: None (main line).
2. UNEXPLAINED: "edit similarity" (aside, named only).
3. EXPLAIN BACK: Before a candidate pair joins two clusters, recompute both pages' shingles from their text, compute exact J, and accept only at or above a threshold; LSH proposes, the check decides. Of 35,728 candidate pairs on the pool, 14,129 are at 0.8 or above, 17,447 below 0.75 and 642 below 0.5: pairs at 0.6 to 0.75 are caught rarely but are many. A check at 0.5 removes 17,534 pages (vs 18,021), at 0.75 10,232 (43% fewer), and would keep 1,906 of the 1,913 Cloudflare notices. A check can only remove candidates, never add missed pairs; costs one exact Jaccard per candidate.
4. QUESTIONS:
   - "a candidate joins only at exact J ≥ 0.75": does the check stop chaining? A chain of pairs each above 0.75 can still join pages far below 0.75.
   - "FineWeb and RefinedWeb do not check, and RefinedWeb says why: its 'main concern is improving recall'.": if recall is the concern, why not lower the band threshold and then check?
   - "a recipe choice, not settled by counts": settled by what, then? (The next section's training runs do not test the checked recipe.)
5. MISCONCEPTION: That verification makes the stage find every pair above 0.75 (it cannot recover pairs LSH missed; the page says so).
6. FOLLOW: 5

---

## What stage 6 removed, and what sparrow gained

1. LOST AT: Main line, mildly: "Each measure, without stage 6 against 14 × 8 (gap; spread used; spreads): C4 bits per byte +0.025 ..., HellaSwag −0.2 (0.5; 0.3), ... SciQ −3.1 (2.2; 1.4)". The sign convention is not stated: for bits per byte + means worse without stage 6, for accuracy − means worse; a reader must work this out. HellaSwag's "−0.2 (0.5; 0.3)" also does not divide to 0.3 as printed (rounding not said).
2. UNEXPLAINED: the sign convention of the gaps; why the spread used for HellaSwag (0.5 points) is far above its noise floor (0.15 points) while C4's is at the floor; "card 1" (sources only).
3. EXPLAIN BACK: sparrow (60M weights, 160M tokens, two seeds) was trained on three recipes: without stage 6 (309.3M tokens, 52% read), with FineWeb's 14 × 8 (294.0M, 54%), and an aggressive 28 × 4 (283.4M, 56%). A gap counts only at 3 or more spreads, using the larger of the pooled seed spread and FineWeb's noise floor. Every verdict is "cannot tell"; closest, C4 bits per byte is 0.025 worse without stage 6 (2.2 spreads at the floor, 4.4 on the pooled spread alone). The page's reason: reading 52% of a recipe once, both pages of a near pair are read only about 27% of the time and near copies are 4.9% of the tokens; the exception is the Cloudflare notice, read about 1,000 times without stage 6, which lesson 5's result suggests may be recited, though these measures cannot see it.
4. QUESTIONS:
   - "These runs' weights were not kept, so we cannot test it": why not rerun one seed and measure recitation of the notice, since it is the stage's claimed benefit?
   - "We predicted an effect too small to see": then why not train at a size or epoch count where repetition shows (e.g. several epochs), as the lesson's argument depends on epochs?
   - Why was the verified recipe (check at 0.75), the lesson's open recipe choice, not trained?
5. MISCONCEPTION: That near-duplicate removal does not matter (the page argues it matters at scale and for heavily repeated texts, not at this sample size).
6. FOLLOW: 4

---

## 7 Global and per-crawl deduplication

1. LOST AT: Main line: "FineWeb2's reason is FineWeb's warning that more dedup 'artificially' upsamples unique, low-quality pages; it keeps the cluster sizes so it can 'selectively upsample' instead". "Upsample" is not defined, and how removing copies can upsample unique pages (their share of the recipe rises) is not explained. The next sentence reuses "removed" for a different filter ("the share of pages its own quality filters later remove ... sizes removed more than the overall rate once"), so the reader loses which removal is meant.
2. UNEXPLAINED: "upsample", "selectively upsample"; "interpolated" weights (how exactly); "the overall rate"; "U shape" (no figure in the main line); "Nemotron-CC ... repeat pages by a quality score" (forward reference to lesson 7).
3. EXPLAIN BACK: Global dedup runs stage 6 over all data at once; per-crawl (or per-file) dedup runs it separately on each crawl (file) and never compares across. On the pool, per-file removes 3,696 pages against 18,021 globally. FineWeb found that a global pass over 96 crawls removed up to 90% of the oldest crawls, and in one crawl the 31B kept tokens trained worse than 171B from the removed pages, so it deduplicated per crawl. FineWeb2 deduplicates globally per language, records each kept page's cluster size, and repeats pages in training up to 10 times by cluster size (rehydration), the weight set from how often its quality filters remove pages of that cluster size. I could not write precisely how a cluster size's weight is computed.
4. QUESTIONS:
   - "what survives a global pass is what nobody copied, often not the best.": why would copied pages be better (popular, high quality pages get reposted)? Stated without reason.
   - "Why remove, then repeat?": if pages are repeated up to 10 times, why not keep the copies in the first place? The answer (choose the repetition instead of inheriting the crawl's copy counts) sits in "our reading" in parentheses.
   - "Which is better is still disputed.": what evidence would settle it?
5. MISCONCEPTION: That global dedup is always better because it removes more; or that rehydration puts the removed copies back.
6. FOLLOW: 3

---

## What near-duplicate detection cannot see, and what comes next

1. LOST AT: None.
2. UNEXPLAINED: "page embeddings and nearest neighbours" (an ML engineer knows these).
3. EXPLAIN BACK: Paraphrases share almost no 5-word shingles, so J is near 0 and stage 6 keeps both; finding them needs semantic deduplication with embeddings and nearest neighbours, costlier and harder to check (Advanced A4). The summary lists the seven ideas and the pool's numbers; stage 6 does not judge whether the kept page is worth training on (lesson 7).
4. QUESTIONS:
   - "It is far costlier, and its removals are harder to check.": how much costlier, and is it used in real recipes?
5. MISCONCEPTION: That stage 6 also removes pages with the same content in different words.
6. FOLLOW: 5

---

## End

Three places most likely to make a newcomer give up:

1. Section 3, the paragraph from "The code makes 112 hash functions from one formula" to "which scrambles the order": it says Carter-Wegman lines behave like random hashes, then shows a line mod P keeps the order of x, then says real code needs a 64-bit wrap and a 32-bit cut, without saying here why keeping the order is harmful. The core idea of the section (one min-hash agrees with probability J) is clear; this implementation detail is where the reader stalls.
2. The bug section: the hedged opening ("most likely that pair"), the unexplained 3.92P, and the "competes on equal terms" step of the 52% argument; plus the apparent tension with section 3 about whether large A or the cut is the fix.
3. Section 7's FineWeb2 paragraph: "upsample" undefined, the "remove, then repeat" reason given only as a quote and "our reading", and "removed" reused for the quality filters' removals.

The single change that would help most: move the line-mod-P mechanics (the tiny example, the wrap and the 32-bit cut) out of section 3's main line into the bug section, and open the bug section with the consequence first ("if a hash function keeps the order of x, many of the 112 functions pick the same shingle, their agreements stop being independent, and the S-curve fails"), then the mechanism. Section 3's main line would then need only: "each function gives every shingle a number in a random order; the code makes 112 such functions from one formula (code aside)".
