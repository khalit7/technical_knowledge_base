# Cold read, lesson 6 (text_v6): Near duplicates, MinHash and LSH

Reader: ML engineer, knows only lessons 0 to 5 as summarised. Main line judged first, asides second.

---

## Opening: Two pages, one date apart

1. LOST AT: None (main line). A small pause at "1,914 copies of one notice from Cloudflare, which hides e-mail addresses on the sites it serves": what the notice says to a reader is only clear later (figure in section 2), but nothing has to be looked up.
2. UNEXPLAINED: none that blocks. "stage 6" is not named in the opening (only "the stage" later); the lesson 5 summary had told me the next stage is near-duplicate removal, so I can guess.
3. EXPLAIN BACK: Stage 5 removes exact copies by hashing each normalised page (SHA-1, a 40-character fingerprint) and keeping the first of equal fingerprints; 235,787 pages go in and 226,419 come out on WET text. Changing one character changes the whole fingerprint, so two blog pages identical except for a date line both survive, and so do 1,914 Cloudflare notices that differ only by site and address. The lesson asks how to find pages that are almost the same without comparing every pair, and promises a measure of alikeness, 112 numbers per page, settings, a run on the pool and a sparrow result.
4. QUESTIONS:
   - "How do we find pages that are almost the same, here and among the billions of a real crawl, without comparing every pair?" What does "almost" mean: share of words, share of characters, same meaning?
   - "each copy names a different site and address, so stage 5 kept all 1,914": is a notice repeated 1,914 times actually harmful to the model, or just wasteful?
5. MISCONCEPTION: that "near duplicate" will mean "same meaning" (a paraphrase), not "mostly the same words"; corrected only in the last section.
6. FOLLOW: 5

## 1. Shingles

1. LOST AT: None (main line or asides).
2. UNEXPLAINED: in the code, `max(1, len(words) - 5 + 1)` (a page shorter than 5 words gets one shingle) is not said; "NeMo Curator" (aside) only as "NVIDIA's"; harmless.
3. EXPLAIN BACK: A page is lower-cased, its punctuation removed, split into words, and every run of 5 consecutive words is a shingle; the shingles form a set, so a run repeated on the page counts once. A page of n words has n - 5 + 1 shingles (119 words give 115). A changed run of w words touches w + 5 - 1 windows, so the 3-word date changes 7 shingles and 108 stay shared. 5 words is a middle ground: 2 words are shared by unrelated pages, long runs make scattered edits look unrelated (aside).
4. QUESTIONS:
   - "each run kept once": a page that repeats its menu three times then looks the same as one that has it once; is that intended?
   - "Lower-cased and without punctuation": numbers stay as words ("16", "2017"); does that make pages that differ only by prices or dates look less alike than a reader would say?
   - "A choice, made together with how much overlap counts as 'almost the same' (section 2), not a law." (aside) How does one decide, by training runs or by looking at pairs?
5. MISCONCEPTION: that a shingle is a line or sentence (the aside corrects it, but it is closed).
6. FOLLOW: 5

## 2. Jaccard similarity

1. LOST AT: None. The Cloudflare union "62 + 62 - 47" uses |A ∪ B| = |A| + |B| - |A ∩ B|, not stated, but derivable from the first worked pair.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: J(A, B) is the number of shared shingles divided by the number of distinct shingles in either page, from 0 to 1. For the cocktail pair the shared shingles are 108 and the union is 108 + 7 + 7 = 122, so J = 0.885; two Cloudflare notices of 62 shingles sharing 47 give 47 / 77 = 0.610. A near duplicate is a pair with J above a chosen threshold; FineWeb aims at 0.75, so the cocktail pair counts and two Cloudflare notices do not, although a reader would call them the same. One changed word in a 100-word page costs 5 shingles on each side (J = 0.901).
4. QUESTIONS:
   - "FineWeb aims at pages 'at least 75% similar', J ≥ 0.75." Why 0.75? Was it tested, or chosen by eye?
   - "the two Cloudflare notices are not, though a reader would call them the same notice." Short pages lose J fast per changed word; is Jaccard then the wrong measure for short pages, and does anyone scale the threshold by length?
   - "J(A, B) = |A ∩ B| / |A ∪ B|": a short page copied whole inside a long one gets a low J; is that ever treated as a duplicate?
