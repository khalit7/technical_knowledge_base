# Expert review, lesson 11 (final polish)

Checked text_final against text_v6, generate.py, generate_depth.py and the recomputations in ~/kb_data/evaluation/review_work/expert_l11/.

## Errors

None found.

## One optional hedge

- **Section 8:** "(RAGTruth's answers are long free text, wren's a verdict and a reason)" reads as the established cause. It is a plausible one, not a measured one. Suggest "probably because RAGTruth's answers are ...".

## Verified

- **Section 3, the 31:** the 5 label gaps, 6 disagreements with SciFact and 20 without support reproduce. "An estimate, since the judge is strict" is the right hedge.
- **Oracle prompt account:**
  - generate.py's prompt always says "the following three passages".
  - generate_depth.py names the count.
  - 166 of the 188 oracle prompts hold one abstract.
  - Of the 9 broken claims, 8 had one abstract and 6 became "Unable to answer". "Why is not measured" is right.
- **Section 1's kept result:** 49 of 63, and 133 against 125; the 17/9 detail is kept in the aside.
- **Section 3 counts:**
  - k = 3 against k = 10: 125 → 141 answerable claims right, 87 → 56 abstentions, 212 → 197 total (−5.0, −9.7 to −0.3).
  - The aside keeps every count.
- **"Depth buys evidence at the cost of abstention":** 10 more claims with the evidence in the prompt, 31 correct abstentions lost.
- **Section 10:** the headline caveat and its remedy (fix the headline before the runs, or correct for the number of comparisons) are right. The 4 fixes "under neither" are correctly called unexplained.
- **My three round 6 wording points are applied correctly:**
  - "says 'Unable to answer' on fewer of them";
  - cosine "near 1 when close", and "down to −1" in the aside;
  - "base 2 ... does not change nDCG".
- **RAGAS:** the noncommittal flag on each of the three generations, as now described, matches the v0.4.3 code.
- **0.734 and 0.612** are means over the 150 BM25 top-3 lists.
- **Section 8:** the formula, −0.24, the θ = 0 floor of 45.7% and "probably" are unchanged and right.
- **Moved material loses nothing:**
  - the oracle detail and why it is not a ceiling;
  - the depth counts;
  - the k = 1 result and the prompt-wording note;
  - section 9's split, version and size summary, which points to the existing aside.
- **Final scan:** nothing else is wrong.
