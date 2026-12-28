# Lesson 4 expert review v1

Scripts: review_work/expert_l4/verdicts.py, lid.py. Sources: datatrove 0.11.0 (world venv), lid.176.bin, arXiv 2406.17557v2, 2412.02595v2, 2506.20920v1, Google c4_utils.py (fetched 2026-12-28).

## Errors
1. **Section 3 chain table, tokens add to 101.0%.** "C4 line edits 2.1%" (analyse.py:49-50) includes edits on pages FineWeb later removes. The FineWeb row (8.5%) counts those pages before the edits, so 2.55M tokens are counted twice. Fix: edits on kept pages only, 2,745,101 tokens = **1.1%**. Add a sum row.
2. **"Short text: of 23,693 pages under 100 characters ... 20,077 pass."** This shows the opposite. Short top-English pages are dropped at 15.3%, against 16.3% for all top-English pages. Drop the short-text wrong drop (and "short ... scores low" in section 1), or use only the band's median length of 605 against 920 characters.
3. **"Mixed pages: the cookie notice"** is listed as a wrong drop, but cookie notices are JUNK in the labeller's prompt, so it is a right drop. The PHP page would fail Gopher anyway (alpha share 0.355, duplicate lines 0.367).
4. **"C4 as published ... (. ? ! " or ')":** c4_utils `_END_MARKS` has no `'`. datatrove added it.
5. **"The tests follow C4 ... later steps move by about their seed noise."** HellaSwag (2.7) and ARC-Easy (2.1) are "cannot tell". HellaSwag drops 0.2767 to 0.2674 at the C4 step, which is 4.6 pooled spreads.
6. **Noise floor rule missing, spreads not beside verdicts.** All pooled spreads exceed their floors: C4 0.0228, HS 0.0020, ARC 0.0059, PIQA 0.0068, SciQ 0.0126. Verdicts are unchanged: 7.0, 2.7, 2.1, 4.5, 3.2 (SciQ is marginal). Add the clause and the spreads.
7. **Epochs not beside comparisons** (lid 0.68, all 1.46, Gopher 1.18, none 0.12). All rules wins while repeating its data: say so beside the 7.0.
8. **One-seed steps get verdict-like numbers** ("-6.4", "Nearly all the gain comes with the first family") from a borrowed spread. Give values only, with "one seed, no verdict".
9. **"(the first pipeline, stages 1 to 6)"**: the README name is "the first pipeline without quality".
10. **20_read_d.html line 9 is missing its `<`**, so the page shows `p class="lr-slogan">` as text.

## Doubtful
- "worse on Wikipedia (1.601 against 1.540)": one seed each, and lid's seeds differ by 0.054 there.
- "table of 2,000,000 rows": the model has 2,040,010 rows (40,010 words plus 2M buckets). "One linear layer" is a hierarchical softmax.
- GlotLID "2,102 labels": FineWeb2 says 1,880 languages. Its thresholds are one sd below each language's median score; the "close neighbour" reason is the page's own.
- "0.1 is a typo": inference. A mean of 0.011 does not exclude 12.47%. Say "almost certainly", resting on the 8,674 and 154 page counts.
- Histogram method partly circular: the JUNK definition ("lists, no sentences") is about line structure. Pages were clipped to 1,500 tokens. "Mostly another language" biases the lid_band sample.
- Summary table pairs "removes alone" with wrong drops sampled from first failures.
- "626 for the pages it reads": 606 in chain order.
- "Exact deduplication" and "Quality classifiers" link to old pages; lesson 2 is not linked.
- Nemotron-CC 0.3 is right (the paper also uses pycld2). Cite the paper, not the old page.

## Ledger (20 depth units, seed 4)
Main line, so core: 6 (lid mechanism), 28 (corners), 31 (lid training data), 86 (line against page rule), 89 (terminal punctuation about 30%), 222 (right and wrong drops). Fragments 47 and 211 are navigation. The `where` field is empty on all 258 units.

## Correct
Every count in sections 2 to 7 against counts.json, and the Wilson intervals. lid.176 settings and the 15 n-grams of "crawl". The C4 swap (c4_filters.py:66-67; 187,068/175,532/13,501/1,965). FineWeb defaults (fineweb_quality_filter.py:20-21). The strict > (language_filter.py:63) against the paper's >=. Gopher thresholds and stop words. FineWeb: 16 candidates, 2013-48, 10.14/12.47/3.73%, about 22%, about 1%, 1.71B including embeddings, 28B tokens, about 30% on 2019-18. Nemotron Table 7. The 0.65 origin. C4's 0.99 with langdetect. FineWeb2's 40%. URL list 4.56M domains. Run values and epochs. The language-ID confound is stated. Old units are dated. Only placeholder emails. No em-dashes.
