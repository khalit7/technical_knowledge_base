# Explain-back check, lesson 4 (text_v1)

## Section by section

- **Opening:** correct. Omits the lesson 2 yardstick recap and the four can-do goals (except the buying question). Nothing wrong or added.
- **1. Language ID:** correct and complete. The four-page examples are only generalised. Its remark that training is implied but not stated applies to the table and layer values.
- **2. Threshold:** mostly correct. Skipped: **short text**, the first of the three listed wrong drops ("wrong drops are pages the score reads badly: code, LaTeX maths, mixed languages"), the GOOD/JUNK definition, RefinedWeb's reason for 0.65, and the warning that section 8 favours language ID by construction.
- **3. Rule filter:** correct and complete. Skipped only that the URL filter acts before the text is read.
- **4. Gopher:** correct and complete for what the lesson states.
- **5. C4:** correct and complete. Skipped only the T5 comparison point.
- **6. FineWeb:** correct but incomplete. Skipped the foundation of the method (**two versions of one crawl** with different model quality; more than 50 statistics, 16 candidates) and that the lesson stops at step 4 on our pool.
- **7. Paper vs code:** correct. "Pages that 0.1 would keep are absent from FineWeb" drops the qualification: 154 extra pages on **one WARC**.
- **8. Ablation:** mostly correct. "A gap is gap / pooled spread" is garbled (the step in pooled spreads is gap / spread). "75% of that recipe's tokens" drops "before deduplication". Skipped: **terminal punctuation alone** (1.405) and the warning that C4's reference text passed that rule; and the takeaway that later families buy less than the noise can show. "Read count is 160M divided by tokens" is not stated but follows.
- **Summary:** correct but thin; skips the table. Nothing added.

## Where the lesson is probably unclear (judged from the explanations and checked against the text)

1. **Section 2, wrong drops.** Short text disappeared from the explanation. Its bullet says 20,077 of 23,693 very short pages *pass*, which does not show a wrong drop.
2. **Section 8.** The terminal-punctuation result and reference-text bias did not survive. The Wikipedia figures (1.601, 1.540) appear in no table, and the spread used (0.0228) is not reconciled with lesson 2's.
3. **Section 6.** The two-crawl starting point was dropped: "deduplicated per crawl / across crawls" is unexplained at this point. The "Check yourself" aside puts JUNK at low values without naming a statistic, the reverse of line breaks per word.
4. **Section 4.** The explanation can only say "similar rules with their own limits": the statistics and limits for the other repetition and quality rules are not given.
5. **Section 1.** How the table and linear layer get their values is never said.

## Text defects the report found, confirmed in the lesson

- Section 5 shows a leaked fragment: `p class="lr-slogan">`.
- Section 5 presents 3 words / 5 sentences as Google's rules; section 7 says the paper has these swapped (5 words, 3 sentences).
- Section 3's answer says "section 8 gives both", but section 8 gives no alone-counts per family.
- Section 3's token column (27.0, 16.8, 1.7, 2.1, 8.5, 44.9) sums to 101.0%.
- The summary table introduces "alone" shares (13.0%, 41.7%) not shown in the body and puts them beside wrong-drop shares measured on first-failure samples.
