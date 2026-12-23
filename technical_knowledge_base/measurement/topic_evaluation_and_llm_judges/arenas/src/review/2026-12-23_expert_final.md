# Expert check of the final polish, lesson 8 (text_final)

## Errors

None.

## Doubtful

1. **Section 3, step 3:** "robin-dpo moves 0.3 points, to 1546.1". From the rounded ratings, 1546.4 − 1546.1 = 0.3. Unrounded it is 1546.44 − 1546.06 = 0.38, which rounds to 0.4. Either is defensible; "under half a point" avoids the clash.
2. **Section 8 takeaway, reading the 3,000 votes as per variant.** The reading is right, and +14.2 depends on it entirely. If 3,000 were the total over 50 tests (60 votes each), the spread would be 173.7 / √(60 × 0.25) ≈ 45 points and the best of 50 would be about +100. Only the per-variant reading gives a number near the reply's +11. Suggest adding: "(read in total, 60 votes each, it would be about +100, far from the reply's +11)".

## Checked

1. **Section 8's uneven-sampling cell and aside** now say the figures cannot be checked against the paper's shares of data, which matches the reply's text. "Other assumptions (ties, the field, the method) are not given" is accurate.
2. **Section 2's bookkeeping sentence** is correct. **Section 5** now has the order right: the anchor's interval is zero because it is pinned, and the pin moves robin-sft's noise into every other player's interval.
3. **Section 3's three refits** match my unpenalised refits and claude_steps:
   - three alone: 1503.9 and 1425.4;
   - with no-brake (200 battles): robin-dpo 1546.4, robin-grpo 1470.1, no-brake 1031.8, a gap of 46;
   - all 320 battles: 1546.1.
   - The earlier 1.3 came from a different refit: dropping only robin-sft's 60 battles against robin-base, which keeps robin-base's other 60, gives 1547.35, so 1.3 points. Both figures are right for their refits; the new step list is the cleaner one.
   - The minus-infinity aside is exact.
4. **The rest of the polish:**
   - 217 battles: "only a 50% chance of detecting the gap (power)" is correct.
   - Section 7's rephrased sentence ("robin-dpo, robin-grpo and no-brake barely move") is correct.
   - Section 8's reason for the expected maximum (each rating's error is roughly normal) is correct.
   - Further reading's lesson 6 time (32 min, plus 8 in closed asides) matches its reading_time.json.