5. MISCONCEPTION: that J is the share of words in common (so one changed word in 100 would give 0.99), rather than the share of 5-word windows.
6. FOLLOW: 5

## Why not compare every pair?

1. LOST AT: None.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: The 226,419 pages make n(n - 1)/2 = 25.6 billion pairs; at about 50 microseconds per exact Jaccard (917 shingles a page on average) that is about 15 days on one core, and a billion-page crawl has about 5 × 10^17 pairs, almost all sharing nothing. Two things are needed: a fixed-size summary of each page from which J can be read, and a way to meet only likely pairs.
4. QUESTIONS:
   - "that is about 15 days on one core": 15 days on one core is a few hours on 100 cores; the decisive number is the billion-page case, which the page leaves as a pair count (it is roughly 800,000 core-years). Why not say it?
   - "And nearly every pair shares nothing." Then why not index pages by shingle (a dictionary from shingle to pages) and compare only pages sharing one? Is that what LSH replaces, and why is it not enough?
5. MISCONCEPTION: that the problem is only a compute budget that more machines would solve.
6. FOLLOW: 5

## 3. MinHash signature

1. LOST AT: Main line: None. Aside "How the 112 functions are made, and the code": "strictly, a line mod P is only pairwise independent (the Carter and Wegman family), not min-wise": "pairwise independent" and "min-wise" are not explained; also "datasketch" and "which scrambles any order left over from x" (which order? only clear after the bug section).
2. UNEXPLAINED: "bottom-k" (named, not explained; harmless); in asides: "xxh32", "pairwise independent", "min-wise", "Carter and Wegman family", "datasketch", "order left over from x". The 896 bytes "at 64 bits a number" against values cut to 32 bits by `& 0xFFFFFFFF` (and 203 MB for the pool later, i.e. 8 bytes a value) is not reconciled.
3. EXPLAIN BACK: The quantity: for one hash function, each shingle of a page gets a random-looking number and the page's min-hash is the smallest; the signature is the 112 min-hashes from 112 different functions, whatever the page's length. Two pages' min-hashes under one function are equal exactly when the smallest-numbered shingle of their union is a shared one; each union shingle is equally likely to be that one, so they agree with probability J (toy: 3/5, 72 of 120 orders). The share of the 112 positions that agree estimates J (cocktail pair 99/112 = 0.884 against 0.885), with spread √(J(1 - J)/k), about 0.03 here. As a loop (from the aside): for each page, hash each shingle once to a 32-bit x (xxh32); for each function t compute ((A_t·x + B_t) mod P), keep the last 32 bits, take the minimum over the page's shingles; store the 112 minimums as one row; the shingles are then dropped (stated only in the stage-6 aside). I could write all of this, but the "store, discard" part needed a later aside.
4. QUESTIONS:
   - "k = 112 numbers per page in FineWeb's setting": why 112? The spread aside answers "more functions, less wobble", and section 4 shows 112 = 14 × 8, but the choice is not justified here.
   - "Only the last 32 bits of each value are kept" (aside): with 917 shingles a page and 32-bit values, how often do two different shingles get the same number, and does that bias the estimate?
   - "At 64 bits a number, 112 numbers are 896 bytes a page" (aside): if only 32 bits are kept, why store 64?
5. MISCONCEPTION: that the 112 numbers can be compared as sets (any shared number counts) rather than position by position, function by function; the main line says "99 of the 112 agree" without stressing that agreement is per position.
6. FOLLOW: 5 (main line); the code aside alone would be 3.

## 4. LSH banding

