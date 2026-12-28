# Lesson 5 plan: Exact deduplication: hashes of documents and lines

Written 2026-12-28 by dc-l5 before any sparrow run. Numbers marked (run) come from the scripts in `lesson/` after they ran.

## Question
Lesson 4's language ID and rules judge one page at a time; they cannot see that the same page is in the pool thousands of times. How do we find exact copies, and what does removing them buy?

## Data and runs (plan fixed before running)
- **Text**: the WET recipe (Common Crawl's WET text through the world's stages 1, 3 and 4: URL filter, language ID, rule filters), because the trafilatura pool is still being extracted (the world's `first` recipe lands overnight 28 to 29 December). Every count names its text. When the trafilatura counts land, the stage table gets a second column (marked in the page source).
- **Copies in the pool** (`lesson/l5_pool.py`, CPU): every page of the 200 WET files hashed raw (lesson 1's count) and normalised as the world's `pipeline/exact_dedup.py` does; the most repeated texts with their number of hosts; where each copy ends in the WET recipe (URL filter, language ID, rules, or the dedup stage). The stage rerun with the world's own `exact_dedup()` on its input (the rules' edited text) and checked equal to `ids/first_wet/exact_dedup.removed.parquet`.
- **Line dedup** (`lesson/l5_lines.py`, CPU): on what the stage kept, every line after its first appearance deleted (lines trimmed; empty lines left): lines, characters and pages touched, pages that lose half or more, pages left under 50 words; one example page.
- **Memorization** (`lesson/l5_memo_build.py`, `l5_memo_eval.py`, `gpu_queue.sh`; card 1, lock gpu1, owner dc-l5, one run per hold, lower priority than dc-world, dc-l3, dc-l4): from the WET recipe after both dedup stages (first_wet, 208,398 pages, 294.0M tokens), 500 pages of 150 to 500 tokens (seed 5) in five groups of 100: never read (G0), read 1, 10, 30, 100 times (G1, G10, G30, G100).
  - `l5_dedup`: G1 to G100 once each plus random other pages, just over 160M tokens (one pass).
  - `l5_copies`: the same pages with G10, G30, G100 repeated 10, 30, 100 times as separate documents, and the same filler cut to the same size (4.35M tokens of copies replace 4.35M tokens of unique pages).
  - sparrow, 160M tokens, the world's `train.py` unchanged, seeds 0 and 1 for each (4 runs, `--save`).
  - Measures: (1) **verbatim continuation rate** per group: `<|endoftext|>` plus the page's first 32 tokens, greedy 50 tokens, share of pages whose 50 written tokens all equal the page's (Lee et al.'s test); also mean tokens matched before the first difference and bits per byte on each group's pages. (2) The main measure on both recipes: C4 bits per byte and the four tests' accuracy (chance beside), verdicts in pooled spreads (2 seeds each: rough).
  - Prediction (from Lee et al. and FineWeb Fig. 14): verbatim continuation rises steeply with copies (G100 high, G0 and G1 near zero); C4 bits per byte "cannot tell" (copies are 2.7% of the tokens).

## Core ideas (section headings; 7)
Opening: lesson 4 judged pages one at a time. The pool's most repeated texts (masked, harmless): 78,788 copies of one bot-check screen from 62,074 hosts; on the pages that reach the dedup stage, one captcha page 871 times, a service's terms of service 70 times. The question. You need: lessons 1, 2, 4.
1. **Exact duplicate**: two pages whose text is the same after normalising (lower case, runs of spaces to one). Counts: copies in the pool and where each goes (sum to the total); copies across pages against lesson 4's repeated lines inside one page.
2. **Deduplication design: item, match, action**: CS336's three questions; this lesson: exact match on documents and lines, keep one; near match is lesson 6.
3. **Hash function**: a fixed-size fingerprint; why not compare all pairs (235,787 pages: 27.8 billion pairs) and why a set of hashes is one pass; collisions and the birthday bound; the hash-size calculator (old page, moved here).
4. **Document-level exact dedup**: normalise, hash, keep the first; run once whole on six real pages (step list); the code that ran (the world's `exact_dedup.py`); the stage on the WET recipe: 235,787 in, 9,368 removed, 2,832 texts with copies, largest groups; why more than the raw copies (the rules' line edits); which copy is kept.
5. **Line-level dedup**: item = line; measured on what the stage kept: 10.6% of characters, 92% of pages touched, 30,651 pages lose half; the dentist page with holes; C4's three-sentence spans; FineWeb E.3 (line dedup trained worse).
6. **Memorization**: verbatim continuation; why bits per byte cannot show dedup at sparrow's size (FineWeb Fig. 14); the experiment and its result (run); the main measure's verdicts.
7. **Bloom filter**: a set of hashes in fixed memory; false positives by design and their formula; the old 4-step figure (moved here); DCLM's BFF in two sentences.
End: checklist, "Summary for later", still open: pages that differ by a date or a counter (lesson 6).

## Tempting wrong ideas
- Exact dedup finds most duplicates (DCLM Table 17: exact 13% vs suffix array 33%; templated pages differ by a few tokens).
- Dedup is only about quality (its first measured effects are memorization and train-test overlap).
- Line dedup is safe (FineWeb E.3).
- A Bloom filter answers exactly (false positives by design).
- A loss gain will show dedup's value on a small run (Fig. 14).

## At scale boxes
- Hash: Olmo 3 / Dolma 3 use a 128-bit text hash.
- Document dedup: Dolma 3: per-dump exact dedup removed 24%, then global a further 43%; 38.7B to 12.8B documents, "67%" (main text) or "66%" to 12.7B (appendix): the report disagrees with itself. DCLM Table 17: exact alone removed 13% of a 76B-token pool, CORE 24.7 to 26.0 at 1B weights.
- Memorization: Lee et al.: one C4 product description 61,036 times; dedup cuts memorized emission about 10 times.
- Bloom: DCLM's BFF on paragraphs (13-token n-grams, threshold 0.8, false-positive rate 0.01).

## Advanced (t-adv)
A1 every older section of this page unchanged with its ids: rd-why, rd-exact (its calculator moved to section 3), rd-sa, rd-bloom (its Fig. 4 moved to section 7), rd-scale, rd-prod; the old top (rd-top). A2 for lesson 6 (Near duplicates: MinHash and LSH), which takes them over: rd-mh, rd-uf, rd-sim, rd-sem, rd-iq. A3 from the course root's Dedup lab (copied, root unchanged): dd-s0, dd-s1, dd-s4, dd-s5, dd-s7, dd-s8. A4 the lesson's own depth: keep-repetition debate, Olmo 3 inconsistency, which copy to keep, run details. Method comparer tab unchanged (lesson 6 takes it over).

## Terms (where defined)
exact duplicate, normalise, copy, host, deduplication, item, match, action, hash function, fingerprint (hash value), collision, birthday bound, set, document-level dedup, line-level dedup, three-sentence span, memorization, verbatim continuation, greedy decoding, prompt, Bloom filter, bit array, false positive. From earlier lessons (re-defined in a clause): the pool, WET text, WARC, recipe, the WET recipe, sparrow, token, bits per byte, reference set, C4, seed, pooled spread, cannot tell, chance, accuracy, epoch, rule filters, language ID, Gopher repetition rule, C4 line rules, trafilatura, MinHash (named only, lesson 6).