1. LOST AT: Main line: "FineWeb chose 14 bands of 8 to aim at 0.75: pairs above it should almost always become candidates and pairs well below it almost never." The next sentences say a pair at 0.75 is caught only 77% of the time and one at 0.6 21% of the time, and the aside puts the curve's middle at 0.685. So in what sense does 14 × 8 "aim at" 0.75? The intended reason (centre the curve below the target so that pairs above it are mostly caught) is not stated; I have to guess it.
2. UNEXPLAINED: "locality-sensitive hashing" (only expanded, never said why it is called that); "bands widen" in "Rows sharpen, bands widen" ("widen" the net? the curve?); "the first page stored in its bucket" consequence deferred to section 6.
3. EXPLAIN BACK: The quantity: under independence, one min-hash agrees with probability s, a band of r = 8 agrees fully with s^8, all b = 14 bands fail with (1 - s^8)^14, so P(candidate) = 1 - (1 - s^8)^14: 0.9987 at 0.885, 0.924 at 0.8, 0.772 at 0.75, 0.211 at 0.6, 0.053 at 0.5; more rows per band move the S right and steepen it, more bands move it left, and its steep part is near (1/b)^(1/r). The loop: (1) for band 1 to 14, start an empty dictionary; (2) for each page, take that band's 8 numbers as a key; (3) if the key is already stored, the page and the stored page are a candidate pair; (4) otherwise store the key with this page's index; (5) after the band, the dictionary is dropped. Stored per band: one key and one page index per distinct band value; no pair is compared. The cocktail pair is a candidate four times over (bands 1, 4, 6, 10). I could write this, but I could not write how FineWeb got from "target 0.75" to "14 × 8".
4. QUESTIONS:
   - "This S-curve is what 'threshold 0.75' means in practice." If the curve is half way at 0.685, is the real threshold 0.69, and why not pick b and r that put the middle at 0.75?
   - "The world's code pairs each page only with the first page stored in its bucket, not with every page there": does that lose pairs? (answered in a section 6 aside; fine, but a reader wonders here.)
   - "so 14 lookups a page": at a billion pages, 14 dictionaries of a billion keys do not fit in memory; how is this done at scale?
5. MISCONCEPTION: that a pair becomes a candidate when its estimated J (share of the 112 agreeing) is at least 0.75; in fact the pair needs one band fully equal, and the estimate is never computed.
6. FOLLOW: 4

## 5. Union-find clusters

1. LOST AT: None in the main line. Small pause: "Two notices (J = 0.610) become a candidate pair with probability 0.237" against section 4's 0.211 at 0.6 (it is the formula at 0.61, but the reader has to work that out).
2. UNEXPLAINED: in the code aside, `parent[i] = parent[parent[i]]` ("shortening the path": why it is allowed and what it buys is not said; optional).
3. EXPLAIN BACK: A cluster is a set of pages linked by a chain of candidate pairs; the stage keeps one page per cluster. Loop: (1) every page starts as its own root (parent[i] = i, one integer stored per page); (2) for each candidate pair (i, j) as the bands produce it, follow parents up from i and from j to their roots; (3) if the roots differ, point the larger root at the smaller, merging the clusters under the lower id; (4) at the end, each page that is its own root is kept, every other page is removed as "near duplicate of" its root. Clusters make the result independent of pair order. All 1,914 notices end in one cluster (each needs only one matching band with any copy), doc 324 kept. Chaining can put two pages at J = 0.30 in one cluster through a middle page.
4. QUESTIONS:
   - "Which copy stays is a choice the stage makes for you." (aside) If the lowest id is a truncated or worse copy, is the better one thrown away? Has anyone measured choosing by content?
   - "Cluster sizes on the pool: most are pairs, a few are huge": how far can chaining go in a huge cluster; are pages in it mostly unlike the kept one?
   - "each of the 1,914 copies needs only one matching band with any other copy to join": with the code pairing only with the first page of a bucket, does that still hold? (It does, since both sit in that bucket, but the reader has to reason it out.)
5. MISCONCEPTION: that every removed page is a near duplicate of the page kept for it, as the removal reason says; chaining shows it need not be.
6. FOLLOW: 5

## Stage 6, run once on the pool

1. LOST AT: None.
2. UNEXPLAINED: "run_global.py" (a file name, fine); "203 MB" implies 8 bytes a value although values are 32-bit (see section 3).
3. EXPLAIN BACK: The five steps (in a closed aside): shingle each page, sign it with 112 min-hashes and drop the shingles, band with 14 dictionaries to make candidate pairs, join pairs with union-find (lower id as root), remove every non-root page. On the pool: 226,419 in, 208,398 kept, 18,021 removed (8.0% of pages, 4.9% of tokens, so removed pages are shorter than average); the extra Cloudflare notices are 11% of the removals.
4. QUESTIONS:
   - "removed pages are shorter than average": why are near copies short (templates, notices)? What are the other 16,000 removals like?
   - The whole algorithm sits in a closed aside here; a reader who skipped it has the pieces but not the order in one place.
5. MISCONCEPTION: that 8% of the data was removed; by tokens it is 4.9%.
6. FOLLOW: 5

## The bug: hash functions that were not independent

1. LOST AT: Main line: "In our reconstruction of the first code, its removed pages' signatures claimed 0.788 on average against a true 0.335": "reconstruction" is not explained in the main line (that the first code is lost is only in an aside), nor is what the first version did wrong ("made its 112 hash functions badly (details in the box below)"). Aside "Why did the first hash functions agree": "on average over pages the smallest x competes on equal terms with each stretch start, so it wins about 1, 1/2, 1/3 or 1/4 of the time": "on equal terms" is asserted, not shown.
2. UNEXPLAINED: "the world's 20-file test set" (new name; lesson 3's 20 WARC files, presumably); "rank correlation" (aside); in the main line, the link from "agreed on half of every band" to "the S-curve no longer held" (a band then needs only about 4 more equal values, so low-J pairs match whole bands) is left to the reader.
3. EXPLAIN BACK: The first version's 112 functions were not independent: about half picked the same shingle as their minimum on any page, so two pages sharing that shingle already agreed on half of each band, and pairs far below 0.75 became candidates; it removed 2,184 pages of 22,879 where the fixed code removes 971. To catch such a bug, compare the signature's estimated similarity with exact Jaccard on a sample of candidates: 0.788 claimed against 0.335 true for the buggy code, 0.707 against 0.712 for the fixed one. From the aside: multipliers below 2^31 keep A·x + B under 4P, so mod P leaves at most four rising stretches and the smallest x is a candidate minimum for every function; keeping only the last 32 bits scrambles the order and alone repairs it (973 removals). I could not write from the main line alone what the fault was.
4. QUESTIONS:
   - "with small multipliers and the cut, 973 pages are removed, against 971 for the fixed code" (aside): if the cut alone repairs it, why does the fixed code also draw A up to P, and does either fix matter for the analysis?
   - "How to catch such a bug: compare the signatures' estimated similarity with the exact Jaccard on a sample of candidate pairs." Would section 6's candidate check at 0.75 have hidden this bug, by rejecting the bad pairs?
   - "the code's wraps past 2^64 ... make it not exactly that family either" (section 3 aside): is the fixed code then provably fine, or only measured fine?
5. MISCONCEPTION: that any set of hash functions with different random constants is automatically "independent"; or that the bug was too few hash functions.
6. FOLLOW: 4 (main line); the "Why" aside 3.

## 6. Candidate verification

1. LOST AT: None.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: Before a candidate pair joins two clusters, recompute both pages' shingles from their text, compute exact Jaccard, and accept the pair only if it reaches the threshold; LSH proposes, the check decides. Of 35,728 candidate pairs on the pool, 14,129 are at 0.8 or above, 17,447 below 0.75 (pairs at 0.6 to 0.75 are caught only 21 to 77% of the time but are many). A check at 0.5 barely changes removals (17,534 against 18,021); at 0.75 removals drop to 10,232 (43% fewer), and 1,906 of the 1,913 removed Cloudflare notices would stay. The check can only remove candidates, never add pairs LSH missed, and costs one exact Jaccard per candidate.
4. QUESTIONS:
   - "at 0.75 it also keeps junk copies a reader calls the same: a recipe choice, not settled by counts." Was a checked recipe trained on sparrow? The next section trains three recipes, none with a check.
   - "a candidate joins only at exact J ≥ 0.75": clusters can still chain through two accepted pairs (A-B 0.75, B-C 0.75, A-C lower); does the check stop chaining or only reduce it?
   - "Pairs left of it were proposed by the S-curve's lower part" (caption): could one use a wider LSH net (more bands) plus a check to catch nearly every pair above 0.75 (Olmo 3's approach in the aside)? What does that cost?
5. MISCONCEPTION: that after the check every removed page is at J ≥ 0.75 with the kept page (chains still exist).
6. FOLLOW: 5

## What stage 6 removed, and what sparrow gained

1. LOST AT: Main line: "Each measure, without stage 6 against 14 × 8 (gap; spread used; gap in spreads; for bits per byte + means worse without stage 6, for accuracy − means worse): C4 bits per byte +0.0252 (0.0114; 2.21), ..." Not a missing concept but a wall: seven measures with three numbers each and two sign conventions; accuracy switches to "points" while the noise-floor aside gives it as a share (0.0015 on HellaSwag means 0.15 points, so the 0.515 used is the pooled spread); and the section says "five measures" while seven are listed (Wikipedia and FineWeb-Edu are lesson 2's contrasts, not named as such here).
2. UNEXPLAINED: "points" (accuracy in percentage points, against the share used in lesson 2); which of the listed measures are "the five"; "first_wet" style recipe names only in sources.
3. EXPLAIN BACK: Three recipes (without stage 6, with 14 × 8, with 28 × 4) each train sparrow on the same 160M tokens, two seeds each. A verdict: the gap between two recipes divided by the spread used, the larger of the two recipes' pooled seed spread and FineWeb's three-seed noise floor (C4 0.0114); 3 or more counts, under 3 is "cannot tell". Every verdict is "cannot tell"; the closest is C4, 0.025 bits per byte worse without stage 6 (2.2 spreads at the floor, 4.4 on the pooled spread, every seed of one recipe better than every seed of the other), a reason for more seeds. Why so small: sparrow reads about 52% of the recipe once, so both pages of a near pair are read together only about 27% of the time, and near copies are 4.9% of the tokens; the exception is the Cloudflare notice, read about 1,000 times without stage 6, which the five measures cannot see.
4. QUESTIONS:
   - "both pages of a near pair only about 27% of the time (0.52 × 0.52)": the reason this matters (a copy harms only when it is read more than once) is left implicit; and in a run that reads its data several times, would stage 6 then show?
   - "aggressive stage 6, 28 bands of 4 (steep near 0.435)": what did its extra 14,000 removals look like; were good pages lost?
   - "each seed of one recipe better than each seed of the other": is the C4 lean from the 1,914 notices or from the other 16,000 near copies? Could a run without only the notices tell?
5. MISCONCEPTION: that near-duplicate removal does not matter (the page says it cannot be seen at this size and on these measures, but a reader skimming "cannot tell" everywhere will conclude "useless").
6. FOLLOW: 4

## 7. Global and per-crawl deduplication

1. LOST AT: Main line: "In one old crawl (2013-48), the 31B tokens kept trained a worse model than 171B tokens from the removed pages, deduplicated on their own": was this at the same number of training tokens? As written, "31B against 171B" reads like "more data wins", which would not say anything about which pages are better. Also "newest first" (which copy is kept, and why that order) needs a moment.
2. UNEXPLAINED: "weight 10" and "weight 1" in FineWeb2's rehydration (is a weight the number of times a page is repeated?); "Nemotron-CC" (named as NVIDIA's dataset, enough); "quality score" (deferred to lesson 7, flagged).
3. EXPLAIN BACK: Global deduplication runs stage 6 over all the data at once; per-crawl (or per-file) runs it on each crawl (file) separately, never comparing across. On the pool, file by file removes 3,696 pages, across the pool 18,021, almost 5 times as many. FineWeb first deduplicated its 96 crawls together and lost up to 90% of the oldest crawls for little gain; in one old crawl, the removed pages (deduplicated alone) trained better than the kept ones, so FineWeb deduplicated each crawl alone. Later recipes go global with rehydration: FineWeb2 keeps each page's cluster size and repeats kept pages by a weight from 1 to 10 set by how often pages of that cluster size are rejected by quality filters (a U shape); Nemotron-CC and Olmo 3 repeat by a quality score. Which is better is disputed.
4. QUESTIONS:
   - "what survives a global pass is what nobody copied, often not the best": why would copied pages be better? (Popular pages get copied?) The reason is not given.
   - "a U shape: pages with no copy and the most copied are rejected most": why are pages with no copy rejected so often?
   - "the pool is one crawl, so this is still per crawl in FineWeb's sense": would the course's pipeline at many crawls follow FineWeb (per crawl) or FineWeb2 (global plus rehydration)?
5. MISCONCEPTION: that removing more (global) always gives better data; the FineWeb 2013-48 result says the opposite.
6. FOLLOW: 4

## What near-duplicate detection cannot see, and the summary

1. LOST AT: None.
2. UNEXPLAINED: "semantic deduplication ... Advanced A4" (pointer, fine). The summary says "cannot tell on all five measures" while the section listed seven.
3. EXPLAIN BACK: Paraphrases share almost no 5-word pieces, so their J is near 0 and stage 6 keeps both; finding them needs embeddings and nearest neighbours (semantic dedup), costlier and harder to check. The summary lists the seven ideas, the stage counts (226,419 in, 18,021 removed, 208,398 kept; 15.3M of 309.3M tokens) and the sparrow verdict, and leaves open whether the kept page is worth training on (lesson 7).
4. QUESTIONS:
   - "It is far costlier, and its removals are harder to check.": by how much, and does anyone run it at crawl scale?
   - "one Cloudflare notice is still in the recipe": would a quality classifier remove it, and would that make near-dedup's choice of kept copy matter less?
5. MISCONCEPTION: that MinHash catches "the same content", including rewrites.
6. FOLLOW: 5

---

## End

Three places most likely to make a newcomer give up:

1. The sparrow result paragraph ("Each measure, without stage 6 against 14 × 8 (gap; spread used; gap in spreads; ...)"): seven measures, three numbers each, two sign conventions, a unit switch from share to points, and "five measures" against seven listed, all inline in one paragraph whose table is already on the right.
2. The bug section: its main line says neither what the first code did wrong nor what "our reconstruction" means, and leaves the step from "agreed on half of every band" to "the S-curve no longer held" to the reader; the "Why" aside is the hardest text of the lesson (stretches, 4P, "competes on equal terms").
3. Section 4's "aim at 0.75": the curve passes one half at 0.685 and catches only 77% at 0.75 and 21% at 0.6, while the text says "almost always" above and "almost never" well below; the reader is not told why FineWeb centres the curve below its target, so "threshold 0.75" stays vague exactly where the settings are supposed to be chosen.

Single change that would help most: in the sparrow section, replace the inline per-measure list with one sentence on C4 and a pointer to the table (with the table stating the units, the sign convention and which five measures are the course's main ones and which are lesson 2's contrasts). Close second: one main-line sentence in section 4 saying that 14 × 8 puts the curve's middle near 0.69 so that most pairs above 0.75 are caught, at the price of catching a fifth of pairs at 0.6.
